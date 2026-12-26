Implements `R12-OWNER-FINDER-PAIRS` (owner order, tvofi, 2026-12-26: "two independent finders per area") on top of `origin/main` merged with `origin/handoff/r12-owner-finder-pairs` / `origin/handoff/r12-owner-bug-cause`.

**Review gate**: Policy text in `dev/audit/README.md` (and paired-finder wiring across `dev/audit/config/scopes.json`, `.claude/workflows/audit-find.js`, and `tools/audit/seat/finder_overlap.py`) requires Opus review and `@tvofi` approval before merge.

Summary of changes:
- `dev/audit/config/scopes.json`: marks `D5`, `D6`, `D11`, and `D13` with `"finder_pairs": false` and updates `_rule`; leaves all 45 product-dimension seats paired and `DX0` (`owner_only: true`) unpaired.
- `.claude/workflows/audit-find.js`: from round 13 (`round >= 13`), `pairedDimsOf` dispatches an isolated twin (`<seat>-twin`, ids `71..99` under `<dim>/<key>-twin/REPORT.json`, own worktree for isolated dimensions) per product-dimension area in `BOXES` in a second sequential pass per box; passes configured `pair_models` `model` option to `agent(...)` for both seat A and twin; reverses brief read order and method steps when both finders use one model (keeps normal order when `pair_models` assigns distinct models); keeps `D5`/`D6`/`D11`/`D13` single-finder unless `ask_two` requests them; never pairs `owner_only` dimensions; bounds seat-A and converted-lead finding ids to `01..70` and rejects duplicate finding ids at intake; leaves `ledgerRound.coverage` un-doubled.
- `tools/audit/seat/finder_overlap.py`: extends `seat` (`--all`, comma-splitting `--ask-pair` with unknown/product/owner-only refusal, `--prior-estimate`, single-finder refusal unless asked, same-model brief reordering), adds `join` (merges paired findings for the judge while refusing colliding/out-of-range/owner-only ids), extends `estimate` (per-area and per-dimension Chapman estimates, unseen-bug estimates and sorted unseen bug lists, `ask_two` hints for `finder_pairs: false` dimensions, `--out-json`, `unread` on missing inputs), and adds `ledger` (seat counts and token ledger deltas filtering strictly to `role == "finder"` and marking ambiguous `seat="-"` on multi-seat dimensions `unread`; prints `unread`, never fabricating counts, when no finder rows exist).
- `dev/audit/README.md`: records the paired-finder workflow in the playbook (`join`, `estimate`, and `ledger` as sibling subcommands; 276 lines / ~5991 tokens, within the 321-line / 6059-token budget without raising `policy_budgets.json`).
- `tools/audit/seat/instruments/finder_overlap.py.md` & `tools/audit/seat/INSTRUMENTS.md`: documents `seat --all`, `join` (`--report-a` / `--report-b`), multi-area `estimate`, and `ledger`.
- `tools/policy/check-wave-script.mjs`: pins round-13 `pairedDimsOf`, twin dispatch for 45 product seats, `pair_models` `opts.model` forwarding, reversed brief/step order on same model vs normal order on distinct `pair_models`, `ask_two` for `D5` vs never `DX0`, `71..99` twin id validation, `01..70` seat-A id bounds, and duplicate finding id rejection.

Round 12 ledger impact (`python3 -I tools/audit/seat/finder_overlap.py ledger --scopes dev/audit/config/scopes.json --tokens "$HPO_STATE_DIR/scorecard/tokens.tsv" --since 2026-12-21T15:14:23Z`):
- `seats without pairing: public 76 (product 45, single 31), owner_only 5, total 81`
- `seats with pairing: public 121 (product 90, single 31), owner_only 5, total 126 (+45 twin seats)`
- `tokens without/with pairing: unread (0 finder rows in ledger window; window_rows=80, classes=local,orchestrator, cloud_rows=0)`

Lightweight checks run cleanly at HEAD (heavy pytest, `prepr.sh`, `stress.py`, `entities.py`, and `tests/run.sh` deferred to CI/full lane):
- `python3 -I tools/audit/seat/finder_overlap.py --self-test` -> `finder_overlap self-test: ok (with mutants)` (33 mutants killed)
- `node tools/policy/check-wave-script.mjs` -> `341 passed, 0 failed`
- `node tools/policy/policy_lint.mjs --budgets` -> passed (`dev/audit/README.md`: 276/321 lines, ~5991/6059 tokens)
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins`
- `node tools/policy/brief_lint.mjs` -> `TOTAL: 0 error(s) across 43 file(s)` (`CARRY ok`, `CONTROL ok`, `PLAYBOOK ok`, `REPIN ok`)
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok`
- `python3 -I tools/audit/seat/selftest_wiring.py --check` -> `182 self-testing, 182 wired, 0 unwired`, `5 control(s) ... 0 without one`, `0 index gap(s)`
- `python3 -I tools/audit/seat/tmp_paths.py --check` & `python3 -I tools/audit/seat/ref_privacy.py --check` -> 0 refused
- `git merge-tree --write-tree origin/main HEAD` -> exit 0 (`fc7d980a92cdd06ade14821f5d77b99c6e06078c`)

## Head

f3f7484f443d7f6f6334566a8b8a60c41994b1c5

## Mutation proof

`python3 -I tools/audit/seat/finder_overlap.py --self-test` kills 33 mutants covering: `seat in scopes`, `seat bound D15/D16/D18`, `seat models`, `single-finder dim refused`, `ask_two override`, `owner-only never paired`, `same model brief order`, `box key`, `shared`, `chapman`, `unseen`, `one model`, `null pair`, `null report`, `null judge`, `twin ids`, `join collision`, `join twin range`, `ask_two threshold`, `ledger no finder unread`, `any dimension number`, `owner-only declared`, `owner-only seat`, `owner-only estimate`, `owner-only seat name`, `scopes required`, `round required`, `ledger strict finder role`, `ledger ambiguous dash seat`, `ask-pair comma split`, and `ask-pair refuse unknown`.
In `node tools/policy/check-wave-script.mjs`, mutating `agent()` options to omit `model` drops `pair_models` model forwarding, mutating seat-A id `< TWIN_FROM` admits `D1-s1-71` from seat A, mutating `seenIds` admits duplicate finding ids, mutating twin finding `D1-s1-01` outside `71..99` triggers intake rejection (`twin id "D1-s1-01" must be numbered 71..99`), and requesting `ask_two: ['DX0']` leaves `DX0` unpaired. In `policy_lint.mjs`, an earlier draft of `dev/audit/README.md` (~6120 tokens) triggered `ERROR [budgets]` against the 6059-token cap before tightening to 5991 tokens.

## Null control

On unmodified `origin/main`, `finder_overlap.py` pairs only three `D1` seats, omits `join` and `ledger`, and `audit-find.js` dispatches one finder per area (verified by `round 9 dispatches exactly the scopes.json seats, one agent each`). Under `round >= 13`: missing finder rows in `tokens.tsv` keep token totals `unread` (`window_rows=80`, `cloud_rows=0`), `D5` with `< 1.0` unseen bugs keeps `ask_two: false`, `pair_models` leaves unpaired `D5-s1` and default-model seats unset, and `pair_models` with distinct models (`opus` vs `sonnet`) retains normal brief/step order.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
