#!/usr/bin/env python3
"""Stage two review patches against a committed FrontComposer checkout in private scratch."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
WORKFLOW = '.github/workflows/mutation-property-nightly.yml'
VALIDATOR = 'eng/validate-stryker-reports.ps1'


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Candidate contract moved: {old[:110]!r}')
    return text.replace(old, new)


def workflow(text):
    text = replace(text, "matrix.segment }})", "matrix.worker }})")
    text = replace(text, "        segment: [happy-path, error-handling]\n", """        worker: [happy-1, happy-2, error-handling]
""")
    text = replace(text, '      # Each segment retains two test servers within the runner\'s four available CPUs.',
                   "      # Each worker retains two test servers within the runner's four available CPUs.")
    start, boundary, aggregate = text.partition('\n  source-tools-mutation:\n')
    if not boundary:
        raise ValueError('Aggregate job missing')
    start = replace(start, '    timeout-minutes: 360', "    timeout-minutes: ${{ matrix.worker == 'error-handling' && 360 || 300 }}")
    start = replace(start, '      - name: Run complete mutation segment', """      - name: Run Happy-path worker and prepare native publication
        id: happy
        if: matrix.worker != 'error-handling'
        env:
          WORKER: ${{ matrix.worker }}
        run: python3 -B .github/happy-sharding/happy_sharding.py capture "$WORKER"

      - name: Upload Happy-path native reports and worker receipts
        if: always() && steps.happy.outcome == 'success'
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7.0.1
        with:
          name: mutation-source-tools-${{ matrix.worker }}-${{ github.run_attempt }}
          retention-days: 14
          if-no-files-found: error
          path: |
            artifacts/mutation/happy-path/reports/source-tools-happy-path.json
            artifacts/mutation/happy-path/reports/source-tools-happy-path.html
            artifacts/mutation/happy-path/happy-worker.json
            artifacts/mutation/happy-path/publication-digests.json

      - name: Run complete mutation segment
        if: matrix.worker == 'error-handling'""")
    start = replace(start, '      - name: Verify segment private-tool provenance\n        if: always()', """      - name: Verify segment private-tool provenance
        if: always() && matrix.worker == 'error-handling'""")
    start = replace(start, '      - name: Prepare segment artifacts for publication\n        id: publication\n        if: always()', """      - name: Prepare segment artifacts for publication
        id: publication
        if: always() && matrix.worker == 'error-handling'""")
    start = start.replace('${{ matrix.segment }}', 'error-handling')
    start = replace(start, 'name: mutation-source-tools-error-handling', 'name: mutation-source-tools-error-handling-${{ github.run_attempt }}')
    aggregate, boundary2, lifecycle = aggregate.partition('\n  lifecycle-properties:\n')
    if not boundary2:
        raise ValueError('Lifecycle job missing')
    aggregate = replace(aggregate, '    if: always()\n    runs-on:', '''    if: always()
    permissions:
      contents: read
      actions: read
    runs-on:''')
    aggregate = replace(aggregate, "      UseSharedCompilation: 'false'\n", """      UseSharedCompilation: 'false'
      CONTROL_RUN_ID: ${{ vars.FRONTCOMPOSER_HAPPY_CONTROL_RUN_ID }}
      CONTROL_ARTIFACT_ID: ${{ vars.FRONTCOMPOSER_HAPPY_CONTROL_ARTIFACT_ID }}
      CONTROL_SHA256: ${{ vars.FRONTCOMPOSER_HAPPY_CONTROL_RECEIPT_SHA256 }}
