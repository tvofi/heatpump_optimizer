Part of #3766 (class N-vocabulary-drift, items carried as R11-CLOSEOUT-CLEANUP carries 25 and 26). Owner ruling 2026-12-18: `checkPrBody` refuses a `## Friction` id `frictionKey` resolves to no policy file, and policy_lint reads a Friction `none` with carry_audit's `NONE_ITEM` vocabulary, so a writer cannot emit a word no reader closes.

**This is a policy change**: it changes what a seat may write in `## Friction` (`.github/PULL_REQUEST_TEMPLATE.md` and `checkPrBody`). It merges under mandate 7761231887 (scope all) after review.

- `tools/policy/policy_lint.mjs`: new exported `frictionResolves(id)` (true when `frictionKey(id)` is a value of the policy-key index, i.e. a policy file); `checkPrBody` refuses a parsed entry whose id fails it (`id \`X\` names no policy file`). `frictionEntries` reads a whole-section and a line-level `none`/`n/a` through `FRICTION_NONE_RE`, the same regex as `carry_audit.py`'s `NONE_ITEM`; `isNone` stays for the `Forward-carry` read only.
- `.github/PULL_REQUEST_TEMPLATE.md`: the Friction section is a bare `none` (the old `none`, or ... line parsed as `none` only under the loose reading, and as one malformed entry under the strict one); the grammar moves to the header comment and names `<policy file>` for `<rule_id>`, inside the file's line (42) and token (336) caps, no raise.
- Fixtures under `tools/policy/fixtures/policy-rot/prepr/` (and `raise/`) that used the unresolvable ids `budgets` and `x.md` in well-formed entries now use `ratchet-budgets` / `CLAUDE.md`, so each keeps its single purpose; new `friction-no-file.md` drives the new arm in the default-run acceptance (`'pr-body'` count 8 -> 9, must `id \`budgets\` names no policy file`).

Alternatives not taken: widening `isNone` globally to the strict shape (also moves the `Forward-carry` reader, which neither carry asked for); teaching carry_audit the loose `none` (re-opens #2341, a `none` that records something); a template accommodation in `checkPrBody` (weakens the template-satisfies-contract acceptance).

## Head

`5fe63b661718aae5dad0d1285c7f287c3850cee1`, against origin/main `88962284d8fda02333bde8b3f56a22a9222710ce`, 2026-12-18T08:21Z.

## Mutation proof

The diff is `.mjs`; `mutant_run.py --list --diff` draws none (it mutates `.py` only), so each mutant is hand-owed, applied to `tools/policy/policy_lint.mjs` and restored, run against bodies built from `good.md` with the Friction section replaced (`nofile`: `no-such-rule-file: cost: x`; `none_text`: `none -- nothing to carry`; `ok`: `gate-scoping: cost: x`; `t`: `none -- see below` over `` `CLAUDE.md`: cost: real``), `node tools/policy/policy_lint.mjs --pr-body <f> --head 0…0`, and the default run (acceptance):

- head: nofile rc=1, none_text rc=1, ok rc=0, t rc=1, acceptance rc=0
- M1 `frictionResolves` body -> `return true`: nofile rc=0, acceptance rc=1 (`friction-no-file.md` must line unmet). KILLED.
- M2 `frictionEntries` whole-section `isFrictionNone` -> `isNone`: none_text rc=0. KILLED by `tests/entities.py` "a `## Friction` `none` that goes on to record something is an entry" (FAIL with `tools/policy/policy_lint.mjs` at origin/main, below).
- M3 line-level `isFrictionNone(raw)` -> `isNone(raw)`: t rc=0. KILLED by the same check's `none_with_text_then_entry` arm.

## Null control

`tests/entities.py` with only `tools/policy/policy_lint.mjs` reverted to origin/main (`git checkout origin/main -- tools/policy/policy_lint.mjs` in a detached worktree at the head): `FAIL a \`## Friction\` id frictionKey resolves to no policy file is refused (#3766)` (rc=0, accepted) and `FAIL a \`## Friction\` \`none\` that goes on to record something is an entry` (rc=0); `ok and an id that resolves to a policy file still passes (null control)` at both ends. At the head all three read `ok`. The set of other FAIL lines is identical at both ends (30 at the head, 32 at the revert = these 2 + the same 30), so the diff adds none.

## Figures

- Friction-items census (carry 26's control): `python3 dev/audit/harnesses/r11_friction_items_census.py origin/main` prints `count_agrees_head=568` of 569 at origin/main (DISAGREE pr=3568) and `count_agrees_head=569` of 569 at the head; `changed=0 newly_unmarked=0` at both.
- Id arm over the round-11 D13 window (carry 25's control): `node dev/audit/rounds/round11/D13/s2/friction_keys.mjs` prints `no_file=105` of `accepted_entries=174` (its own `named()` rule, unchanged by this diff: it reads the merged window). The same 174 ids (`friction_keys.mjs --list`) through the head's `frictionResolves`: 105 entries / 82 distinct ids unresolved, i.e. the entries the new arm would have refused had it run; resolved 69 = that harness's `one_file=69`. At origin/main `checkPrBody` refuses none of them (the `no_file_id` fixture is accepted, rc=0, above). The window is merged history, so `no_file` itself moves only as new bodies pass the gate.
- `node tools/policy/policy_lint.mjs` (default run, acceptance included): `TOTAL: 0 error(s) across 58 policy file(s)`, rc=0; the template sits at its caps (one draft at 340 tokens was refused by `files_tokens` 336 and cut).
- `python3 tests/structure.py` rc=0; `tests/harness_headers.py` rc=0; scope `tests/closure.py select`: `MODE: SCOPED -- 3 script(s) run` (doc_claims, entities, harness_headers). `tests/doc_claims.py` did not finish inside a local 200 s timeout (rc=124) and is left to CI.
- Production Friction writers (`git grep -n -F '## Friction' -- tools .claude`): `tools/pr/app_push.sh` and `tools/pr/push.sh` emit a bare `none`, the rest are fixtures or `- none`; each is `none` under `FRICTION_NONE_RE`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending. Owner ruling 2026-12-18 (roster group R11-FRICTION-VOCABULARY's brief on `handoff/audit-r11-roster` 3b798d907a): build it, approved under mandate 7761231887 (scope all) after the fix review; the approving review at this head records it.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
