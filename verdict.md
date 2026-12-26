Fix review: blocked 237e2364465bef1a012073abacf400a982c26bd3 code-defect: pair_models omits agent model option; no seat-A id bound/collision check; ledger_summary counts non-finder rows; --ask-pair D5,D6 silently ignored

Adversarial pre-PR review (round 1, light local seat) of `R12-OWNER-FINDER-PAIRS` at `237e2364465bef1a012073abacf400a982c26bd3` (diff vs `b26e2c968c0868f3bd24da544854457b04a3da29`, stacked over `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d` + `202f187b323526914196ce4e3b62a8c036929e1b`; body `dfaaeeaf46414bc9e5cb9b2e2da56ce0e102be56`).

Mergeability: `git merge-tree --write-tree origin/main 237e2364465bef1a012073abacf400a982c26bd3` exits 0 (`e6633a7519c303286be5f50384ab6a8961c48961`).
Version/manifest/release notes/budgets: untouched (`git diff --stat b26e2c968c0868f3bd24da544854457b04a3da29...237e2364465bef1a012073abacf400a982c26bd3 -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md "*budgets.json"` empty).
Roles diff vs `origin/main`: empty.

## Blocking findings (code-defect)

1. **`.claude/workflows/audit-find.js` (`finder()`): `pair_models` never passes `model` to `agent(...)`, yet disables brief/step reversal when distinct models are configured.**
   - Sibling workflows (`.claude/workflows/web-fix-wave.js`, `web-stamp.js`, `web-triage.js`) pass `{ model: ... }` in `agent()` options.
   - `audit-find.js` computes `sameModel`, disables brief/step reversal when `pm.a !== pm.b`, mentions `model ${seat.modelB} vs ${seat.modelA}` in the twin prompt prose, and still invokes `agent(..., { label: seat.id, schema: reportSchema })` with no `model` option for either seat A or seat B.
   - Effect: configuring `pair_models` with distinct models (e.g. `opus` vs `sonnet`) turns off both independence mechanisms at once (runtime default model for both finders AND identical brief/step order).
   - Fix: pass `model: seat.isTwin ? seat.modelB : seat.modelA` (when configured) in `agent()` options for both seat A and twin, and add a `check-wave-script.mjs` assertion checking the passed `opts.model`.

2. **`tools/audit/seat/finder_overlap.py` (`ledger_summary()`): misclassifies non-finder rows as finder rows and double-counts rows with `seat="-"`.**
   - `if r.get("role") == "finder" or m or dim:` counts any `tokens.tsv` row carrying a `dimension` (`verifier`, `judge`, `fixer`, etc.) or matching `SEAT_RE` as a finder row.
   - Repro 1: `role="verifier", dimension="D0", seat="-", tokens="999"` + `role="finder", dimension="D5", seat="D5-s1", tokens="500"` prints `tokens without pairing: 1499 (product 999, single 500)` and `tokens with pairing: 2498`.
   - Repro 2: `role="fixer", dimension="D0", seat="D0-s1", tokens="9999"` + `role="finder", dimension="D5", seat="D5-s1", tokens="500"` prints `tokens without pairing: 10499`.
   - Repro 3: `passes` is keyed on distinct `seat_name` strings; two `role="finder"` rows for a 2-seat dimension `D0` with `seat="-"` (1000 tokens each) yield `pass_count=1`, `dim_total=2000`, `by_dim_single["D0"]=4000` (`tokens without pairing: 4500` instead of `2500`).
   - Current round-12 ledger prints `unread` only because it happens to hold 0 rows with `role=finder`, `dimension=D*`, or `seat=D*-s*`.
   - Fix: filter strictly on `r.get("role") == "finder"` (never admitting `verifier`/`fixer`/`judge` rows by `dimension` or `seat`), treat ambiguous `seat="-"` rows on multi-seat dims as `unread` (or key passes by unique run/session rather than collapsing distinct rows onto `"-"`), and cover both in `--self-test` with mutants.

3. **`tools/audit/seat/finder_overlap.py` (`main()`) vs `tools/audit/seat/instruments/finder_overlap.py.md`: documented `--ask-pair D5,D6` silently drops both dimensions (exit 0), and documented `join --reports-a`/`--reports-b` flags exit 2.**
   - `finder_overlap.py` uses `ap.add_argument("--ask-pair", action="append", default=[])` and `set(a.ask_pair)` with no comma-splitting.
   - Repro 1: `python3 -I tools/audit/seat/finder_overlap.py seat --all --scopes dev/audit/config/scopes.json --model-a opus --model-b sonnet --round 13 --ask-pair D5,D6 --out p1.json` exits 0 with `SEATED round 13: 45 pair(s), 31 single-finder seat(s), owner-only excluded: DX0` (`D5_paired=False`); repeating `--ask-pair D5 --ask-pair D6` yields `66 pair(s), 10 single-finder seat(s)`.
   - Repro 2: `python3 -I tools/audit/seat/finder_overlap.py join --scopes dev/audit/config/scopes.json --pair p1.json --reports-a x --reports-b y` exits 2 (`error: unrecognized arguments: --reports-a x --reports-b y`); implemented flags are `--report-a` and `--report-b`.
   - Fix: split comma-separated entries in `--ask-pair` (and refuse unknown/non-single-finder tokens rather than silently ignoring them, while keeping `owner_only` refusal explicit) and update `finder_overlap.py.md` to match the real flags (`--report-a`/`--report-b`).