""")
    aggregate = replace(aggregate, '    steps:\n      - uses: actions/checkout', '''    steps:
      - name: Require all three complete workers in this attempt
        env:
          SEGMENT_RESULT: ${{ needs.source-tools-mutation-segment.result }}
        run: test "$SEGMENT_RESULT" = success

      - uses: actions/checkout''')
    a = aggregate.index('      - name: Download Happy-path reports and provenance\n')
    b = aggregate.index('      - name: Prepare aggregate artifacts for publication\n', a)
    aggregate = aggregate[:a] + """      - name: Require a reviewed candidate control pointer
        run: |
          set -euo pipefail
          [[ "$CONTROL_RUN_ID" =~ ^[1-9][0-9]*$ ]]
          [[ "$CONTROL_ARTIFACT_ID" =~ ^[1-9][0-9]*$ ]]
          [[ "$CONTROL_SHA256" =~ ^[0-9a-f]{64}$ ]]

      - name: Download exact reviewed unsharded Happy-path control
        uses: actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131 # v7.0.0
        with:
          artifact-ids: ${{ env.CONTROL_ARTIFACT_ID }}
          run-id: ${{ env.CONTROL_RUN_ID }}
          github-token: ${{ github.token }}
          repository: ${{ github.repository }}
          path: artifacts/happy-sharding/control

      - name: Download Happy-path worker 1
        uses: actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131 # v7.0.0
        with:
          name: mutation-source-tools-happy-1-${{ github.run_attempt }}
          path: artifacts/happy-sharding/happy-1

      - name: Download Happy-path worker 2
        uses: actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131 # v7.0.0
        with:
          name: mutation-source-tools-happy-2-${{ github.run_attempt }}
          path: artifacts/happy-sharding/happy-2

      - name: Download Error-handling reports and provenance
        uses: actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131 # v7.0.0
        with:
          name: mutation-source-tools-error-handling-${{ github.run_attempt }}
          path: artifacts/mutation/error-handling

      - name: Verify original Error-handling publication bindings
        shell: pwsh
        run: |
          if (!(Test-Path -LiteralPath 'artifacts/mutation/error-handling/publication-digests.json' -PathType Leaf)) {
            throw 'Missing original Error-handling publication capture.'
          }
          ./eng/prepare-mutation-artifacts.ps1 -Segment error-handling

      - name: Derive and score the single Happy-path cohort
        id: derived
        run: python3 -B .github/happy-sharding/happy_sharding.py aggregate

      - name: Validate strict mutation reports
        if: always() && steps.derived.outcome == 'success'
        shell: pwsh
        run: ./eng/validate-stryker-reports.ps1 -RequireCompatibilityProvenance -UseShardedHappyPath

      - name: Validate finite mutation identities and statuses
        if: always() && steps.derived.outcome == 'success'
        run: python3 eng/check-mutation-triage.py

