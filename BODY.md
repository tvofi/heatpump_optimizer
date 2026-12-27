Implements `R12-OWNER-FINDER-PAIRS` (owner order, tvofi, 2026-12-26: "two independent finders per area") merged cleanly with `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`, stamped `2026-12-27T14:10:41Z`), ready for PR opening.

Prior review `refs/heads/probe/pre-owner-finder-pairs-f3f7484f-local` (`c488818bf063a294f76a10f7a563755f4367ed08`) returned `verdict=merge` (`blocking_findings=0`, `checks_failed=0`, `mutants_killed=7`) at `f3f7484f443d7f6f6334566a8b8a60c41994b1c5`.

Commits added since `f3f7484f443d7f6f6334566a8b8a60c41994b1c5`: `9c808c5f08e780d026350bed31775e2091a240a3` merged `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) cleanly (`r12-owner-bug-cause` is already in `origin/main`, leaving the 7 `R12-OWNER-FINDER-PAIRS` files, `+987/-197`); `852b0860af7afb0b98c465f5e26a6f208baf2146` reused `SEAT_RE` in `load_reports_inputs()` (`tools/audit/seat/finder_overlap.py`) instead of duplicating `r"D(?:[0-9]+|X0)"` (which `ci_predict.py` / `tools/policy/agreement.mjs` refused as `UNREGISTERED` against `tools/audit/seat/ref_privacy.py`), and added the `load_reports_inputs` path-derivation self-test case.

**Review gate**: Policy text in `dev/audit/README.md` (and paired-finder wiring across `dev/audit/config/scopes.json`, `.claude/workflows/audit-find.js`, and `tools/audit/seat/finder_overlap.py`) requires Opus review and `@tvofi` approval before merge.

Summary of changes (7 files vs `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`):
- `dev/audit/config/scopes.json`: marks `D5`, `D6`, `D11`, and `D13` with `"finder_pairs": false` and updates `_rule`; leaves all 45 product-dimension seats paired and `DX0` (`owner_only: true`) unpaired.
- `.claude/workflows/audit-find.js`: from round 13 (`round >= 13`), `pairedDimsOf` dispatches an isolated twin (`<seat>-twin`, ids `71..99` under `<dim>/<key>-twin/REPORT.json`, own worktree for isolated dimensions) per product-dimension area in `BOXES` in a second sequential pass per box; passes configured `pair_models` `model` option to `agent(...)` for both seat A and twin; reverses brief read order and method steps when both finders use one model (keeps normal order when `pair_models` assigns distinct models); keeps `D5`/`D6`/`D11`/`D13` single-finder unless `ask_two` requests them; never pairs `owner_only` dimensions; bounds seat-A and converted-lead finding ids to `01..70` and rejects duplicate finding ids at intake; leaves `ledgerRound.coverage` un-doubled.
- `tools/audit/seat/finder_overlap.py`: extends `seat` (`--all`, comma-splitting `--ask-pair` with unknown/product/owner-only refusal, `--prior-estimate`, single-finder refusal unless asked, same-model brief reordering), adds `join` (merges paired findings for the judge while refusing colliding/out-of-range/owner-only ids), extends `estimate` (per-area and per-dimension Chapman estimates, unseen-bug estimates and sorted unseen bug lists, `ask_two` hints for `finder_pairs: false` dimensions, `--out-json`, `unread` on missing inputs), adds `ledger` (seat counts and token ledger deltas filtering strictly to `role == "finder"` and marking ambiguous `seat="-"` on multi-seat dimensions `unread`; prints `unread`, never fabricating counts, when no finder rows exist), and reuses `SEAT_RE` in `load_reports_inputs()`.
- `dev/audit/README.md`: records the paired-finder workflow in the playbook (`join`, `estimate`, and `ledger` as sibling subcommands; 276/321 lines, ~5991/6059 tokens, within `policy_budgets.json`).
- `tools/audit/seat/instruments/finder_overlap.py.md` & `tools/audit/seat/INSTRUMENTS.md`: documents `seat --all`, `join` (`--report-a` / `--report-b`), multi-area `estimate`, and `ledger`.
- `tools/policy/check-wave-script.mjs`: pins round-13 `pairedDimsOf`, twin dispatch for 45 product seats, `pair_models` `opts.model` forwarding, reversed brief/step order on same model vs normal order on distinct `pair_models`, `ask_two` for `D5` vs never `DX0`, `71..99` twin id validation, `01..70` seat-A id bounds, and duplicate finding id rejection.

Ledger seat impact (`python3 -I tools/audit/seat/finder_overlap.py ledger --scopes dev/audit/config/scopes.json`):
- `seats without pairing: public 76 (product 45, single 31), owner_only 5, total 81`
- `seats with pairing: public 121 (product 90, single 31), owner_only 5, total 126 (+45 twin seats)`
- `tokens without/with pairing: unread (no token ledger provided or file unreadable)`

Checks run cleanly at `852b0860af7afb0b98c465f5e26a6f208baf2146` (heavy pytest, full `prepr.sh`, `stress.py`, `entities.py`, and `tests/run.sh` deferred to CI/full lane):
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against 5058e9d1086f (a data-file read is not seen)`
- `python3 -I tools/audit/seat/finder_overlap.py --self-test` -> `finder_overlap self-test: ok (with mutants)` (33 mutants killed; new `load_reports_inputs` case ok)
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins`
- `node tools/policy/policy_lint.mjs --budgets` -> passed (`dev/audit/README.md`: 276/321 lines, ~5991/6059 tokens)
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok: every generated rule is the generated form of its source`
- `python3 -I tools/audit/seat/selftest_wiring.py --check` -> `183 self-testing, 183 wired, 0 unwired`, `5 control(s) that need a run line, 0 without one`, `0 index gap(s)`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 5058e9d1086f`
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 887 line(s) added since 5058e9d1086f judged, 0 refused`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-owner-finder-pairs-ready --commits HEAD --over refs/remotes/origin/main -C .` -> exit 0
- `git merge-tree --write-tree origin/main HEAD` -> exit 0 (`2c12ce213d93a31bdd366a8b81c2827e52cbb6bf`)

Checks run on the merged tree `9c808c5f08e780d026350bed31775e2091a240a3` (all 6 files other than `tools/audit/seat/finder_overlap.py` are byte-identical to `852b0860af7afb0b98c465f5e26a6f208baf2146`):
- `python3 -I tools/audit/check_scopes.py --repo .` -> `ref=9c808c5f08e780d026350bed31775e2091a240a3 seats=81`, `ok coverage tracked=23749 in_universe=2178 excluded=21571 unclassified=0`, `ok harness citations: 0 harness(es) implementing a brief's rule the brief does not cite`
- `node tools/policy/check-wave-script.mjs` -> `341 passed, 0 failed`
- `node tools/policy/brief_lint.mjs` -> `TOTAL: 0 error(s) across 43 file(s)`