4. **`.claude/workflows/audit-find.js` (intake validation): seat A finding ids are not bounded below `TWIN_FROM` (`71`), and seat A vs twin id collisions are not rejected.**
   - `finding.schema.json` allows `-[0-9]{2}$`, so `D1-s1-71` is schema-valid for seat A.
   - Repro: driving round 13 with `D1-s1` returning `D1-s1-71` and `D1-s1-twin` returning `D1-s1-71` yields `rejected: []` and forwards both findings with identical id `D1-s1-71` into `accepted` and the `intake` prompt (whereas `finder_overlap.py join_reports` refuses both `outside 01..70` and `colliding finding id`).
   - Fix: enforce `1 <= num < TWIN_FROM` (matching `join_reports`) for non-twin seats when paired (or `01..70` unconditionally, matching `ids: "<seat>-01..50"` / leads `51..70`) and reject duplicate ids in `accepted` at intake, with a `check-wave-script.mjs` case and mutant.

## Non-blocking notes

Note: isolation: For non-isolated product dimensions (`D1`, `D2`, `D4`, `D7`, `D8`, `D10`, `D12`, `D17`; 26 of 45 product seats), `workdir(seat)` returns the shared `prep.exportDir` for both seat A and twin. Because twins run in a second pass after seat A finishes, seat A's `REPORT.md` and harnesses are already on disk beside the twin; independence rests on the prompt wall rather than filesystem isolation (unlike `ISOLATED` dims `D0`, `D3`, `D9`, `D14`, `D15`, `D16`).

Note: owner-only-defense-in-depth: `load_reports_dir()` reads `*/*/REPORT.json` including `DX0/*/REPORT.json` if present on disk into memory before filtering by `pair`. `refuse_owner_only` rejects any `pair` naming `DX0` before `load_reports_inputs` runs, so no leak occurred, but skipping `owner_only(scopes)` directories during directory globbing is safer.

Note: cli-inputs: `load_reports_inputs()` silently ignores flat `--reports <file>` paths not shaped `<dim>/<key>/REPORT.json`. `join_reports` uses `tail.isdigit()`, accepting `D0-s1-071` (3 digits); `audit-find.js` uses `Number(tail)`, accepting `D1-s1-71.0` if bypassing the schema regex (repro: `rejected: []`).

Note: docs: `dev/audit/README.md` line 44 nests `ledger` inside `estimate (...)`; `ledger` is a sibling subcommand (`finder_overlap.py ledger`). Existing compressed policy sections (`Lessons`, `Closure`, `Production share`, `thread_factor`, `Rounds 1-3`, `D14 P2 sweep`, instrument defect rule) preserve their substantive rules and fit the budget (`276/321` lines, `~5991/6059` tokens).

Note: heavy-checks: Light local seat; `tests/entities.py`, `prepr.sh`, `stress.py`, and `tests/run.sh` were not run and remain for CI/full lane.

## Independent checks run at 237e2364465bef1a012073abacf400a982c26bd3

- `python3 -I tools/audit/seat/finder_overlap.py --self-test` -> `finder_overlap self-test: ok (with mutants)` (29 mutants killed)
- `node tools/policy/check-wave-script.mjs` -> `335 passed, 0 failed`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins`
- `node tools/policy/policy_lint.mjs --budgets` -> ok (`dev/audit/README.md`: 276/321 lines, ~5991/6059 tokens)
- `node tools/policy/brief_lint.mjs` -> `TOTAL: 0 error(s) across 43 file(s)` (`CARRY ok`, `CONTROL ok`, `PLAYBOOK ok`, `REPIN ok`)
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok`
- `python3 -I tools/audit/seat/selftest_wiring.py --check` -> `182 self-testing, 182 wired, 0 unwired`, `5 control(s) ... 0 without one`, `0 index gap(s)`
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `0 refused`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `0 refused`
- `python3 -I tools/audit/seat/finder_overlap.py ledger --scopes dev/audit/config/scopes.json --tokens <state>/scorecard/tokens.tsv --since 2026-12-21T15:14:23Z` -> matches body exactly (`public 76 (product 45, single 31), owner_only 5, total 81`; `public 121 (product 90, single 31), owner_only 5, total 126 (+45 twin seats)`; `unread (0 finder rows in ledger window; window_rows=80, classes=local,orchestrator, cloud_rows=0)`)
- Additional checks verified: round 12 null control dispatches 0 twins (`paired: false`); round 13 dispatches 45 twins (`paired: true`), keeps `D1` `M1` coverage universe un-doubled (`1` vs `1`), reverses multi-step order on same model (`D0-s1`: `M1,M2,M3` vs `M3,M2,M1`), forwards twin leads (`raised_by: "D1-s1-twin"`).

## Independent planted mutants (isolated temp copies; worktree clean)

- Mutant A (`finder_overlap.py`: drop `e.get("owner_only") is not True` in `paired_dims`): KILLED (`FAIL seat: owner-only dimension is never paired even if asked`)
- Mutant B (`finder_overlap.py`: drop `"reversed"` brief order for same model): KILLED (`FAIL seat: one model uses a reordered brief for the twin`)
- Mutant C (`audit-find.js`: `round >= 13` -> `round >= 14`): KILLED (R13 twin count drops from 45 to 0)
- Mutant D (`audit-find.js`: drop `owner_only !== true` in `pairedDimsOf`): `pairedDimsOf(scopes, ["DX0"])` admits `"DX0"` (while `DX0` still absent from `PUBLIC`/`SEATS` so 0 twins dispatched)
- Mutant E (`audit-find.js`: drop twin id `71..99` range check): `D1-s1-twin` returning `D1-s1-01` accepted (`rejected: []`)

RESULT head=237e2364465bef1a012073abacf400a982c26bd3
RESULT verdict=blocked
RESULT class=code-defect
RESULT blocking_findings=4
RESULT checks_failed=0
RESULT mutants_killed=4