""" + aggregate[b:]
    aggregate = replace(aggregate, '        if: always()\n        shell: pwsh\n        run: ./eng/prepare-mutation-artifacts.ps1',
                        "        if: always() && steps.derived.outcome == 'success'\n        shell: pwsh\n        run: ./eng/prepare-mutation-artifacts.ps1")
    aggregate = replace(aggregate, '''            artifacts/mutation/happy-path/**/reports/source-tools-happy-path.json
            artifacts/mutation/happy-path/**/reports/source-tools-happy-path.html
            artifacts/mutation/happy-path/tool-provenance.json
            artifacts/mutation/happy-path/publication-digests.json''', '''            artifacts/mutation/happy-path/derived/reports/source-tools-happy-path.json
            artifacts/mutation/happy-derived-evidence.json''')
    aggregate = replace(aggregate, '            artifacts/mutation/publication-input-audit.json\n', '')
    return start + boundary + aggregate + boundary2 + lifecycle


def validator(text):
    text = replace(text, '  [switch] $RequireCompatibilityProvenance\n', '''  [switch] $RequireCompatibilityProvenance,
  [switch] $UseShardedHappyPath
''')
    text = replace(text, '$ReportRootFullPath = Join-Path $RepoRoot $ReportRoot\n', '''$ReportRootFullPath = Join-Path $RepoRoot $ReportRoot
if ($UseShardedHappyPath -and !$RequireCompatibilityProvenance) {
  throw 'Derived Happy-path evidence requires exact private-tool provenance.'
}
''')
    text = replace(text, '''        $verifiedText = & python3 (Join-Path $RepoRoot "eng/stryker_compat.py") verify ([string] $segment.name)
        if ($LASTEXITCODE -ne 0) { throw "Private tool verification refused." }
        $toolProvenance = ($verifiedText -join "`n") | ConvertFrom-Json -Depth 100
        $StrykerToolVersion = [string] $toolProvenance.build.informational_version''', '''        if ($UseShardedHappyPath -and $segment.name -ceq "happy-path") {
          Push-Location $RepoRoot
          try {
            $verifiedText = & python3 -B (Join-Path $RepoRoot ".github/happy-sharding/happy_sharding.py") verify-derived
            if ($LASTEXITCODE -ne 0) { throw "Derived private-tool provenance verification refused." }
          }
          finally { Pop-Location }
          $toolProvenance = ($verifiedText -join "`n") | ConvertFrom-Json -Depth 100
          $StrykerToolVersion = [string] $toolProvenance.informational_version
        }
        else {
          $verifiedText = & python3 (Join-Path $RepoRoot "eng/stryker_compat.py") verify ([string] $segment.name)
          if ($LASTEXITCODE -ne 0) { throw "Private tool verification refused." }
          $toolProvenance = ($verifiedText -join "`n") | ConvertFrom-Json -Depth 100
          $StrykerToolVersion = [string] $toolProvenance.build.informational_version
        }''')
    # Select only the verified derived report, never a newer competing JSON.
    text = replace(text, '''  if ($null -eq $jsonReport) {
''', '''  if ($UseShardedHappyPath -and $segment.name -ceq "happy-path") {
    $derivedPath = Join-Path $segmentReportRoot "derived/reports/source-tools-happy-path.json"
    $jsonReport = Get-Item -LiteralPath $derivedPath -ErrorAction SilentlyContinue
  }
  if ($null -eq $jsonReport) {
''')
    text = replace(text, '  $reportText | Set-Content -LiteralPath $jsonReport.FullName -Encoding utf8\n', '''  if ($UseShardedHappyPath -and $segment.name -ceq "happy-path") {
    if ($publication.Changed) { Add-Failure "Derived Happy-path evidence requires normalization and is not publishable." }
  }
  else {
    $reportText | Set-Content -LiteralPath $jsonReport.FullName -Encoding utf8
  }
''')
    return replace(text, '''      $artifactText | Set-Content -LiteralPath $_.FullName -Encoding utf8
''', '''      if (!$UseShardedHappyPath -or $_.FullName -cne (Join-Path $expectedRoot "happy-path/derived/reports/source-tools-happy-path.json")) {
        $artifactText | Set-Content -LiteralPath $_.FullName -Encoding utf8
      }
''')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--module', required=True, type=Path)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='fc-sharding-') as name:
        checkout = Path(name) / 'source'
        subprocess.run(['git', '-c', 'submodule.recurse=false', '-c', 'core.autocrlf=false',
                        'clone', '-q', '--shared', '--no-checkout', str(args.module.resolve()),
                        str(checkout)], check=True)

        def git(*args):
            return subprocess.check_output(['git', '-c', 'submodule.recurse=false', '-c', 'core.autocrlf=false',
                                            '-C', str(checkout), *args])

        commit = git('rev-parse', '--verify', args.revision + '^{commit}').decode().strip()
        if commit != args.revision:
            raise ValueError('Supply the full exact candidate commit')
        git('checkout', '--quiet', '--detach', commit)
        if git('ls-tree', 'HEAD', '--', '.github/hexalith-ci.json'):
            raise ValueError('FrontComposer is adopted. Use the appropriate authorized renderer route.')
        for name, updates in (
            ('cicd-owned-delivery.patch', {WORKFLOW: workflow(git('show', 'HEAD:' + WORKFLOW).decode()),
                                           '.github/happy-sharding/happy_sharding.py': (HERE / 'happy_sharding.py').read_text(),
                                           '.github/happy-sharding/partition-v1.json': (HERE / 'partition-v1.json').read_text()}),
            ('frontcomposer-strict-bridge.patch', {VALIDATOR: validator(git('show', 'HEAD:' + VALIDATOR).decode())}),
        ):
            for path, body in updates.items():
                target = checkout / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(body)
            git('add', '--', *updates)
            git('diff', '--cached', '--check')
            (args.output / name).write_bytes(git('diff', '--cached', '--binary'))
            git('reset', '--quiet', commit, '--', *updates)
    print(f'Prepared two unapplied review patches at {commit}')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
