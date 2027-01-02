---
title: "Fix Platform native preparation for Projects"
ticket: 323
status: blocked
interactive: true
review: medium
review_model: "session model"
baseline_revision: "0765fc3d40b62c146fce2268a9d6a51e8a44877b"
blocked_at: "2027-01-02"
blocked_reason: "Steps 1 (Custody 2ec90abd) and 2 (f82b0a1c/4c93223e/773edaf0) complete and reviewed locally. On 2027-01-02 maintainer approved Step 3 (Option B: Builds v6.27.1 on published Platform v2.35.0 3bfe61806006, Story 1.18 Projects contract deferred after Step 5) and Step 4 local qualification on v2.35.0 (receipt 18404000307, full local + 8 local-container OpenBao 2.6.2/Dapr 1.18.7 cases, Custody 2ec90abd verification + local test commit prep; 1 hosted AttemptStore case deferred to 1.26). Step 4 execution/review and separate Step 5 Custody push & Projects handoff acceptance remain pending. Keep 1.18 blocked."
---

# Story 1.323 · Platform native preparation for Projects

## January 1 · Step 2 · Platform source binding

**Reviewed local change (2027-01-01 `medium` independent two-pass review clean — 0 findings). Stories 1.323 and 1.18 remain blocked.** Maintainer approval recorded on 2027-01-01 for the four-revision proposal at CiCd `4f76c85e6b72ad5aa2fe8bf942872de4af1c7a50` (approval commit `b81056f01996d7566bdfbe671d09357a3c33c8f3`, rebased onto `f64f13f4` as `bd2b6684`; working base `248f337ae5106335315d5ffd255e318bf130b64f`). Covers retaining the four direct gitlinks on Platform `f82b0a1c53e9224183223114d0c526cfff5d5687` and regenerating only `eng/current-tuple-source.json`. Reviewed Step 1 Custody archive `Platform-1.323-Custody-afa3e99b.zip` (tree `2ec90abd`, SHA-256 `7db600c47d59eadd129274a2f4b65d480e47c33358a85b8d2b7ae3878b18db0e`) stays separate and untouched. Steps 3–5 remain separately gated.

### Verification & AC Proof

All Platform paths refer to the standalone scratch candidate over `f82b0a1c53e9224183223114d0c526cfff5d5687` (tree `e27be666b254da8b3b75fb804378d7b943710041`).

| ID | Implementation (file and lines) | Executed test or command | Observed result |
| --- | --- | --- | --- |
| Step 2 · Readback & adoption | Platform `f82b0a1c`, Projects `83ca69af`, Builds `159ebf90`, CiCd `f64f13f4` | Verified `jpiquot` (`GH_TOKEN`/`GITHUB_TOKEN` unset, command-local `GH_CONFIG_DIR`), `git ls-remote`, `gh api releases/latest` and tag peel, shallow nonrecursive tree checks | All 4 remote main heads, trees, 8 latest stable release IDs (and 4 peeled commits), CiCd `builds-version` blob `97730357`, 13 delivered refs excluding Platform/Projects, absent `.github/hexalith-ci.json`, script/lock/provenance blobs, Custody trees, 18 gitlinks and all 4 bound+approved canonical owner manifests matched the January 1 readback with zero drift. |
| Step 2 · Original refusal | `eng/current_tuple_source.py:54-77` | `current_tuple_source.read_selection(Path('.'), 'f82b0a1c53e9224183223114d0c526cfff5d5687')` | Exit 1. `ValueError: Current owner gitlink differs from the committed source binding: Hexalith.EventStore`. |
| R16 · Exact tree generation & parity | `eng/current-tuple-source.json:5,9,13,17` | Clean index `git write-tree` (`e27be666...`), `python3 -B eng/prepare_tuple_sources.py binding --source <base-tree\|staged-tree\|candidate-commit> --output <fresh>` | Exit 0 on all 3 runs. All 3 generated outputs, staged Git blob, commit Git blob and working file are byte-identical (929 bytes, LF, mode `100644`, blob `773edaf0723b3b73afc60cf6dc5215294c52263a`, SHA-256 `6e7fc060ad0a251aa19118f188ccad44f2fe13ffbbf7f9c37c09d2e4e44c7f6f`). |
| R16 · Four revision-only diff & full tree | `eng/current-tuple-source.json:1-22` | `git diff --binary --full-index`, `--numstat`, `git ls-tree -rz` full/gitlink/owned comparison | Exactly 1 path changed (`4+/4-`), replacing only `ownerSources.{eventstore,parties,tenants,memories}.sourceRevision` with the 4 approved revisions. Schema, keys, 4 `declarationSha256`, `packageProvenanceSha256` (`8c1ac8de...`), 8 snapshots, 33,419 unchanged entries, 18 gitlinks, 88 owned entries and Custody prod/test trees (`3396e51d...`/`b878a653...`) unchanged. |
| R16 · Selection, checkout & package releases | `eng/current_tuple_source.py:54-131` | `read_selection` on staged tree `4c93223e...` and commit `55d707e7...`; `verify_checkout` and `verify_package_release_identities` on `55d707e7...` with 4 direct owners initialized and 8 package tags fetched | All exit 0 (`qualificationCredit: false`). Staged-tree and commit `read_selection` outputs matched identically. All 4 direct owner checkouts and all 8 actual package release tags (`v8.2.0`, `v4.2.1`, `v8.3.0`, `v4.6.0`, `v2.7.6`, `v2.2.0`, `v6.0.6`, `v2.6.1`) and canonical release blobs authenticated. |
| R16 · Isolated source controls | `eng/test_current_tuple_source.py` | `python3 -B eng/test_current_tuple_source.py -v` | Exit 0. 17/17 passed, 0 skips, 0 failures, including wrong owner HEAD with unchanged manifest, crossed tags, missing tags, snapshot tampering, self-consistent forged snapshot and duplicate fields at every depth. |
| R6 / R16 · Separate Builds refusal | `eng/builds_publication.py:44-62`, `eng/builds-tuple.json` | `builds_tuple.validate_owner_pins` + `builds_publication.verify_release` on `55d707e7...` via `gh api` reader | Exit 1 (expected Step 3 blocker). `ValueError: Builds release tag v6.27.1 names commit 2d3665a65ca6647b57537dffa4351f0e4e8e659d, but the recorded Builds gitlink is a075c39633016a6fd249d6afef4a844c9b009f50.` Left unfixed per Step 2 scope. |
| Steps 3–5 · Alignment, qualification, live cases, publication & Projects handoff | Outside Step 2 | Not executed | NOT VERIFIED. No dependency, lock, intake, owned-file, Custody overlay, shared checkout, Projects or remote changes. |

### Source and replay (Step 2)

| Input or candidate | Commit, tree or blob | Detail |
| --- | --- | --- |
| Fresh Platform `origin/main` | `f82b0a1c53e9224183223114d0c526cfff5d5687` | Tree `e27be666b254da8b3b75fb804378d7b943710041` |
| Base `eng/current-tuple-source.json` | Blob `c8bc97df33680ab4647de2401cb6884856bcada3` | SHA-256 `cb623d2f048f247f5780bda1d2c3538cfbc2e1d3cd9c86268b8692935422d4fc` |
| Candidate staged & commit tree | `4c93223e42a49b67b584507630ee3c97824894fe` | Isolated local commit `55d707e7d411be2f6be8b62c8587294217ae1b98` |
| Candidate `eng/current-tuple-source.json` | Blob `773edaf0723b3b73afc60cf6dc5215294c52263a` | 929 bytes, 100644 LF, SHA-256 `6e7fc060ad0a251aa19118f188ccad44f2fe13ffbbf7f9c37c09d2e4e44c7f6f` |
| Unchanged tree entries (33,419 of 33,420) | NUL-delimited `git ls-tree -rz` | SHA-256 `9dbd8ce7a4898202a88227b885179b443bf73941e7a6a90f472c11866ad841a6` |
| Direct gitlinks (18) | NUL-delimited `160000` records | SHA-256 `c9fbb7af1f230eeec762019c6f02237a68a43655d79d339b6da946d490d2c410` |
| Owned entries (88) | Gitlinks, `.github`, `.claude`, `.codex`, `.gitmodules`, `AGENTS.md`, `CLAUDE.md` | SHA-256 `90a9e73699367279742d1fbbb39c1c94dfac66fa1398bcdc37eca187ddbff078` |

Preserved reviewable artifacts outside scratch (independent zip-to-tree, patch-apply, and bundle-replay verified):
- `/mnt/data/Platform-1.323-Step2-f82b0a1c-current-tuple-source.json` (929 B, SHA-256 `6e7fc060ad0a251aa19118f188ccad44f2fe13ffbbf7f9c37c09d2e4e44c7f6f`)
- `/mnt/data/Platform-1.323-Step2-f82b0a1c.patch` (1385 B, SHA-256 `eb9db534fa4ad7981628a23be22585fb7723b4d4780c4d1abdec2f9fb49330c6`)
- `/mnt/data/Platform-1.323-Step2-f82b0a1c.zip` (1085 B, SHA-256 `60036bf7d394d2bcf9170c985daa3758524287a5d6c5ed585c42e83a5fd323b9`)
- `/mnt/data/Platform-1.323-Step2-f82b0a1c.bundle` (821 B, SHA-256 `be371760d5816df871a660dbf5b2036e1a48bc83e76e44443613c9982ee9400d`)
- `/mnt/data/Platform-1.323-Step2-f82b0a1c.md` (SHA-256 `3065b314797fea727940eba92e34819ae8a42365f1ffe3fbb40a1c59e6c960e9`)

### Result digests (Step 2)

Executed in standalone scratch under `TMPDIR=/var/tmp run-with-temp` (Git 2.53.0, Python 3.14.4, 2027-01-01T12:15:45Z). Raw logs remained private in `$TMPDIR` and were deleted on exit.

| Check | Exit | Result | Log SHA-256 |
| --- | ---: | --- | --- |
| `original_eventstore_refusal` | 1 | `ValueError: Current owner gitlink differs from the committed source binding: Hexalith.EventStore` | `7febe45dc32d54e10da8d915a025559f40081f191abb0970ed187f7895efbee5` |
| `generate_from_base_tree` | 0 | 929 B output (`6e7fc060...`) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `generate_from_staged_tree` | 0 | Byte-identical output (`6e7fc060...`) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `generate_from_commit` | 0 | Byte-identical output (`6e7fc060...`) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `read_selection_staged_tree` | 0 | Accepted staged tree `4c93223e...` (4 owners, 8 provenance entries) | `21b4b63f83f142f82f7229d6d5ddbdbbbdb2c0ca7bbf41a1ec46b2c169248a27` |
| `read_selection_commit` | 0 | Identical acceptance on commit `55d707e7...` | `21b4b63f83f142f82f7229d6d5ddbdbbbdb2c0ca7bbf41a1ec46b2c169248a27` |
| `verify_checkout` | 0 | 4 direct owner checkouts + 8 package tags/blobs authenticated (`qualificationCredit: false`) | `1130909be58214d02420bde346807fc644183044731c61939d74a232f5b31139` |
| `verify_package_release_identities` | 0 | 8/8 actual package release tags & canonical manifest blobs authenticated | `6d524595933b062222545b39d583c76927b5b7ee340532c7cdd21a1547511306` |
| `test_current_tuple_source` | 0 | 17/17 passed, 0 skipped, 0 failed | `62e1bb2016b091975d37c2c5780887a4ebca500480b26260ff043f86ad7a322d` |
| `builds_publication_refusal` | 1 | `ValueError: Builds release tag v6.27.1 names commit 2d3665a65ca6647b57537dffa4351f0e4e8e659d, but the recorded Builds gitlink is a075c39633016a6fd249d6afef4a844c9b009f50.` | `cb2cf8765cb296c3c20868fb54424633c3e824e7e74c1ac58c486359d41ee343` |

## December 31 · Step 1 · Custody save completion

**Reviewed local change (2027-01-01 `medium` review patch applied and verified). Stories 1.323 and 1.18 remain blocked.** Maintainer approval `1307e8be501b62a93abf98da11f5cecf8d4ce603` covers the fixture and regressions only. CiCd working base `529ffbd87420bdca4d73b02cb452f59f638b897d`. The December 27 records below retain their original scope.

### Verification & AC Proof

All line numbers refer to the tested Platform tree under `tests/Hexalith.Platform.Custody.Tests/`.

| ID | Implementation (file and lines) | Executed test or command | Observed result |
| --- | --- | --- | --- |
| R10 · Pending save | ActorPendingFixture.cs 27–54, DeletionCapabilitySigningActorTests.cs 663–704 | WholeSigningActorBudgetPreservesOriginalAndStateIoBoundary, stage-save and terminal-save | Entry left release pending and backend uncommitted (empty for stage-save, pending transition present for terminal-save). After the backend saved, a second gate held the callback, committed state was asserted directly (AnchoredStateTransition for stage-save, signed outcome with pending key removed for terminal-save), Finished stayed pending, and lookup and signing returned Unavailable with no new state calls or admissions. |
| R10 · Completion | ActorPendingFixtureTests.cs 10–77 | FinishedIsSelectedSave, ordinals 1 and 4 | 6/6. Finished and the returned task have reference identity. Each succeeded, faulted with the original exception or canceled with the original token, and verified selected state committed before afterSave ran while pre-release committed state remained prior-save. Earlier saves did not signal entry or completion. |
| R10 · Completed stage save | DeletionCapabilitySigningActorTests.cs 703–722 | stage-save | After joining Finished, lookup reached state I/O and returned Unavailable. Pending bytes and journal count held. Signing recovered Unknown with the original payload and request ID, zero signatures and durable Unknown after restart. |
| R10 · Completed terminal save | DeletionCapabilitySigningActorTests.cs 725–730 | terminal-save | Lookup and restart retained the original Signed outcome with exactly one signature. |
| R10 · Regression coverage | DeletionCapabilitySigningActorTests.cs 645–733, ExportKeyDeliveryActorTests.cs 345, CustodyKeyLifecycleTests.cs 300 | Fresh reviewed candidate runs below | Seven budget cases, six fixture cases, both other Suspended callers and the full suite passed (982/982). Swapping ActorPendingFixture.cs 51–52 failed 2/7 in signing budget and 6/6 in fixture tests. Original 30-second virtual deadline, wait bounds and recovery assertions retained. No sleeps or retry credit. |
| Invariants & Boundaries | All three test files | Git tree comparison, source archive reconstruction and DLL hashes | Production +0/−0, tests +137/−14. No other changes in Platform. |
| R6 · Compatible release and R16 · Qualification and handoff | Outside step 1 | No qualification or publication | NOT VERIFIED. No binding, dependency, owned-file, Projects or shared module edits. No live cases, remote writes, adoption or approval for steps 2–5. |

