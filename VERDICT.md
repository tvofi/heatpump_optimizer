Fix review: merge e3bf280a423fc896624461c0c541327110ed608e

bus-nonce: abf5513e19864ff55a39192aebaa86ed

## Scope

Round 1, full review at head e3bf280a42 (merge base 180f1b4eed). The diff is test-only: `tests/guard_pins.py` (new `R11-MUTPIN-sysid` section, `_sidA1_run` split), 33 new ledger rows under `tests/mutation_ledger/{killed_by,survivor_triage}/sysid.py/`, 7 sysid.py rows retired from `tests/mutation_survivors.json`, and the delivery row. No line under `custom_components/` changes. Role contracts on main are unchanged since the merge base (the diff of `dev/governance/roles/` is empty).

## Evidence

- RESULT mutation proof (step 1), re-driven by this seat: `mutant_run.py --spec ev/spec_pinned.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` builds each mutant from `mutation_table.inventory([sysid.py])` for the 26 anchors of the PR's `killed_by/sysid.py/` rows. It prints `SURVIVED NULL`, 30 KILLED and 3 SURVIVED, rc 0 (ev/mutant_run_pinned.txt). The 3 survivors are the declared equivalent second mutants on shared anchors: f030484a `sigma2 >= 0.0`, 9174794d `excursion >= 1e-9` and 0eeb79b8 `/ ua >= 0.10`. Their sibling mutants are KILLED.
- RESULT each kill is its own check's: ev/percheck.py execs each mutated sysid.py in place and runs `_sidM_pins()` (ev/percheck.txt). Each of the 25 new kills fails exactly the check its anchor names. The 5 drained GUARD_OFF mutants fail no new check (d2773033 fails 8ea824b2's); the full-script driver kills all 5 through earlier guard_pins checks. The 8 triaged mutants and the 3 shared-anchor equivalents fail none.
- RESULT triaged equivalents: `mutant_run.py --spec ev/spec_triaged.json` gives SURVIVED NULL plus 8 SURVIVED (ev/mutant_run_triaged.txt). I checked each `survivor_triage` argument against sysid.py at the head. 6d84603f and 79ab3a2f hold because `len(rows) < 5` returns first. b175344d and e0931a59 hold because the solution has length 4 with drift set, or length 2 on the `a[:, :2]` fallback with drift None. e3918152 holds because subtracting a 0.0 product is an identity. 440ee7e3#3 holds because abort sets PHASE_ABORTED, so execution falls through to step()'s final `return None`. 036bc6d8's argument is a measured walk that I did not re-run.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 479 GUARD PIN CHECKS PASSED` under each kernel, then `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels-guard_pins.txt). This is the null control: every new check passes on the unmutated head.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. No pinned test can pass with a fix reverted, because there is no production fix. The pins are new kills on unchanged code.
- RESULT figures: sysid.py UNPINNED goes 41 at the merge base to 0 at the head; all modules go 889 to 848 (−41); `mutation_survivors.json` sysid.py rows go 7 to 0 (ev/figures-unpinned.txt). Kill rate: 30 killed and 11 equivalent of 41 sites. `closure.py select` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`. `structure.py` prints `STRUCTURE RATCHET PASSED`. I did not finish `entities.py` and `doc_claims.py` locally; I cite CI's `gate` success at this head for them.
- RESULT steps 4-5: no file under `tests/golden/` and no claim file, `VERSION`, manifest or `RELEASE_NOTES.md` is in the three-dot diff.
- RESULT step 6 / D12: the matrix in the body says "every axis unchanged". That holds: sysid.py is byte-identical, so no D12 row is reachable by this diff.
- RESULT step 10 carry: the body's `Carry: R11-MUTATION-SURVIVOR-ROUTING` (item 67e826d0) is in that group's entry of `dev/programme/rosters/wave-r11-groups.json` on origin/handoff/audit-r11-roster.
- RESULT step 13: `git merge-tree --write-tree origin/main e3bf280a42` exits 0 (ev/merge-tree.txt).
- RESULT CI / step 11: `merge_train.py classify e3bf280a… --pr 4156` prints `GREEN e3bf280a423fc896624461c0c541327110ed608e pending: none red: none` (ev/classify.txt). The one red at the head, `tests / nightly-status`, is not in `merge_train.py owed-reds` (ev/owed-reds.txt), so no `## Red checks` answer is owed. The review packet could not read the live head because GraphQL is refused here (`head-ready` refusal). I read the head over REST instead: `pulls/4156` `.head.sha` = e3bf280a42.

## Findings

- Note: figure-stale: the body's all-module count "base 982 → head 941" was measured at an older base. At this head's merge base 180f1b4eed the same command prints 889 → 848; the −41 delta and the sysid.py 41 → 0 are unchanged. Carry: dismissed: paperwork, the delta and sysid.py figures re-derive
- Note: figure-miscount: the body says equivalents are "9 under 7 survivor_triage anchors, 2 under killed_by anchors". The 7 triage anchors hold 8 mutants (036bc6d8 ×2 plus 6), and three shared-anchor equivalents sit under `killed_by` (f030484a, 9174794d, 0eeb79b8), as the body's own head section says. The total of 11 is right. Carry: dismissed: paperwork, total re-derives
- Note: carry-control-missing: the forward-carry to R11-MUTATION-SURVIVOR-ROUTING states the problem but no control to re-establish it. A control would be a per-site re-drive of 9174794d `excursion >= 1e-9`, which `pin_reverification` should print as PIN NOT REPRODUCED. Carry: R11-MUTATION-SURVIVOR-ROUTING
- Residual: 9174794d's second mutant (`excursion >= 1e-9`) is dispositioned equivalent by argument only; its ledger reason says "no input constructing it was found, and none was searched for". The 036bc6d8 analogy covers a solved coefficient, and `excursion` here is likewise a range less a solved drift ramp. A per-mutant verdict on a shared anchor should carry a measured search or a stated residual. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Friction

none
