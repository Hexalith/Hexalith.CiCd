# Memories release companion rehearsal

DW-812 keeps the primary package/OCI archive unchanged and adds one deployment
companion. This candidate is intentionally outside `.github/workflows` and the
delivered templates. It is not a new publishing path or a Memories registration.

After Builds ships the companion contract, replace both `__BUILDS_RELEASE_SHA__`
tokens with the same reviewed, released Builds commit. Lint the rendered workflow
with `actionlint`. Only a separately authorized owner delivery may install it
as `.github/workflows/release-handoff-rehearsal.yml` in Memories. Keep legacy
release and recovery workflows active and unchanged throughout qualification.

## Rehearsal

1. Use current `main` with successful exact-source push CI and the existing
   protected `production` approval. Leave `HEXALITH_RELEASE_PUBLISH_ENABLED`
   closed. Do not enable publication to rehearse. The owner must confirm that
   `HEXALITH_REGISTRY_PULL_USERNAME` and
   `HEXALITH_REGISTRY_PULL_PASSWORD` are scoped to reads of the required
   repositories. Never substitute the push identity. This proposal authorizes
   no settings or credential changes. Choose an unused stable version above
   published versions.
2. Dispatch with `version` and no `failed-handoff`. Preparation has no
   environment, registry or NuGet credentials, or OIDC permission. After
   approval the verifier checks the original pair and runs the wrong-run and
   wrong-digest controls. Its job has read-only GitHub permissions, no
   publishing credentials, and no OIDC. It deliberately fails only after
   retaining the separate simulated failure receipt and printing its replay
   handoff in the summary. An earlier failure is not rehearsal evidence.
3. Use a new dispatch, leave `version` empty, and pass the summary JSON as
   `failed-handoff`. Do not rerun preparation. Require a successful replay
   without a build, draft, release, registry credentials or OIDC exchange. The
   verifier uses the original failed run and attempt, authenticates the
   receipt, and reads the same retained bytes.

The pair and receipt must all remain available. Record both run URLs, the
released Builds SHA, the reviewer and branch-policy evidence and the read-only
verification results. The verifier pins the renderer, Kubernetes inputs and
canonical rendering for this candidate. An intentional deployment change needs
a reviewed pin update. The rehearsal proves transport and recovery without minting a
NuGet token or proving that a new publishing identity is authorized. Before cutover,
CiCd and the release owner must separately accept parity and verify the intended
workflow/environment binding for NuGet Trusted Publishing. The standard CiCd
delivery template uses `hexalith-release`, while Memories currently uses
`production`. Do not assume one environment's policy transfers to the other.
