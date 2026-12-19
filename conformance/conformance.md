# D11 M3: conformance over every merged pull request in the window

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Window: first-parent merges in (2026-12-12T14:15:42Z, 2026-12-19T14:15:42Z], 116 merges.
Harness: `python3 dev/audit/rounds/round12/D11/s2/conformance.py [--table OUT]`. It runs offline from `dev/audit/rounds/round12/D11/s2/cache/`, which holds slimmed copies of the API JSON. The full JSON is in `$SCRATCH/out/conformance/cache/`; both copies give identical output.
Cache writers (read-only GETs, run once): `conformance_fetch.py --cache DIR` for REST, then `conformance_refs.py --cache DIR --bare TMP`, which fetches `refs/heads/{verdict,probe/rev-*,ciproxy}/*` into a private bare repo and computes carry ranges from local git.

## Enumeration (D13 output 1)
- API mode, the same as `policy_lint.mjs` `enumerateMerges`/`resolvePrFromCommit` (`/commits/<sha>/pulls`, rows[0]): **116 PRs, api_failures=0, subject-gap recoveries 0**.
- Second source: merge-subject parsing (`^Merge pull request #(\d+)`), 116 PRs. **Set difference both ways = 0**. The two sets were compared as sets, not as totals.
- All 116 merges have second parent == `pulls/<n>.head.sha`, so the "merged head" is the PR head.

## The fractions (exact, tolerance 0)
| obligation | definition | result |
|---|---|---|
| O1 verdict, literal | `Fix review: merge <head40>` as an issue comment or PR review (VERDICT_RE), login != PR author, over non-exempt PRs | **41/91 = 0.4505** |
| O1w, any channel | the same line in a comment/review, in `refs/heads/verdict/<pr>` history, or in `probe/rev-<pr>-*` history | 76/91 = 0.8352 |
| O1wc, any channel or carry | O1w, or a merge verdict at an earlier head that carries (approver-App approval at the head, or a range-only carry, see below) | 91/91 = 1.0000 |
| O2 first pr-contract green | first concluded `pr-contract / pr-contract` run at the merged head (check-runs `filter=all`, earliest `started_at`) concluded success | **89/116 = 0.7672** (10 first-red, 17 no run at the head) |
| O3 disposition row | a #3394 comment starting `Merged #<n> <merge sha>` (record_beat.py TEMPLATE) | **82/116 = 0.7069** |
| O4 red answered | PRs with an owed red at the head (conclusion `failure`, name in `merge_train.py owed-reds` less `gate` and `pr-contract`, as policy_lint OWN_VERDICT_CHECKS does) whose `## Red checks` names every such red | **22/26 = 0.8462** |
| O5 ruleset met at merge (added: "a gate that let it through") | `gate` concluded success at the head before `merged_at` AND an APPROVED review before `merged_at` | **80/116 = 0.6897** |
| O5s, unmet with a substitute | of the unmet ones: a verdict (O1wc or exempt) AND (`ciproxy/<pr>-<head8>*` RESULT.md `VERDICT: PASS` with head=<merged head>, or gate green) | 32/36 = 0.8889 |

