# EventStore Story 2.18 runner provisioning

The proposed change supplies the pinned Dapr 1.19.1 executable and the placement, scheduler and Redis image digests required by the Story 2.18 evidence adapter. The existing installer verifies the archive and executable and exports the private runner path. The workflow selects the exact Story 2.18 slice before provisioning for either evaluation or consumption. Its existing verifier authenticates the approvals, source revision and completed run.

| Identity | Value |
| --- | --- |
| EventStore base commit | `cc768bd17988dad90b8b2382fb65f1bf5bf26989` |
| Workflow before | `f35f83d217bd289e098bfc6f692d423dd3bce063` |
| Workflow after | `baaeb5f8e7e2a9d68ec1b8e337b7a53e110bff65` |
| Proposed EventStore tree | `93a226f61734996be016d9f2d75c639495ca43b2` |
| Patch SHA-256 | `bdca267f2cf88fb10f458c203966916725531e686e5d3a1ee6772182ffd3066f` |

The [owner patch](eventstore-story-2-18-runner.patch) modifies one EventStore workflow. The exact tree and candidate workflow passed `git diff --check` and `actionlint`. Both valid completion targets selected the pinned installer and three image pulls. Malformed and other-story requests invoked no provisioning commands. The installer also passed `--validate-only` for the repository's Dapr 1.19.1 lock.

Deliver the patch through an approved CiCd owner route. Requalify it against current EventStore `main` if the base changes. After delivery, generate separate spec and tracker requests for the published revision. Each request needs both authenticated owner comments after the guard's 24-hour window and its own completed successful evaluation run.