## Head

852b0860af7afb0b98c465f5e26a6f208baf2146

## Mutation proof

`python3 -I tools/audit/seat/finder_overlap.py --self-test` kills 33 mutants covering: `seat in scopes`, `seat bound D15/D16/D18`, `seat models`, `single-finder dim refused`, `ask_two override`, `owner-only never paired`, `same model brief order`, `box key`, `shared`, `chapman`, `unseen`, `one model`, `null pair`, `null report`, `null judge`, `twin ids`, `join collision`, `join twin range`, `ask_two threshold`, `ledger no finder unread`, `any dimension number`, `owner-only declared`, `owner-only seat`, `owner-only estimate`, `owner-only seat name`, `scopes required`, `round required`, `ledger strict finder role`, `ledger ambiguous dash seat`, `ask-pair comma split`, and `ask-pair refuse unknown`.
Hand mutant for the `852b0860af` edit (`base_key = key[:-5] if key.endswith("-twin") else key` -> `base_key = key` in an isolated temp copy running `finder_overlap.py --self-test --no-mutants`): `rc= 1 ['FAIL load_reports_inputs: derives seat and twin keys via SEAT_RE and rejects malformed paths']`.
In `node tools/policy/check-wave-script.mjs`, mutating `agent()` options to omit `model` drops `pair_models` model forwarding, mutating seat-A id `< TWIN_FROM` admits `D1-s1-71` from seat A, mutating `seenIds` admits duplicate finding ids, mutating twin finding `D1-s1-01` outside `71..99` triggers intake rejection (`twin id "D1-s1-01" must be numbered 71..99`), and requesting `ask_two: ['DX0']` leaves `DX0` unpaired.

## Null control

On unmodified `origin/main`, `finder_overlap.py` pairs only three `D1` seats, omits `join` and `ledger`, and `audit-find.js` dispatches one finder per area (verified by `round 9 dispatches exactly the scopes.json seats, one agent each`). Under `round >= 13`: missing token ledger keeps token totals `unread`, `D5` with `< 1.0` unseen bugs keeps `ask_two: false`, `pair_models` leaves unpaired `D5-s1` and default-model seats unset, and `pair_models` with distinct models (`opus` vs `sonnet`) retains normal brief/step order. In `load_reports_inputs()`, malformed paths (`D0/s1-twin-twin/REPORT.json`, `BAD/s1/REPORT.json`, `D0/s1-other/REPORT.json`, `D0-s1/s2/REPORT.json`) are excluded while `D0/s1/REPORT.json` and `D0/s1-twin/REPORT.json` resolve.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending `@tvofi`'s approving GitHub review before merge (policy text in `dev/audit/README.md`, keyed as `tools/audit/README.md`, plus paired-finder wiring across `dev/audit/config/scopes.json`, `.claude/workflows/audit-find.js`, and `tools/audit/seat/finder_overlap.py`). Owner order: tvofi, 2026-12-26 ("two independent finders per area").

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
