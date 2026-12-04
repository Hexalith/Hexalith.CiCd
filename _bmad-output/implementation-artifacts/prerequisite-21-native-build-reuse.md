# Prerequisite discovered during story 21: native build reuse

The approved Parties migration requires every retained native scenario and
forbids repeated hook builds. The shipped native runner cannot currently satisfy
both conditions. This records an implementation blocker; it does not change the
approved package boundary or claim that shared support has shipped.

## Exact inspected interfaces

The cached `Hexalith.Builds.Module.Cli` 5.2.2 nuspec names source
`02ed624aa19781cac75d2c9112940e9bd830441a`. Parties' unchanged Builds gitlink
`73e60af8a1fcdf3f06726d5d1b6e1199cce778ee` is v6.0.4; CiCd's selected v6.0.6
is `fdda17c0a4538b0f7c99f813c20ca24b49006530`. Exact file hashes and relevant
source lines for all three are recorded in
`../specs/spec-cicd/evidence/21/runner-build-reuse.json`.

- `NativeTestExecutor.CreateArguments` emits `dotnet test --project` for MTP
  without `--no-build` or `--no-restore`. Each selected execution adds a new
  private `test-builds` artifact root.
- `PlatformManifestCommand` compiles the Platform model into each run workspace.
- `PlatformManifestValidator` permits a Python entry only in source mode;
  package-mode native profiles require their declared .NET project entry.

The native fixture consumes the runner-issued descriptor and credential/control
channels. Launching its DLL without those channels cannot replace the real
scenario. Changing the profile to source mode, providing an unvalidated shim,
or repinning old CI receipts would violate the approved boundary.

## Required shared capability

Add an explicit, validated way to consume the original audited Release test and
composition artifacts without restoring or compiling them in a hook. Keep
existing consumers' default behavior. Bind reused artifacts to the selected
source, package cohort, target framework, configuration and composition model;
reject missing, stale, foreign or changed bytes.

Preserve private credential issuance, descriptor ownership, authenticated
endpoints, persisted-state observation, cancellation, attachment expiry,
termination and cleanup, and native TRX validation. Preserve every declared
Parties native scenario. Tests must demonstrate reuse across profiles without
compiler invocations and reject mismatches through the same production boundary.

Ship and qualify this capability through the authorized shared release process
before enabling package-mode native hooks for Parties. The frozen-created
prerequisite remains separate. Neither prerequisite authorizes adoption,
registration, a credential change, publication or a bypass in this local phase.

## Status

- 2026-11-27: Scheduled in `_bmad-output/specs/spec-cicd/stories.yaml` as backlog story `31-1` (`spec_checkpoint: true`) immediately before story `21` (Parties).
- 2026-12-04: The selected Builds `v6.13.1` can seal multiple package profiles, but the shared integration stage and its finalizer still support only one runner-owned profile. The production selector refused the exact three-profile Parties manifest. The remaining runner work must exercise every profile against the prepared build and verify cleanup, including on failure. See the [production refusal and exact inputs](../specs/spec-cicd/evidence/21/pin-recovery-qualification-2026-12-04.md).
- 2026-12-04 local candidate: Story `31-1` at `21cd287d6619d55b9321ba108cfdf0b80f1c429b` selected both Parties owners and bound the attached profile to the lifecycle owner. The exact Parties package replay still refused receipt creation at Platform release-tag and catalog identity validation. No real attachment or runner-owned cleanup has been qualified for Parties. See the [Story 21 candidate and exact tuple inventory](../specs/spec-cicd/evidence/21/cutover-candidate-2026-12-04.md#resume--platform-identity-and-package-lock-inventory).
