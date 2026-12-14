# Released mapper for Projects G-6

Projects PR #13 and its main baseline build the Conversations source mapper
from an older Builds gitlink. SonarAnalyzer rejects three collection properties
with S2365 before the package graph is restored.
[Failed Projects job](https://github.com/Hexalith/Hexalith.Projects/actions/runs/49254220420/job/151533937364)

The [owner proposal](proposals/projects-g6-released-mapper/projects.patch) installs
`Hexalith.Builds.Module.Cli` 6.18.0 from NuGet in each runner's scratch directory.
Its source includes Builds fix `b29ee6fa6279d52e9b873a539eea546121ec9fc1`.
The CI restore, release restore and live runner use the same installer. Each
launches `prepare-build` from the Conversations checkout and retains diagnostics
on failure. The Projects gitlinks, selected catalog, dependency audit and native
G-6 checks keep their existing authority.
[Builds release](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.18.0)
· [NuGet package](https://www.nuget.org/packages/Hexalith.Builds.Module.Cli/6.18.0)

The proposal applies to Projects
`1d25dfb8bd60040d5365f0da34b14c513e4d835a` with base tree
`94729e0169c01e14093402059809377a576e88a3` and result tree
`d5649301215f673efa2e83814674996521eb152c`. Its patch SHA-256 is
`f71040e601bdfba7991f0c641ec4794ea9acdfb1507a6d5f7dfe748b73b21b7b`.

On the proposed tree, `bash -n tools/qualification/install_g6_mapper.sh` and
`actionlint .github/workflows/ci.yml .github/workflows/release.yml` passed.
All seven cases in `tests/tools/test_g6_mapper_build.py` passed. The published
tool also prepared the actual Conversations source mapping locally. These
checks cover mapper installation and preparation. The CiCd owner must review
and deliver the exact Projects tree before the hosted G-6 qualification can run.
