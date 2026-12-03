# Story 19 cutover candidate, 2026-12-03

The local product candidate is in the adjoining workspace
`chatbot-story-19-cutover` on
`fix/story-19-chatbot-cutover` from the locally tracked ChatBot `origin/main`
`00dc525cfeff525f3e82beeacc0c6c1b69e2601e` (tree
`8d2c33dac9d4ff021160959c37ad4b79f0923947`). CiCd was at
`65005e8a6b982eba1f8dc1f526b2d55b30c0074c`. No candidate commit, push, hosted
settings read or write, registration,
adoption, or hosted result is claimed.

## What is prepared

- Removed the restored story-evidence tool, its test suite and policy, the legacy-only
  CI/release scripts, and the tool-only npm manifest and lock. Kept the active
  developer source-mapping helper and its test. The still-active legacy workflows
  refer to removed files and test identities, so the candidate must not be published
  as a standalone product update ahead of an authorized cutover.
- The three required live checks remain in `Hexalith.ChatBot.Live.IntegrationTests`.
  The two positive-state checks remain in `Hexalith.ChatBot.Release.Tests`.
  Removed duplicate wrappers selected only by the legacy filters. The positive
  M2/origin, refusal and browser scenario bodies are unchanged.
- The dedicated weekly recovery project retains the complete destructive sweep.
  The retained-bundle product replay is now a separate whole nightly test project
  instead of a filtered ordinary integration test. The nightly action retains the
  separate producer/replay processes, 250/280/300-minute timing and cleanup, and
  the release step's independent failure. Both recovery stages use the pinned SDK's
  Microsoft.Testing.Platform whole-project invocation without rebuild.
- The native review queue product scenarios now run as a whole project from the
  existing isolated state-store hook. Ordinary integration stays in shared CI.
  A result hook rejects unexpected nonpassing outcomes in the shared test TRX
  and separately reports the two pre-existing manual cases when unexecuted.
  These are the optional observer in ordinary integration and the explicit
  confidential-host qualifier in browser E2E. The latter remains available
  through its separate product qualification harness.

When registration is permitted, enable `after-unit-tests`,
`after-integration-tests` and `nightly` and turn on `tests.reports.trx`. Assign the
native review queue project to `after-unit-tests` and the Release, Recovery and
RecoveryGate projects to `nightly` via `tests.exclude`. Let the shared stage
classifier run ordinary and required-live integration. The prepared required-live
configuration enforces skips as failures for the whole required-live project. Set
its expected-test floor to three when preparing the registration.

## Verification and holds

- All protected paths, the SDK pin, and all 16 dependency gitlinks were unchanged
  relative to the product base. The module checkout mounted in CiCd was not changed.
  No nested submodule was initialized. The verification snapshot's 6,484 source
  entries matched the candidate's bytes and executable modes before the final
  reporting-only correction below. Tracked patch
  SHA-256 `e2c000c514c53b5ef0c7550668bdeb55c6f30be900ba2e4cd63235b98a7e1238`.
  The SHA-256 of the sorted untracked path, mode and content-digest manifest is
  `3698919f8d04c7c49686a60004525fbbcd1763e1fc143930e9384184356ab4b6`
  (seven files). The combined candidate diff, including the seven new files,
  passed `git diff --check` and has SHA-256
  `df38dcc539905914f5778a573bec71f25c9744808d2c354e0e8455cb5a61e6c3`.
- In a disposable standalone copy of the exact gitlink objects using the existing
  canonical sibling source mappings, SDK `11.0.100` compiled the entire package-mode
  Release solution with warnings as errors, zero errors and seven existing
  Platform Aspire deprecation warnings. Full Architecture execution passed
  125 of 126 tests with zero skips. The unchanged package-catalog authority test
  failed because the exact FrontComposer gitlink
  `5b24140bed54fb7bce54d6e431ce295d0f4f776e` changes the catalog's
  `Hexalith.Conversations.Client` version from `2.3.0` to `2.2.1`.
  Build/Architecture log SHA-256
  `4a003ce202adca0110c80b22b5f1713798408158945242524def59fc02e5f639`.
