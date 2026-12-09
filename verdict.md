Fix review: merge c6e7f4b2fe383bf86fa8d2b29772e8ba6cb78a2e

bus-nonce: 93bb96ed8d2be5807accef6709599585

## Summary

This is round 3, a delta over the reviewed head 79812ef908 (merge verdict). `review_carry.py` prints FRESH-REVIEW because 3f9578b0de is not the automatic merge of its parents. So I compared the PR's own three-dot diff at both heads. The delta has four parts:
- the `_topology_pins()` comments now cite the current topology.py lines (766 … 1037), which resolves the previous verdict's only note;
- three `killed_by` records (`_sensor_gap_lines GUARD_OFF e757547d`, `looks_like_pulse_power GUARD_OFF 624a2695`, `render_text_summary GUARD_OFF 75061fb1`) left the PR's diff because main now carries them (`11409a606b ci: record nightly kills`);
- `tests/mutation_survivors.json` deletes 5 topology rows instead of 2, because main brought 3 more, and each deleted row has its `killed_by` or `equivalent` record in this diff;
- `dev/programme/delivery/4146.md` is new.

topology.py and tariff.py are byte-identical between the two heads. The PR changes no `custom_components/` line, and the head's `custom_components/` tree matches origin/main. Nothing widens the scope.

## Evidence

- RESULT classify: `GREEN c6e7f4b2fe383bf86fa8d2b29772e8ba6cb78a2e pending: none red: none` (ev/classify.txt). The packet's digest shows `tests / nightly-status` failing. That check is not in the `owed-reds` set (ev/owed-reds.txt), so it is owed no answer.
- RESULT merge-tree: `git merge-tree --write-tree origin/main c6e7f4b2fe` rc=0 (ev/merge-tree.txt).
- RESULT guard_pins at head: `ALL 575 GUARD PIN CHECKS PASSED`, rc 0, and all 7 `R11-MUTPIN-topology` checks pass (ev/guard_pins_head.txt).
- RESULT null control: main's `tests/guard_pins.py` on this tree prints `ALL 568 GUARD PIN CHECKS PASSED`. 575 − 568 = 7 = this PR's checks, matching the body (ev/null_control_main_guard_pins.txt).
- RESULT mutation proof, re-taken at this head: I applied all 9 pinned mutants (766, 769, 812, 833, 873, 1037 GUARD_OFF; 915 GUARD_OFF plus a CMP_BOUND on each operand). Each one took guard_pins to rc 1, and the FAIL lines are the checks the body names for that mutant. The tree was restored clean after each run (ev/mutants.txt).
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT figures at head (ev/figures.txt):
  - 0 UNPINNED topology.py sites under each of GUARD_OFF, CMP_BOUND, RETURN_DEL, BOOLOP and CLAMP_DROP;
  - topology survivor rows: 5 at the merge base d6da72aa8c, 0 at head;
  - `STRUCTURE RATCHET PASSED`;
  - `MODE: SCOPED -- 3 script(s) run, 37 scoped out`;
  - `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- RESULT role contracts: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty. VERSION, the manifest, RELEASE_NOTES and goldens are untouched.
- RESULT D12: the PR changes no `custom_components/` or `www/` line, so no axis is reached. The matrix carried from the previous verdict stands.
- Note: paperwork: the body's opening bullets still cite topology.py line numbers from before main's +40 shift (726, 793, 997, 848 for current 766, 833, 1037, 888). Anchors are by hash, so no check depends on these numbers.
