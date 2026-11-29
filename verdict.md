Fix review: blocked 8e2ac9d31c83ab80b904ad225d9913d4dff698c0 mutation-survivors: gate() exit status and FULL exec untested (X3 X4), run() failure exits (X1 X2 X5) on the new scoped path

bus-nonce: 6c0300b677550424faf28370d3997f8f

Round 1 (first review; full scope).

## Block

- `tests/case_select.py` `gate`, new in this PR: two mutants of its two load-bearing lines survive `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test` (`PASSED (55 checks)` for each):
  - X4: `return run(script, ids, key=line)` changed to `run(...); return 0`. Every scoped run of `features.py`/`entities.py` then exits 0 whatever its FAIL lines say. `tests/run.sh` `run_always` decides by exit status (`leased "$@" || rc=$?; [ "$rc" -eq 0 ] || word=FAILED`), so a scoped CI run with failing checks would report as passed.
  - X3: the FULL path `os.execv(sys.executable, [sys.executable, script])` changed to `return 0`. Every FULL plan on a scoped pull-request run (a changed `tests/harness.py`, `tests/hastub/`, the table, a header or blob mismatch, an opaque span) then runs nothing and passes. The body's "On FULL it prints the line and execs `python3 <script>`" is a claim that no check tests.
- `run()` (P1 text, which this PR makes the scoped CI exit path): X1 (a raising span `return 1` changed to `return 0`), X2 (a non-int `SystemExit` mapped to 0) and X5 (`SystemExit` always 0, so `sys.exit(R.close(...))` of a failing plan exits 0) also survive. The only exit-status check, "runner equivalence: ... exit status included", compares a passing fixture (rc 0 == 0).
- Owed: self-test checks that drive a fixture with one failing check (a) through `run --plan` and (b) through `gate` with a scoped plan and with a FULL plan. Each asserts a non-zero exit, and the FULL case also asserts output equal to `python3 <fixture>`. Then rerun `case_select_p2_mutants.py` with X1 to X5 added. The mutants, exact substitutions and outputs are in `ev/own_mutants.txt`.

## Findings

- Follow-up: the recorder's `files` for a span holds only the argv paths of the subprocesses it starts, never what the child reads. features.py's span "v4.0.4 — the quarter snap and DST windows, under a real timezone" (63 s) runs `tests/dst_checks.py`, which imports at least 14 `heatpump_optimizer` modules. Its recorded files hold no `custom_components/` path (`ev/dst_span_files.txt`). It is not under-selected at this head: for each single `custom_components/` file the table holds (112 for features.py, 125 for entities.py), the fraction-0 plan includes every subprocess-spawning span, which the forward closure pulls in through wide producers (`ev/subprocess_seam.txt`, `ev/probe3.py`; `ev/probe2.py` gives the 14 modules 252 of 252). This conforms to design 25fa1f76 (d), argv paths only. Any narrowing of producer width (P3 re-recording, a narrower static rule) can drop the span on a diff its child reads. Control: `ev/probe3.py`, with expected output `worst ... None`, against the DST span's recorded `files` lacking every module that `tests/dst_checks.py` imports. Re-measure by rerunning probe3 at P3's merge base after each table re-record. The outer gate's strace closure (`closure.py` `DRIVEN_BY_OTHERS`) already covers the child at script level, so it can supply the span's files. Carry: R11-CI-CASE-SELECT-P3

## Evidence

- Head measured: 8e2ac9d31c83ab80b904ad225d9913d4dff698c0 (`ev/HEAD.txt`), the body's `## Head`. Merge base 1059c04a8b693920217315c9ca6d52fd6fc25990. The role-contract diff between merge base and origin/main is empty.
- RESULT self-test: `CASE-SELECT SELF-TEST: PASSED (55 checks)` (`ev/selftest.txt`), matching the body.
- RESULT mutation proof (body's harness): `python3 dev/audit/harnesses/case_select_p2_mutants.py` gives `RESULT survivors=0`, M0 PASS and M1 to M26 each KILLED by its named check (`ev/mutants.txt`), matching the body.
- RESULT reviewer mutants: X1 to X5 SURVIVED (`ev/own_mutants.txt`), the block above.
- Merges with main: `git merge-tree --write-tree origin/main 8e2ac9d3...` exit 0, tree abca2abc, origin/main e041ac24 (`ev/merge-tree.txt`).
- Cheap figures re-run at the head: `tests/structure.py` STRUCTURE RATCHET PASSED; `tests/comment_ratchet.py` OK; `bash -n tests/run.sh` OK; `tools/ci/shards.py --self-test` 28 checks, 0 failed.
- `VERSION`, `custom_components/`, `RELEASE_NOTES.md` and `tests/golden/` are untouched in the three-dot diff. Neither claim file is touched, so step 4 is vacuous.
- Fail-safe list against design 25fa1f76 "Fail-safe: FULL for the script": every arm is present in `plan`. `e["header"]` is not read by `plan`. Its only header-only files are the four `tests/hastub/**/__init__.py`, which are already FULL triggers.
- Not re-derived: the body's measurement-table seconds (`case_select_p2_measure.py prs`), the 200-pin static replay, the dynamic replay `RESULT KILLED=5 ...` and the recorder-overhead percentages. These are heavy runs I did not repeat, so they are taken as the fixer's.
- Finder's harness: none named (review packet). This is a CI-tooling design part, and the fixer's mutant driver is the committed harness.
- CI at this head: `merge_train.py classify ... --pr 3958` read `WAIT ... pending: gate red: none` on every poll from 04:19 to 04:35 UTC (`ev/classify.log`). At that time `tests / closures` was in progress, and `tests / fast (3.14)` 1/4 to 4/4 were success. The body predicted a `fast` red, which did not happen. The verdict is blocked on code, so it does not wait for CI.

## Red checks

- `gate` (run 46221491750) concluded failure at 03:44Z, while `classify` reads `gate` as pending with no red, so whether it is owed is unsettled at this head. It is noted, not answered. `tests / nightly-status` failure is outside `merge_train.py owed-reds` and is owed nothing.
