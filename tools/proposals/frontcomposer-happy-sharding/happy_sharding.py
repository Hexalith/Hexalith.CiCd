#!/usr/bin/env python3
"""Candidate-bound Happy-path execution and derived evidence. Never rebind native IDs."""
from collections import Counter
from decimal import Decimal
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

PROJECT = 'src/Hexalith.FrontComposer.SourceTools'
TESTS = 'tests/Hexalith.FrontComposer.SourceTools.Tests'
CONFIG = TESTS + '/Mutation/stryker-happy-path.json'
MANIFEST = TESTS + '/Mutation/mutation-target-manifest.json'
PARTITION = '.github/happy-sharding/partition-v1.json'
TRACE = 'eng/trace-mutation-run.py'
ROOTS = [PROJECT + '/Parsing', PROJECT + '/Transforms']
SELECTORS = ['Parsing/**/*.cs', 'Transforms/**/*.cs', '!Emitters/**/*.cs', '!**/*.g.cs',
             '!**/*.generated.cs', '!**/obj/**/*.cs', '!**/bin/**/*.cs']
WORK = Path('artifacts/happy-sharding')
LEGACY = Path('artifacts/mutation/happy-path')
NAME = 'source-tools-happy-path'
REPORTS = {kind: 'reports/' + NAME + '.' + kind for kind in ('json', 'html')}
DERIVED = LEGACY / 'derived' / REPORTS['json']
ARMS = ('happy-1', 'happy-2')
EXECUTED = {'Killed', 'Timeout', 'Survived'}
DETECTED = {'Killed', 'Timeout'}
VALID = DETECTED | {'NoCoverage', 'Survived'}
FILTER = 'Removed by mutate filter'
PLACEHOLDER = {'language': 'none', 'source': 'File ignored by mutate filter', 'mutants': []}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n').encode()


def unique(pairs):
    row = dict(pairs)
    require(len(row) == len(pairs), 'Duplicate JSON member')
    return row


def decode(data):
    def invalid(value):
        raise ValueError('Non-JSON number: ' + value)
    return json.loads(data, object_pairs_hook=unique, parse_constant=invalid)


def regular(path):
    require(path.is_file() and path.absolute() == path.resolve(), f'Missing or linked input: {path}')
    return path.read_bytes()


def read(path):
    return decode(regular(path))


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root)


def gittext(root, *args):
    return git(root, *args).decode().strip()


