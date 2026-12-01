# FrontComposer mutation container setup

The [owner patch](mutation-container.patch) changes one workflow at the two setup definitions used by the Happy-path worker, Error-handling worker and aggregate. Both historical runs used the same workflow blob. Ubuntu archive and security downloads timed out on HTTP port 80 in the older aggregate and the newer workers. APT then attempted installation without usable indexes. [Older aggregate](https://github.com/Hexalith/Hexalith.FrontComposer/actions/runs/46608940650/job/142722059667) · [Newer workers](https://github.com/Hexalith/Hexalith.FrontComposer/actions/runs/46634587800/attempts/1)

The setup uses HTTPS for both official Ubuntu endpoints in the image's existing deb822 source file, preserving the suites and Ubuntu signing key. It sets three APT retries and a 30-second HTTPS connection and data timeout for index and package downloads. The five-minute setup step bounds the whole operation. An index-fetch error fails the step before installation. Python and patch must both execute successfully inside the container before preparation continues. [APT update error handling](https://manpages.ubuntu.com/manpages/resolute/man8/apt-get.8.html) · [APT acquisition options](https://manpages.ubuntu.com/manpages/resolute/man5/apt.conf.5.html)

| Input or output | Exact identity |
| --- | --- |
| FrontComposer base commit | `51e91eb68ecb33d44d1bdc6d37f4596f8395205b` |
| Workflow before | `5d9a9dbb12b4616a709978495f2ea3c8488769b9` |
| Workflow after | `65c47b5907bc543030b729fb53b16f25fd3b08a6` |
| Workflow-only FrontComposer tree | `f13e2a9d6a1a0ddb1013d5be4b46758d1fbeaed8` |
| Patch SHA-256 | `b21bef86b2cff6602ae22258bd4255d31674d74d3073ddbd1cb893d48d148a9f` |
| Pinned SDK image | `mcr.microsoft.com/dotnet/sdk@sha256:7913685c883a29dd8ba79da96172f5c6b29ed9be706ebe95935e3ef45f19c9c1` |

In a disposable checkout, `git apply --cached --check`, `git diff --cached --check` and actionlint 1.7.12 passed. The staged diff contained only `.github/workflows/mutation-property-nightly.yml`, with byte-identical setup bodies in the matrix job and aggregate. Three fresh local containers used the pinned image and the workflow's CPU, memory and swap limits. The extracted setup fetched the Resolute, updates, backports and security indexes over HTTPS and ran Python 3.14.4 and GNU patch 2.8. In a separate fresh container, replacing the security index endpoint with a closed local port made the exact setup exit 100 before installing either tool.

The CiCd owner must approve the delivery route and requalify the patch against the exact product candidate if its base moves. Hosted proof requires successful HTTPS index acquisition, package installation and both version checks in all three mutation jobs on the approved workflow blob. The complete run also requires FrontComposer's disposition of private-tool receipts and finite mutation identities.