The fixture creates the selected task once. `Entered` passes the invocation's cancellation token to that task and `Release` permits persistence. The substitute returns the task itself without another async wrapper. The optional post-save callback lets tests control the last interval before completion. The other fixture callers need no extra gate. A wrapper would break the identity guarantee.

### First observations

1. **Baseline** passed 7/7 without intervention. This does not resolve the historical failures.
2. **Early** kept the original notification and held the callback immediately after it. In scratch only, inspection of the actor's pending task confirmed that it remained incomplete after Finished. Both lookup and signing were excluded without new calls or admissions. Original stage signing then observed Unavailable instead of Unknown and terminal lookup observed Unavailable instead of Signed. Exit 1, 5/7. This demonstrates a sufficient cause. The December 27 failures lack a task trace.
3. **Red** ran the final regressions against that same early notification with the post-save gate. Both pending checks and all six task identity checks failed. Exit 1, 5/13. The disposable actor inspection is absent from the candidate.
4. **Initial candidate (`be0f7f37`)** changed the fixture only from red. The first Release build had zero warnings and errors and the first full run passed 982/982 with zero skips.
5. **Reviewed candidate (`2ec90abd`, 2027-01-01)** addressed `medium` code review finding F1 by asserting pre-release uncommitted state and post-persistence committed state before `completeSave.SetResult()` in `DeletionCapabilitySigningActorTests.cs` and inside `afterSave` in `ActorPendingFixtureTests.cs`. Fresh Release build had zero warnings and errors; all five suites passed (`seven` 7/7, `fixture` 6/6, `export` 28/28, `lifecycle` 43/43, `full` 982/982; 0 skips, 0 errors). A swap mutation placing `afterSave()` before `backend.SaveStateAsync(token)` failed `mut-seven` (5/7, exit 1) and `mut-fixture` (0/6, exit 1).

### Source and replay

Interactive AD-7 readback used verified `jpiquot`, command-local GitHub CLI configuration and HTTPS helper, with both token overrides absent. CiCd main `33d284fc629d55a2d4e1b0f397afad559a03a40d` had no Platform setup or delivered branch. Platform lacked managed CI JSON. The fresh main SHA still matched at readback.

| Input | Commit or tree | Tree or detail |
| --- | --- | --- |
| Diagnostic Platform | `18108769542bc8f9d2a1c9230cbd734b5892d78f` | `70c8b1c429d2962d516e845c690c067b6ead3fdc` |
| Fresh Platform origin/main | `afa3e99b2dd04702b88c1671a1c8a7d910f94eb0` | `c0ea89088bf3a235a2f91703a8504eefc0406382` |
| Direct Builds gitlink | `a075c39633016a6fd249d6afef4a844c9b009f50` | `c43094681bfbca0dacbed84612da79972d25e95f` |
| Reviewed Platform candidate (2027-01-01) | `2ec90abd3fc114c20df10e6fc50777761513884c` | Custody tests tree `f4a309167d0cd7c7e67a46ba15162a5ff259736c` |
| Prior pre-review candidate (2026-12-31) | `be0f7f37be3b4fffc7a3f0138171f757907a8495` | Custody tests tree `2f8640ba8bf9f74e209dd5a23b6163135712f661` |

Both Platform baselines share Custody production tree `3396e51d1d56136fe2534b54390f3afb00334cf0`, tests tree `b878a6536dbe4ad226276fea82edb18ae25b3a0f` and the four merged native and declaration repair blobs. Other inputs have changed since the diagnostic. Its Builds gitlink advanced from `2d3665a6` to `a075c396` while the tuple now names 6.27.1. No alignment attempted. Reassess sources and dependencies on the separately approved base.

| File (100644, CRLF) | Base blob | Tested blob (`2ec90abd`) |
| --- | --- | --- |
| ActorPendingFixture.cs | `9f25c044cebff260186f3dd189d113e4c41eab1c` | `7eea79369701c0a05e180bc7aa8693077be79390` |
| ActorPendingFixtureTests.cs | New | `a59e4f13368387a8e613f0bc3a208ef488f4eee7` |
| DeletionCapabilitySigningActorTests.cs | `62c44b890500906f4b85a0cc4b30c84f1d343c97` | `bf8c5e5ac92baddb76fb275298913df1e66e1a0a` |

SHA-256 over unchanged NUL-terminated `git ls-tree -rz` records including modes and paths matched on both sides. All 33,390 other entries hash to `64709560e6ffc6611ffd7f54d13330c5d505d161b1b334f1dd28eae8f587057d`. The 18 gitlinks hash to `c9fbb7af1f230eeec762019c6f02237a68a43655d79d339b6da946d490d2c410`. The 88 entries covering gitlinks, .github, .claude, .codex, .gitmodules, AGENTS.md and CLAUDE.md hash to `90a9e73699367279742d1fbbb39c1c94dfac66fa1398bcdc37eca187ddbff078`.

The local review archive `Platform-1.323-Custody-afa3e99b.zip` contains only the three tested source files. SHA-256 `7db600c47d59eadd129274a2f4b65d480e47c33358a85b8d2b7ae3878b18db0e`. Rebuilding a separate Git index from the fresh parent and the archive bytes and modes gave the exact tested tree `2ec90abd3fc114c20df10e6fc50777761513884c`. The companion HTML comparison hashes to `4e60deeee77f511da2f06a991f4342d612a9cd65476efd70b423d490e4d976bb`.

Use a standalone Linux clone at the fresh base under `TMPDIR=/var/tmp run-with-temp` with private CLI and package caches, recursion disabled, only direct Builds at its recorded gitlink and the archive overlaid at the root. Git 2.53.0, SDK 11.0.101, runtime 11.0.1. From Platform run the following with a fresh private output directory in `out`.

```bash
export CI=true DOTNET_PROCESSOR_COUNT=6
s=Hexalith.Platform.Custody.Tests
dotnet build "tests/$s/$s.csproj" -c Release -p:UseHexalithProjectReferences=false --disable-build-servers -m:4
dll="$PWD/tests/$s/bin/Release/net11.0/$s.dll"
dotnet "$dll" -result-xml "$out/seven.xml" -method "$s.DeletionCapabilitySigningActorTests.WholeSigningActorBudgetPreservesOriginalAndStateIoBoundary"
dotnet "$dll" -result-xml "$out/fixture.xml" -class "$s.ActorPendingFixtureTests"
dotnet "$dll" -result-xml "$out/export.xml" -class "$s.ExportKeyDeliveryActorTests"
dotnet "$dll" -result-xml "$out/lifecycle.xml" -class "$s.CustodyKeyLifecycleTests"
dotnet "$dll" -result-xml "$out/full.xml"
```

### Result digests

All diagnostic and reviewed builds had zero warnings and errors. Production tree stayed `3396e51d1d56136fe2534b54390f3afb00334cf0` (original December 31 production DLL SHA-256 `8c7685901f7e1fc58f62b54a42df023b36a767a0750be8ef136f53e2c3bffda6`; reviewed 2027-01-01 scratch build production DLL SHA-256 `5a572d1ecf2b3c8432318633ef563bb4672853a7d1d1b0d57838dc88691a3289` across distinct `TMPDIR` paths). SHA-256 of `git diff --binary --full-index` including the new file where applicable was `88d38f11140f21eb7748dfcd30e9dd9944b3ecc62b476ebedd3ffbd5a16d7465` for early, `ae07291b04aea39b10a8553b674d6b844baf4c53f27572d5a2b1aa13b8a6d457` for red, `c902c9f61c7c1b3d910d14dfe2f5e064837ee322da76035fd8c0184ab4989ca7` for initial candidate (`be0f7f37`), and `1353797093c826f2753459eee4acdd137e6297b76e4c1ca5e633babcdcd6395b` for reviewed candidate (`2ec90abd`). Raw logs, diagnostic instrumentation, generated diffs and XML stayed private in scratch.

| Release build | Exit | Log SHA-256 | Test DLL SHA-256 |
| --- | ---: | --- | --- |
| baseline | 0 | `9d9cc4a81607722d98e5dcc29f5515990a04f68b01abae7d84a0b7fa79f53610` | `c8e7dd591398220422ad6d16934b10bce8794a9ade166dfe075feda1d936d573` |
| early | 0 | `3e17187670fcdaa4ac3ebb518b35bd3780bf3b263220617c817bab396da9c97b` | `d67004c77b44216c95a81c893cb9218fd0329445b1ca59d6c01e83e66ee2c8b6` |
| red | 0 | `212a723b0bd9479643862b54da079dd9888f4cc0b4b39c6499ec909948dae88c` | `8c5689c6ac054740831b1d072e3ecc11f0d9269192fdff9bc650ebbb9e2b619c` |
| candidate (`be0f7f37`) | 0 | `17e51512e4b69a12da70a8d4c0f858756875084b6213adcdf44a590f47ee2b2f` | `9dc930bb9d11826ef1677f6d1ee1a7c1c12ca068085bdde9129771d1959ca6a8` |
| reviewed (`2ec90abd`) | 0 | `025f4e6e6daa7a8e0db5fd4b089a45eada09e4f606aff5416ef2e02efa54af0c` | `d9c4a7039f6cd3854e41306db6d46ec2f1e7db4eef89cf644457424b17d363e6` |

| Run | Exit | Passed/total | Failed | XML SHA-256 | Log SHA-256 |
| --- | ---: | ---: | ---: | --- | --- |
| baseline-seven | 0 | 7/7 | 0 | `00739ffa1a2740a871aff5603caaaef3038fcf923958892f433d009908cdc53e` | `53e3cfe665f7ffb0b5e2290f23e755d44ce608dbfdd42eb700060664cf1a1986` |
| early-seven | 1 | 5/7 | 2 | `4e2b828aa1d1d86ae39b879e70cbf039552496daf9c1fdafcb548f829ed05cba` | `e32ea28ea53e44cbcdda4f93e28a116551ab0446aac5152f67c4db3821867c13` |
| red-tests | 1 | 5/13 | 8 | `b56d408ad378927791df1bcd827706140b330b860d1877d81d6831983b7d702d` | `a276f6f8e07ac100c24fc8292f064d6c4a1dc24704575d9199198abd84b2ab02` |
| reviewed-seven | 0 | 7/7 | 0 | `1da88bfadd2e401a0e53584b60d82546a65c7047dc3cf9ad92012c552f0e82a3` | `6ebdcfd89ec0fe15ecce67abd55ae0017813105594ef8803356d87a3204d2f86` |
| reviewed-fixture | 0 | 6/6 | 0 | `d97200154637c92332151be59aacbc4e4e17b5eb2c711f2ec9c8b59e72888206` | `9d6dfd88be0b4dd76edb9a4b8e07db97fbbecc3ed16052b075f9a5f8e9efe1ee` |
| reviewed-export | 0 | 28/28 | 0 | `788912cd764e9ef0c9fe505bc558bb0c695d0ecee3a3196d14f44ee7bc53d2ae` | `45848864f769c866546e28c6a0879d095743e054a70f87e866183e5e2a0868ea` |
| reviewed-lifecycle | 0 | 43/43 | 0 | `f05b39aedb713bcb064c7f69a1d381110522f1e520408270492c9e03ed515b0b` | `373c0e3fa427fca45dd5f3e320a73ae9d5204fde6616a46d8ca36e4a4da491d8` |
| reviewed-full | 0 | 982/982 | 0 | `b6d8f19c0088a9981cfda47e9988c9f8c761849682d4419a1501299835dac80f` | `6e2cb023f313b612531e67e365cd33082bb922794746cecfeb672f606520d85d` |
| mut-swap-seven | 1 | 5/7 | 2 | `2f8cb1368f7ec28d448f39700e5933ac994a5f05615882bc94e58aa05560191b` | `5ef0f795ec977041d6b4e80b245d04a25d56f7f6e10ddf55876d12cadcc03cfe` |
| mut-swap-fixture | 1 | 0/6 | 6 | `13e7e61f8160a2839ac50bdafb8a2c1ad73f2ce13c38e6a40b854d03a1ffa3df` | `5816871e484e7b766df03e89de11d540bf0c0decc0939381761f8d94fd8673db` |

## December 27 follow-up · Memories declaration checks

