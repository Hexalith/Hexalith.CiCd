# Parties release CodeQL triage

The maintainer authorized a read-only lookup on 2026-12-15. GitHub returned all four alert instances for Parties `1321dece3d5432d94911df7142e432ba2dd53507`, tree `a3bfa5d299bf2ec0f3b3ed4d6621ad82b37d69f1`. Every instance is on `refs/heads/main`, with analysis key `.github/workflows/release.yml:codeql`, category `hexalith-release/python`, severity high and state open. [Release attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/49343253779/attempts/1)

| Alert | Rule | Original location and blob | Triage disposition |
| --- | --- | --- | --- |
| [#1 Redis fixture credential](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/1) | `py/clear-text-storage-sensitive-data` | `_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:106–111`, `fc822eb369782b58b8e11cb34388643396a10288` | Fix. The SARIF trace follows the generated value at line 100 into generated Dapr YAML. Source review also shows the same value entering the Redis provisioning arguments at line 101. |
| [#2 Installed BMAD parser](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/2) | `py/redos` | `.agents/skills/bmad/scripts/bmod_utils.py:36`, `0e0f4afe7376660b80dea78be90de6067b3510f9` | Fix. Replace the flagged regex with deterministic validation in the canonical BMAD source and sync the installed copy. |
| [#3 BMAD runtime parser](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/3) | `py/redos` | `_bmad/scripts/bmod_utils.py:36`, `0e0f4afe7376660b80dea78be90de6067b3510f9` | Fix. Sync the same canonical change to the runtime copy. |
| [#4 HTTPS fixture protocol](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/4) | `py/insecure-protocol` | `tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:626`, `89e87af293280ab972ea2a2cbea0d36509beb988` | Harden the fixture. The reported call wraps the server socket with no explicit protocol floor. Require TLS 1.2 or newer and scope trust in the fixture certificate to the test client. |

Python analyses `2395755336` and `2396597667` at this commit each returned these four results. C# analyses `2395785571` and `2396629405` each returned zero results. Both processed-alert checks failed on the same four Python alerts. [Python gate](https://github.com/Hexalith/Hexalith.Parties/actions/runs/49343253779/job/151844321268) · [C# gate](https://github.com/Hexalith/Hexalith.Parties/actions/runs/49343253779/job/151844321186)

## Local remediation

The reviewed Parties commit `8e85e5cf3949b187fd723c47cf13770fddcdf33d`, tree `dd570c0d927cb0633d3ef2f36776e7fcd2f92709`, contains the fixes for all four alerts. The two installed SemVer parsers match the canonical BMAD fix `6a14d73beddb6a39cb2df8f709c760771f328f98`, parser blob `c83335664cd1e1150096bdc6eefeb7d1c4a46ace`.

- **#1** Ten runner tests and the live Redis 7.4.12 and Dapr 1.19.3 qualification passed. The .NET 11 runtime test exercised the ACL denial and recovery with a loopback listener. The runner verified sentinel absence and removal of private configuration, Redis and Dapr. Receipt SHA-256 `4cbda9b9a4157103098fbe45a08e71e39f05df7e3e45fe64b0123882f8b48156`.
- **#2 and #3** All 383 upstream BMAD tests passed under locked Python 3.11. The two installed copies passed the same SemVer, ordering and bounded validation cases and the renderer used the updated runtime parser. Upstream retest log SHA-256 `d0887e5a22c2debab6ae3902b9455e1b72ffd131c99354d68f9eeb73172b8e34`.
- **#4** Five HTTPS cases passed, including downgrade rejection, trusted identity, untrusted certificate and hostname mismatch. Both certificate rejection cases failed TLS verification before an HTTP request reached the server.

The normal standalone Builds check passed at the reviewed commit with 6,587 successes, one skip and zero failures. Combined verification log SHA-256 `394c1f66cbb9658f47e88e12ea3efb9fa11eff2c24bb89c200a8796bc557e286`. Parties hosted CI and clearance in both release gates still require publication and a fresh Nightly run. All four alerts were handled as source fixes.
