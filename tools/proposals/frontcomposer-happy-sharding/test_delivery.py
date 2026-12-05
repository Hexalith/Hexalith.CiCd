"""Focused proposal controls, plus optional read-only replay of historical native artifacts."""
from copy import deepcopy
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import happy_sharding as h

A, B = (h.PROJECT + '/Parsing/' + p + '.cs' for p in ('A', 'B'))
CASE = 'ab' * 32
LOCAL_RUN = {'GITHUB_REPOSITORY': 'Hexalith/Hexalith.FrontComposer',
             'GITHUB_RUN_ID': '111', 'GITHUB_RUN_ATTEMPT': '1'}
FINITE = SimpleNamespace(canonical=lambda source: source,
                         extract=lambda source, span: source,
                         qualified_invalid_candidate=lambda _: False)


def mutation(ident, status='Killed', replacement='x', **extra):
    return {'id': str(ident), 'status': status, 'mutatorName': 'String', 'replacement': replacement,
            'location': {'start': {'line': 1, 'column': 1}, 'end': {'line': 1, 'column': 2}}, 'static': False,
            'coveredBy': [CASE], 'killedBy': [CASE] if status == 'Killed' else [], **extra}


def native(files):
    return {'schemaVersion': '2', 'projectRoot': './' + h.PROJECT, 'thresholds': {'high': 80, 'low': 80},
            'files': {'./' + p: {'language': 'cs', 'source': 'y', 'mutants': rows} for p, rows in files.items()},
            'testFiles': {'./' + h.TESTS + '/Test.cs': {'language': 'cs', 'source': 't',
                          'tests': [{'id': CASE, 'name': 'case', 'location': {}}]}}}


def scan(files, owners):
    return h.inspect(native(files), './', owners, lambda _: 'y', FINITE)


def publish(directory, body):
    for name in h.REPORTS.values():
        (directory / name).parent.mkdir(exist_ok=True, parents=True)
    (directory / h.REPORTS['json']).write_bytes(h.encode(body))
    (directory / h.REPORTS['html']).write_bytes(
        b'<!DOCTYPE html><mutation-test-report-app id="app">\n            app.report = ' + h.encode(body).rstrip() +
        b';\n\n            function updateTheme()...</html>')
    rows, binding = [], {}
    for kind, path in h.REPORTS.items():
        sha = h.digest((directory / path).read_bytes())
        rows.append({'path': path, 'originalSha256': sha, 'publishedSha256': sha})
        binding[kind] = {'original': sha, 'published': sha}
    record = {'schema': 'hexalith.mutation-publication.v1', 'segment': 'happy-path',
              'capture': 'before-first-preparation', 'files': rows}
    publication = h.encode(record)
    (directory / 'publication-digests.json').write_bytes(publication)
    return binding, h.digest(publication)


