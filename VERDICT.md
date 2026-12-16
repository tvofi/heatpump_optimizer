Fix review: merge 28755e163292187fde88c45c4a5a1e56578cff65

bus-nonce: bb1e321ff18055e1613a44dd72bed213

## Evidence

- Round 1 (first review of #4315), measured at head 28755e163292187fde88c45c4a5a1e56578cff65, merge base 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723. The diff touches tools/policy/field_coverage.mjs and dev/programme/delivery/4315.md only, so no custom_components/ or www/ path, no D12 axis and no golden moves. VERSION, the manifest, the RELEASE_NOTES heading and both claim files are byte-identical to the base.
- Merge with origin/main: `git merge-tree --write-tree origin/main 28755e163292187fde88c45c4a5a1e56578cff65` exits 0, with no conflict (ev/merge-tree.txt).
- CI: `merge_train.py classify 28755e163292187fde88c45c4a5a1e56578cff65 --pr 4315` prints `GREEN 28755e163292187fde88c45c4a5a1e56578cff65 pending: none red: none` (rc 0). The packet's one red, `tests / nightly-status`, is outside the `owed-reds` set, so it is owed no `## Red checks` answer. The body's `none` stands.
- Mutation proof (step 1): reverting the substitution `cuts=(json.loads(sys.argv[1]),)+tuple(R.COST_CUTS[1:])` to the base's `cuts=(json.loads(sys.argv[1]),)` makes `node tools/policy/field_coverage.mjs --self-test` fail with rc 1. It prints `FAIL replay_cuts: a second synthetic cut leaves the unperturbed first cut green` (ev/mutant1-selftest.txt). The fixed head's self-test is ok, rc 0 (ev/selftest-head.txt).
- Mutant 2 (my own): dropping the `${prelude}` injection survives (rc 0, ev/mutant2-selftest.txt). The prelude is a self-test hook whose production default is the empty string, so its deletion changes no production verdict. Mutant 1 being killed shows the prelude is applied, since without it the doctored second cut would not exist. Mutant 2 is not a vacuous pin.
- `vacuous_probe.py` (proto/vacuous-probe) prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt).
- Null control (step 3), re-taken. At the merge base, `node tools/policy/field_coverage.mjs --only replay_cuts` prints `RESULT read=5 ignored=1 declared_none=0 blind=0 dead=0 refused=0` and `FIELD COVERAGE ok` (ev/null-base.txt). At the head it prints the same (ev/only-replay-head.txt). In the head's self-test, the emptied-evidence leg reads red both with and without the fix.
- The defect figure, re-taken at the spike head d1848e39fa6d8263e7a9127c7778d04bbed19587 (two synthetic cuts) (ev/spike.txt).
  - The base grader prints `REFUSED replay_cuts: the first cut of tests/replay.py COST_CUTS, unperturbed, is already red`.
  - With this head's grader copied in, the unperturbed cut is measured. `evidence` reads BLIND, as the body states, and the body attributes that to the spike's hand-retired table, not p2's. I did not re-derive that attribution: p2 owns it and re-runs the arm at its own head.
- Gate scope: `python3 tests/closure.py select --diff 9c6f6d93eb` prints `MODE: SCOPED -- 1 script(s) run, 40 scoped out.` (ev/closure-select.txt). For the selected `tests/entities.py` and for `tests/structure.py` I cite CI's `gate` success at this head and do not re-quote the body's `ALL 3107 ENTITY CHECKS PASSED`, which I did not re-derive here; my local entities.py run did not finish within the seat window.
- Class (step 6): the body names its enumeration rule (`grep -n "cycle_cost\|cpu_ratio\|fallback" tests/replay.py`) and dispositions every seam it returns to p2. This diff touches the grader's verdict only, which is a one-seam change.
- Forward-carry (step 10): the p2 carry names a split part the approved plan names, which is fixer.md's own-group exception (lines 293-295). `carry_audit` at the head resolves it on origin/handoff/audit-r11-roster.
- No actuator write and no budget, closure, INERT, golden or archscore figure moves (steps 14 and 16 are n/a).
