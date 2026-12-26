Fix review: merge f3f7484f443d7f6f6334566a8b8a60c41994b1c5

Adversarial delta review (round 2, light local seat) of `R12-OWNER-FINDER-PAIRS` at `f3f7484f443d7f6f6334566a8b8a60c41994b1c5` (delta `237e2364465bef1a012073abacf400a982c26bd3..f3f7484f443d7f6f6334566a8b8a60c41994b1c5`, 5 files, +170/-29; prior blocked verdict `edf64f75976e5d624660db6f8ba6b72d80c8ccee`; body `4ef05ac2acb4b3b1e8af01b2eb8049fdb060f52e`).

Mergeability: `git merge-tree --write-tree origin/main HEAD` exits 0 (`fc7d980a92cdd06ade14821f5d77b99c6e06078c`).
Guarded files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `*budgets.json`, `dev/governance/roles/`) vs merge-base `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`: empty.
Worktree status: clean (`git status --short` empty). `audit-find.js` CR count: 0.
Review gate reminder: policy text in `dev/audit/README.md` (and paired-finder wiring) still requires Opus review and `@tvofi` approval before merge.

## Prior blocking findings resolved

1. **Resolved — `.claude/workflows/audit-find.js` (`finder()`): `pair_models` forwards `model` to `agent(...)`.**
   - Computes `model` from `seat.modelB || pm.b` (twin) or `seat.modelA || pm.a` (seat A) when `paired`, trimmed; passes `{ ...(model ? { model } : {}), label: seat.id, schema: reportSchema }`.
   - Independently verified: distinct `{ a: "opus", b: "sonnet" }` forwards `opus`/`sonnet` and keeps normal brief/step order; same model `{ a: "opus", b: "opus" }` forwards `opus`/`opus` and reverses brief/step order; `default` forwards to paired `D1` and requested `ask_two: ["D5"]` while omitting `model` on unpaired `D5-s1`; whitespace-only names omit `model`; round 12 null control dispatches 0 twins and omits `model`.
   - Mutant (`...(model ? { model } : {}), label: seat.id` -> `label: seat.id`) killed by `check-wave-script.mjs` and independent Node repro.

2. **Resolved — `tools/audit/seat/finder_overlap.py` (`ledger_summary()`): strict `role == "finder"`, dimension validation, ambiguous `seat="-"` refused as `unread`.**
   - Filters strictly on `r.get("role") != "finder"`; rejects finder rows whose `dim` is not in `scopes` as `unread (finder row missing valid dimension)`; rejects non-`SEAT_RE` seat values on multi-seat public dimensions as `unread (ambiguous seat ...)` instead of collapsing onto `"-"` and double-counting.
   - Independently verified: `verifier`/`fixer`/`judge` rows carrying `dimension`/`seat` are ignored; missing/unknown dimensions (`""`, `"D14"` outside mini scopes) return `unread`; duplicate `seat="-"` rows on multi-seat `D0` return `unread`; multiple rows for one named seat aggregate without double-counting passes; round-12 ledger output matches body verbatim (`window_rows=80, classes=local,orchestrator, cloud_rows=0`).
   - Mutants (`strict_role`, `ambig_dash`) cleanly killed with `FAIL` in isolated mirrored temp copies (`--self-test --no-mutants`).

3. **Resolved — `tools/audit/seat/finder_overlap.py` (`parse_ask_pair()`, `main()`) and `tools/audit/seat/instruments/finder_overlap.py.md`.**
   - `parse_ask_pair()` splits comma-separated entries, trims whitespace, and returns exit 1 with `REFUSED` for empty tokens (`""`, `"D5,"`, `",D6"`), unknown tokens (`"BOGUS"`, `"_rule"`), product dimensions (`"D0"`), and `owner_only` dimensions (`"DX0"`, `"D5,DX0"`).
   - `--ask-pair D5,D6` and `--ask-pair "D5, D6"` both seat `66 pair(s), 10 single-finder seat(s)`.
   - `finder_overlap.py.md` updated to `--report-a ... --report-b ...` (CLI tested: parses without exit 2) and `33 mutants` (matching `--self-test`).
   - Mutants (`comma_split`, `refuse_unknown`) cleanly killed with `FAIL` in isolated mirrored temp copies (`--self-test --no-mutants`).

