Fix review: merge 161aeadf7ce5f0a3d7fcedcfa6d4fe70f1da3dac
pending-ci: gate

Group R12-MOVE-M6-SOLVE-FRAME, first review. Base of the review: batch D at 8846b9404fddc30afd8907abf46436edc0d83bc1, an ancestor of the head. Worktrees detached at both. The head was read again on origin before this was published and had not moved.

## Result

The move changes no plan, no published figure and no actuator write in any install compared. The harness is the reviewer's own, not the finder's: a move has no finder's harness.

| comparison, base against head | installs | result |
|---|---|---|
| D12 population, the pairwise cover of tests/generality_matrix.py, 8 h at 30 min | 73 | 0 differ |
| reviewer's pairwise cover of 20 solve inputs, 8 h at 15 min, and its 16 failing-solver rows again with the solver whole | 49 | 0 differ |
| full cross of zones, hot water, wood and valve | 300 | 0 differ |
| one real coordinator cycle, solve and actuation, every service call in order | 48 (149 calls) | 0 differ |
| tests/golden.py, default mode, run at each end | 57 | no drift at either end; both claim files unchanged |
| the branch's own r12_solve_frame_ab.py | 86 (105 log lines) | 0 differ |

The first three rows compare the dtype and bytes of arrays and the repr of every other result field but the solve time, plus the log lines, any attribute outside the dataclass, and the optimizer's own state after the solve (_space_avail, _dhw_requirement, _combi_dhw_fraction, _evaluations, _pv_surplus). That state answers the one change of order in the diff: on the hot-water path the objectives and the baseline are now built before the hot-water plan.

## Combination matrix of the reviewer's rows

- Zones and emitters: one, two; zone groups of one slab, three slabs, slab with direct. Hot water: none, tank, windows, legionella due, combi store. Valve: none, manual, smart_read, smart_write. Wood: none, tank, tank with coil. These four are crossed in full.
- Paired: second source, priced fuel; priced duty switches, duty legs; learned approach; space pinned on or off, hot water pinned on; space blocked, hot water blocked on a cold tank, off steps; flat and falling power caps; three price shapes; three climates; PV surplus; partly known prices; power tariff; half price weight; margins and room lifts; a solver that raises; part-load derate with humidity; flow-dependent COP; warm, cold and running start.
- Writes: one and two zones; no hot water, tank, combi; valve write on and off; full actuator set and switch only; the five modes. The four modes beside auto were run without the valve write, with the full actuator set.
- Optional sensors: present and absent in the D12 cover.
- Cooling: not a row. The solver plans no cooling; the package only reads and corrects a pump's cooling mode, which this diff does not touch.
- No setup is worse: every row is bit-identical, so the priced figure per row is identical too. The independent plant was not run, because equal schedules give it equal input.

## Controls

Eleven faults were planted in the head. The matrix columns count installs that moved; four plants were run against the section only.

| plant | 122 installs | tests/features_plan.py, frame section |
|---|---|---|
| space path bills the draw as shipped | 2 | 2 checks fail |
| tank caps dropped | 21 | 1 |
| reference tank left as measured | 6 | 1 |
| store flux dropped | 0; 15 of the 300 cross | 1 |
| fuel left out of the saving | 21 | 1 |
| settlement handed the bill with hot water | 7 | 0; tests/golden.py goes red |
| breach not stamped | 57 | 1 |
| always-hot tank left out of the baseline | not run | 1 |
| unpriced space not stamped | not run | 1 |
| hot water left out of the zone walk | not run | 1 |
| hot-water path bills the draw as shipped | not run | 1 |

The section was run by itself, with the statements it depends on (reason: first note). Unplanted, its seven checks pass.

## Other steps

- Money enumerator: 0 seams on the package; the five new plants read 1 each. tests/class_ratchet.py and tests/guard_pins.py exit 0.
- tests/structure.py: ratchet passed; every changed budget row goes down. Architecture score against the base: +5.2224, duplication_copies 2 to 1 in the scorer's count.
- Shape as designed: one _framed, no branch in it on which path runs, both callers through the lambda. tests/features_plan.py counts one call site for each of the nine steps.
- VERSION, manifest version, notes heading, goldens and claim files: untouched. No path of a box in the added lines.
- Processor time of the branch's harness, one run per end on a shared box: 354 s base, 373 s head; one half read 153 and 154 s, the other 201 and 219 s. One run cannot tell a cost of this size from noise.
- Not run here, left to the gate: tests/entities.py, tests/features.py, the stress lane, the mutation table. The stress reading the design asks for before the handoff was not seen by this review. The red history was not read. No pull request body was available, so its figures and carry lines are unchecked.

## Findings

- Note: coverage: non-blocking; at this head tests/features_plan.py stops with an AttributeError at line 10718 ('types.SimpleNamespace' object has no attribute 'builds'), before it reaches the frame section, so the seven new checks do not run in the suite. The base stops at the same line, with the same two combi checks failed before it (482 ok, 2 FAIL at both ends). The frame's checks count as run only on a head where batch D has repaired this. Carry: dismissed: batch D's own red, identical at the base and outside this diff
- Note: typing: non-blocking; tests/typing_ruler.py fails at both ends with the same count, one no-any-return error above the recorded 0. Carry: dismissed: batch D's own red, identical at the base and outside this diff
- Note: settlement-end: non-blocking; with a learned approach the space path bills the draw as received and replays the end state from the draw as shipped, so the saving settles another house than the one billed. It is so at the base too, and the design keeps it apart as part C, undecided. Handing the received draw to _replay_end_state moves deferred_energy_cost, predicted_savings and savings_percentage in 1 of 122 installs and no plan. Control: no other install moves. Carry: R12-SEAM-solver-tank-credit