def module(root, name, path):
    spec = importlib.util.spec_from_file_location(name, root / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def scope(root, config, manifest, partition):
    settings = config['stryker-config']
    require(settings['mutate'] == SELECTORS and manifest['approvedTargetRoots'] == ROOTS,
            'Unsupported Happy-path target selectors or manifest roots')
    expected = {'coverage-analysis': 'perTest', 'concurrency': 2, 'additional-timeout': 170000,
                'test-case-filter': 'Category!=MutationErrorHandling&Category!=Performance',
                'thresholds': {'break': 80, 'high': 80, 'low': 80}}
    require(all(settings[k] == v for k, v in expected.items()), 'Happy-path execution contract drift')
    require([row['threshold'] for row in manifest['segments'] if row['name'] == 'happy-path'] == [80],
            'Happy-path declared floor drift')
    require(partition['schema'] == 'hexalith.frontcomposer-happy-partition.v1'
            and set(partition['shards']) == set(ARMS), 'Unsupported partition')
    paths = {}
    for entry in git(root, 'ls-tree', '-r', '-z', 'HEAD', '--', *ROOTS).decode().split('\0'):
        if not entry:
            continue
        meta, path = entry.split('\t', 1)
        if path.endswith('.cs') and not path.endswith(('.g.cs', '.generated.cs')) and not (
                {'bin', 'obj'} & set(path.split('/')[:-1])):
            require(meta.startswith('100644 blob ') and re.fullmatch(r'[A-Za-z0-9_./-]+\.cs', path),
                    'Ambiguous or nonregular target: ' + path)
            paths[path] = meta.split()[-1]
    groups = {arm: partition['shards'][arm]['paths'] for arm in ARMS}
    flat = groups[ARMS[0]] + groups[ARMS[1]]
    require(all(groups.values()) and len(flat) == len(set(flat)) and set(flat) == set(paths),
            'Partition is not disjoint and equal to the exact committed Happy-path scope')
    return groups, paths


def run_identity():
    return {key: os.environ[key] for key in ('GITHUB_REPOSITORY', 'GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT')}


class Candidate:
    def __init__(self, root):
        self.root = root
        # The producer and consumer must each prepare and verify the private executable.
        self.compat = module(root, 'compat', 'eng/stryker_compat.py')
        self.finite = module(root, 'finite', 'eng/check-mutation-triage.py')
        self.definition, self.inputs = self.compat.load_definition(root)
        self.compat.verify_source(root, self.inputs)
        self.config = read(root / CONFIG)
        self.groups, self.paths = scope(root, self.config, read(root / MANIFEST), read(root / PARTITION))
        self.private = self.compat.tool_root(self.inputs)
        self.build = self.compat.verify_build(self.private, self.definition, self.inputs)
        self.commit = gittext(root, 'rev-parse', 'HEAD')
        require(self.commit == os.environ['GITHUB_SHA'], 'Checkout is not the selected candidate')
        self.identity = {
            'tree': gittext(root, 'rev-parse', 'HEAD^{tree}'),
            'inputs': {path: {'blob': gittext(root, 'rev-parse', 'HEAD:' + path),
                              'sha256': digest(regular(root / path))}
                       for path in (CONFIG, MANIFEST, PARTITION, TRACE, '.config/dotnet-tools.json',
                                    'eng/mutation-artifact-policy.ps1', 'eng/validate-stryker-reports.ps1',
                                    '.github/happy-sharding/happy_sharding.py',
                                    '.github/workflows/mutation-property-nightly.yml')},
            'repository': os.environ['GITHUB_REPOSITORY'],
        }

    def invocation(self, arm):
        args, legacy = self.compat.invocation(self.root, self.private, 'happy-path', self.build)
        settings = decode(encode(self.config))
        if arm != 'control':
            settings['stryker-config']['mutate'] = [p.removeprefix(PROJECT + '/') for p in self.groups[arm]] + SELECTORS[2:]
            # Only the pooled gate applies an 80% floor. Keep the display thresholds unchanged.
            settings['stryker-config']['thresholds']['break'] = 0
            args[args.index('--config-file') + 1] = '../../' + (WORK / 'worker-config.json').as_posix()
        return args, settings, {'candidate': self.identity, 'private_invocation': legacy,
                                'arm': arm, 'execution_config_sha256': digest(
                                    regular(self.root / CONFIG) if arm == 'control' else encode(settings)),
                                'arguments': [args[0], '$PRIVATE_BUILD/runtime/Stryker.CLI.dll', *args[2:]]}


def report_pair(directory, *, published=False):
    native = read(directory / REPORTS['json'])
    html = regular(directory / REPORTS['html']).decode()
    start, delimiter, payload = html.partition('\n            app.report = ')
    embedded, end, _ = payload.partition(';\n\n            function updateTheme()')
    require(delimiter and end and start.startswith('<!DOCTYPE html>') and '<mutation-test-report-app ' in start
            and html.rstrip().endswith('</html>'), 'Native JSON and HTML differ or are incomplete')
    rendered = decode(embedded.replace('<" + "', '<'))
    def comparable(report):
        if not published:
            return report
        # Both originals must agree in full. The existing publication policy
        # scans decoded JSON but encoded HTML, which can normalize path-like
        # text inside test source literals differently. Compare the published
        # ownership, mutation rows and discovered tests without that text.
        tests = {}
        for path, file in report['testFiles'].items():
            require(isinstance(file['source'], str), 'Missing published native test source')
            tests[path] = {key: value for key, value in file.items() if key != 'source'}
        return {**report, 'testFiles': tests}

    require(comparable(rendered) == comparable(native), 'Native JSON and HTML differ or are incomplete')
    return native


def inspect(native, prefix, owned, source, finite):
    require(set(native) == {'files', 'projectRoot', 'schemaVersion', 'testFiles', 'thresholds'}
            and native['schemaVersion'] == '2' and native['projectRoot'] == prefix + PROJECT
            and native['thresholds'] == {'high': 80, 'low': 80}, 'Unexpected Happy-path report contract')
    test_prefix = prefix + TESTS + '/'
    tests, test_ids, semantic = {}, set(), {}
    for raw, file in native['testFiles'].items():
        require(raw.startswith(test_prefix), 'Unexpected native test path')
        path = raw.removeprefix(prefix)
        require(re.fullmatch(r'[A-Za-z0-9_./-]+\.cs', path) and '..' not in path.split('/')
                and file['language'] == 'cs' and isinstance(file['source'], str), 'Malformed native test file')
        cases = []
        for row in file['tests']:
            ident = row['id']
            require(re.fullmatch(r'[0-9a-f]{64}', ident) and ident not in test_ids, 'Invalid or duplicate native test ID')
            test_ids.add(ident)
            cases.append(encode([row['name'], row['location']]))
        semantic[path] = (file['source'], sorted(cases))
        tests[path] = file
    require(test_ids, 'Missing test inventory')
    ids, rows, metadata, files = set(), {}, {}, {}
    for raw, file in native['files'].items():
        require(raw.startswith(prefix + PROJECT + '/'), 'Unexpected native source path')
        path = raw.removeprefix(prefix)
        expected = source(path)
        if file == PLACEHOLDER:
            require(path not in owned, 'Owned file was replaced by a filtered placeholder')
            continue
        real = finite.canonical(file['source'])
        require(file['language'] == 'cs' and real == expected, 'Native source differs from committed source: ' + path)
        is_owned = path in owned
        if is_owned or file['mutants']:
            files[path] = file
        for row in file['mutants']:
            ident, status = row['id'], row['status']
            require(re.fullmatch(r'(?:0|[1-9][0-9]*)', ident) and ident not in ids, 'Invalid or duplicate native mutant ID')
            ids.add(ident)
            require(status in VALID | {'Ignored', 'CompileError'} and type(row['static']) is bool,
                    'Unknown native status or static flag')
            for name in ('killedBy', 'coveredBy'):
                refs = row[name]
                require(type(refs) is list and len(refs) == len(set(refs)) and set(refs) <= test_ids,
                        'Duplicate or dangling native test reference')
            invalid = finite.qualified_invalid_candidate(row)
            require(status != 'CompileError' or invalid, 'Unqualified compiler candidate')
            filtered = status == 'Ignored' and row.get('statusReason') == FILTER and not row['killedBy']
            require(not filtered if is_owned else filtered or invalid, 'Wrong-owner execution or filtered owner row')
            loc = row['location']
            span = tuple(loc[edge][axis] for edge in ('start', 'end') for axis in ('line', 'column'))
            require(all(type(i) is int and i > 0 for i in span) and span[:2] < span[2:]
                    and finite.extract(real, span), 'Invalid native source span')
            require(isinstance(row['mutatorName'], str) and row['mutatorName'] and isinstance(row['replacement'], str),
                    'Missing native mutator or replacement')
            key = path, digest(real.encode()), span, row['mutatorName'], finite.canonical(row['replacement'])
            require(key not in rows and key not in metadata, 'Duplicate canonical mutant identity')
            (rows if is_owned else metadata)[key] = row
    require(rows, 'Empty owned mutant inventory')
    return rows, metadata, files, tests, semantic


def logged_selector(row):
    parts = []
    for token in row['Glob']['Tokens']:
        kind = token['$type']
        if kind == 'WildcardDirectoryToken':
            parts.append(('/' if token.get('LeadingPathSeparator') else '') + '**/')
        elif kind == 'WildcardToken':
            parts.append('*')
        elif kind == 'PathSeparatorToken':
            parts.append('/')
        else:
            require(kind == 'LiteralToken' and re.fullmatch(r'[A-Za-z0-9_.-]+', token['Value']),
                    'Unsupported effective file selector')
            parts.append(token['Value'])
    require(type(row['IsExclude']) is bool and row['TextSpans'] == [
        {'Start': 0, 'End': 2147483647, 'Length': 2147483647, 'IsEmpty': False, '$type': 'TextSpan'}],
        'Effective selector does not cover the whole file')
    return ('!' if row['IsExclude'] else '') + ''.join(parts)


def read_trace(path, inventory, elapsed, settings, root, output=LEGACY.as_posix()):
    issued, finished, start, exit_events = set(), set(), [], []
    outputs, effective, scores = Counter(), [], []
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            if line.startswith('mutation-diagnostics '):
                row = decode(line.removeprefix('mutation-diagnostics '))
                if row['event'] == 'diagnostic-scope':
                    require(row['execution'] == 'direct', 'Not a directly traced private worker')
                    start.append(row['unix_time'])
                if row['event'] == 'command-exit':
                    exit_events.append(row)
                require(row['event'] != 'wrapper-signal', 'Worker cancelled')
                continue
            if line.rstrip() in ('Your json report has been generated at:', 'Your html report has been generated at:'):
                outputs[line.rstrip()] += 1
            score = re.fullmatch(r'\[\d\d:\d\d:\d\d INF\] The final mutation score is (\d+(?:\.\d+)?)\s*%', line.rstrip())
            if score:
                scores.append(Decimal(score[1]))
            stamped = re.match(r'^\[\d\d:\d\d:\d\d DBG\] (.*)', line)
            if stamped:
                msg = stamped[1]
                if msg.startswith('Stryker started with options: '):
                    effective.append(decode(msg.removeprefix('Stryker started with options: ')))
                attempted = (re.match(r'^MtpRunner-\d+: Testing mutant\(s\) \[([0-9]+)\] with active mutation ID: \1$', msg)
                             or re.match(r'^MtpRunner-\d+: Wrote mutant ID ([0-9]+) to memory-mapped file ', msg))
                ended = re.match(r'^Test run for ([0-9]+):', msg)
                if attempted:
                    issued.add(attempted[1])
                if ended:
                    finished.add(ended[1])
    require(len(start) == len(exit_events) == 1 and exit_events[0]['exit_code'] == 0
            and 0 < exit_events[0]['unix_time'] - start[0] <= elapsed + 1 and sorted(outputs.values()) == [1, 1],
            'Missing worker start, successful exit, or full reporter completion')
    expected = {row['id'] for row in inventory.values() if row['status'] in EXECUTED}
    require(expected and issued == finished == expected, 'Worker log does not account for exactly the owned executed mutants')
    project = root + '/' + PROJECT
    fields = {'WorkingDirectory': project, 'ProjectPath': project, 'Concurrency': settings['concurrency'],
              'AdditionalTimeout': settings['additional-timeout'], 'TimeoutRatio': 2,
              'ReportFileName': NAME, 'Reporters': [name.title() for name in settings['reporters']],
              'TestCaseFilter': settings['test-case-filter'], 'OptimizationMode': 'CoverageBasedTest',
              'TestRunner': 'MicrosoftTestPlatform', 'BreakOnInitialTestFailure': True,
              'OutputPath': project + '/../../' + output,
              'Thresholds': {**{k.title(): v for k, v in settings['thresholds'].items()}, '$type': 'Thresholds'}}
    require(len(effective) == 1 and all(effective[0].get(k) == v for k, v in fields.items())
            and [logged_selector(row) for row in effective[0]['Mutate']] == settings['mutate'],
            'Worker effective config does not match the candidate invocation')
    counts = Counter(row['status'] for row in inventory.values())
    valid, detected = sum(counts[s] for s in VALID), sum(counts[s] for s in DETECTED)
    require(len(scores) == 1 and valid > 0 and abs(Decimal(100 * detected) / valid - scores[0]) <= Decimal('0.005'),
            'Native terminal score does not match the executed inventory')
    return sorted(expected, key=int)


def source_reader(candidate):
    root, commit = candidate.root, candidate.commit
    cache = {}
    def source(path):
        require(re.fullmatch(r'[A-Za-z0-9_./-]+\.cs', path) and '..' not in path.split('/'),
                'Noncanonical source path')
        if path not in cache:
            cache[path] = candidate.finite.canonical(git(root, 'show', commit + ':' + path).decode('utf-8-sig'))
        return cache[path]
    return source


def capture(candidate, arm):
    root = candidate.root
    destination = root / LEGACY
    require(not destination.exists(), 'Refusing to overwrite previous native output')
    work = root / WORK
    work.mkdir(parents=True, exist_ok=False)
    args, config, invocation = candidate.invocation(arm)
    if arm != 'control':
        (work / 'worker-config.json').write_bytes(encode(config))
    else:
        # This is the actual unsharded invocation, not a receipt for the derived union.
        args = [sys.executable, str(root / 'eng/stryker_compat.py'), 'run', 'happy-path']
    log = work / 'private-worker.log'
    with log.open('xb') as stream:
        started = time.monotonic()
        result = subprocess.run([sys.executable, str(root / TRACE), '--', *args],
                                cwd=root / PROJECT, stdout=stream, stderr=subprocess.STDOUT)
        elapsed = time.monotonic() - started
    require(result.returncode == 0, f'{arm} private worker returned {result.returncode}')
    native = report_pair(destination)
    owned = candidate.paths if arm == 'control' else candidate.groups[arm]
    original = inspect(native, str(root) + '/', owned, source_reader(candidate), candidate.finite)
    completed = read_trace(log, original[0], elapsed, config['stryker-config'], str(root))
    originals = {name: digest(regular(destination / path)) for name, path in REPORTS.items()}
    if arm == 'control':
        require(read(destination / 'tool-provenance.json') == invocation['private_invocation'],
                'Native unsharded provenance differs')
    # Normalize only a publication copy. Originals stay in the producer's
    # private workspace and are never selected by upload-artifact.
    raw = work / 'originals'
    destination.rename(raw)
    for path in (*REPORTS.values(), *(['tool-provenance.json'] if arm == 'control' else [])):
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(raw / path, target)
    subprocess.run(['pwsh', '-NoProfile', '-File', 'eng/prepare-mutation-artifacts.ps1', '-Segment', 'happy-path'],
                   cwd=root, check=True)
    capture_record = read(destination / 'publication-digests.json')
    published = report_pair(destination, published=True)
    # The publication copy may normalize paths, but may not alter the owned mutations.
    require(inspect(published, './', owned, source_reader(candidate), candidate.finite)[0] == original[0],
            'Publication changed owned mutant rows')
    bindings = {name: {'original': originals[name], 'published': digest(regular(destination / path))}
                for name, path in REPORTS.items()}
    check_publication(destination, arm, capture_record, bindings)
    with log.open('rb') as stream:
        trace_sha = hashlib.file_digest(stream, 'sha256').hexdigest()
    receipt = {'schema': 'hexalith.happy-worker.v1', 'invocation': invocation, 'run': run_identity(),
               'exit': result.returncode, 'elapsed_seconds': round(elapsed, 6), 'executed_ids': completed,
               'trace_sha256': trace_sha,
               'publication_sha256': digest(regular(destination / 'publication-digests.json')), 'reports': bindings}
    (destination / 'happy-worker.json').write_bytes(encode(receipt))
    print(f'{arm} completed in {elapsed:.2f} seconds. Native debug trace retained locally only.')


def check_publication(directory, arm, capture, bindings):
    require((capture['schema'], capture['segment'], capture['capture']) ==
            ('hexalith.mutation-publication.v1', 'happy-path', 'before-first-preparation'),
            'Invalid worker publication capture')
    expected = set(REPORTS.values())
    if arm == 'control':
        expected.add('tool-provenance.json')
    rows = {row['path']: row for row in capture['files']}
    require(len(rows) == len(capture['files']) and set(rows) == expected, 'Wrong publication inventory')
    require(set(bindings) == set(REPORTS), 'Incomplete native publication binding')
    for name, path in REPORTS.items():
        row = rows[path]
        require(bindings[name] == {'original': row['originalSha256'], 'published': row['publishedSha256']}
                and re.fullmatch(r'[0-9a-f]{64}', row['originalSha256'])
                and digest(regular(directory / path)) == row['publishedSha256'], 'Native publication hash mismatch')
    if arm == 'control':
        row = rows['tool-provenance.json']
        require(row['originalSha256'] == row['publishedSha256'] ==
                digest(regular(directory / 'tool-provenance.json')), 'Unsharded tool receipt hash mismatch')


def verify_arm(candidate, arm, directory, control_sha):
    files = set()
    for path in directory.rglob('*'):
        require(not path.is_symlink() and (path.is_dir() or path.is_file()), 'Unexpected worker artifact entry')
        if path.is_file():
            files.add(path.relative_to(directory).as_posix())
    expected_files = {'happy-worker.json', 'publication-digests.json', *REPORTS.values()}
    if arm == 'control':
        expected_files.add('tool-provenance.json')
    require(files == expected_files, 'Worker artifact inventory is missing or ambiguous')
    receipt_bytes = regular(directory / 'happy-worker.json')
    receipt = decode(receipt_bytes)
    require(receipt['schema'] == 'hexalith.happy-worker.v1' and type(receipt['exit']) is int
            and receipt['exit'] == 0 and type(receipt['elapsed_seconds']) in (int, float)
            and receipt['elapsed_seconds'] > 0 and re.fullmatch(r'[0-9a-f]{64}', receipt['trace_sha256']),
            'Worker did not complete successfully')
    expected = candidate.invocation(arm)[2]
    require(receipt['invocation'] == expected, 'Worker source/config/independent private build provenance differs')
    if arm == 'control':
        require(digest(receipt_bytes) == control_sha and
                receipt['run']['GITHUB_RUN_ID'] == os.environ['CONTROL_RUN_ID'] and
                receipt['run']['GITHUB_REPOSITORY'] == run_identity()['GITHUB_REPOSITORY'] and
                read(directory / 'tool-provenance.json') == expected['private_invocation'],
                'Unreviewed or mismatched unsharded control')
    else:
        require(receipt['run'] == run_identity(), 'Worker run or attempt differs')
    publication = regular(directory / 'publication-digests.json')
    require(digest(publication) == receipt['publication_sha256'], 'Worker publication receipt hash mismatch')
    check_publication(directory, arm, decode(publication), receipt['reports'])
    owned = candidate.paths if arm == 'control' else candidate.groups[arm]
    scanned = inspect(report_pair(directory, published=True), './', owned, source_reader(candidate), candidate.finite)
    require(receipt['executed_ids'] == sorted((row['id'] for row in scanned[0].values()
                                              if row['status'] in EXECUTED), key=int),
            'Worker execution inventory differs from report')
    return scanned, digest(receipt_bytes)


def combine(control, shards, scope_paths):
    expected, baseline_metadata, _, _, baseline_tests = control
    combined, ids, files, test_files, test_ids, deltas = {}, set(), {}, {}, {}, []
    outside_files = {}
    def metadata_identity(rows):
        # Native test IDs depend on the checkout. The report retains them
        # verbatim, but coverage links on ignored rows are not execution.
        return {key: {k: v for k, v in row.items() if k != 'coveredBy'} for key, row in rows.items()}

    for arm, (rows, metadata, worker_files, tests, semantic) in zip(ARMS, shards, strict=True):
        require(semantic == baseline_tests, 'Discovered test inventory differs from unsharded control')
        outside = {key: row for key, row in metadata.items() if key[0] not in scope_paths}
        require(metadata_identity(outside) == metadata_identity(baseline_metadata)
                and set(metadata) <= set(expected) | set(baseline_metadata), 'Unexpected non-owner metadata inventory')
        require(all(row['id'] == expected[key]['id'] and row['static'] == expected[key]['static']
                    for key, row in metadata.items() if key not in outside),
                'Non-owner native identity differs from the control')
        if arm == ARMS[0]:
            outside_files = {path: worker_files[path] for path in {key[0] for key in outside}}
        worker_files = {path: file for path, file in worker_files.items()
                        if any(key[0] == path for key in rows)}
        require(not (set(files) & set(worker_files)), 'Duplicate owned files')
        files.update(worker_files)
        for key, row in rows.items():
            ident = row['id']
            require(key not in combined and ident not in ids, 'Duplicate owned mutant')
            require(key in expected, 'Unexpected owned mutant')
            before = expected[key]
            require(ident == before['id'] and row['static'] == before['static'],
                    'Native identity drift. Owner review required; no ID rebinding.')
            if before['status'] != row['status']:
                deltas.append({'worker': arm, 'path': key[0], 'id': ident,
                               'source_sha256': key[1], 'span': list(key[2]), 'mutator': key[3],
                               'baseline': before['status'], 'shard': row['status']})
            combined[key] = row
            ids.add(ident)
        for path, file in tests.items():
            target = test_files.setdefault(path, {**file, 'tests': []})
            for case in file['tests']:
                key = case['id']
                if key in test_ids:
                    require(test_ids[key] == (path, case), 'Native test ID collision')
                else:
                    test_ids[key] = path, case
                    target['tests'].append(case)
    require(set(combined) == set(expected), 'Missing owned mutants against complete unsharded control')
    # Keep matched nonexecuted metadata once for the unchanged strict and finite
    # checks. It is not part of the owned inventory or score.
    for path, file in outside_files.items():
        for row in file['mutants']:
            require(row['id'] not in ids and set(row['coveredBy']) <= set(test_ids) and not row['killedBy'],
                    'Non-owner metadata collides with an owned ID or has execution references')
            ids.add(row['id'])
        files[path] = file
    counts = Counter(row['status'] for row in combined.values())
    detected = sum(counts[status] for status in DETECTED)
    valid = sum(counts[status] for status in VALID)
    require(valid > 0, 'No valid mutants')
    derived = {'schemaVersion': '2', 'projectRoot': './' + PROJECT, 'thresholds': {'high': 80, 'low': 80},
               'files': {'./' + p: file for p, file in files.items()},
               'testFiles': {'./' + p: file for p, file in test_files.items()}}
    score = {'owned': len(combined), 'nonexecuted_outside_scope': len(baseline_metadata),
             'detected': detected, 'valid': valid, 'statuses': dict(counts),
             'score_percentage': f'{Decimal(100 * detected) / valid:.2f}', 'floor': 80,
             'passes_floor': 100 * detected >= 80 * valid, 'status_differences': deltas}
    return derived, score


def aggregate(candidate, verify_only):
    root = candidate.root
    sha = os.environ['CONTROL_SHA256']
    require(re.fullmatch(r'[0-9a-f]{64}', sha), 'Missing reviewed control receipt SHA-256')
    evidence = {arm: verify_arm(candidate, arm, root / WORK / arm, sha) for arm in ('control', *ARMS)}
    derived, result = combine(evidence['control'][0], [evidence[a][0] for a in ARMS], candidate.paths)
    payload = encode(derived)
    audit = {'schema': 'hexalith.happy-derived-evidence.v1', 'kind': 'derived, not a native report',
             'source_commit': candidate.commit, 'source_tree': candidate.identity['tree'],
             'build_digest': candidate.build['build_digest'], 'informational_version': candidate.build['informational_version'],
             'worker_receipts': {arm: row[1] for arm, row in evidence.items()},
             'derived_sha256': digest(payload), **result}
    if not verify_only:
        (root / DERIVED).parent.mkdir(parents=True, exist_ok=False)
        (root / DERIVED).write_bytes(payload)
        (root / 'artifacts/mutation/happy-derived-evidence.json').write_bytes(encode(audit))
    else:
        require(regular(root / DERIVED) == payload
                and read(root / 'artifacts/mutation/happy-derived-evidence.json') == audit,
                'Derived report or provenance receipt was modified')
    if not verify_only:
        require(result['passes_floor'], 'Happy-path pooled score is below 80%')
    print(encode(audit).decode(), end='')


def main():
    root = Path(gittext(Path.cwd(), 'rev-parse', '--show-toplevel')).resolve()
    mode, *args = sys.argv[1:]
    if mode == 'scope' and not args:
        _, paths = scope(root, read(root / CONFIG), read(root / MANIFEST), read(root / PARTITION))
        print(f'{len(paths)} exact tracked Happy-path target files')
    elif mode == 'capture' and len(args) == 1 and args[0] in ('control', *ARMS):
        capture(Candidate(root), args[0])
    elif mode in ('aggregate', 'verify-derived') and not args:
        aggregate(Candidate(root), mode == 'verify-derived')
    else:
        raise ValueError('Expected scope, capture <arm>, aggregate, or verify-derived')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
        print(f'Happy-path evidence refused: {error}', file=sys.stderr)
        raise SystemExit(1)