class Inventory(unittest.TestCase):
    def setUp(self):
        self.control = scan({A: [mutation(1), mutation(2, replacement='z')], B: [mutation(3)]}, [A, B])
        self.left = scan({A: [mutation(1), mutation(2, replacement='z')]}, [A])
        self.right = scan({B: [mutation(3)]}, [B])

    def test_pooled_floor_not_average_or_per_worker(self):
        left = [mutation(i, replacement=str(i)) for i in range(1, 10)]
        right = [mutation(10, status='Survived')]
        _, score = h.combine(scan({A: left, B: right}, [A, B]),
                             [scan({A: left}, [A]), scan({B: right}, [B])], [A, B])
        self.assertEqual((score['detected'], score['valid'], score['passes_floor']), (9, 10, True))

    def test_pooled_score_boundary_exact_integer_comparison(self):
        left = [mutation(1), mutation(2, replacement='z'), mutation(4, replacement='zz')]
        for count, floor in ((1, True), (2, True), (3, False)):
            right = [mutation(3)]
            right += [mutation(10 + i, status='Survived', replacement=str(i)) for i in range(count - 1)]
            _, score = h.combine(scan({A: left, B: right}, [A,B]),
                                 [scan({A: left}, [A]), scan({B: right}, [B])], [A,B])
            self.assertEqual(score['passes_floor'], floor)

    def test_missing_owned_mutant(self):
        with self.assertRaisesRegex(ValueError, 'Missing owned mutants'):
            h.combine(self.control, [scan({A: [mutation(1)]}, [A]), self.right], [A, B])

    def test_duplicate_native_and_duplicate_canonical(self):
        for rows, reason in (([mutation(1), mutation(1, replacement='other')], 'duplicate native'),
                             ([mutation(1), mutation(7)], 'Duplicate canonical')):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                scan({A: rows}, [A])

    def test_wrong_owner_and_ignored_owner(self):
        with self.assertRaisesRegex(ValueError, 'Wrong-owner'):
            scan({A: [mutation(1)], B: [mutation(2)]}, [A])
        with self.assertRaisesRegex(ValueError, 'filtered owner'):
            scan({A: [mutation(1, status='Ignored', statusReason=h.FILTER)]}, [A])

    def test_no_native_id_rebinding(self):
        with self.assertRaisesRegex(ValueError, 'Native identity drift'):
            h.combine(self.control, [self.left, scan({B: [mutation(7)]}, [B])], [A, B])

    def test_status_change_is_explicit(self):
        _, score = h.combine(self.control, [self.left, scan({B: [mutation(3, 'Timeout')]}, [B])], [A, B])
        self.assertEqual([(row['worker'], row['path'], row['id'], row['baseline'], row['shard'])
                          for row in score['status_differences']],
                         [('happy-2', B, '3', 'Killed', 'Timeout')])

    def test_duplicate_across_shards(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate owned files'):
            h.combine(self.control, [self.left, self.left], [A, B])

    def test_strict_scope_partition(self):
        config = {'stryker-config': {'mutate': h.SELECTORS, 'coverage-analysis': 'perTest',
                                    'concurrency': 2, 'additional-timeout': 170000,
                                    'test-case-filter': 'Category!=MutationErrorHandling&Category!=Performance',
                                    'thresholds': {'break': 80, 'high': 80, 'low': 80}}}
        manifest = {'approvedTargetRoots': h.ROOTS, 'segments': [{'name': 'happy-path', 'threshold': 80}]}
        partition = {'schema': 'hexalith.frontcomposer-happy-partition.v1',
                     'shards': {'happy-1': {'paths': [A]}, 'happy-2': {'paths': [B]}}}
        ls_tree = f'100644 blob ab\t{A}\0' + f'100644 blob cd\t{B}\0'
        with patch.object(h, 'git', return_value=ls_tree.encode()):
            self.assertEqual(h.scope(Path.cwd(), config, manifest, partition)[1], {A: 'ab', B: 'cd'})
            partition['shards']['happy-2']['paths'].append(A)
            with self.assertRaisesRegex(ValueError, 'not disjoint'):
                h.scope(Path.cwd(), config, manifest, partition)
            partition['shards']['happy-2']['paths'] = [B.replace('B.cs','missing.cs')]
            with self.assertRaisesRegex(ValueError, 'exact committed'):
                h.scope(Path.cwd(), config, manifest, partition)


class Receipt(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.expected = {'candidate': {'tree': 'a' * 40}, 'private_invocation': {'config_git_blob': 'b' * 40,
                         'build': {'build_digest': 'c' * 64}}, 'arm': 'happy-1'}
        self.verified = SimpleNamespace(invocation=lambda _: (None, None, self.expected), paths=[A,B],
                                        groups={'happy-1': [A]}, finite=FINITE)
        binding, publication = publish(self.directory, native({A: [mutation(1)]}))
        self.receipt = {'schema': 'hexalith.happy-worker.v1', 'invocation': deepcopy(self.expected),
                        'run': dict(LOCAL_RUN), 'exit': 0, 'elapsed_seconds': 1,
                        'executed_ids': ['1'], 'trace_sha256': 'd' * 64,
                        'publication_sha256': publication, 'reports': binding}

    def verify(self):
        (self.directory / 'happy-worker.json').write_bytes(h.encode(self.receipt))
        with patch.dict(os.environ, LOCAL_RUN), patch.object(h, 'source_reader', return_value=lambda _: 'y'):
            return h.verify_arm(self.verified, 'happy-1', self.directory, None)

    def test_positive_receipt(self):
        self.assertEqual(len(self.verify()[0][0]), 1)

    def test_recomputed_receipt_mismatched_independent_inputs(self):
        for level, field in (('candidate', 'tree'), ('private_invocation', 'config_git_blob'),
                             ('private_invocation', 'build')):
            with self.subTest(field=field):
                self.receipt['invocation'] = deepcopy(self.expected)
                self.receipt['invocation'][level][field] = 'f' * 64
                with self.assertRaisesRegex(ValueError, 'independent private build provenance'):
                    self.verify()

    def test_old_attempt(self):
        self.receipt['run']['GITHUB_RUN_ATTEMPT'] = '2'
        with self.assertRaisesRegex(ValueError, 'attempt differs'):
            self.verify()

    def test_incomplete_worker_exit(self):
        self.receipt['exit'] = 1
        with self.assertRaisesRegex(ValueError, 'did not complete'):
            self.verify()

    def test_missing_or_ambiguous_worker_artifact(self):
        extra = self.directory / 'second-report.json'
        extra.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'inventory is missing or ambiguous'):
            self.verify()
        extra.unlink()
        (self.directory / h.REPORTS['html']).unlink()
        with self.assertRaisesRegex(ValueError, 'inventory is missing or ambiguous'):
            self.verify()

    def test_original_and_published_bytes(self):
        self.receipt['reports']['json']['original'] = 'e' * 64
        with self.assertRaisesRegex(ValueError, 'publication hash mismatch'):
            self.verify()
        self.receipt['reports']['json']['original'] = self.receipt['reports']['json']['published']
        with (self.directory / h.REPORTS['json']).open('ab') as stream:
            stream.write(b'\n')
        with self.assertRaisesRegex(ValueError, 'publication hash mismatch'):
            self.verify()

    def test_mismatched_native_pair(self):
        (self.directory / h.REPORTS['html']).write_text('not a complete html report')
        with self.assertRaisesRegex(ValueError, 'JSON and HTML differ'):
            h.report_pair(self.directory)

    def test_control_requires_reviewed_hash_and_run(self):
        private_receipt = self.expected['private_invocation']
        self.expected['arm'] = 'control'
        tool = h.encode(private_receipt)
        (self.directory / 'tool-provenance.json').write_bytes(tool)
        publication = self.directory / 'publication-digests.json'
        contents = h.read(publication)
        contents['files'].append({'path': 'tool-provenance.json', 'originalSha256': h.digest(tool),
                                  'publishedSha256': h.digest(tool)})
        publication.write_bytes(h.encode(contents))
        self.receipt['publication_sha256'] = h.digest(publication.read_bytes())
        self.receipt['invocation'] = self.expected
        self.receipt['run'] = {**LOCAL_RUN, 'GITHUB_RUN_ID': '957'}
        receipt = self.directory / 'happy-worker.json'
        receipt.write_bytes(h.encode(self.receipt))
        with patch.dict(os.environ, {**LOCAL_RUN, 'CONTROL_RUN_ID': '957'}), patch.object(
                h, 'source_reader', return_value=lambda _: 'y'):
            h.verify_arm(self.verified, 'control', self.directory, h.digest(receipt.read_bytes()))
            with self.assertRaisesRegex(ValueError, 'Unreviewed or mismatched'):
                h.verify_arm(self.verified, 'control', self.directory, '0' * 64)
        with patch.dict(os.environ, {**LOCAL_RUN, 'CONTROL_RUN_ID': '958'}):
            with self.assertRaisesRegex(ValueError, 'Unreviewed or mismatched'):
                h.verify_arm(self.verified, 'control', self.directory, h.digest(receipt.read_bytes()))


class HistoricalReplay(unittest.TestCase):
    def test_read_only_native_replay(self):
        root = Path(os.environ['FC_REPLAY'])
        evidence = root / 'artifacts/happy-path-sharding-7cec6d0c-restore'
        commit = '7cec6d0ce5843082fc07f339ea140ddc47e99671'
        finite = h.module(root, 'finite', 'eng/check-mutation-triage.py')
        source = h.source_reader(SimpleNamespace(root=root, commit=commit, finite=finite))
        partition = h.read(Path(h.__file__).with_name('partition-v1.json'))
        groups = [partition['shards'][arm]['paths'] for arm in h.ARMS]
        results = []
        for n, (name, arm, owners) in enumerate(zip(('baseline', 'shard-1', 'shard-2'),
                                                   ('baseline', 'shard-1/native', 'shard-2/native'),
                                                   (groups[0] + groups[1], *groups), strict=True)):
            native_report = h.report_pair(evidence / arm)
            original = native_report['projectRoot'].removesuffix(h.PROJECT)
            report = h.inspect(native_report, original, owners, source, finite)
            results.append(report)
            if n:
                config = h.read(evidence / name / 'stryker.json')['stryker-config']
                completion = h.read(evidence / name / 'completion.json')
                invocation = h.read(evidence / name / 'invocation.json')
                h.read_trace(evidence / name / 'worker.log', report[0], completion['elapsed_seconds'],
                             config, original.rstrip('/'), invocation['output'])
        control, *shards = results
        derived, score = h.combine(control, shards, set(groups[0] + groups[1]))
        self.assertEqual((score['owned'], score['nonexecuted_outside_scope'], score['detected'], score['valid']),
                         (3618, 340, 2099, 2562))
        self.assertEqual({row['id']: row['shard'] for row in score['status_differences']},
                         {'14628': 'Timeout', '15022': 'Survived', '15084': 'Survived'})
        self.assertEqual(score['statuses']['Timeout'], 3)
        self.assertIn('./' + h.PROJECT + '/FrontComposerGenerator.cs', derived['files'])
        # Real native negatives, not only synthetic receipts.
        broken = deepcopy(shards)
        broken[0][0].pop(next(iter(broken[0][0])))
        with self.assertRaisesRegex(ValueError, 'Missing owned mutants'):
            h.combine(control, broken, set(groups[0] + groups[1]))

    def test_publication_policy_preserves_native_pairs(self):
        root = Path(os.environ['FC_REPLAY'])
        evidence = root / 'artifacts/happy-path-sharding-7cec6d0c-restore'
        with tempfile.TemporaryDirectory() as work:
            stage = Path(work)
            script = stage / 'prepare.ps1'
            script.write_text('''
param($Policy, $ArmPath, $Stage, $Project)
$ErrorActionPreference = 'Stop'
$raw = Join-Path $ArmPath 'reports/source-tools-happy-path.json'
$projectRoot = (Get-Content -LiteralPath $raw -Raw | ConvertFrom-Json).projectRoot
$RepoRoot = $projectRoot.Substring(0, $projectRoot.Length - $Project.Length - 1)
. $Policy
foreach ($suffix in @('json', 'html')) {
  $relative = "reports/source-tools-happy-path.$suffix"
  $result = Get-PublicationArtifactText (Get-Content -LiteralPath (Join-Path $ArmPath $relative) -Raw) -Json:($suffix -eq 'json')
  if ($result.Unsafe) { throw $result.Unsafe }
  [IO.File]::WriteAllText((Join-Path $Stage $relative), $result.Text)
}
''')
            for arm in ('baseline', 'shard-1/native', 'shard-2/native'):
                with self.subTest(arm=arm):
                    (stage / 'reports').mkdir(exist_ok=True)
                    subprocess.run(['pwsh', '-NoProfile', '-File', str(script),
                                    str(root / 'eng/mutation-artifact-policy.ps1'),
                                    str(evidence / arm), str(stage), h.PROJECT], check=True)
                    self.assertEqual(h.report_pair(stage, published=True)['projectRoot'], './' + h.PROJECT)


if __name__ == '__main__':
    unittest.main()
