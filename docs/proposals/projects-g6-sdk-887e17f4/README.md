# Projects G-6 SDK provisioning proposal

Review only. This proposal targets [Projects 887e17f4](https://github.com/Hexalith/Hexalith.Projects/commit/887e17f4e5f5f7250c9a469c6a713fec47d04c21).
[The manifest](proposal.json) binds the full parent and result trees, workflow
mode, blob identities and [patch](projects.patch). The only Projects change
is the SDK setup and immediate check in the `g6-current` job of `.github/workflows/ci.yml`.

[Governed attempt 1](https://github.com/Hexalith/Hexalith.Projects/actions/runs/50388486578/job/155464465351)
observed SDK 11.0.101 after the Platform build. The [pinned setup action](https://github.com/actions/setup-dotnet/blob/0f4a354dd5547a28c70b7853dbd95d5b67886e73/src/setup-dotnet.ts)
maps the Projects `latestPatch` request to 11.0.1xx.
[SDK selection](https://learn.microsoft.com/en-us/dotnet/core/tools/global-json)
also allows a later patch from a mixed installation.

The existing pinned action receives only the exact SDK version as version input.
Its step-local install directory is under runner.temp. The subsequent Bash step
checks the exported DOTNET_ROOT, canonical executable and SDK against the selected
policy before preflight, mapper builds, restores, AppHosts or fixtures. It covers
Projects, Builds, Conversations, Platform and EventStore. The later exact tool
observation remains mandatory. All other jobs, release, developer defaults,
policy and dependency identities remain intact.

Local Linux replay used the pinned action on Node 24 with its declared defaults
and file-command outputs. The isolated SDK list contained only 11.0.100.
The action retained its default LTS runtime pre-pass. Real mixed 11.0.100 and
11.0.101 SDKs selected 11.0.101 in 26 directories where the isolated installation
selected 11.0.100. Host-first PATH, wrong DOTNET_ROOT, policy drift, mixed
installation, only 11.0.101, absent installation and missing SDK all failed.
These are provisioning checks. The [automatic push failure](https://github.com/Hexalith/Hexalith.Projects/actions/runs/50387391617)
remains a separate November 30 audit issue.

Projects is absent from the registry at CiCd 5107346211979715b81931f6533a0dddebf3dba5.
No existing closed writer authorizes this proposal. Require fresh CiCd and Projects
owner review, explicit approval for a one-file pre-adoption delivery and its
exact-tree pre-push gate, and separate publication authorization. Follow the
[closed delivery precedent](../../projects-g6-catalog-acquisition.md) with a new
bounded plan. Recheck live adoption, both sources, tree identities, gate results
and all 14 gitlinks before any write. Stop on drift. Prior approvals cannot transfer.
A new Projects commit requires new source-only P1R and execution decisions.
