Fix review: blocked c8d0f60023de853937b3fe07c6da70c29bc6edd6 correctness: a triaged equivalent hides a live survivor on the same line, and the router refuses mutation_table.py's own stdout

bus-nonce: 2358b4b2f92c072c067b8868d7a1f6de
pending-ci: gate

First review round at this head, by this seat.

## Block

Harness: `ev/producer_probe.py <checkout>`, built by this reviewer (the PR names no finder's harness). It drives the head's router over inputs in the shapes the producers print; output in `ev/producer_probe.txt`.

1. **A live survivor is dropped silently (rc 0).** `parse_text` stores a `[triaged equivalent]` row as `file:line` without the operator, and `_enrich_and_classify` drops every record on that line. With `a.py:2 GUARD_OFF` and `a.py:2 CMP_BOUND` both LIVES and only CMP_BOUND triaged, the router reports `active_survivors: 0`; with neither triaged it reports 2. The driver triages per site (`survivor_gaps`), so GUARD_OFF is still a gap there. One `if` line yielding GUARD_OFF, BOOLOP and CMP_BOUND is the ordinary case. Fix: key the triaged set by file, line and operator, with a self-test holding two operators on one line.
2. **The advertised `mutation_table.py` text input is refused.** The real stdout of CI's mutation job 158269738454 (`ev/real_table_stdout.txt`) exits 2 with three MALFORMED lines: the `MUTATION TABLE -- scope` header, the scope line and the `MUTATION TABLE PASSED` verdict. A table with rows also fails on `N mutant(s) over`, `  SKIP  <site>` and `MUTATION TABLE BREACHED`. The self-test never sees this because its `clean.txt` is hand-written without them. `--warn-malformed` gets past it only by giving up the fail-closed guarantee. The same holds for `FORKCAP` and `HAND-OWED` lines of `mutant_run.py --diff`. Fix: accept the lines the producers print, and test on captured producer output.
3. **A ledger-equivalent site is not excluded from `mutant_run.py --diff` input.** That format carries the mutated line; the router stores it as `old` and compares it with the ledger's original line, so the match always fails. The same site is dropped as `equivalent` from `survivors.txt` and kept from `SURVIVED ... GUARD_OFF  if False:`. The brief then also shows the mutated line as the source line. The body claims this exclusion without a format limit.
4. **A stale line record is kept.** `a.py:4 GUARD_OFF`, where line 4 has no GUARD_OFF site, is emitted as active; only a line past the end of the file is dropped. The body claims stale line records are excluded. For an operator in `mutation_table.LISTED`, a missing site on that line is stale.

The self-test also leaves 157 surviving line mutants of this file (list below in Evidence), among them guards on the ledger and stale paths (lines 245, 249, 262, 264, 288, 313 to 321). The tests for items 1 to 4 should reach these; answer the rest in the body.

## Evidence

- RESULT body mutants: all four named mutants fail the self-test with the counts the body gives (2, 2, 2 and 1 failed). `ev/body_mutants.txt`.
- RESULT line mutants: `mutant_run.py --diff origin/main...HEAD --path tools/audit/seat/mutant_router.py --cmd <self-test>` drew 484 mutants, 157 output lines in `ev/mutants.txt`. The operators listed there include GUARD_OFF, RETURN_DEL, CMP_BOUND, CALL_DEL, CONST_SWAP and STMT_DEL.
- RESULT figures re-derived at this head: self-test 15 checks, 0 failed; 148/457 shown over 40 modules; selftest_wiring 175/175, 0 unwired; selftest_scope 185 checks, 0 failed; tmp_paths 0 refused; structure ratchet passed; doc_claims 476 passed; ci_predict no red.
- RESULT figure not reproduced: the body quotes `closure.py select` as SCOPED with 3 scripts; at this head it prints MODE: FULL, because `tools/ci/selftest_closures.json` changed. `ev/closure_select.txt`.
- Not re-derived: the base-side selftest_wiring figures (174 wired, then 1 unwired).
- Merge: `git merge-tree --write-tree origin/main c8d0f60023de853937b3fe07c6da70c29bc6edd6` exits 0. VERSION, release notes, golden fixtures and `custom_components/` are untouched, so env_drift and the kernel matrix do not apply.
- CI: classify prints WAIT, pending gate, red none. The gate was cancelled in the drain and is not part of this block. The stand-in result `ciproxy/4848-c8d0f600` reads FAIL, not PASS: one stress.py timing check (69.49x against a 68.54x budget) and `owner-only-launcher` under load (rc 0 alone). Neither is in this diff's reach by its description, and neither is a ground for this block.