- Twelve Python checks passed, covering runtime detection, expected and unexpected
  skip handling, retained TRX identity, recovery export and failure handling, and
  the preserved source-mapping helper.
- Seven unaffected shared unit projects passed all 5,141 tests with zero skips,
  including all 4,102 Server cases. A package-catalog check in the UI unit lane
  identified that this verification layout exported a canonical sibling alias
  for Builds, where the assertions require the normal module-local import path.
  Materializing the exact Builds archive at that path and removing the temporary
  override cleared all four failures without changing the assertions. All 658 UI
  and 32 Workers unit cases and 19 AppHost cases passed with zero skips. Logs
  SHA-256 `6e296b7d1431aa106ee1127a24cb8dcf5ef47a03c257a49f53f96869c791ff2c`
  and `2a1537d953f211b7f7d4dd1bab865bf7d7fd9a204acc36ca2c04c72342c1eee0`.
- The native queue hook ran both cases with zero skips. The released Builds
  `v6.13.0` shared Microsoft.Testing.Platform executor ran all 630 ordinary
  integration cases, with 629 passes and only the original manual observer
  unexecuted. The initial result hook identified the observer from the real shared
  TRX. Docker, Dapr `1.19.1` and Chrome `159.0.8154.6` passed preparation.
  The whole UI E2E project passed 303 cases with only its pre-existing explicit
  confidential-host qualifier unexecuted. The build, runtime, native, integration,
  discovery and browser log SHA-256 is
  `54db38002ac10f1988c69f3ca4fe9395fba95549827e7cced3125742883c981d`.
  The first shared TRX browser run reported one intermittent failure in
  `TwoSameCodeSubmissionsShouldUseDistinctAnnouncementKeys`. Its unchanged
  Playwright assertion could not find the announcement status within five seconds.
  The permitted whole-project retry passed all 303 runnable cases. Its real TRX
  showed that xUnit represents the explicit qualification as `NotRunnable`, not
  the ordinary observer's `NotExecuted`. The final hook accepts each status only
  for its exact named case, and the focused fixture tests passed for that contract.
  The final hook was not replayed against the discarded real TRX. No product
  assertion or coverage was changed for the retry.
- Microsoft.Testing.Platform discovery matched the required-live, positive release
  and weekly sweep inventories (three, two and one respectively). In an intentional
  no-prerequisite run, xUnit's `failSkips` converted all three required-live skips
  into failures and the runner exited 2 with zero reported skips. A separate
  whole-project negative replay also exited 2 with zero skips because retained
  evidence was missing. Fail-skips proof SHA-256
  `cc38d020fbdb6bec62979530d5c6b0b1e461fcdaac9d2ec81fccdb9263acf8bc`.
- A separate real, bounded whole required-live run used all 16 exact gitlinks, with
  Docker, Dapr and Chrome ready. All three cases executed and failed before
  product assertions with zero skips. EventStore's compiled-owner preparation at
  `LiveCatalogFixture.cs:198` refused the selected child because its
  `Hexalith.EventStore.Contracts` differed from the AppHost SDK. This is separate
  from the FrontComposer catalog-ownership assertion. The run did not need its
  eight-minute cap. Each fresh backend reported removal, no scoped containers
  remained, and the disposable workspace was removed. The browser retry and
  required-live run log SHA-256 is
  `7d483819fbd1878d6dd0ef5952b950bc5a82cadcb7cdad8fd4c4f2fcff489673`.
- Story `29-3` has not shipped. The central controller on CiCd still gives wait
  one 300-minute deadline inside a 330-minute job. This cannot cover ChatBot's
  360-minute hook plus later release stages. No workaround was implemented in
  story 19.
- The production atomic participation validator (blob
  `ed45bc97c943e24b7f8b4a113830ed88bf023bfd`) remains unchanged and always returns
  `CanonicalExecutionUnavailable`. Both positive-state release checks still need
  the product-owned change before they can pass. The historical AD-21 evidence is
  not a current authenticated status. Exact-run publication checks, hosted
  acceptance, and the next qualified nightly remain outstanding. The release
  project was discovered but not run against its unchanged refusal, and the
  actual destructive Sunday recovery was not run.