The range-only carry applies when the verdicted sha is an ancestor of the head and every branch-only commit (`git log <v>..<head> --not <merge>^1`) is a 2-parent merge or a github-actions `ci:` commit. This approximates `review_carry.py`, which cannot be asked after the merge because it refuses "a head that is no branch tip of origin" (run on #4247: FRESH-REVIEW for that reason alone). It does not inspect merge resolutions, so O1wc is an upper bound.

## Exemptions applied, each with the rule cited
| class | obligation | rule |
|---|---|---|
| `record/autofix` head (13 PRs) | O1 | `.github/workflows/nightly.yml:866-873` (tvofi 2026-10-07, "THE REVIEW IS A PREDICATE"): the automerge guard approves as the approver App with no reviewer |
| `handoff/selftest-absorb` head (11 PRs) | O1 | `tools/audit/seat/selftest_absorb.py:53-68` (owner ruling 2026-11-29, D2: the table-only PR "merges on its word"). `fix-review.md`'s absorb bullet makes `verify` the review |
| `dependabot[bot]` author (1 PR) | O1, O4 | `.github/workflows/dependabot-automerge.yml:3-17` (tvofi 2026-10-24); `tools/policy/dependabot_contract.mjs:21` (no `## Red checks` owed from a bot) |
| none | O2, O3 | No rule exempts any class from the pr-contract run. `orchestrator_tick.py:2326-2328` states that every merge owes a record comment, "a record merge too". D13.md:41 states that no rule in the tree exempts record PRs from verdicts; the two automerge rules above are workflow and tool texts that quote owner rulings, not role-contract text |
| mandate approvals | O1 | no exemption. Decision 0013's 2026-10-02 amendment lets an agent approve as tvofi; it does not waive the verdict ("The verdict line names the mandate it used") |

## Seat other than author: what the records can prove
- Comment/review channel: verdicts are by `hpo-approver[bot]` and PRs are by `hpo-author[bot]` (115 of 116 PRs are hpo-author, the other is dependabot; all 165 verdict comments are hpo-approver, and no verdict was posted as a PR review). The logins differ, and GitHub authenticates the App login. That proves App identity, not seat identity: `orchestrator.md:124` says every GitHub write is the orchestrator's, through both Apps.
- Ref channel: all 489 verdict-ref commits carry author email `70032254+tvofi@users.noreply.github.com`, with names `hpo-fixer` (262), `tvofi` (210) and `Tvofi2` (17). This is unauthenticated git metadata, the name on a review verdict is often "hpo-fixer", and GitHub's REST records do not show who pushed a ref. **Reviewer != author is not provable from these records** for the 50 non-exempt PRs whose head verdict exists only there or only by carry.
- Approval: 35 of those 50 were approved at the head by the `tvofi` account under a mandate, posted by the orchestrator (the review bodies say so). 12 had no approval at the head.

## Per-PR table
Columns: O1 (comment/review verdict at head), O1w (any channel: y, carry, n, or exempt), O2, O3, O4, O5, approval at head (`approver@head` = hpo-approver App, `approved@head` = another login, in practice tvofi).

| PR | head | head ref | O1 verdict@head (comment/review) | O1w any channel | O2 first pr-contract green | O3 #3394 line | O4 red answered | O5 ruleset met at merge | approval@head |
|---|---|---|---|---|---|---|---|---|---|
| #4154 | a68445d | fix/r11-d12-tank-ambient-ent | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4155 | 55c2b99 | fix/r11-d12-peak-guard-lever | y | y | y | n(no line) | n/a(gate red only) | y | approved@head |
| #4159 | f890196 | fix/r11-d12-curve-learner-su | n(merge@other:623b1ba,d2ebe16) | y | n(no run) | n(no line) | n/a(gate red only) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4173 | 42e3dcb | fix/r11-recut-dhw-charge-hea | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4175 | ee93e82 | fix/r11-outside-cop-source-p | n(merge@other:5f7c80e,db4c8c6) | carry | y | y | y | y | approver@head |
| #4179 | 0bc88b5 | fix/r11-d12-clamped-caps | n(merge@other:66b9d50,3754379,fc29bbb) | carry | n(no run) | n(no line) | n/a | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4183 | ae28ec3 | fix/r11-nightly-slow-lane | n(merge@other:7b1f094) | carry | y | y | y | y | approved@head |
| #4203 | ad08695 | fix/r11-main-selftest-timeou | n(blocked-only) | y | y | y | n/a(gate red only) | y | approved@head |
| #4222 | ef616f8 | fix/r11-d12-cause-language-p | n(merge@other:70d7487,59319d8) | y | n(no run) | y | n/a(gate red only) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4223 | b05612f | fix/r11-outside-dhw-restart- | y | y | y | y | y | y | approver@head |
| #4224 | ccb62e6 | fix/r11-outside-dhw-approach | n(merge@other:34d0408,0954f06) | y | n(no run) | y | n/a(gate red only) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4226 | 6cf204e | fix/r11-d12-meter-standby-re | n(blocked-only) | y | n(no run) | y | n/a(gate red only) | n(gate-not-green,no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4231 | 3c93ce3 | fix/r11-mutpin-comfort-band | y | y | n(first=failure;runs=5;last=success) | y | n/a(gate red only) | y | approver@head |
| #4234 | f95fec9 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4235 | aa07fd4 | record/autofix | exempt(nightly.yml:866-873) | exempt | y | y | n/a(gate red only) | y | approver@head |
| #4237 | a3a70ea | fix/r11-d4-whatif-refused-te | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4240 | 240a46f | fix/r11-d0-solver-basins-p2- | n(merge@other:b184798,907894c,2fe87cd) | carry | y | y | n/a(gate red only) | y | approved@head |
| #4245 | 7f5de75 | fix/r11-red-4174-bisect | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4246 | a4e4dee | fix/r11-outside-dhw-evidence | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4247 | b98d390 | fix/r11-seam-mode-label-spli | n(none) | carry | n(no run) | y | n/a | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4248 | 7120a89 | fix/r11-d3-pins-ok-value | n(none) | y | y | y | n/a(gate red only) | y | approved@head |
| #4249 | b013024 | fix/r11-outside-hybrid-sourc | n(blocked-only) | y | y | y | y | n(gate-not-green,no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4250 | 7c1032e | fix/r11-ci-nightly-ha-typed | n(none) | y | y | n(no line) | n/a(gate red only) | y | approved@head |
| #4251 | d89ac12 | fix/r11-outside-slab-state-k | n(blocked-only) | carry | y | y | y | n(gate-not-green,no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4252 | 40689c6 | fix/r11-d12-twozone-no-lower | y | y | y | n(no line) | n/a(gate red only) | y | approved@head |
| #4253 | fd262e5 | fix/r11-outside-dhw-deadline | n(none) | carry | y | y | n/a(gate red only) | y | no-approval@head |
| #4254 | 49fca34 | fix/r11-d0-combi-dhw-breach- | y | y | y | y | y | y | approver@head |
| #4255 | 7600d77 | fix/r11-rca-class-open-axis | y | y | y | n(no line) | n/a(gate red only) | n(no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4256 | 9d6aa5a | fix/r11-outside-settings-fin | n(blocked-only) | y | n(first=failure;runs=1;last=failure) | n(no line) | n(unnamed: tests / closures) | n(gate-not-green,no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4257 | 2b1930a | fix/r11-ci-mergemain-verdict | n(none) | y | n(no run) | n(no line) | n/a(gate red only) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4258 | c6ee3ca | fix/r11-outside-dhw-evidence | n(blocked-only) | y | n(first=failure;runs=1;last=failure) | n(no line) | n(unnamed: tests / closures) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4259 | 6dc14ad | fix/r11-hotfix-codeql-redos- | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4260 | 51fe0e4 | fix/r11-owner-only-messaging | n(none) | y | n(no run) | y | n/a(gate red only) | n(gate-not-green,no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4261 | ca6512d | fix/r11-train-throughput-p2- | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4264 | be1f45c | fix/r11-eval-rev7-pr | n(none) | y | y | n(no line) | n/a(gate red only) | n(no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4265 | 9d9e273 | fix/r11-outside-restart-base | y | y | y | n(no line) | n/a(gate red only) | y | approved@head |
| #4266 | e87c2f4 | record/autofix | exempt(nightly.yml:866-873) | exempt | n(no run) | n(no line) | n/a(gate red only) | n(gate-not-green; substitute=NO: verdict=n ciproxy@head=none) | approver@head |
| #4268 | 1644ba4 | fix/r11-hotfix-main-closures | n(none) | y | n(no run) | n(no line) | n/a(gate red only) | n(gate-not-green,no-approval; substitute=yes: verdict=y ciproxy@head=PASS) | no-approval@head |
| #4269 | 49003f0 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4270 | 4e0ddd1 | record/autofix | exempt(nightly.yml:866-873) | exempt | n(no run) | n(no line) | n/a(gate red only) | n(gate-not-green; substitute=NO: verdict=n ciproxy@head=none) | approver@head |
| #4271 | 6969026 | fix/r11-ai-setup-assistant | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4273 | ef53418 | fix/r11-outside-hybrid-sourc | y | y | y | y | y | y | approver@head |
| #4275 | 9919434 | dependabot/pip/tests/pip-6da | exempt(dependabot-automerge.yml:3-17) | exempt | y | y | exempt(dependabot_contract.mjs:21) | y | approver@head |
| #4276 | 8e679af | fix/r11-d12-clamped-floor | n(merge@other:e701b68) | carry | y | y | n/a(gate red only) | y | approver@head |
| #4277 | 0d5a2f3 | fix/r11-hotfix-prepr-selftes | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4278 | 91b11dc | fix/r11-deps-actions-4274 | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4279 | 069cc1d | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a | y | approver@head |
| #4280 | 8968c29 | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4281 | 68bbcc6 | fix/r11-outside-dhw-evidence | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4282 | ede9e0a | fix/r11-outside-cop-source-c | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4283 | f63a410 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4284 | 0a3157e | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4285 | d113d9d | fix/carry-3529-shi-watchdog | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4286 | b5659c9 | fix/r11-hardening-seams | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4287 | c286899 | fix/r11-fixture-placeholders | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4289 | 9f29350 | fix/r11-cold-rank-bound-reme | y | y | y | y | n/a | y | approver@head |
| #4290 | a7f899b | fix/r11-d12-twozone-learner- | n(merge@other:7b91060) | carry | y | y | y | y | approver@head |
| #4291 | 3858f6e | fix/r11-ci-flake-hardening | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4293 | eca5da7 | fix/r11-d0-guess-energy-seed | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4294 | 9caa413 | fix/r11-outside-solar-foreca | y | y | n(first=failure;runs=7;last=success) | y | n/a(gate red only) | y | approved@head |
| #4295 | 16567c7 | fix/r11-outside-hybrid-sourc | y | y | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4296 | 752b46c | fix/r11-zero-power-builds-t3 | n(merge@other:416ae3a) | carry | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4297 | bb6c392 | fix/r11-outside-hybrid-sourc | n(blocked-only) | y | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4298 | 2a1aef0 | fix/r11-owner-scenario-savin | n(none) | y | n(no run) | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4299 | c3212a4 | fix/r11-antigravity-local-po | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4300 | 98ee3e2 | fix/r11-antigravity-instrume | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4301 | e0c1f89 | fix/r11-outside-wood-masonry | n(blocked-only) | y | y | y | n/a(gate red only) | y | approved@head |
| #4302 | 5bd87df | fix/r11-antigravity-adoption | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4303 | f78309c | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4304 | c3e972a | fix/r11-docs-screenshots | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4305 | db10d37 | record/autofix | exempt(nightly.yml:866-873) | exempt | y | y | n/a(gate red only) | y | approver@head |
| #4306 | dccd6c6 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4307 | a134d51 | fix/r11-docs-screenshots-car | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4308 | dfd5e05 | fix/r11-n-confounded-learner | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4309 | 65f3542 | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4310 | 37dab63 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a | y | approver@head |
| #4311 | 0926736 | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4312 | 0c3b056 | fix/reintake-r11-register | y | y | y | y | n/a(gate red only) | y | approver@head |
| #4313 | 6ed774f | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a | y | approver@head |
| #4314 | 78b7158 | fix/r11-ai-setup-assistant-p | n(merge@other:3f9f53d) | carry | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4315 | 28755e1 | fix/r11-replay-cost-class-ru | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4316 | 1086b24 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4317 | 10899fb | fix/r11-replay-cost-class-ru | n(blocked-only) | y | y | y | n/a(gate red only) | y | approved@head |
| #4318 | d2960e9 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4319 | d13853f | fix/r11-hotfix-replay-cycle- | n(none) | carry | y | y | n/a(gate red only) | y | approved@head |
| #4320 | 3f8d9a3 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a | y | approver@head |
| #4321 | 13a46c7 | fix/r11-owner-topology-role- | n(none) | y | y | y | n/a(gate red only) | y | approved@head |
| #4322 | e6b33ac | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4323 | 6d8966d | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4324 | e7d5469 | fix/r11-options-flow-consoli | n(merge@other:65653bd) | carry | n(no run) | y | n/a(gate red only) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4325 | e6ac29c | fix/r11-ai-setup-assistant-p | n(none) | y | y | y | n/a(gate red only) | y | approved@head |
| #4326 | fa053d7 | fix/r11-closeout-cleanup-pre | n(none) | y | n(first=failure;runs=10;last=success) | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4327 | 1980f38 | fix/r11-closeout-branch-clea | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4328 | c65194d | fix/r11-docs-truth-audit | n(none) | y | y | y | n/a(gate red only) | y | approved@head |
| #4329 | eb6742a | fix/r11-hotfix-startup-track | n(none) | y | n(first=failure;runs=1;last=failure) | y | n(unnamed: tests / coverage-ratchet) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4330 | 3a69c3e | fix/r11-outside-hybrid-sourc | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4331 | 5b05258 | fix/r11-owner-setup-process- | n(blocked-only) | y | y | y | y | y | approved@head |
| #4332 | 3b97592 | fix/r11-ci-coverage-runtime- | y | y | n(first=failure;runs=5;last=success) | y | n/a(gate red only) | y | approved@head |
| #4334 | 016bf85 | fix/r11-closeout-cleanup-p2- | n(none) | y | n(first=failure;runs=10;last=success) | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4335 | 78097f6 | fix/r11-hotfix-codescan-1217 | n(blocked-only) | y | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4337 | 9cd6be1 | handoff/selftest-absorb | exempt(selftest_absorb.py:53-68) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4338 | fb58dfd | fix/r11-hotfix-10416-failed- | n(none) | y | n(first=failure;runs=1;last=failure) | y | n(unnamed: tests / coverage-ratchet) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4339 | e1be868 | fix/r11-owner-comfort-holida | n(blocked-only) | carry | n(no run) | y | n/a(gate red only) | n(gate-not-green; substitute=NO: verdict=y ciproxy@head=none) | approved@head |
| #4340 | 96cb06e | fix/r11-owner-monthly-saving | n(none) | y | n(first=failure;runs=2;last=failure) | y | n/a(gate red only) | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4341 | 6bde742 | fix/r11-owner-card-startup-l | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4342 | 0bef0c2 | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4343 | 28efef1 | fix/r11-owner-legionella-nev | n(none) | y | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4345 | b676d0b | fix/r11-friction-vocabulary | n(none) | y | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4347 | 269295c | fix/r11-owner-role-slot-pick | n(merge@other:10f49e5) | carry | y | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4348 | 12a2862 | fix/r11-outside-hybrid-sourc | y | y | y | y | n/a(gate red only) | y | approved@head |
| #4349 | a342aed | fix/r11-outside-wood-masonry | n(blocked-only) | y | n(no run) | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |
| #4350 | fe33cb9 | fix/r11-hotfix-climate-resto | n(none) | y | n(no run) | y | n/a(gate red only) | n(gate-not-green; substitute=NO: verdict=y ciproxy@head=none) | approved@head |
| #4351 | e0827a8 | record/autofix | exempt(nightly.yml:866-873) | exempt | y | n(no line) | n/a(gate red only) | y | approver@head |
| #4352 | f7f671f | fix/r11-hotfix-ai-ask-visibl | n(none) | y | y | y | n/a(gate red only) | y | approved@head |
| #4353 | 86d835f | fix/r11-room-source-role-slo | n(blocked-only) | y | y | y | n/a(gate red only) | y | approved@head |
| #4354 | 13ab81c | fix/r11-setback-runtime-rail | n(none) | y | n(no run) | y | y | n(gate-not-green; substitute=yes: verdict=y ciproxy@head=PASS) | approved@head |

## Exposure (GitHub reads, all GET, nothing written)
REST via `gh api`: `repos/tvofi/heatpump_optimizer/commits/<merge>/pulls` (116); `pulls/<n>`, `issues/<n>/comments`, `pulls/<n>/reviews` (116 each); `commits/<head>/check-runs?filter=all` (116, all pages); `rulesets` and `rulesets/<id>` (5); `issues/3394` and `issues/3394/comments` (1059 comments, 2026-11-10..2026-12-19T13:57Z). `merge_train.py owed-reds` read the live ruleset once (cache/owed_reds.txt). Git fetch, read-only, into a private bare repo: `refs/heads/verdict/*`, `refs/heads/probe/rev-*`, `refs/heads/ciproxy/*`. Fetch time: 2026-12-19 about 15:36-15:46Z.
