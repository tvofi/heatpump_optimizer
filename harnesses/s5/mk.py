import json
P = "tools/audit/seat/mutant_run.py"
e = {
 "id": "D5-s5-01", "seat": "s5", "vote": "verify", "severity": "medium",
 "severity_note": "Earned by the LINE_REVERT unit alone; the other units are low. Silent consequence: diff mode (and the report-only prepr step) exits 0 and prints no survivor while the fix, reverted, still passes the killing command, because no other mutant on the line reproduces the old string. Bounded: the required --probe proof refuses the undrawn mutant loudly (rc 2) and hand mutation is the workaround; history shows 0 production code lines of this shape, the hits are under tools/.",
 "finder_number": "11 units; 2 of 2 same-length swaps draw no LINE_REVERT (0 perturbed)",
 "my_number": "10 of 11 units contradicted by execution (f58b20f91e is an undefined term, not a false statement); CLI: 5 of 5 same-length-swap cases draw no LINE_REVERT (strong-test case included), 2 of 2 different-length controls draw it; on 3 of them the reverted fix passes the test while the run exits 0 with empty output (return, assignment, call argument). History: 66 of 3144 1:1 pairs in 1500 non-merge .py commits (65 tools/, 1 production, that one a docstring line).",
 "metric_definition": "per case: LINE_REVERT listed by --list; run rc; rc of the test on the base (reverted) file. Per unit: the executed behaviour that decides the quoted text.",
 "method": "temp git repos, two commits, the tool's own CLI with --root: --diff base...HEAD --list, the same without --list, and --probe --mutant; functions imported and driven for the other units; changed_lines/_code of the real module over repository history (read only).",
 "rerun": {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py mutant_masked_fix [--perturb]", "result": "2 (load1 3.32, thread_factor 1.00)", "perturbation_result": "0 (load1 3.32, thread_factor 1.00)"},
 "attacks": [
  {"attack": "another mutant on the same line covers the lost revert", "outcome": "no. return: only RETURN_DEL; assignment: only STMT_DEL; call argument: RETURN_DEL and CONST_SWAP keep the new string. All killed by a test that does not pin the value, which the reverted fix also passes. The guard case had GUARD_OFF only and a test that did catch the revert."},
  {"attack": "harness-only path", "outcome": "no: reproduced through the CLI, not only _revert_mutants"},
  {"attack": "the mandatory proof path is also silent", "outcome": "no: --probe refuses 'not a mutant this diff draws', rc 2"},
  {"attack": "CI covers it", "outcome": "tests/mutation_table.py operators edit no string literal (read, not run) and prepr runs mutant_run --report-only"},
  {"attack": "exposure", "outcome": "rare: 2.1 percent of 1:1 pairs in history, none of them production code"}],
 "sentences_total": 11, "sentences_false": 10,
 "sentences_not_confirmed": [
  {"where": P + ":345", "quote": "MUTANT_RUN_TIMEOUT_S, the overlay's", "why": "the variable is honoured (9 gives 9.0); 'the overlay' is undefined (C5/C2), no executed check contradicts the text"},
  {"where": P + ":2", "quote": "`elif cond:` becomes `if False:`", "why": "sub-sentence only: the tool writes 'elif False:', a reader is not misled; the unit is false on other sentences"}],
 "still_at_main": True, "kind": "both", "owner_module": P, "seam_rule_ok": True, "duplicate_of": None,
 "harness": ["out/h_01.py", "out/h_01_units.py", "out/h_01_history.py"],
 "not_checked": ["tool --self-test", "seam_rule command ledger_m4.py --only mutant_run.py run not repeated; its TSV rows were read", "history scan is one shape (string swap, masked code equal) on baseline ancestry only"]}
json.dump([e], open("out/medium.json", "w"), indent=1)
