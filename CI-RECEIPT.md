PR: #0
Head: dc0f4bebd541a35b07770750ce02df996fd40266
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Status: PASS
Gate-Status: PASS
Gate-Checks: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / mutation
Mutation-Check: mutation_table.py --base 5316ce35843dce194572cc44c6ccf5796ab4b40a PASS
Golden-Ref: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Checks: tests/structure.py, tests/closure.py no-copies, tests/guard_pins.py, tests/mutation_table.py --scope changed --base 5316ce35843dce194572cc44c6ccf5796ab4b40a --max 0, tests/features_actuation.py

## Scoped CI Receipt (`r12-post1500-w3-ci-carry-actuation-p3`)

- Branch: `refs/heads/handoff/r12-carry-actuation-feedback-p3`
- Head: `dc0f4bebd541a35b07770750ce02df996fd40266`
- Base: `5316ce35843dce194572cc44c6ccf5796ab4b40a` (`origin/main`, merge-base `5316ce35843dce194572cc44c6ccf5796ab4b40a`)
- Generated: `2026-12-28T19:26:00Z`
- Verdict: `PASS` (5 of 5 requested checks passed, 0 failed)
- Closure select (`tests/closure.py select --diff 5316ce35843dce194572cc44c6ccf5796ab4b40a`): `MODE: SCOPED -- 34 script(s) run, 10 scoped out.` (13 changed files)

## Check Results

| Check | Command | Exit Code | Verbatim Tally | Log |
|---|---|---|---|---|
| `tests/structure.py` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `STRUCTURE RATCHET PASSED` (`max_class_loc 6558<=6558`, `max_method_loc 333<=333`, `seam_cut_total 398<=398`, `unloaded_package_imports 0<=0`) | `logs/structure.log` |
| `tests/closure.py no-copies` | `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `tests/guard_pins.py` | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | `0` | `ALL 661 GUARD PIN CHECKS PASSED` | `logs/guard_pins.log` |
| `tests/mutation_table.py` | `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 5316ce35843dce194572cc44c6ccf5796ab4b40a --max 0` | `0` | `247 unpinned site(s) of 11830 candidate sites, 247 at the ratchet base 5316ce35843dce194572cc44c6ccf5796ab4b40a`; `MUTATION TABLE PASSED (empty pool)` | `logs/mutation_table.log` |
| `tests/features_actuation.py` | `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=5316ce35843dce194572cc44c6ccf5796ab4b40a python3 tests/features_actuation.py` | `0` | `ALL 652 FEATURE CHECKS (ACTUATION SEAM) PASSED` (elapsed `536s`) | `logs/features_actuation.log` |
