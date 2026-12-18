Part of #3766 (class N-vocabulary-drift, items carried as R11-CLOSEOUT-CLEANUP carries 25 and 26). Owner ruling 2026-12-18: `checkPrBody` refuses a `## Friction` id `frictionKey` resolves to no policy file, and policy_lint reads a Friction `none` with carry_audit's `NONE_ITEM` vocabulary, so a writer cannot emit a word no reader closes.

**This is a policy change**: it changes what a seat may write in `## Friction` (`.github/PULL_REQUEST_TEMPLATE.md` and `checkPrBody`). It merges under mandate 7761231887 (scope all) after review.

- `tools/policy/policy_lint.mjs`: new exported `frictionResolves(id)` (true when `frictionKey(id)` is a value of the policy-key index, i.e. a policy file); `checkPrBody` refuses a parsed entry whose id fails it (`id \`X\` names no policy file`). `frictionEntries` reads a whole-section and a line-level `none`/`n/a` through `FRICTION_NONE_RE`, the same regex as `carry_audit.py`'s `NONE_ITEM`; `isNone` stays for the `Forward-carry` read only.
- `.github/PULL_REQUEST_TEMPLATE.md`: the Friction section is a bare `none` (the old `none`, or ... line parsed as `none` only under the loose reading, and as one malformed entry under the strict one); the grammar moves to the header comment and names `<policy file>` for `<rule_id>`, inside the file's line (42) and token (336) caps, no raise.
- Fixtures under `tools/policy/fixtures/policy-rot/prepr/` (and `raise/`) that used the unresolvable ids `budgets` and `x.md` in well-formed entries now use `ratchet-budgets` / `CLAUDE.md`, so each keeps its single purpose; new `friction-no-file.md` drives the new arm in the default-run acceptance (`'pr-body'` count 8 -> 9, must `id \`budgets\` names no policy file`).