4. **Resolved — `.claude/workflows/audit-find.js` (intake): seat A / converted-lead id bounds (`01..70`) and duplicate rejection via `seenIds`.**
   - Validates exact `f.id === "${ownScope}-${tail}"` with `/^\d{2}$/` (`01..70` for non-twin seats and converted leads, `71..99` for twins) and rejects duplicates across seat A, twin, and converted leads using `seenIds`.
   - Independently verified (13 rejected, 6 accepted): rejects `D1-s1-00`, `D1-s1-71`, `D1-s1-71.0`, `D1-s1-071`, `D1-s1-x-01`, duplicate `D1-s1-01`, `D5-s1-71`, twin `D1-s1-70`, twin `D1-s1-100`, duplicate twin `D1-s1-71`, lead colliding with seat A `D1-s1-01`, lead `D1-s1-71`, and duplicate lead `D1-s1-51`; accepts `D1-s1-01`, `D1-s1-70`, `D5-s1-01`, twin `D1-s1-71`, twin `D1-s1-99`, and lead `D1-s1-51`.
   - Mutants (dropping seat-A `< TWIN_FROM`, dropping `seenIds` in main loop, dropping `seenIds` in leads loop) all killed.

5. **Resolved nit — `dev/audit/README.md:44`.**
   - `join`, `estimate`, and `ledger` now listed as sibling subcommands; file stays within budget (`276/321` lines, `5991/6059` tokens).

## Non-blocking notes

- Note: partial-pair-models: `{ "D1-s1": { a: "opus" } }` (with `b` omitted) passes `model: "opus"` to seat A, omits `model` on twin (runtime default), and keeps `sameModel = true` (reversed brief/step order).
- Note: carried-r1: non-isolated product dimensions (`D1`, `D2`, `D4`, `D7`, `D8`, `D10`, `D12`, `D17`) still share `prep.exportDir` between seat A and twin (prompt wall only); `load_reports_dir()` still globs `*/*/REPORT.json` before filtering (safe behind `refuse_owner_only`, but skipping `owner_only(scopes)` during globbing would add defense in depth); flat `--reports <file>` paths not shaped `<dim>/<key>/REPORT.json` are ignored; `join_reports` uses `tail.isdigit()` (so `D0-s1-071` passes Python `join`).
- Note: prompt-wording: `audit-find.js` twin prompt prose mentions `01..50` (primary findings) while intake allows `01..70` for seat A and converted leads (`51..70`); `seenIds` prevents collisions across all three.
- Note: heavy-checks: light local seat; `tests/entities.py`, `prepr.sh`, `tests/stress.py`, and `tests/run.sh` were not run and remain for CI/full lane.

## Verification at f3f7484f443d7f6f6334566a8b8a60c41994b1c5

- `python3 -I tools/audit/seat/finder_overlap.py --self-test` -> `finder_overlap self-test: ok (with mutants)` (33 mutants killed)
- `node tools/policy/check-wave-script.mjs` -> `341 passed, 0 failed`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins`
- `node tools/policy/policy_lint.mjs --budgets` -> ok (`dev/audit/README.md`: 276/321 lines, 5991/6059 tokens)
- `node tools/policy/brief_lint.mjs` -> `TOTAL: 0 error(s) across 43 file(s)` (`CARRY ok`, `CONTROL ok`, `PLAYBOOK ok`, `REPIN ok`)
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok`
- `python3 -I tools/audit/seat/selftest_wiring.py --check` -> `182 self-testing, 182 wired, 0 unwired`, `5 control(s) ... 0 without one`, `0 index gap(s)`
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `0 refused` (`2928 line(s) added since aa618b5ad146 judged`)
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `0 refused, 0 stale allow entries`
- `git merge-tree --write-tree origin/main HEAD` -> exit 0 (`fc7d980a92cdd06ade14821f5d77b99c6e06078c`)
- Body `4ef05ac2acb4b3b1e8af01b2eb8049fdb060f52e:BODY.md` verified against HEAD (`## Head` matches, counts and ledger output match verbatim).

## Independent checks and planted mutants

- `finder_overlap.py` (`ledger_summary`, `parse_ask_pair`, `join --report-a/--report-b`, real round-12 `tokens.tsv`): all passed.
- 4 isolated `finder_overlap.py` mutants (`strict_role`, `ambig_dash`, `comma_split`, `refuse_unknown`): all 4 killed cleanly (`FAIL ...`).
- `audit-find.js` Node repros (`pair_models` distinct/same/default/whitespace/ask_two/round-12 null, 13 rejected / 6 accepted intake IDs across seat A/twin/leads) + 3 mutants (`model` option, seat-A bound, leads `seenIds`): all passed/killed.

RESULT head=f3f7484f443d7f6f6334566a8b8a60c41994b1c5
RESULT verdict=merge
RESULT blocking_findings=0
RESULT checks_failed=0
RESULT mutants_killed=7