**Both declaration failures are resolved locally. Keep Story 1.323 and [Story 1.18](story-migrate-projects-plan.md#local-release-requalification-2026-12-27) blocked.** The current local Platform candidate is `fix/projects-native-declarations` at `55a8eb91`. The user authorized a local declaration repair and requalification. No shared checkout edits, pushes, PRs, merges, releases, dispatches, pin changes, adoption, delivery or access changes. The first candidate and prior results remain below for traceability.

### Source and scope

| Platform revision | Commit | Tree | Full commit message SHA-256 |
| --- | --- | --- | --- |
| Fetched main | `699e58078831535134ff8c99ce4693928df799fd` | `c62fe40797c2c772b370fbaae2b26ff67f5061e6` | Outside range |
| Reapplied native producer and tests | `14e296149f3510bac9218ea21d576c703831c11c` | `3fe7aa51bcc49c585ddbcbb860bf1a5a37c47342` | `57ef537bfbe1c3f29d619ec218f9ccf7463446894ff62ed3b3e8bcaf6468086d` |
| Declaration checker and regressions | `55a8eb917d871f48e5b0a35c61cf778d812e595c` | `019902c1e54191cc3c3aaec4edf9fae71e4b0043` | `d81e39e5e1de0c9464d9f4ce1382426531da2d69a8797904f0af28ba55bee1a1` |

I fetched Platform main without submodule recursion and reapplied only the earlier repair. Its two blobs match `b7d0f596`. The follow-up adds 21 checker lines and 48 test lines. All four changed paths are mode 100644. Every other entry matched the new parent. SHA-256 for the 33,343 unchanged `git ls-tree -rz` records including modes and all 18 gitlinks is `bbf97cd3190f2bb3b246389d85e9c805caf587c5fb39188ccdf442daaa5516d2`. The separate owned-tree digest on both sides remains `eeb6bd0479eb0ad64c49e1546e8325af1c1e4074808873f962baa4f433619444`. The earlier gitlink, locked catalog and declaration identities still apply.

| File | Parent blob | Candidate blob |
| --- | --- | --- |
| `eng/test_reference_module_declarations.py` | `53ca892907776e7a2f17f457b790b8cdf5f5c4ab` | `48b20bb53e636ff1575e7789b4f2861e034e2969` |
| `scripts/test-reference-module-declarations.py` | `7d7fb9c3ccceec68e09eaa9461dde4446d5743c3` | `089bfa3544603ab808494e117235e085fbd699c0` |
| `src/Hexalith.Platform.Composition/PlatformNativeBuildProducer.cs` | `98d56565150db2a86b7f0ed3a3da958623d5711b` | `931511dccb5f67afb23b96ca447a019e1d32664a` |
| `tests/Hexalith.Platform.Composition.Tests/PlatformProjectsCompanionTests.cs` | `new` | `5a6f8c35adaa2ed92700525da8ffd513198c523c` |

### Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R16 · Reproduction | `scripts/test-reference-module-declarations.py` at `14e29614` | `python3 -B eng/test_reference_module_declarations.py` and the real checker | 3/5. Both optimized inventory inspection and end-to-end validation failed. The real validator reported Memories integration.secrets and integration.egress. |
| R16 · Pinned declaration | `scripts/test-reference-module-declarations.py:28–32,55,63–64` | Compared source blobs at owner release and gitlink, then ran `Configuration=Release UseHexalithProjectReferences=false python3 -B scripts/test-reference-module-declarations.py` | 46 PASS lines including joint acceptance. Exact inventory rose from six to nine secret references and seven to nine outbound records. The public validator still checks the three owner declarations together. |
| R16 · Negative controls | `eng/test_reference_module_declarations.py:263–310` | `python3 -B eng/test_reference_module_declarations.py` including optimized subprocesses | 5/5. Fifteen additional mutations cover all five omissions and duplicates, a changed destination, wrong proof and token bindings, a conflicting duplicate endpoint and split server declarations. |
| R10 · Binding parity | `scripts/test-reference-module-declarations.py:495–507` and `PlatformLocalProfile.cs:30–57` | Checked the server's own configuration inputs against the pinned records and launch contract | Exactly one Memories.Server extension, no repeated keys, three exact secret mappings and the declared issuer endpoint. No secret values supplied. |
| R10 · Native behavior | `PlatformNativeBuildProducer.cs:89–109` and `PlatformProjectsCompanionTests.cs:54–140` | Explicit focused, additional composition and realm selectors on this commit | See fresh counts below. The untagged companion fixture checks the audited reader, active Projects executable and package extensions. Signed Projects launch and both native TRX cases remain NOT VERIFIED. |
| Invariants & Boundaries | All four files | Fresh Git identities, all direct checkout revisions, protected bytes and modes, package checks and full range commitlint | No owner manifest, existing validator rule, workflow, lock or dependency pin removed or relaxed. |
| R6 · Compatible release | `hexalith-platform.json:3` and `eng/builds-tuple.json:3` | Compared the immutable producer against Projects `129b3201` | BLOCKED. Platform uses Builds 6.25.1 and Projects requires 6.25.0 with roll-forward disabled. |
| R16 · Handoff | [Full Projects gates](story-migrate-projects-plan.md#tasks--acceptance) | Rechecked release metadata and existing authority | No approved compatible repaired release. All handoff gates below apply to the new candidate. |

The pinned Memories checkout `a276183a4dcd3d92202ba6265d991620ff904448`, release 4.4.0 at `81860016d75228720fe197b6ba430e92a98f2a6c` and Platform snapshot all hash to `68e0bcec9ee9d57cb60745ed613297f7a2f78ff8697997c353cbfbde15860b65`. The checker now expects the stream-read and command proof key references, issuer client secret reference, and explicit and discovery-based HTTPS token destinations. It continues to compare the complete records independently of their order.

### Declaration review

A fresh medium two-pass review on the session model found that a second issuer endpoint could coexist with the expected one. The initial checker also accepted an endpoint split across two server extensions. Both cases reproduced. A new optimized regression failed before the correction. The final checker rejects both. Both findings were addressed. Platform launch retains its complete input contract. The checker covers the declared inventory and these bindings only.

### Reproduce the local qualification

Use the replay archive below from the CiCd root with `TMPDIR=/var/tmp run-with-temp bash /absolute/path/to/run.sh`. It restores the local Git bundle over the exact parent. The historical parent is fixed for replay only. The same toolchain, package-mode Release flags, policy sources, selector lists and required counts as in the original procedure below apply. This pass used a fresh standalone Platform clone with 13 direct checkouts, private caches and scratch outside any Git ancestor. Verify all result exits and XML counts. Recheck live inputs independently before any authorized publication.

The static checker builds its own pinned declaration validator under the direct Builds checkout. Its initial default Debug invocation correctly failed Platform's Release gate. The real checker ran with explicit Release and package settings on both revisions. Projects native preparation still requires the released tool. The earlier HXW013 reproduction remains the baseline. This follow-up changed no Projects files and ran no new Projects consumer tests.

### Qualification on the exact candidate

Release restore and build succeeded with 12 CS0618 warnings and zero errors. All 54 focused cases passed including the three companion cases. The additional 27 composition and 100 realm cases passed. All 39 tuple selectors met their exact counts across 35 current groups (488), two base groups (29) and two extension groups (27). No skips in those selectors. Each collector and XML count was checked separately from graph-only preflight. Catalog Builder verified consumer binding. Owner package locks, all eight declaration identities, 34 project asset graphs, 355 SDK evaluations, released policy, full messages, actionlint, npm signatures and audit passed.

All four changed paths and the 13 direct checkout revisions were checked before and after the run. Source receipts matched byte for byte. The two-commit bundle restored the exact candidate and tree from its recorded parent. The full range is 325 insertions and 24 deletions. The replay archive was checked for integrity against the scripts and bundle. The commands ran in independent batches. The combined serial replay was not run a second time.

The separate XML inventory reconciled all 59 files including diagnostics. A pattern review of 185 log and XML files found no apparent generated credential values. The previous companion output review still applies to the unchanged producer and tests. No raw diagnostics, generated inputs or credential values are retained in this record.

After release readback, I checked out the exact v2.34.0 commit in a second clean, detached clone with direct Builds, EventStore, Memories and Tenants at the recorded gitlinks. Both declaration commands above exited 1. The same two tests failed and the real checker again reported both Memories fields. This is a released-source baseline. The candidate itself remains unpublished.

### Failures and diagnostic repeats

- Custody passed 975/976 on the first run. In `DeletionCapabilitySigningActorTests.cs:687`, the stage-save case observed `Unavailable` in place of `Unknown` after suspended I/O. Three unchanged seven-case method runs and an unchanged complete run passed 976/976 on the same DLL. This repeats the earlier pattern. Cause unresolved. The first failure still blocks a clean result. No test, timeout or product change.
- Works first passed 266/268. `WorksPreviewModelTests.cs:34–36` explicitly uses a sibling named `works` in two negative cases. A link to the direct checkout yielded 267/268 because `WorksPreviewModel.cs:684–692` resolves links to determine owner identity. A separate clean sibling checkout of the exact same gitlink `cb256c99c4d2cadc7c3fe92eca02196061f8ebb5` restored the intended unconfirmed-owner condition. All 268 passed with unchanged assertions. Other cases still used the verified direct paths. The replay now creates that separate checkout. The first two layouts remain in the table for diagnosis.
- AttemptStore passed 48/49 with one hosted writer skip. Protection passed 686/694 with seven OpenBao skips and one real Dapr skip. All nine remain **NOT VERIFIED**. Strict validation checked the full tuple groups, then exited 1 on the original Custody result. A separate inventory checked every saved XML and command digest, including failures and repeats. No clean overall pass.

### Current release and Projects decision

Interactive AD-7 readback at 22:48 UTC on December 27 used only the verified `jpiquot` profile, command-local `GH_CONFIG_DIR`, both token overrides unset and the GitHub CLI HTTPS helper. Platform main was still the tested parent. CiCd main `46bd00d6f63725e1a44f13649f7eb2baa4cff30e` had no Platform or Projects setup. No delivered Platform ref or managed Platform configuration appeared. Projects main was `d9b96d0653338b6397c80a24be7492ef876bad7b`. This record uses the local CiCd base `8b816687ff1f4f8f918f8b7f078403785120fe5d`.

**Reject [Platform v2.34.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.34.0) for this handoff.** Release 500068016 appeared during testing at 22:20:35 UTC. Its stable mutable tag resolves to `699e58078831535134ff8c99ce4693928df799fd` and the parent tree above. The producer still has the original `98d56565` blob. Neither fix is present. The release points to the exact candidate parent, so the first reproduction and declaration failures remain relevant. No approved release contains the local changes.

Both latest matching main push runs on that **unrepaired** SHA passed on attempt 1. I matched their IDs and attempts to the [source release](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180184521) attempt 1 `published` receipt, verified the archive digest and checked the source, executing checkout and tag. Receipt SHA-256 `268b8e591bed0b87faff5e876b6434d24278bcdb48018f8e22484837c9893555`. It grants no native, candidate or story acceptance. A [later failed workflow](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180702448) attempt 1 refused the earlier `50e49b3f` source for `main-advanced`. Its check JSON SHA-256 is `e8e9afa3948a186de51d2ddd8672d8885e2c236eb86910e49315517dcf32e4ab`.

| Run and artifact | Archive SHA-256 from GitHub |
| --- | --- |
| [52180184521](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180184521) · [source-release-52180184521-1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180184521/artifacts/18004306597) | `7d1dd913e03f9a385d8663e79f6c7bf523050dc092ca5cefcc5c08f83670397b` |
| [52180184521](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180184521) · [source-release-check-52180184521-1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180184521/artifacts/18003743045) | `1d787d4f140251c835b217dc4808f7f6275e528bf2d47dd7ea4ccf51e4d9eccd` |
| [52180702448](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180702448) · [source-release-check-52180702448-1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180702448/artifacts/18004147553) | `723984ada52ae7a3a13a760f710845f163f8b66c7f8045720cf44ef30a93e395` |
| [52172323160](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323160) · [platform-tuple-52172323160-1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323160/artifacts/18002454727) | `801fd7d3987dbc2ef68a10c0d8908788516add78336ee2f0e419c91f8ea41a8b` |
| [52172323160](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323160) · [platform-host-evidence-52172323160-1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323160/artifacts/18000603944) | `2c52bba1c617bdb0c6a0c97f8c3480661ea544bb8f4e28283e7df0d6c8f468e1` |
| [52172323274](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323274) · [catalog-builder-consumer-binding](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323274/artifacts/18001655149) | `5c293b7e3ec0d39afcf789a4b2fda12382b38c299b6405ece38491b5923b67f7` |

Projects `129b32013e157a94302977096f1e5b826020e31b` still selects immutable [Builds 6.25.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.0) #499431199 at `4abb324547789db4f304f0a56fda67b3f90f1866`. Both v2.34.0 and the local candidate require `[6.25.1, 7.0.0-0)` and select immutable [6.25.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.1) #499522029 at `29b3dcba9735912b0e321dc5b2287313eb6d490e`. Latest immutable [6.26.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.26.0) #500041196 at Builds main `1d72b6423af72badf922eec5fa673f1051e550dd` is unselected. The previous v2.33.0 shares the Projects pin but lacks the repair.

**Stop before publication or any change to a pin.** Resolve the remaining gates, confirm the applicable preparation route, obtain separate authority for any publication and centrally managed alignment, and repeat affected checks. Require the exact repaired main push pair, matching published receipt and stable release, released-source regression, compatible immutable inputs and explicit maintainer and Projects-owner approval. Follow all five steps under [Projects handoff](#projects-handoff--blocked) below. No signed native receipt, resource allocation, Projects TRX, browser, delivery or acceptance credit was established. Story 1.18 remains blocked pending its own requalification.

### Local command results on 55a8eb91

Counts overlap across selectors. The digest covers the command log, except graph rows which identify the JSON result. Each tuple log records each group’s result and output digest. The inventory digest covers every XML hash and outcome. A successful process exit does not clear a skip.

| Replay name | Exit | Observation | SHA-256 |
| --- | ---: | --- | --- |
| `actionlint` | 0 | No findings | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `alignment` | 0 | AppHost, EventStore and Dapr pins | `b998d16b9d5dc095ddff622405b935827576bd2fbab510f840fb7b79453ead57` |
| `assets` | 0 | 34 project asset graphs | `349cb263f1b0154ef01ff4aeaade4d2ed156d5cd36184593bcd5363c9c46bd1d` |
| `AttemptStore` | 0 | 48/49 passed, 1 skipped | `98a1b8b943ddf0a93f7e129ae672d9b49ad60022eb9687e5f112e3ea58726188` |
| `base` | 0 | 29 passes in 2 groups, 0 groups failed | `d33765c56d91e921bacaf0020d4c75c423083885a6fc116040e0af93bad73537` |
| `bound_builds` | 0 | 12 tests, OK | `b17c18ddb405fdbe0ad282d2c0563203d91d55f8bc2e6c400c3926c836e1a481` |
| `build` | 0 | Release driver, see restore and build below | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `builder` | 0 | Release CatalogBuilder | `1503023996a12d4cb2bf6bda3080831dcf7857b37fd045ce04c32a42cdae0162` |
| `builds_publication` | 0 | 13 tests, OK | `b0906c137aaabea8c82b0734ce68aa6c0de4fe900dc5a892f751ffd05896f015` |
| `builds_tool_lock` | 0 | 8 tests, OK | `77d39d232626e3e59e6a916819491f0ba13a87739af70ac3ae4468c1f8dea0c8` |
| `builds_tuple` | 0 | 27 tests, OK | `0d0c18438f4a6a5380dd8149dddd466ba7355245417498849833ba592fde2c74` |
| `catalog` | 0 | 15 cases, consumer binding verified | `7e7135020e25730b83abd2b0f44bfc87d3eee5e567963850d81a395144e20c7c` |
| `collection` | 0 | 1 tests, OK | `b5fb85273092a05048ce10177d1171f1eb190750d859bf9dce6b7f4d821fa833` |
| `composition-extra` | 0 | 27/27 passed | `97dd183b207e23f3202cd2970fd54c344dc400dbcf47794e3def8cd80c1d2c55` |
| `contracts` | 0 | 4 tests, OK | `7926728658ddf2bf527023750a1a9bdaf2c602b4e4a723c944deea18276d56bb` |
| `current` | 0 | 488 passes in 35 groups, 0 groups failed | `4c6cae1dd65a8169b79d987dab54799529de80d7d000a4747ab30f04abe8bd0a` |
| `current_catalog_view` | 0 | 9 tests, OK | `457d237b9f6462c6bf7c461a47a1ea20ceb22743c89441169b4fbc92a1d0ea4f` |
| `current_tuple_source` | 0 | 17 tests, OK | `ddf7f578f0264be8aa05ddb0ca8edb22e1a6543014476fb3157ea6bb2ff26a2d` |
| `Custody` | 1 | 975/976 passed, 1 failed | `8f3204e30c54915200286360dd8fcc37f0cec2d425f848f15ca91695e673c7f4` |
| `custody-boundary-1` | 0 | 7/7 passed | `d386cac5df2050cb1cd44c3d5187d45b9beda30fbd202073c66ed690ee403da3` |
| `custody-boundary-2` | 0 | 7/7 passed | `98d0718c08fd995fab1c013099fc2e210595267077b43a40abd915ef421106e3` |
| `custody-boundary-3` | 0 | 7/7 passed | `95e3c5daa7d506361ba2fd36a3f864eda2644bfd30573566fde30c612636dfab` |
| `Custody-repeat` | 0 | 976/976 passed | `063e33b509c368273fa7eeb1b73e42ab6c0055d40a14f365ad3d151529c59a0c` |
| `Custody.Component` | 0 | 9/9 passed | `fbff466d2759b4e67ae561bc49b62226ae2557a6a4f2b37e3e7c9ffe31121934` |
| `extension-controls` | 0 | 14 passed | `015a041b7546fd8df140df320b8f352b5557729fe15f7a0d93d5f711ebb085a3` |
| `extensions` | 0 | 27 passes in 2 groups, 0 groups failed | `04f20b2baba80dfbc9e9620dd9227a43f1a7eeb1f4795aecbe902406a257b0b0` |
| `focused` | 0 | 54/54 passed | `ea2575bcfcaecad548171d87c332c43ea08c6bf36f3c285f9fa427cc6719e935` |
| `graph-base` | 0 | graph-verified only | `d4f92c92e943537bb26ce808cafbdf01b7d60676f9dbb153bdee404ca279c180` |
| `graph-current` | 0 | graph-verified only | `6350b45accf5cadbe3565e93aa42335124d39faa51b2307dd630934384821c92` |
| `graph-extensions` | 0 | graph-verified only | `07f4214bba657bfb60f1289ad5ff1b16ddd0df471d384b349b06c0df1970d56b` |
| `historical_security_packages` | 0 | 4 tests, OK | `cae4a723b8011c1ffe2a5da6008012fe99ad72cadce6d10ceed9974064738e8b` |
| `host_builds_resolution` | 0 | 15 tests, OK | `be162497b0dd13580b61b319b7c659a4c032e8ef99600bd89be2e4ca0aa0903e` |
| `Identity` | 0 | 360/360 passed | `f9d15fcc10677b014cc0c6c402dc068982559a335517606fdf7212d45f4430c7` |
| `intake` | 0 | Module intake against parent | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `intake-tests` | 0 | 25 tests, OK | `8857a48880adcbb9c93c26bf43cef42f06fde467e1b0a50fcc070fab933dd939` |
| `lock` | 0 | Matches recorded tool lock | `b0f752b3ab92a11877c7ffb9ea7643ac146dfbc438007f3fd3c88df468f22068` |
| `npm-audit` | 0 | Zero vulnerabilities | `2df04f2328ac692c6996b7a2f0abf0a3c462a3cc385e8dd962406dec7ab50fca` |
| `npm-install` | 0 | Locked install, scripts disabled | `614288c5bb6476347da9ed620335e9b8cb93e4becda18782329e37e977eca6b3` |
| `npm-sign` | 0 | 315 registry signatures, 56 attestations | `be61ed78b50a4d669ac8d0898383d10a281b52500332831be242a7c1e90f1a18` |
| `owner_packages_lock` | 0 | 12 tests, OK | `4aa9685a86d577d53ff49c2115698b4c5844a88db196c1632a3f29f18e96c709` |
| `owners` | 0 | 24 locked owner packages | `5b462c0d2814d69874957cefad0573664d0d78592e0985b921997000acb5d9b5` |
| `OwnerServices` | 0 | 2/2 passed | `5ecfb188443524c6d73f757b4a376d030af6f1241b2e24da57acbe30d832ab55` |
| `package-controls` | 0 | 37 tests, OK | `9c5b5af59ecff58e1ec4994b62f23ecbcd7345d762f1bfca4581abe87dd28a99` |
| `policy` | 0 | Released lint, guarded actions and messages | `6e0e0397d26ec615dc7d4a23494dddd2fc7451d0a1d3a92098048c1f289f6866` |
| `Protection` | 0 | 686/694 passed, 8 skipped | `1d79e1719a41a75fc0e1dc1b1a1478d3722befa73bec368714cc76a4580ea8df` |
| `publication` | 0 | Local identity only | `fcb463b4d0e6447ab49f3e93287345d04454856ab565780897c9dd7c88f0f369` |
| `range` | 0 | Two complete messages | `41ad41b84b0ea3abf5f73b590f008e945a4d7685fc7682525002e4d965016bea` |
| `reader-lock` | 0 | 22 cases | `57e526f225fafc30041d056365e65923a9c9de579a7523e52e870f3008f5f0b7` |
| `realm` | 0 | 100/100 passed | `176e7d6e96ddcb84826913ae62873f35cdf36fe0476e59a89e7c2137140d54d5` |
| `reference` | 0 | 5 tests, OK | `9da293af097c3d8354ef77bfbed55851f4f3ef5a6383e00de0fbbe74b819183b` |
| `reference-real` | 0 | 46 PASS lines including joint acceptance | `41c9a0e1ddd302a5e204e41e0ab13c198ee565d365256105b54b4b6506dd7bf1` |
| `release-controls` | 0 | 99 passed | `7ed7734bbebdbbd22e47559eeca63ce63d334003ef88895ebff9cf9a270f283d` |
| `sdk` | 0 | 355 evaluations | `7268d74be668fa0b693d66389e95d50f1cd22540b32b14dc50e65d46e207990d` |
| `Secrets.Authority` | 0 | 111/111 passed | `d05f952f31e4b8eed5cf1cdaf405c4b14a5b6ef5529ccd96e9c351037240e1f3` |
| `Secrets.Custody` | 0 | 178/178 passed | `6f26555e18e186cadf4c64e2662776aeafe61592ac37d8e83ea235334565a0d4` |
| `Secrets.Inventory` | 0 | 90/90 passed | `790487b0d281b063bb1fda22d2dc9bb77990b9a5a18f02d95c3c3ed82fe82b29` |
| `Secrets.Runtime` | 0 | 967/967 passed | `f842163b291197f697752772bb4c1ebdfd1f3dcb565b088c85b0d4e74a3d01e2` |
| `signed` | 0 | Released CLI signature | `528855921ee2e2c649998584a175552151d05cde2eff785e7938c1aa4cf5e93f` |
| `source-sdk` | 0 | 30 tests, OK | `534f8d4524769e606d2a374bfa2628343b2cc2a5609acb1b7b2137349dbbab04` |
| `test-lock` | 0 | 8 tests, OK | `389e01ee0077dce7ff8ae1df1438b65e14d6292ee9b9d485b644cb488f507f64` |
| `tuple` | 0 | Producer binding | `aa47cf66d33f35d8b35c3d37100dc04e536910e1a907fe3bb564e6ce6e2d7471` |
| `tuple-defs` | 0 | 8 tests, OK | `988ce78dcbc6ad958a909868f1540f1f8e04035fd67fb203dd52fc889230c6b1` |
| `tuple_collectors` | 0 | 4 tests, OK | `56e03afda220e7ba78bbcecf9a2e53a0149cfc3e311fa10bbd01b25e8e5ba671` |
| `tuple_output_identity` | 0 | 8 tests, OK | `d052c8e5db27d50fcf27d93c1378db3afabffcc76ba6286309d383883ff7d02e` |
| `tuple_runtime_context` | 0 | 2 tests, OK | `fdcd374dea9c3b929c774ab5a1be7550f868a64de06022e61ec0ec563481b2eb` |
| `verify_platform_pins` | 0 | 20 tests, OK | `850555044d322b97f3e0a6fb94376e5d4778656712632d263dfef9642b98d2cd` |
| `works-catalog` | 0 | Exact direct catalog, no local override | `6a8cecf7d2909ffe7a4c388e8ea198fcf9d2f0e882fd1a6bb8f9871e5a25d69f` |
| `works-distinct` | 0 | 268/268 passed | `f41b7d620c0bc66a29766114b93bd5b39ca5262c4747446a6837611acd84ebe4` |
| `works-distinct-catalog` | 0 | Exact direct catalog, no local override | `6a8cecf7d2909ffe7a4c388e8ea198fcf9d2f0e882fd1a6bb8f9871e5a25d69f` |
| `works-distinct-parent` | 0 | Package mode, EventStore 8.0.0 | `798faeee274a425afa1668f61f3e81cca1ae942a8d91bb38a6126a26b37f5367` |
| `works-final` | 1 | 266/268 passed, 2 failed | `ec59c8edc0206233248bf26249935b404f263c3e8b9ddb943b322d41772aeb3c` |
| `works-parent` | 0 | Package mode, EventStore 8.0.0 | `798faeee274a425afa1668f61f3e81cca1ae942a8d91bb38a6126a26b37f5367` |
| `works-repeat-catalog` | 0 | Exact direct catalog, no local override | `6a8cecf7d2909ffe7a4c388e8ea198fcf9d2f0e882fd1a6bb8f9871e5a25d69f` |
| `works-repeat-parent` | 0 | Package mode, EventStore 8.0.0 | `798faeee274a425afa1668f61f3e81cca1ae942a8d91bb38a6126a26b37f5367` |
| `works-sibling` | 1 | 267/268 passed, 1 failed | `eb9a2ea710347dd3d81d5dfebfb0c1cabaa8a4b8248b804d2b30d647044f10d6` |

### Reproduction files and checksums for 55a8eb91

| File | Observation | SHA-256 |
| --- | --- | --- |
| `baseline.log` | 14e29614, two declaration failures | `d03625a382064a5f2196b09c77e84f00430ac1aeea032df8f348f502ead8446f` |
| `released-tests.log` | v2.34.0, exit 1, same two failures | `d06636021bcb2f37448c92489bbef885de1927291bbcffb8853fd3281a6892bb` |
| `released-check.log` | v2.34.0, exit 1, same two stale inventories | `a3d5799d299b1246056af893023808622e1dc87dd3d0a1c48f4b1f8f4d279dab` |
| `original-checker.log` | Default Debug refused | `224bd98f0525545bb6185b01195158f3c77a68fd23fda6377bcc64c46c8ebb4f` |
| `checker-red.log` | Release checker confirms stale inventory | `1b9a70a3e5533b25529d62fc021ab40a57cefcef5c56040e798a40d7178c9a69` |
| `duplicate-red.log` | Intermediate duplicate mutation escaped | `1ecc256456afb71f88da54690b7057032c66b261eb46af89acf2801bfe16e137` |
| `duplicate-green.log` | Optimized regression fixed | `d4c0f31fa1bf56d26159313f472393a94a597c35fecff26a5b05692113c210e1` |
| `sources.log` | Fresh clone and final source checks match | `10d34252ecdf6e1637434c7592712a6a496126bc8ea51727f413a8011f0a8d34` |
| `final-restore.log` | Package restore with audits | `dc84263e6042ebd084ba63a15999d3fe4f7778bc04679f9d1e6a7155063eb5ff` |
| `final-build.log` | Release, 12 warnings, zero errors | `894b77882652549a9110a0e652ef213f08ad47fd5a5d8f329929a40d1608b10b` |
| `artifact-identity.json` | Authenticated tool identity | `f126be3459de97e7443df94d43a7c200a2a6f771901a25dbd695a4c96ea819d9` |
| `hexalith.builds.module.cli.6.25.1.nupkg` | Released tool archive | `cd36817032b87ece1ef2a9e0a4e27d410c275be50b5e73001b072f21ab8ea403` |
| `candidate-lock.json` | Tool lock matches repository bytes | `fc3d7ddf9dc0ec8c9ebab4a07964b113c11a4ee5237c01a0b84853849fa0541c` |
| `sdk.json` | SDK evaluations | `f7b283ab89878a9719d275c2596a3decc075f29f09a45966a9bd957a2809263b` |
| `focused.xml` | Includes three companion cases | `80d73dec4258c0b6fc74c7bcc8a206b09f82abbb58160c3581f4eae641b3c5b5` |
| `inventory.log` | All local test XML hashes and outcomes | `ed5c237ba2a08d49db998c7bb56f43dd0f3aa9d687ff2983ed2add956f2ba2a8` |
| `validation.log` | Strict validation, see disposition | `326abcecadbda938bf29cd470f8700324f3c1d238bf2c720b61c3efbd8d040bd` |
| `review.txt` | Diagnostic scan | `5e03e02707da7ceb6d67f01f12a056f0c5dff9b5d2603a53211c7434c08d5cde` |
| `readback.log` | Interactive release and route readback | `26e5c13cbc070476824971fb244f9a958e867cc707acac50324434f4560950b2` |
| `new-release.log` | Tag and main push identities at readback | `235226761032898be0ea18249839f63234e6e6a9429b01e5fe357669bff67f3a` |
| `artifacts.log` | GitHub artifact metadata for release and qualification runs | `b80f80b25fa9ba4964570748742a0dcdf53e04cd8b9a514e25c4716e007c5e43` |
| `recovery.log` | Restored commit and tree from parent | `814e3db7e878546b0b47ea8a66cb595a63b1f71ceb820ec3bfe81949e7adcb24` |
| `Platform-1.323-55a8eb91.bundle` | Two local commits above 699e5807 | `3f7dc9ca597ff81845b1f052cad0be819946dfee786f0780e28a694a6b347f14` |
| `Platform-1.323-55a8eb91-replay.zip` | Command scripts and bundle | `0546109309ac57b8fd76c3b049104a0031edfc51c2948d7a23dceda9df62b7cd` |

---

## Historical record · first candidate b7d0f596

The remaining sections describe the earlier candidate and release state. The December 27 follow-up above supersedes its qualification results and release selection. The original Projects gates remain in force.

**Blocked at publication and compatibility.** The local repair is on Platform branch `fix/projects-native-realm`. The [December 27 Projects inputs](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md) still fail before sealing. No approved repaired Platform release matches the Projects Builds pin. Keep [Story 1.18](story-migrate-projects-plan.md#local-release-requalification-2026-12-27) blocked.

## Exact candidate

The initial fetched baseline was `0765fc3d40b62c146fce2268a9d6a51e8a44877b`. The original producer blob was identical on v2.33.0 and both fetched bases. After upstream changes, I reapplied only the product repair and regression tests to freshly fetched main. The qualification below uses one local commit.

| Source | Commit | Tree |
| --- | --- | --- |
| Platform origin/main at qualification | `50e49b3f38c02a6203c202a3c073f7429de52e55` | `fe512dd7f47fcf6db383115e923458eebf79bef5` |
| Platform candidate | `b7d0f596faf09a1b4e60c16062af4c6d838aff97` | `ece74d851fb6ea013d6869a5072f7cf305a0a319` |
| Projects local reproduction | `129b32013e157a94302977096f1e5b826020e31b` | `b2f4688cd0f60865f71abd167213cf7fcace6935` |
| Platform v2.33.0 | `504e7ebf429db1c8c3ef6599db01f528dcb1c13d` | `aaf0dd00ff3c8ae0bc038d450e86cd2266f147d5` |
| Builds v6.25.0 | `4abb324547789db4f304f0a56fda67b3f90f1866` | `3fe011e18e805a20bd5fc529ced0adea60deb4a2` |
| Builds v6.25.1 | `29b3dcba9735912b0e321dc5b2287313eb6d490e` | `81b1f5bd68ac46562952b1377d7bfa8e690de68e` |

The range `50e49b3f..b7d0f596` changes two files, both mode `100644`. Production +54/−24, tests +202/−0. Full message SHA-256 `57ef537bfbe1c3f29d619ec218f9ccf7463446894ff62ed3b3e8bcaf6468086d` covers every byte after the commit header separator. Released Builds guard tools and project commitlint each accepted that message. No other tracked entry changed. SHA-256 of all 33,345 other sorted Git tree entries in `git ls-tree -rz` order with NUL separators is `5dd69ed5a28341f7f13df563efa5a7ec544d21fade18a8ba37b892256856e07b` on both trees. The narrower ownership comparison covers .github, .claude, .codex, AGENTS.md, CLAUDE.md, .gitmodules and all gitlinks including modes. Both SHA-256 values are `eeb6bd0479eb0ad64c49e1546e8325af1c1e4074808873f962baa4f433619444`.

## Verification & AC Proof

Paths below are relative to Platform at the candidate. Production is in `src/Hexalith.Platform.Composition/` and tests in `tests/Hexalith.Platform.Composition.Tests/`.

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R10 · Regression | PlatformNativeBuildProducer.cs:19–21,89–109 | Released `prepare-native-build` twice, then PlatformProjectsCompanionTests.cs:54–140 | Both CLI calls returned HXW013 before sealing. The original resolver failed at Conversations workload authority. The repaired exact MTP selection resolves before building, with no runner key or owner allocation. |
| R10 · Realm parity | PlatformLocalProfile.cs:113–123, PlatformAppModel.cs:142–180, PlatformLocalRealm.cs:904–969 | ProjectsDefersOnlyRealmInputsAndBuildsTheThreeReleaseComponentsAsync, PlatformRealmTransportTests and PlatformLocalRealmTests | All six declared Conversations keys absent during preparation. Development launch verifies the owner first. ConfigureValidator supplies workload authority and issuer. ConfigureDevelopment supplies EventStore authority, token endpoint, client ID and secret. Authenticated Projects launch remains NOT VERIFIED. |
| R10 · Required input | PlatformNativeBuildProducer.cs:105–108 | Remove only the Conversations workload audience in a private copy and restore its bytes | Resolution refused the missing scoped key before building. The intact default is `conversation`. |
| R10 · Other selections | PlatformPreparedNativeBuild.cs:12–24, PlatformNativeBuildProducer.cs:91–96 | RefusesOtherSelectionsBeforeResolvingTheClosure | Varied module, active module, test mode, mapping mode, profile, executor, entry, empty, duplicate and inconsistent selection. All refused. |
| R10 · Audited closure | PlatformNativeBuildProducer.cs:36–53,112–165 | Real `dotnet <composition.dll> --prepare-native-companion <plan.json>` subprocess | Exactly catalog-reader, owner.projects and owner.eventstore under `composition.durable-story-7-1-package`. Checked entry, assets, restored project, audit true/all/low and extension package versions. Active Projects executable, no Projects image or McpCli workload. |
| R10 · Prepared owner | PlatformAppModel.cs:142–155, PlatformPreparedNativeBuild.cs:36–72 | PlatformProjectsPreparedEntryTests.cs:14–48 | Missing and mismatched evidence refused. Both builders retained zero resources. |
| R10 · Source and Parties | PlatformNativeBuildProducer.cs:98–105 | PlatformProjectsNativeRealmTests, PartiesKeepsItsPrivateSigningKeyAndOwnerProofAsync, PlatformPartiesRunProofTests | Existing Development source selector preserved. Valid Parties signing and proof retained. Changing the realm invalidated the proof. |
| Invariants & Boundaries | PlatformNativeBuildProducer.cs:80–84,120–146 | Verified original mapping by content hash, checked restored libraries, compared full trees and policy | Consumer mapping unchanged, gateway references only its own Platform projects. Owner extensions remain packages. No new defaults, credentials, tag, descriptor, policy, dependency or lock changes. |
| R6 · Compatible release | hexalith-platform.json:3, eng/builds-tuple.json:3 | Read authenticated release and tag metadata, matched gitlinks, signed tool and owner locks, intake and declarations | BLOCKED. The repaired candidate uses Builds 6.25.1. Projects requires 6.25.0. |
| R16 · Platform qualification | Candidate and checks below | Release, package and compatibility checks, tuple selectors, catalog, lint, complete range and preserved paths | Local results only. Reference inventory failures and incomplete live coverage prevent clearance. |
| R16 · Published repair | Qualified Platform source release | Read releases, latest main push attempts and release workflow outcomes | NOT VERIFIED. No stable repaired release or matching published receipt. |
| R16 · Handoff | Story 1.18 plan | Compared the approved Projects pins with the readback | BLOCKED. No approval for a compatible replacement. No publication or pin action taken. |

## Reproduction and diagnosis

Run in standalone Linux x64 clones beneath `run-with-temp` with private CLI home, NuGet packages, HTTP and plugin caches and npm cache. Recurse disabled, direct dependencies only. Git 2.53.0, .NET SDK 11.0.101 via committed 11.0.100 latestPatch, runtime 11.0.1, Python 3.14.4, Node 24.22.1, npm 11.19.1, actionlint 1.7.12. Set `CI=true` and `DOTNET_PROCESSOR_COUNT=6`.

1. In Projects at `129b3201` use direct Builds, Platform, EventStore, EventStore.PackageMode, Tenants and Folders from its gitlinks. Run `dotnet tool restore`. Apply the [December 27 Release arguments](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#reproduction-and-limits) to `dotnet restore --force-evaluate` and `dotnet build --no-restore` for `tests/Hexalith.Projects.Platform.IntegrationTests/Hexalith.Projects.Platform.IntegrationTests.csproj` only. Use its absolute csproj, bin/Release/net11.0 DLL and obj/project.assets.json as project, entry and assets of a one-element JSON array with role `test.durable-story-7-1-package`.
2. Run `dotnet tool run hexalith-module -- prepare-native-build --manifest module/hexalith.module-manifest.v2.json --build-inputs <json> --workspace <fresh> --output json`. Exit 2 twice, identical HXW013 diagnostic. No sealed build, receipt, run ID, native TRX or allocated owner.
3. In a disposable Platform test fixture the first binding test used the extracted pre-fix resolver. It failed on `conversations/domain/Authentication:WorkloadJwtBearer:Authority`. Setting only the realm exposed a second failure. Replaying the gateway build showed HXW006 when the consumer mapping attempted to convert Platform.Protection and Platform.Identity into duplicate Platform.TestExtension package references.
4. The gateway now gets a dedicated package-mode mapping for the already selected Platform root and same pinned catalog. Its internal Platform project edges survive and Projects is a package extension there. The active Projects executable still uses the original consumer mapping. This change does not resolve or waive the separate Projects shared-stage HXW006.
5. The green test uses the committed Projects manifest at Platform's direct `d9b96d06` gitlink and the EventStore revision recorded by that owner. It builds from the candidate and its own signed Builds dependency in an untagged companion fixture. This test cannot establish compatibility for `129b3201` or issue a signed Projects receipt. No consumer admission gate was bypassed.

## Release decision

At 21:52 UTC on December 27 the authenticated readback showed Projects main `d9b96d0653338b6397c80a24be7492ef876bad7b`, Builds main `1d72b6423af72badf922eec5fa673f1051e550dd` and CiCd main `46bd00d6f63725e1a44f13649f7eb2baa4cff30e`. No Platform setup, delivered ref or managed CI configuration appeared. The shared CiCd checkout moved to unrelated work. This record is isolated on local `docs/story-1-323-platform-native` from `87ada70164e23a48dc2ccf8b8480b0c1667ab324`, which contains the ticket and blocked Projects plan.

Platform main moved to `699e58078831535134ff8c99ce4693928df799fd`, tree `c62fe40797c2c772b370fbaae2b26ff67f5061e6`. The difference from the tested parent was two documentation files. No approval or push readiness carries over. Its [tuple push](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323160) attempt 1 had no conclusion, [catalog push](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172323274) attempt 1 succeeded and [latest observed source release](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52176313671) attempt 1 failed. An [earlier successful release workflow](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52172845130) on that unrepaired SHA cannot supply evidence for this candidate. No matching repaired main push, release ID, receipt or artifact digest exists for the local commit.

Interactive AD-7 readback used only the verified `jpiquot` profile with command-local `GH_CONFIG_DIR` and both token overrides unset. Checked `gh api user`, latest releases, tag metadata, `git ls-remote` main and tag targets, CiCd setup and delivered refs, Platform .github, main push runs and release runs. These lightweight tag targets match the selected commit IDs above.

| Selection | Readback and decision |
| --- | --- |
| [Platform 2.33.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.33.0) · 499574268 | Latest published stable, mutable. Contains the original fault. Tool range `[6.25.0, 7.0.0-0)`. |
| [Builds 6.25.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.0) · 499431199 | Stable immutable. Exact gitlink in Projects and Platform 2.33.0. Projects module tool 6.25.0 with rollForward false and exact fixture PackageDownload from Directory.Packages.props. |
| [Builds 6.25.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.1) · 499522029 | Stable immutable. Exact gitlink, tuple, signed tool and released policy for the local candidate. Its `[6.25.1, 7.0.0-0)` range excludes the Projects CLI. |
| [Builds 6.25.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.2) · 499992987 | Newer stable immutable at `96db0e89c6733fbc920c36e3dd36e2fdbd9d2939`. Neither input selects it. |

No authorization to align pins, publish, request a PR, merge, dispatch, alter access, register or adopt. No source substitution, local release tag or substitute CLI. No edits to Projects, Builds, delivery, Nightly or shared Platform files. The [November preparation decision](story-migrate-platform-plan.md#intent) requires successful exact product and policy qualification. Branch isolation does not grant publication. The Projects approvals and earlier Parties decisions do not transfer.

## Package and qualification procedure

- For each Platform input regenerate `eng/builds_tool_lock.py --archive <nupkg> --output <private-lock>` and compare with the committed lock. Run `python3 -B eng/owner_packages_lock.py --check`. NuGet signature and advertised hashes verified for each CLI and both sets of 24 packages. For the candidate use `python3 -B eng/prepare_builds_artifacts.py --require-recorded --archive <6.25.1 archive> --output <tool>`. Check archive source and signed tool path. Compare each declaration digest against `git show <owner-commit>:<source>` and provenance. Six matching intake rows provide 16 image records per input. EventStore 8.0.0 uses the built gateway and McpCli has no workload. Neither has a matching image row. No live image validation claimed.
- Run `dotnet restore Hexalith.Platform.slnx --force-evaluate` then `dotnet build Hexalith.Platform.slnx --no-restore -c Release`. Apply `-p:Configuration=Release -p:UseHexalithProjectReferences=false -p:HexalithBuildsRoot=<direct Builds> -p:HexalithBuildsPublishedToolRoot=<tool>/published/tools/net11.0/any -p:NuGetAudit=true -p:NuGetAuditMode=all -p:NuGetAuditLevel=low -p:EnableNETAnalyzers=true -p:RunAnalyzers=true -p:RunAnalyzersDuringBuild=true -p:UseSharedCompilation=false -nr:false -m:3 -warnaserror` to both. Build ended with zero errors and 12 existing CS0618 warnings. No audit or warning settings changed.
- For current, base and extensions run `python3 -B eng/run_tuple_ci.py --audit-only --suite <suite> --artifacts <tool> --evidence <fresh>`. Check all 34 restored graphs for audit settings and project edges inside the evaluated solution. Use `verify_collecting_cohort` and `verify_test_sdk` against the actual composition assets and deps. Run `eng/verify-platform-pins.py` and `eng/test_tuple_collection_graph.py` with the authenticated catalog, its digest and tuple binding. Run `eng/test_source_sdk_propagation.py` with the published tool root. Pass fresh evidence paths to both controls. Initial invocations without required CLI arguments exited 2 before testing.
- Execute `dotnet tests/Hexalith.Platform.<suite>.Tests/bin/Release/net11.0/Hexalith.Platform.<suite>.Tests.dll -result-xml <private XML>`. For focused Composition use `-class` for PlatformProjectsCompanionTests, PlatformProjectsNativeRealmTests, PlatformProjectsPreparedEntryTests, PlatformPartiesRunProofTests and PlatformOrdinaryDeclarationCompatibilityTests. Also run the two realm classes and eight tuple workflow PlatformAppModel methods. For each of 39 committed selector groups use the declared project, filter and each selector separately, require the process exit, collector framework and exact passing count, zero failed, errors, skipped and not-run. Counts overlap across runs. Local selector execution does not supply hosted preflight.
- For other full suites use `-parallelMode none -noColor`. Works requires its direct pinned source and the pinned EventStore path. Set `Platform__Works__SourceRoot` and `Platform__Works__EventStoreSourceRoot` to their Platform direct checkouts, `Configuration=Release`, `ArtifactsPath` in scratch and `HexalithEventStoreVersion=8.0.0` read from Platform. Verify `ValidateHexalithDependencyMode`, source references false, local candidate override absent and the exact Builds catalog. Earlier probes omitted these paths or the catalog context and failed.
- Separately build CatalogBuilder Release with warnings as errors, package mode and direct Builds. Run `tests/catalog-builder/verify_sdk_gates.py`, `verify_catalog_builder.py` and `verify_owner_package_lock_reader.py` with their private evidence outputs, passing the Builds root to the last two. Run `eng/module_intake.py --check --against origin/main`, `eng/builds_publication.py --revision <candidate>` (local validation only), `eng/builds_tuple.py` and package controls. Python controls below are `python3 -B eng/test_<name>.py` except contracts discovery in tests/contracts. Source release uses `npm run test:source-release`. Extension tests use `node --test eng/test-extension-release/gate.test.mjs` and `python3 -B eng/test-extension-release/run-controls.py`.
- Run locked `npm ci --ignore-scripts`, `npm audit signatures`, `npm audit --json` and `actionlint`. From the immutable Builds checkout use `expected_state.tree_snapshot`, `audit_lint.lint`, `guard_tools.Tools` in a private directory with locked install and signature checks, `guard_actions.lint` and `Tools.lint_message`. Also run project commitlint on the range and on the raw full message. Preserve empty outputs by exit and digest.

## Failures and remaining gates

The unchanged `eng/test_reference_module_declarations.py:201,324` failed 2/5 on candidate and on an independent checkout of its parent. The pinned Memories declaration disagrees with the separate checker’s expected secrets and egress inventory. Normalizing only the checkout name, generated directory and elapsed time gives the same SHA-256 `97f372ead6534bd1ba2ec3a01a27357fd572f90bf931d2503fa8348e95771f1b`. The signed package checks and snapshot provenance do not waive this failure. Leave the unrelated checker and pins untouched.

The first Custody run returned Unavailable instead of Unknown in `DeletionCapabilitySigningActorTests.cs:687` for stage-save. Three repeats of the seven-case method and a complete unchanged 976-case rerun passed. Cause unresolved. Preserve the first failure. Hosted AttemptStore verification skipped for missing live configuration. No live acceptance credit.

The first current run passed 487/488. Group 29 failed at `PlatformCompleteEnvironmentTests.cs:750` while resolving the Tenants executable in `CompletePackageQualificationRefusesTamperedClosureAndMissingOrMismatchedLockEntries`. The wrapper's default temporary parent contained a .git marker. `ManifestPathValidator.cs:23–41` selects such an ancestor before falling back to the fixture directory. I left the marker and all source files intact. Repeating the entire group under `TMPDIR=/var/tmp run-with-temp` outside that marker passed 13/13 on the same DLL. I matched every original group 29 test name against the rerun and checked zero skips, exits, framework and counts. Across attempts, 35 current groups cover all 488 expected cases. Both base groups passed 29/29 and both extension groups passed 27/27. The separate Memories control still failed outside the marker. Rerun the full matrix in clean scratch on the actual publication candidate.

Secrets.Runtime passed 967/967. Protection passed 686/694. One Dapr/Redis case, six OpenBao cases and one native bootstrap case required separate live harnesses and skipped. With the hosted AttemptStore case this leaves nine live cases NOT VERIFIED. The tuple counts include ordinary AttemptStore cases and exclude hosted verification. No skips were added.

## Review

Medium independent review by a fresh agent using the session model, followed by a second inspection. The first review identified the missing direct EventStore owner plan in the regression fixture. The second identified the materializer exception path. The fixture checks out the recorded EventStore commit and the producer now handles mapping refusal through the same bounded diagnostic. Additional assertions verify the original mapping hash, both Platform dependencies and package-only extensions. No rejected findings. Review of the successful companion output is enforced by exact JSON field, path and stderr assertions. A pattern scan of local diagnostic logs and XML found no generated secret values. No raw diagnostics, secrets, generated plans or packages are part of this receipt. Live authenticated launch and released-source repair verification remain outstanding.

## Projects handoff · blocked

1. Recheck adoption, current base, actual candidate, complete messages, approval and preserved bytes immediately before any separately authorized preparation push. Repeat affected checks on drift under the [exact-input procedure](../../../../../docs/pre-adoption-publication.md). If adoption changes the route, stop and replan with the normal Builds checker. Resolve product failures. Obtain separate central authorization for any owned pin change and repeat qualification on the actual aligned inputs.
2. Require the latest attempts of the latest matching **main push** Platform tuple CI preflight and Catalog builder consumer binding on the repaired SHA to pass. Match both IDs and attempts to Qualified Platform source release and its `published` receipt. Record artifact digests, URLs, release ID, tag, peeled SHA and tree. Require a stable non-draft newer than v2.33.0 with that exact repaired main SHA. Reject PR-only, untagged, stale, skipped, cancelled, failed and no-release outcomes. Recheck mutable tags at consumption. Repeat the regression against released source and independently verify the shared immutable Builds revision, CLI, locks, declarations and images. Obtain explicit maintainer and Projects-owner approval for the replacement before changing Projects.
3. Preserve `129b3201` with JWT and fixture grant repairs, Tenants `bb8d3fec` and both EventStore `2ecaf16c` pins. Refresh upstreams and reconcile only approved changes. [Story 1.18 retains the full contract](story-migrate-projects-plan.md#tasks--acceptance). Repeat the approved Release, package, dependency, policy and full-range checks. Use the released tool on the real manifest and require a sealed build and signed receipt. Run `test --profile durable-story-7-1-package --mode package` through the authenticated running descriptor on that same build. Keep HXW013 missing receipt and HXC002 source/package refusal controls.
4. Require two distinct passing TRX rows with zero skips, bound to the same run and owner receipt. Verify `ProjectsDomainAndEventStoreBindingsAreReadyWithOwnedPersistenceAsync` including isolated Redis and `EventStoreGatewayRefusesAnonymousCommandStatusAsync` returning 401. Verify exact-run cleanup and empty inventory. Neither has run here. Bare DLLs, historical results and fixture-only cleanup provide no credit.
5. Repeat eight ordinary suites, isolated restart, package gates, six consumers, retained generator output and both product hooks. Resolve the separate Projects HXW006, both npm audits, bootstrap status and activation timeout. Require all six browser phases, four scenarios, both authorities, readiness, production guard, Playwright, independent durable state, denial, telemetry and teardown. Retain the Projects-only preparation procedure, live AD-21 Zot and NuGet scope confirmation, 106 CodeQL analysis review, authenticated App cutover before legacy cleanup, post-adoption checker, green CI, genuine Nightly release or authenticated nothing-to-release, CodeQL, independent scan and delivery evidence. No automatic unblock.

## Input identities

Gitlink modes are 160000. The Platform list below also identifies uninitialized direct dependencies. Only the inputs needed for each job were checked out.

| Platform direct reference | Gitlink |
| --- | --- |
| Hexalith.AI.Tools | `709344a401a184f6c8b7c22073cf72ec957b4886` |
| Hexalith.Agents | `5c38aab5f4eca0ce15aba142c602b2db4b187f85` |
| Hexalith.Builds | `29b3dcba9735912b0e321dc5b2287313eb6d490e` |
| Hexalith.ChatBot | `285e29f3fa58a9440297ce1b56c7f089c9f8e456` |
| Hexalith.CiCd | `fb7e972d6b4411443541bae88ed71807e647b135` |
| Hexalith.Commons | `80bf9cabb3cdbfef407980dd8daa0a1184e0e135` |
| Hexalith.Conversations | `e7e9d7097638986b4f23c95c11877596dd12c8f1` |
| Hexalith.EventStore | `b9ab1f7f9c5b21c565eba68f4f5e9f8033eec2f1` |
| Hexalith.Folders | `8c8eca6f24145be7016a67c21532f54d9a23f9c5` |
| Hexalith.FrontComposer | `97f09a0f2969d4a59719fcf261ea8ee3bf4c1243` |
| Hexalith.McpCli | `ec3c91586d5095e35a9cc12a84879f036ebc9d84` |
| Hexalith.Memories | `a276183a4dcd3d92202ba6265d991620ff904448` |
| Hexalith.Parties | `a8688a6b348611a1518b6942023c2a596b9bff67` |
| Hexalith.PolymorphicSerializations | `16f3f35283bddfb225d780d2a375dfdfc30e562d` |
| Hexalith.Projects | `d9b96d0653338b6397c80a24be7492ef876bad7b` |
| Hexalith.Tenants | `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6` |
| Hexalith.Timesheets | `c8418f985bb900178e33f943a103a32874d86c3e` |
| Hexalith.Works | `cb256c99c4d2cadc7c3fe92eca02196061f8ebb5` |

### Selected blobs

Hashes cover committed bytes before checkout line endings. Builds rows are in the direct producer of the named Platform input. The original producer blob also applies to the parent.

| Checkout | Path | Blob | SHA-256 |
| --- | --- | --- | --- |
| platform Builds | `Props/Directory.Packages.props` | `48e9074a76c5c0851e37ca2e6c47f4442e18f74d` | `43d6d079ef654ad9662e1533f68fa4bc282a759b06b79e9280cfb78d9deb5a81` |
| platform Builds | `Github/guard/package-lock.json` | `26dd11b8b9627210faba13b9d14fb1a35ca0674a` | `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46` |
| platform Builds | `Github/lib/guard_tools.py` | `0c859a97a75809e74db79754dc3e6fee0c093431` | `a6c546e85fe795e6e2f752be74a19c13970e9075ea2b187089e68a02ee1b4631` |
| platform Builds | `Github/lib/guard_actions.py` | `fb03bd06cd6a9eee2b752bf93ad9b4c4ac8b0543` | `d17711dac3f7a2043098270d677b8560c13636c20ae7112fc396d72662587eea` |
| platform Builds | `Github/lib/audit_lint.py` | `4c4476019c7ab2f8a63f993b26002222db698bf7` | `e19abe384db51e6d49b9eace83f771fa5760162d95382d0e1a1baaa0d8220970` |
| platform | `hexalith-platform.json` | `026e60e846abe8802a165d1e5c80bf2e89b9a374` | `ce134fcb78b0ad774f1b81fa5510df3e5cf1705bd6ecebb37cbccec31aacffd2` |
| platform | `eng/builds-tuple.json` | `156c6188eb2ed314281b4b9eb7b948d84f89b8d8` | `d3159e3685be03a2eeb12c39229b2aea1a4192e866b835b68759798a899cd93b` |
| platform | `eng/builds-tool.lock.json` | `56d9f231a31bbedaa5923fc9df907cca674fb346` | `fc3d7ddf9dc0ec8c9ebab4a07964b113c11a4ee5237c01a0b84853849fa0541c` |
| platform | `eng/current-tuple-source.json` | `eaae420bfcbcb1e59266633b7c349cca63906deb` | `73146be1ec4e3afb6b3360173f052dbe9783e56bd6b1e197734b0dfbc55168d5` |
| platform | `eng/module-intake.json` | `3f6feca1f5547eafecba8a14640a8582b25bdce1` | `d464dd67bad958dfe1eca8b51d06caa49d80c3bb69cf7411682004302ca130db` |
| platform | `eng/owner-packages.lock.json` | `9d65a0f66b93c8b88c7eed3f805be43626ea5aec` | `48d748bd66fb468c70be8ddd27f08016e62e1343d4c8f3b06cfd8a65a76939a1` |
| platform | `src/Hexalith.Platform.Composition/Declarations/provenance.json` | `549271ecc4660471948c8b8ce37918f520d5cba8` | `01beb10fe4a6c90d53e94a025f211a9117b39fa87c90630513106631efb1c8eb` |
| platform | `src/Hexalith.Platform.Composition/PlatformNativeBuildProducer.cs` | `931511dccb5f67afb23b96ca447a019e1d32664a` | `474c1129cb6bd08fe34e79d3b58d53395d212e4bb110d11e3d50b91689670ecb` |
| released Builds | `Props/Directory.Packages.props` | `64ad561b1135a0e0cf8953542d289965c04ded6d` | `3661a8637f51a7db0804f10014440acaf50f08fb2dc269070f6cec1e0a7aa10a` |
| released | `hexalith-platform.json` | `ecf8b4d9d66c4e4561f7feeb36840495d51ddbea` | `7aec887a4e811ecf4561f88375b739ec166f91f2bb2ceecf7ea66684e368d2cb` |
| released | `eng/builds-tuple.json` | `1fe2ab1dbf9443cf5a9f6f8d47fc367cebac22d5` | `221c54b2308782094a3ed503754fd327b9ddced686a8a1f54bab4440e748185e` |
| released | `eng/builds-tool.lock.json` | `54e1c04083220f2ce0e73873c6c99872b5d0e474` | `b67d262109c6c7418c2158f18c7c41dc723940d8a3b30407988365aa896bd0f5` |
| released | `eng/current-tuple-source.json` | `10111d8caca03f93926169034821e9c158487bff` | `8de6274c3a76d590d98326eab152fa416fbb5dda41aa401f9184bdc9df439340` |
| released | `eng/module-intake.json` | `11a7cfc9b3820b3d9fd0fba5c19d026083e1e48b` | `19ca0702b03ee5dcc1ebb0d2cffbaed69b7588f54940773bce0d9e793d817f0c` |
| released | `eng/owner-packages.lock.json` | `f20860b4426051da69dc5cc9ed2aafd515a1944d` | `11d50edf0829c9edfa2c0c7e6774a694fa014128d5d53490a7eedb7f9c4819f0` |
| released | `src/Hexalith.Platform.Composition/Declarations/provenance.json` | `b775d8d02ec10da51d7987dee73b0650b993cc69` | `b36906cdac15eff94f218a367dbeffa1fe834b311cd5aa71620c8f940f2c22d2` |
| released | `src/Hexalith.Platform.Composition/PlatformNativeBuildProducer.cs` | `98d56565150db2a86b7f0ed3a3da958623d5711b` | `aca3a84cdd63fc67a84615952fd54e13f1499dbc7480ed507d0cd3cf6a578ee0` |
| platform | `package-lock.json` | `ca078fc782ffe33a13089189b3176ee9ea7069aa` | `1c1f149d7f9d5e0ba79a497863f50b932bc2e96d67eb77bfdedbcc2608ed13cb` |
| platform | `eng/test_reference_module_declarations.py` | `53ca892907776e7a2f17f457b790b8cdf5f5c4ab` | `fa4c9bfde20913107dde6159f48c4dfe04703b3e5f67d4f190e714cef91a6157` |
| platform | `scripts/test-reference-module-declarations.py` | `7d7fb9c3ccceec68e09eaa9461dde4446d5743c3` | `32e5e138bafde521ac09beb783f12d4d9eee327d4d5d7175735a7e4057bc175a` |
| platform | `src/Hexalith.Platform.Composition/PlatformPreparedNativeBuild.cs` | `b60ef3620bbd8f729b1b335f2100d4b15e6f05aa` | `8e426ade0b7570791166d8ae0aa6c4c532b9b899efe69855fcbd0ef12969c3c5` |
| platform | `src/Hexalith.Platform.Composition/PlatformAppModel.cs` | `b97f8c89e6a180cc22ab4cf1f4e56d4496395006` | `14d50024b80b9e189398d53f2c7a118d85ba7465fdf931b36ab733bc2478fdc8` |
| platform | `src/Hexalith.Platform.Composition/PlatformLocalProfile.cs` | `76ccb5c345656f11a93c8697b4ff35aa75b92baa` | `2957aa5b54dd2568134a2af54c16402a47ae16133fa64904af960f5f68dd0257` |
| platform | `src/Hexalith.Platform.Composition/PlatformLocalRealm.cs` | `defc8958a49d2cbe2fdb7b72052da3b751fc1821` | `016c75a81acfdc2a64bbb6e5177a3707cb62d3520d3e5fa03a24b7cb6c47d877` |
| platform | `tests/Hexalith.Platform.Composition.Tests/PlatformProjectsCompanionTests.cs` | `5a6f8c35adaa2ed92700525da8ffd513198c523c` | `959a3e239ea59a6f2211a242352da22c4e52900ee92ae99020a7e1d7b09c78b7` |
| platform | `eng/tuple-ci-current-suites.json` | `c0d383ed4e845f9ad00d449f07420471cf7cbc38` | `42d146979e22e13711b669599eaae8f1c7f73ee40ac21acc6004d1c8a1c69671` |
| platform | `eng/tuple-ci-base-suites.json` | `349a4b7b23849351700e49c11dcd2d62d13934c1` | `1e5fceed17ef9d6efeb0a21470d6962d44184f4f32c245d0c9c118722f078a0a` |
| platform | `eng/tuple-ci-extension-suites.json` | `4124bbb6eb61f807d430081b2e9bb46b55af7284` | `03aeba078d451a0b388c40d0cead9986aa268d2ae8290e76103521e14adfb77d` |
| projects | `.config/dotnet-tools.json` | `4e5c697becd44ecab264c9d3ffcef81eed8dc9ab` | `8707ea0209f1e52f7b70d56c138a78000e8c3596a03ec7e82f700e05fc815f6a` |
| projects | `Directory.Packages.props` | `838922e0e0b8510aab9736f0b01c2a6de0c80c20` | `2f81bd6e2f66e9f842eec2a26482c1e3faa47fdade257f4fa3b34c58de8161d9` |
| projects | `tests/Hexalith.Projects.PackageFixtures.AppHost/Hexalith.Projects.PackageFixtures.AppHost.csproj` | `2d82e1946030ece42a298fcae5d3559b9d314d0e` | `8c9c8639c256a5ce3843a88e9e60c8eb24bc760d61ed27ee022f17d5e0a874f0` |
| projects | `module/hexalith.module-manifest.v2.json` | `7f3487145afdcb5943040528254f2bf783c89838` | `b165f1e9fbf9f389861a5c08ecc122dd870dda65fb7c9f126b81adc065ba17f6` |
| projects | `tests/Hexalith.Projects.Platform.IntegrationTests/Hexalith.Projects.Platform.IntegrationTests.csproj` | `18e13505c72a0d048ee0271329e22bca93b89405` | `aed6bef80a9cacedcdd082259849045ee3b619a73e589ddc002eccb798ee8bb9` |

### Candidate provenance

All eight declarations were compared to the originating Git blobs on both inputs. [The baseline owner table](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md) still matches 2.33.0. Versions and intake changes below are outside existing Projects approval.

| Owner | v2.33.0 → candidate | Candidate declaration commit | Declaration SHA-256 | Image records |
| --- | --- | --- | --- | --- |
| eventstore | 8.0.0 → 8.0.0 | `2ecaf16cdea445be8310d0a1666528f8ddfd50a5` | `cc81780f0d8343e67387ee916c824df08f9a7eb0c805cedb8accd9de6c26bb53` | 0 |
| tenants | 8.2.6 → 8.2.6 | `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6` | `16eb566f21800e1be434afaac6dd48fd70ce6052b43f8a0b276bb6ea69d66746` | 2 |
| memories | 4.3.0 → 4.4.0 | `81860016d75228720fe197b6ba430e92a98f2a6c` | `68e0bcec9ee9d57cb60745ed613297f7a2f78ff8697997c353cbfbde15860b65` | 5 |
| parties | 4.1.0 → 4.2.0 | `b4aa462828315a977c35206c11f5bfb3082d79bd` | `a02a5e6c2213841ef1f0a573f3b69c5077c39bc9fcdb754b262c74f4bfb9d625` | 3 |
| folders | 2.7.4 → 2.7.5 | `cda8b6ce1286ab134f50ded9f770979f3e781dd3` | `bd3c5a501e95813c8fef795c6fd1e6d3bc12f9326b50012a0b2e22ce2008efbe` | 3 |
| projects | 2.2.0 → 2.2.0 | `78718eb986195774975e1c1badb3377d21abd40b` | `0c1b2769941786d230430f08b852a0afc053dc5eda0d0894946e004afa6ea092` | 1 |
| mcpcli | 6.0.4 → 6.0.5 | `417a214c77e9cdee44260d1cbd2ca2bca0c61123` | `79556a3d886e450cf8e7c8fedbf09e51300e8f9aa56e1cb7baedbd82a0037219` | 0 |
| conversations | 2.6.1 → 2.6.1 | `8978540cfc6d8c561e17ec516a88b0f296bedbfd` | `e9c7fe584232f623b08729492f8f0ca9ea6722283e097abdcb81b3bec39d3496` | 2 |

## Reproduction files and result digests

The local archive contains the standalone setup, commands, assertion scripts and Git bundle. Use its README for a historical replay. The scripts are diagnostic aids and grant no publication authority. The bundle requires the exact parent. The replay check restored the parent, candidate, tree and Projects input. Reproduction checks compare outcomes and identities. Private paths, elapsed times and process metadata affect raw log digests.

| File or result | Observation | SHA-256 |
| --- | --- | --- |
| `Platform-1.323-b7d0f596.bundle` | Verified single commit | `15cc9ed5a66ec780b7f73c2aab623aade4d963780199b0936af46716985435dc` |
| `Platform-1.323-replay.zip` | Local diagnostic scripts and bundle | `3e49d7cd7f8daf47b0924c512acbf38a2a7fe64505726a4dd77cd77858e80368` |
| `replay2.log` | Clean recovery | `75d730a3d0def28a0947e3c4e99083182fb39c72e69070d0c19569bdd4c53e29` |
| `readback-final.log` | Authenticated release, main and adoption readback | `4ce988421078a88c50720ff065b19efea1f87905d47924b4ce7d40a12788860b` |
| `inventory.log` | Candidate, consumer and direct inputs checked | `62dd2c6d12e0b99f24b14072a2c66015a7e6bb0c5e8c5996a3b2deb1ff06c83d` |
| `provenance.log` | 16 declaration comparisons | `bfe1dd10a2dbb196b36beecf57090c024b6cfce0944ad0d92a365134e75879f9` |
| `review.txt` | inspected 216 files | `656e9bbd2b80994e84766134e8329037bc0bae03cf7609c419a1dbf9bafde686` |
| `check_groups.log` | 39 groups checked, including matched repeat | `745217761bff41be5f83d58aa7d968e8ed3c9a118c04d72ae3cea36ca18e9151` |
| `current29.xml` | 12 of 13 on first attempt | `fc91fcb17981270aad624c903f62dd6417a81c328789d517745be254c9cdec99` |
| `repeat29.xml` | 13 of 13 outside Git | `596f4c85d7a3f0fe5da4ba7bfacc629d1617b4810ddd670aca923c2ff32b0e4d` |
| `tool.log` | Projects tools restored | `6c04d253df93708a9c782dd4fced737ebddc6a40b6ae69a3bb153ad18d2bc990` |
| `mtp-restore.log` | Projects MTP restore passed | `80ddd9c18fc6c3485051ee66741e9a42c27b6d574cc3020181ac5f5493bb8b23` |
| `mtp-build.log` | Projects MTP Release build passed | `4b5bccbb7ab2cc17611e0de4e728d6e4ee5f6150211191dbf95e7f5aff910465` |
| `inputs.json` | Single real MTP entry | `251d1eaef6e73410244c2767759142a7612f099fc1cd415043a7ced0dd681c22` |
| `red.log` | HXW013 twice with identical digests | `2b26ffe48989a05837e77c98edde739b4f61d3e90fc9a78ce85bcc7f92230cc5` |
| `before-test.log` | Original binding failed at authority | `62e119a4d5abc12f707b12a9ad9a26e1601acd9aae46207a1ffca8d87a9662e1` |
| `gateway.log` | Gateway mapping refused HXW006 before correction | `16dd24429472030ec4f4b2e99cf30220cd37604ec42a33d1b5559d6601bdf9f9` |
| `release-cli.log` | 6.25.0 tool lock reproduced | `b7cd31d5118e8162527b368cb8b3ee9d526e61ed0989448e1924d5369af0a72f` |
| `release-owners.log` | 24 baseline packages verified | `41d5e1eaf4d7ca20bf35ee21b08ccdd8977d2924d42ec53bc203730b4f0ba466` |
| `final-restore.log` | Candidate solution restore passed | `9cad8bb89ab8dcc81b6794b28628dc44b098528fa079d826ed35a9dffe72f33b` |
| `final-build.log` | Release built with 12 warnings | `70fceb75e55f1e68bebd5000c8fab95e63c88f4b0d8b202d9223a79786c04000` |
| `tool/artifact-identity.json` | Recorded producer and package identity | `ae72d982ad07a34c5979b35fdb3e814a07826f9ad9a331f8ab080e14714eb574` |
| `tool/signature.stdout` | NuGet signature verified | `563a3d54d6c9dc4ab7525e0b6e12c5a5a4b45d8a4e003e3b6bc6a3992bc5a83f` |
| `assets.log` | 34 audited graphs and SDK matched | `621ec4fd0fc3a9d9915dfc5e7497deaa1ba28b9c26ea1ebc4f421ff88b7106ff` |
| `sdk.json` | 355 SDK gate evaluations passed | `c5b8566302794fc2e5709c50b537eda55938290789dfa365daa1c621fef81447` |
| `CLI 6.25.0` | Signed NuGet archive | `6b29d43af4e28d884ab7819643e6111143b1418556eeff113310e6fb34c562d5` |
| `CLI 6.25.1` | Signed NuGet archive | `cd36817032b87ece1ef2a9e0a4e27d410c275be50b5e73001b072f21ab8ea403` |
| `obj/project.assets.json` | Reproduction input | `d084e3f0c1adfc43afb38c197af6a0585c66924a1ee4dd6474004fd61255aa00` |
| `bin/Release/net11.0/Hexalith.Projects.Platform.IntegrationTests.dll` | Reproduction input | `7af01a282001153654912246458267a29dd8388636659918a2f56a2f9ebfec9b` |
| `Hexalith.Platform.Composition.Tests.dll` | Release runner | `3fda16d74fc327272b3523f6171d7cf2443c5f9f2960ed5dce83a72a068e7053` |
| `Hexalith.Platform.Custody.Tests.dll` | Release runner | `d232fb47969a2765260ebbf29968474d2e73dd954b94ab7622afecb58292ed47` |
| `Hexalith.Platform.Secrets.Runtime.Tests.dll` | Release runner | `51b22dc1fd6751351c99175df58cff27cf475dc5dc6277732b55390a2a117f2c` |
| `Hexalith.Platform.Protection.Tests.dll` | Release runner | `554d33a6106c998c4dc12650abd5f276944e2fb72fbd457085a714f888d765ca` |
| `Hexalith.Platform.Works.Tests.dll` | Release runner | `d82708afe89e03617f5691b6999a8224cf5db9795190e0f2ba9ae6347e4f742f` |
| `Hexalith.Platform.AttemptStore.Tests.dll` | Release runner | `0e3d7e4e1f8f69d2f9ca7ba449beb01d4d98b82b51a57dfca8233ea43093e224` |

### Command results

Each row gives a private log digest unless a result file is named. The three selector summaries include process exits, group counts and per-group log digests. Empty stdout and stderr yield the SHA-256 of empty input. Separate runs overlap.

| Check | Exit | Result | SHA-256 |
| --- | --- | --- | --- |
| `npm-install` | 0 | Locked install | `cd05f44a46e0283f7b5b316f28521461978e5158081e6a7a9ece30361131c6d6` |
| `npm-sign` | 0 | 315 registry signatures and 56 attestations | `df6938787c640a1b749331c594e13b9c4201f78af57e2d52c26ff74c9b9ee00e` |
| `npm-audit` | 0 | No vulnerabilities reported | `2df04f2328ac692c6996b7a2f0abf0a3c462a3cc385e8dd962406dec7ab50fca` |
| `signed` | 0 | Recorded CLI admitted | `c5c24f8c6226d39d8d2ab5d96f222eeeeed923d4ca10a94c789415d0220b5244` |
| `intake` | 0 | Checked against fetched parent | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `lock` | 0 | Tool lock matched | `b0f752b3ab92a11877c7ffb9ea7643ac146dfbc438007f3fd3c88df468f22068` |
| `final-range` | 0 | Project range commitlint | `4150a79e2dcd84c10bd6b14d4e65046f8ce6361703af12db80b9b152b3b85cd1` |
| `actionlint` | 0 | Workflow lint | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `owners` | 0 | 24 current packages | `5b462c0d2814d69874957cefad0573664d0d78592e0985b921997000acb5d9b5` |
| `tuple-defs` | 0 | 8 passed | `389e01ee0077dce7ff8ae1df1438b65e14d6292ee9b9d485b644cb488f507f64` |
| `contracts` | 0 | 4 passed | `e94a3e69b16b3b508c4367edcdaacee41b1ffb1125e70a9ec95c0001f3dffa05` |
| `historical_security_packages` | 0 | 4 passed | `f25fa9df7e5a3becd21dc90828a1b795660075f52241b7bc0727c045d7ce6c3a` |
| `graph-current` | 0 | 34 projects, graph verified | `2aa927ec2aadb45d3fff7b8d24880d6cebcaf7a7fec2deed3e5f5e7bfa8b937a` |
| `current_catalog_view` | 0 | 9 passed | `ab9708ce1498ae7cb23508b498155a9bf9d759ef7bae94462dbd8c30f33b25bf` |
| `builds_tuple` | 0 | 27 passed | `05c78ade1c2c1a16b434d22572b377ce8bb283f41d080d879804447978a63db1` |
| `tuple_output_identity` | 0 | 8 passed | `d2c6a9bc981a90f83741abca5675fff24e991855bfffa05d538f02e5aa9ee5cc` |
| `host_builds_resolution` | 0 | 15 passed | `59b850b2be2b25641c0cb3380171ff99d5873500b3d5390f84e27303fb32927d` |
| `verify_platform_pins` | 0 | 20 passed | `2fe9f4ffb1c9d51732e82872ab96150389999c74510ad04855d3a8817d17b724` |
| `builds_tool_lock` | 0 | 8 passed | `74202dc09a3347400de94f86db7081b0c92ff6270bca74570c143aa53888e576` |
| `owner_packages_lock` | 0 | 12 passed | `353aaba837b341526775d2f99527db8cfdef034f2a85d4c5d541bd024c0875bd` |
| `builds_publication` | 0 | 13 passed | `de10a8324d5b35e03e26244560d40d852524f77c7bc0f37738100eb078a40fdd` |
| `graph-base` | 0 | 34 projects, graph verified | `59b9243ae762068533c938df0139e42bade8f35fabd555924de6972203cb3fc5` |
| `current_tuple_source` | 0 | 17 passed | `3dcb4e9b05bfb0976b9a2f20c384ac271a5458ab4b815fab639463223ad495a4` |
| `release-controls` | 0 | 99 source release tests | `3f8f87f9892405021382418e8d0f258f62d212cde94664ed981f8e93acdcb574` |
| `extension-controls` | 0 | 14 extension tests | `84dfa29bdd175f86dc15ac9eaa93e53dd6faa8c3d5b296227350f0fd8d7ae853` |
| `package-controls` | 0 | 37 passed | `07dfc359852e37ff4a0dfbbcd0e4d960bb8700077188198ddd260c4b0d668854` |
| `graph-extensions` | 0 | 34 projects, graph verified | `c638bea682457a44646b27448620533d56aa644000cc1a49c45ce65510425b2a` |
| `final-policy` | 0 | Preservation, diff check, audit, signatures, action lint and both message checks | `c7f8ca558370a1a7818d1cb553a061cadb541961dfdce75af27a529175d65152` |
| `focused` | 0 | 54/54 passed | `37e4fcaef315fbff31636d9e7dab31a0b157caede889c37a2a492ef0527c1cf3` |
| `sdk` | 0 | 355 SDK evaluations | `7268d74be668fa0b693d66389e95d50f1cd22540b32b14dc50e65d46e207990d` |
| `builder` | 0 | Catalog Builder Release | `5b4b09b4d22b45b8b348c5bc1e532b808843dd2d5c539f0c5c78ffa6b54d3e3a` |
| `publication` | 0 | Local publication contract only | `fcb463b4d0e6447ab49f3e93287345d04454856ab565780897c9dd7c88f0f369` |
| `tuple` | 0 | Tuple and producer | `aa47cf66d33f35d8b35c3d37100dc04e536910e1a907fe3bb564e6ce6e2d7471` |
| `test-lock` | 0 | 8 passed | `274f6bac38cd9c543013527ca3004ec792d15edc09b5a81dc5a505bd86dbbc90` |
| `intake-tests` | 0 | 25 passed | `0b754ed8f71acf011f4bc87926eb708708f10d6d63e6e4317f65cd6c6fdf18ef` |
| `Secrets.Authority` | 0 | 111/111 passed | `4420452a16b03a2ee7269e8d1b682b10e0b4cd8e48690134ce1090096f73db01` |
| `catalog` | 0 | Consumer binding verified | `07552721a11130c3d1416dd4e4982faaa614e7c5fdd01e1c832d77dab2ccf461` |
| `reader-lock` | 0 | 22 cases | `57e526f225fafc30041d056365e65923a9c9de579a7523e52e870f3008f5f0b7` |
| `Identity` | 0 | 360/360 passed | `de0f6c93c9db8632bc6ab310a9e416c5b334f4bd0294f6ede963a49348a56de0` |
| `bound_builds` | 0 | 12 passed | `846671029c3a54c03797e815de11489ec3195af297f42c6e72e2b7e8df35a6c3` |
| `reference_module_declarations` | 1 | 3/5 passed, inventory mismatch | `c7666f1031c57a6f0cfdb347c553d57f7852b453e2e8f14fc41de84feaf5d26d` |
| `tuple_collection_graph` | 2 | Missing arguments, repeated with evidence paths | `fb8a5d61dc16b648c4d861ca685c589ef3047693c67fde953bcf801926a99883` |
| `tuple_collectors` | 0 | 4 passed | `d094b1bd2c8318c96097f80c50da282add5b2972970a77046de8db6c8935f6ca` |
| `tuple_runtime_context` | 0 | 2 passed | `7446928ed7772585152814ae50d2b09247a4e7180a7ac20d69161c5b7c2e44fd` |
| `source_sdk_propagation` | 2 | Missing arguments, repeated with evidence paths | `b9f99b2c495852ade34d31a1cc6c31cc40dd6d293e4f90d3095e931db8f71f93` |
| `AttemptStore` | 0 | 48/49 passed, 1 skipped | `8f721d99f00d21cccdb3231a58e62cb126db5abfd4f4ca8525e10c827cea3d41` |
| `alignment` | 0 | AppHost SDK, EventStore and Dapr match | `b998d16b9d5dc095ddff622405b935827576bd2fbab510f840fb7b79453ead57` |
| `collection` | 0 | 1 passed | `b72a8194040c9ef617ab9e307d6a02ac3785410a20c8a3f3231d620fe19c10df` |
| `parent-control` | 1 | 3/5 passed, inventory mismatch | `49760e81238167d9eb215faae076b434086d55ee8c1aba89c7a6a9b14a752d09` |
| `source-sdk` | 0 | 30 passed | `733371d29d9bbae5ef64d26cfa6bfa74f524ecef89a8f1bb412cd836c2d828cc` |
| `assets` | 0 | Passed | `621ec4fd0fc3a9d9915dfc5e7497deaa1ba28b9c26ea1ebc4f421ff88b7106ff` |
| `composition-extra` | 0 | 27/27 passed | `0f712015dc4feb0d14b7379c36d1d991fa0ea3768004b350f598e134ef9204f1` |
| `realm` | 0 | 100/100 passed | `cae963df77bd601681b09b69f4f5f012563ceedb3d9fe84eea33014101e8a515` |
| `Custody` | 1 | 975/976 passed, 1 failed | `68c3631f60a1f1fc4257ee45f7e75f5061081116bbaa151c1b6fa6cba9689614` |
| `Custody.Component` | 0 | 9/9 passed | `499718e8a16ec466959c474899e10d43c7697c653d22577a18066091aa4af4c2` |
| `Secrets.Inventory` | 0 | 90/90 passed | `c42e47807d5043f7a80598345c429ffad424cab8959d8307623baa536eaf61e2` |
| `OwnerServices` | 0 | 2/2 passed | `188e57e8ff9c04b142d270bd71bc860c34f13740d8e3e334180b5f01aa0eaf47` |
| `Secrets.Custody` | 0 | 178/178 passed | `ef94787504459d803af4f6489263d6ee386d211ae9b8116411316c0dea708e43` |
| `Works` | 1 | 238/268 passed, 30 failed | `3d19945ba3ff7e10ab22cc84f4477caaee9d278a53d618fbac19624007ed6004` |
| `Works-direct` | 1 | 240/268 passed, 28 failed | `50ee1da5c56c9f5ff1f15a167622405795289cc8018c1b3655b0adb0e1090b5b` |
| `custody-boundary-1` | 0 | 7/7 passed | `1306de78de1fc9000dba4894e798f4b347b8c716463343f07f282d866401e976` |
| `custody-boundary-2` | 0 | 7/7 passed | `bf25f2452ef869a62195804140c6a0043bd6a5c8cfcab1f31bc8603c1d77c1b8` |
| `custody-boundary-3` | 0 | 7/7 passed | `f6f84fe311d72e3d147b48e9c5112b893cea3030570da9c5e4c6c3961e8215df` |
| `Works-sibling` | 1 | 243/268 passed, 25 failed | `6a384a81fb218dca3698ef321066b2e1dc961262a5139441ec3fb74bc4731bf7` |
| `Works-pinned` | 1 | 249/268 passed, 19 failed | `5f748c202a433d3a961896c9074b93f53da3d1eaa16926545fc5c16b0fc62cc7` |
| `works-parent` | 0 | Parent selects EventStore 8.0.0 | `c657f4a88c975a4fc8eadfce58eaf74d47dc44e2ad5d55b259515860d1b97411` |
| `works-catalog` | 0 | Declared pin and package mode verified | `5c9d8d5f7cf882f7e7abef593ae58d2b69581d39c562ca4bdd92ed7ab0939e45` |
| `Custody-repeat` | 0 | 976/976 passed | `4f953aa728694c70310f87fcfd0475c939747474fe47b2ee2d3ec3055f04ea13` |
| `works-final` | 0 | 268/268 passed | `10dbbfb8bef08b0585af7a7573b0361c52b70aeb4f024dbd45310dab8489a1e0` |
| `Secrets.Runtime` | 0 | 967/967 passed | `2e2c20ba174312fe2ba7b5683c50b00c5f4abf6bd0ad8625b6cac6929c47ed97` |
| `reference-clean` | 1 | 3/5 passed, inventory mismatch | `43ece7f21cfd3a9d5f3178bfcb251dca5372af760d3d98725a945e79fe7c1de0` |
| `current` | 1 | 487 passed in 35 groups | `26e2313c201da8e07693ea9747fbb7f83a12c40ba43f73e28597cc34b573daf2` |
| `repeat29` | 0 | 13/13 passed | `f2c123787e48eda981a776acc294058244140c4016a99bc73eb5bf4910cc773e` |
| `base` | 0 | 29 passed in 2 groups | `2f5c22f5a6d300d74185b7b5679162c84b45731f4536a18a958dcd42dcfd4246` |
| `extensions` | 0 | 27 passed in 2 groups | `a50034c5ee99ca9cfc8c7391549f92d9b350e4cd93bdb3b9688d96ff0e094f95` |
| `Protection` | 0 | 686/694 passed, 8 skipped | `ac8074706a4230bd16f3256e14408317bacdba8b6ca2c189f099c505d891b0d6` |


## Code Review

### 2027-01-01 · Step 2 · Platform source binding

**Code review complete (`medium`, fresh independent subagent on session model `b59a4061-6de5-4e6c-8c8a-62332ae79438`).** Clean — 0 `decision-needed`, 0 `patch`, 0 `defer`, 0 rejected, 0 unreadable assignments.

Reviewed local Step 2 Platform candidate (`eng/current-tuple-source.json` over `f82b0a1c53e9224183223114d0c526cfff5d5687`, tree `4c93223e42a49b67b584507630ee3c97824894fe`, commit `55d707e7d411be2f6be8b62c8587294217ae1b98`, blob `773edaf0723b3b73afc60cf6dc5215294c52263a`) and all preserved `/mnt/data/Platform-1.323-Step2-f82b0a1c*` artifacts across Pass 1 (spec-blind diff, artifact reconstruction, 33,420-entry tree check, direct owner & 8-tag package provenance objects, caller trace across `.github/workflows/tuple-ci.yml`, `eng/test-extension-release/verify-package.py`, `eng/prepare_tuple_sources.py`, `eng/owner_packages_lock.py`, `eng/builds_publication.py`) and Pass 2 (Step 2 approval at `4f76c85e`, Step 1 Custody archive separation, pre-adoption boundaries and repo `AGENTS.md`). Live network API calls and runtime script execution were settled by the builder's logged scratch runs with underlying Git objects and SHA-256 digests statically verified.

### 2027-01-01 · Step 1 · Custody save completion

**Code review complete.** 0 `decision-needed`, 1 `patch`, 0 `defer`, 0 rejected.

Reviewed Step 1 local Platform archive (`Platform-1.323-Custody-afa3e99b.zip` over `afa3e99b2dd04702b88c1671a1c8a7d910f94eb0`, tree `be0f7f37be3b4fffc7a3f0138171f757907a8495`) at `medium` depth (`change` / `focused`, isolated scratch clone; shared Platform checkout untouched). Independent `run-with-temp` Release verification passed with 0 warnings and 0 errors (`seven` 7/7, `fixture` 6/6, `export` 28/28, `lifecycle` 43/43, `full` 982/982; 0 skips, 0 errors).

- [x] [Review][Patch] Regression tests do not assert that backend persistence committed before `afterSave` holds `io.Finished` pending [tests/Hexalith.Platform.Custody.Tests/DeletionCapabilitySigningActorTests.cs:689-698]
  - Also applies to [tests/Hexalith.Platform.Custody.Tests/ActorPendingFixtureTests.cs:23-64].
  - Evidence (`CONFIRMED`, `medium`, `two-pass`): `backend.CommittedState` is never checked between `await persisted.Task` and `completeSave.SetResult()` (only read at lines 706, 713, 716, 720, and 723 after `await io.Finished`), and `ActorPendingFixtureTests.cs:23` discards `new InMemoryStateManager()` without staging or reading `CommittedState`. Swapping `ActorPendingFixture.cs:51-52` violates R10 while leaving all 7 signing budget cases and all 6 fixture cases green.
  - Applied and verified (2027-01-01, reviewed tree `2ec90abd3fc114c20df10e6fc50777761513884c`, archive SHA-256 `7db600c47d59eadd129274a2f4b65d480e47c33358a85b8d2b7ae3878b18db0e`): Added pre-release and post-persistence `backend.CommittedState` assertions in `DeletionCapabilitySigningActorTests.cs:685-696` and staged/committed assertions in `ActorPendingFixtureTests.cs:23-76`. Fresh Release build passed (0 warnings, 0 errors); `seven` 7/7, `fixture` 6/6, `export` 28/28, `lifecycle` 43/43, `full` 982/982 (0 skips, 0 errors). Swapping `ActorPendingFixture.cs:51-52` now fails `mut-seven` (5/7, exit 1) and `mut-fixture` (0/6, exit 1).

#### Rejected

None.