Alternatives not taken: widening `isNone` globally to the strict shape (also moves the `Forward-carry` reader, which neither carry asked for); teaching carry_audit the loose `none` (re-opens #2341, a `none` that records something); a template accommodation in `checkPrBody` (weakens the template-satisfies-contract acceptance).

## Head

`80580a7523c43011901a2e466c87f2ee75edd5a4` repairs the CI-proxy red `tools/pr/app_push.sh --self-test` (`FAIL real contract: a row-only push onto a pull request that lowers a budget cap passes`): its row-only contract repo carried no policy corpus, so `frictionResolves` resolved no id and refused `good.md`'s `ratchet-budgets` entry. The repo now carries `git archive HEAD CLAUDE.md dev/governance`; fixture and assertions unchanged. At this head, against origin/main `88962284d8fda02333bde8b3f56a22a9222710ce`, 2026-12-18T09:50Z: self-test rc=0, 0 FAIL; null control, the previous head `6b9081d5`: rc=1, 1 FAIL (that line); the raise arm reads `rc=110` (ok) at both.

`6b9081d50767f335bf6ef468dbfb41c9d0853b69` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4345.md`. The authored code head is `5fe63b661718aae5dad0d1285c7f287c3850cee1`.

`5fe63b661718aae5dad0d1285c7f287c3850cee1`, against origin/main `88962284d8fda02333bde8b3f56a22a9222710ce`, 2026-12-18T08:21Z.

## Mutation proof

The diff is `.mjs`; `mutant_run.py --list --diff` draws none (it mutates `.py` only), so each mutant is hand-owed, applied to `tools/policy/policy_lint.mjs` and restored, run against bodies built from `good.md` with the Friction section replaced (`nofile`: `no-such-rule-file: cost: x`; `none_text`: `none -- nothing to carry`; `ok`: `gate-scoping: cost: x`; `t`: `none -- see below` over `` `CLAUDE.md`: cost: real``), `node tools/policy/policy_lint.mjs --pr-body <f> --head 0…0`, and the default run (acceptance):

- head: nofile rc=1, none_text rc=1, ok rc=0, t rc=1, acceptance rc=0
- M1 `frictionResolves` body -> `return true`: nofile rc=0, acceptance rc=1 (`friction-no-file.md` must line unmet). KILLED.
- M2 `frictionEntries` whole-section `isFrictionNone` -> `isNone`: none_text rc=0. KILLED by `tests/entities.py` "a `## Friction` `none` that goes on to record something is an entry" (FAIL with `tools/policy/policy_lint.mjs` at origin/main, below).
- M3 line-level `isFrictionNone(raw)` -> `isNone(raw)`: t rc=0. KILLED by the same check's `none_with_text_then_entry` arm.

- App push self-test repair (`tools/pr/app_push.sh`, the added `git archive HEAD CLAUDE.md dev/governance` line, hand-owed: a `.sh` addition): reverted (= the previous head `6b9081d5`), `bash tools/pr/app_push.sh --self-test` rc=1 with `FAIL real contract: a row-only push onto a pull request that lowers a budget cap passes (... got 'rc=10', want 'rc=00')`; present, rc=0, 0 FAIL. KILLED.

## Null control

`tests/entities.py` with only `tools/policy/policy_lint.mjs` reverted to origin/main (`git checkout origin/main -- tools/policy/policy_lint.mjs` in a detached worktree at the head): `FAIL a \`## Friction\` id frictionKey resolves to no policy file is refused (#3766)` (rc=0, accepted) and `FAIL a \`## Friction\` \`none\` that goes on to record something is an entry` (rc=0); `ok and an id that resolves to a policy file still passes (null control)` at both ends. At the head all three read `ok`. The set of other FAIL lines is identical at both ends (30 at the head, 32 at the revert = these 2 + the same 30), so the diff adds none.

## Figures

- Friction-items census (carry 26's control): `python3 dev/audit/harnesses/r11_friction_items_census.py origin/main` prints `count_agrees_head=568` of 569 at origin/main (DISAGREE pr=3568) and `count_agrees_head=569` of 569 at the head; `changed=0 newly_unmarked=0` at both.
- Id arm over the round-11 D13 window (carry 25's control): `node dev/audit/rounds/round11/D13/s2/friction_keys.mjs` prints `no_file=105` of `accepted_entries=174` (its own `named()` rule, unchanged by this diff: it reads the merged window). The same 174 ids (`friction_keys.mjs --list`) through the head's `frictionResolves`: 105 entries / 82 distinct ids unresolved, i.e. the entries the new arm would have refused had it run; resolved 69 = that harness's `one_file=69`. At origin/main `checkPrBody` refuses none of them (the `no_file_id` fixture is accepted, rc=0, above). The window is merged history, so `no_file` itself moves only as new bodies pass the gate.
- `node tools/policy/policy_lint.mjs` (default run, acceptance included): `TOTAL: 0 error(s) across 58 policy file(s)`, rc=0; the template sits at its caps (one draft at 340 tokens was refused by `files_tokens` 336 and cut).
- `python3 tests/structure.py` rc=0; `tests/harness_headers.py` rc=0; scope `tests/closure.py select`: `MODE: SCOPED -- 3 script(s) run` (doc_claims, entities, harness_headers). `tests/doc_claims.py` did not finish inside a local 200 s timeout (rc=124) and is left to CI.
- Production Friction writers (`git grep -n -F '## Friction' -- tools .claude`): `tools/pr/app_push.sh` and `tools/pr/push.sh` emit a bare `none`, the rest are fixtures or `- none`; each is `none` under `FRICTION_NONE_RE`.

- Class census for the repair, rule: `git grep -l -e '--pr-body' -- tools tests .github .claude ':!*.md' | xargs grep -l -e 'throwaway_git_init\|git init\|mktemp -d'` (instruments that drive the contract and build a scratch tree), each `--self-test` run at the head, its stdout grepped for `^FAIL` and `names no policy file`: `app_push.sh` repaired here (rc=1, 1 FAIL at the previous head, so the census detects the class); `body_patch.sh`, `bus.sh`, `merge_train.py`, `record_row.py`, `review_packet.py`, `tmp_paths.py`, `budget_raise_gate.py`, `ci_predict.py`, `push.sh` rc=0, 0 FAIL, 0 hits; `prepr.sh --self-test` did not finish inside a local 900 s timeout (rc=124, 0 FAIL and 0 hits in the lines it wrote) and is left to CI; `tests/entities.py` is the scoped gate's.

## Red checks

- `governance / policy-docs` (red at `6b9081d5`, job 155018138418): step `python3 -I tools/audit/machinery_ratchet.py --check-event`, `FAIL target nonproduction_merges 412 <= 406 + band 5 (305 merge(s) past anchor 95e30c6d40ec, 48 down per 290)`. It counts this pull request as one more machinery merge in the window on origin/main `88962284`; no line of this diff is read by it, and the head repair (`tools/pr/app_push.sh` self-test) does not move it. It is the cheapest detector of what it measures (a window count, available only once the PR is a candidate), so no cheaper detector exists; the payment it names (production merges, an exemption under `ratchet-budgets.md`, or an owner raise) is the orchestrator's, not a fixer's. Carry: dismissed: a window-level cap answered at merge by the orchestrator, not by this diff.
- `pr-contract / pr-contract` (red at `6b9081d5`): its only error is the body not naming `governance / policy-docs`, answered above.
- `governance / instrument-self-tests` (red at `6b9081d5`, not in the owed set): the `app_push.sh --self-test` FAIL this head repairs (`## Head`).

## Forward-carry

none

## Friction

none

## Approval

Pending. Owner ruling 2026-12-18 (roster group R11-FRICTION-VOCABULARY's brief on `handoff/audit-r11-roster` 3b798d907a): build it, approved under mandate 7761231887 (scope all) after the fix review; the approving review at this head records it.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

