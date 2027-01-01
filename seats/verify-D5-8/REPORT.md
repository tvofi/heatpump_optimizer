# verify-D5-8, round 13

Machine: 4-core Linux cloud container, Python 3.14. All numbers are counts. V1 outputs are in `out/v1/`, V2 in `out/`.

Scripts: `v1_rerun.sh` (finder's harnesses), `v2_bugs.py` (01 to 03), `v2_comments.py` (04 to 31), `packets.py` (the evidence read per unit), `sample30.py` (the ledger sample). `warn.py` is the partial WARNING count of D5-s8-05; its run ended on an import error.

## D5-s8-01: verify (low)

delivery_status.py --check --require-rows exits 0 EMPTY when git log cannot read the window

- My number: 4 of 4 windows exit 0; null (readable, one unrowed merge) exits 1
- Reproduced: 3 cells, 0 under --perturb, null exits 1; load1=1.58, thread_factor=1.000
- Metric: windows git log cannot read, of four, for which the real CLI with --require-rows exits 0
- Method: Finder's harness and --perturb re-run; then the unpatched CLI as a subprocess in throwaway repositories, with the stamp's flags and a fourth cell, GIT_DIR gone (v2_bugs.py 01).
- Attacks: Patched harness? The unpatched CLI fails open too. Reach: stamp.py is the only live caller; it passes a tag it has just read VERSION from and a HEAD it has resolved and compared with origin/main, so bad refs cannot come from it. What is left is a hand-run CLI or git failing between those reads and this one. A household meets nothing; a release could be stamped with unrowed merges only in that narrow case, hence low. Same root as unit 3 of D5-s8-19.
- Reachable: developer tool only; by hand yes, through stamp.py only when git itself fails mid-run
- Class: N-silent-zero
- Seam rule enumerates: partly: 4 line(s), finds stdout reads of subprocess.run in this file but not whether the status is checked

## D5-s8-02: verify (low)

cycle_lane.py's real_yields floor counts 0 multi-start starts; the documented floor would be red

- My number: 0 starts counted on all five labels; slack (got minus floor) 2, 3, 2, 2, 2
- Reproduced: 0 counted of 34 real starts; 34 under --perturb, where the worst cycle reads got=8 floor=13; load1=2.27, thread_factor=1.000
- Metric: calls of optimizer._lbfgsb_run, over the lane's five labels, whose caller is named _multi_start_minimize
- Method: Finder's harness and --perturb re-run; then the lane's own measure() on all five labels with pauses tallied by call site, and one production pause removed (v2_bugs.py 02).
- Attacks: One-label artefact? No, 0 on each of five labels. Test gap: deleting the GIL pause `_time_mod.sleep(0.002)` in custom_components/heatpump_optimizer/optimizer.py (_solve_with_dhw, line 5502) leaves the real_yields row green on all five labels (7/6, 9/7, 8/7, 7/6, 8/7); I read only that row, not the `yields` row or the rest of the suite. The documented floor is not met by production either, so the fix is the description or the count, not more pauses. Consequence: a small loss of GIL yielding could land unseen by this row; no household effect today. Same root as units 1 and 3 of D5-s8-21.
- Reachable: yes, run by tests/run.sh's fast lane; it measures through FakeHass, but the counts are of production solver calls
- Class: N-structure-blind
- Seam rule enumerates: yes for this file (4 lines: both name-keyed counters); it does not look at other tests

## D5-s8-03: verify (low)

coverage_ratchet's pragma cap misses 3 spellings coverage.py excludes; its comment says the patterns match

- My number: 4 of 6 uncounted (the finder's three and '# PRAGMA NO COVER'); the plain-comment null is neither excluded nor counted
- Reproduced: 3 of 5 spellings, 0 under --perturb, null 0; load1=1.58, thread_factor=1.000
- Metric: spellings, of six probed, that coverage 7.18.0 itself excludes from a module's statements and count_pragmas() does not count
- Method: Finder's harness and --perturb re-run; then the real coverage 7.18.0 run on a module with one statement per spelling, against count_pragmas() on the same file (v2_bugs.py 03).
- Attacks: Pinned literal instead of the package? The installed package behaves the same. Live today? 0 production lines use an uncounted spelling, so the cap is right now and the gap is latent: a mistyped or deliberate pragma would leave the denominator without moving the cap. Low. Same root as unit 4 of D5-s8-17.
- Reachable: latent: 0 occurrences in production at the baseline; a new line could use it
- Class: N-structure-blind
- Seam rule enumerates: yes (4 lines), it lists the pattern and its users

## D5-s8-04: verify (low)

tests/card.mjs: 53 of 1104 comment units contradict the code (C1/C2)

- My number: 47 of 53 units; own probes holding 3/3
- Reproduced: 53 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: two 'end of this file' placements, the 17.85 px against an 18 px ceiling, 'no recorded history' in a fixture that has none, 'two slots', 'only a key, never a graph' (positions are not a graph). Two sustained themes carry many units: 'both languages' where the card ships six, and the 92-unit margin that is now 52. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 53 recorded rows, so it cannot find a new false comment

## D5-s8-05: verify (low)

tests/config_flow_steps.py: 48 of 571 comment units contradict the code (C1/C2)

- My number: 40 of 48 units; own probes holding 2/2
- Reproduced: 48 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: three surfaces, 'every page' with a read-only page skipped, 'and one entry', the fee page, two dated measurements, the guard the note itself says it removes, 're-derives', 'derived set' that the test does derive. The example holds: a partial run (the run stopped on an import error under my wrapper) already logged 37 WARNING records from five modules, so 'the one WARNING' is false; the finder's 1666 was not reproduced. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 48 recorded rows, so it cannot find a new false comment

## D5-s8-06: verify (low)

tests/closure.py: 26 of 380 comment units contradict the code (C1/C2)

- My number: 25 of 27 units; own probes holding 4/4
- Reproduced: 27 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: The claim's 26 disagrees with its own evidence value and harness, both 27. Not counted: the 'PR 0' sequence and the phantom-test ordering note. Four units share one fact: merge_fastpath.py no longer reads inert_reads. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 27 recorded rows, so it cannot find a new false comment

## D5-s8-07: verify (low)

tests/mutation_table.py: 21 of 246 comment units contradict the code (C1/C2)

- My number: 19 of 21 units; own probes holding 2/2
- Reproduced: 21 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: the completeness docstring that explains its own forward direction, and a census dated to a named commit. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 21 recorded rows, so it cannot find a new false comment

## D5-s8-08: verify (low)

tests/doc_claims.py: 14 of 277 comment units contradict the code (C1/C2)

- My number: 14 of 17 units; own probes holding 2/2
- Reproduced: 17 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: The claim's 14 disagrees with its own evidence value and harness, both 17. My stricter count is 14 by a different route: three above/below, 'through the next key' and signature units dropped. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 17 recorded rows, so it cannot find a new false comment

## D5-s8-09: verify (low)

tests/replay.py: 13 of 251 comment units contradict the code (C1/C2)

- My number: 12 of 13 units; own probes holding 1/1
- Reproduced: 13 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: the units fallback the controls also use. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 13 recorded rows, so it cannot find a new false comment

## D5-s8-10: verify (low)

tests/run.sh: 12 of 101 comment units contradict the code (C1/C2)

- My number: 11 of 12 units; own probes holding 2/2
- Reproduced: 12 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: 'wiring it in would make the suite run itself' (only its self-test is wired). The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 12 recorded rows, so it cannot find a new false comment

## D5-s8-11: verify (low)

tests/dst_checks.py: 9 of 141 comment units contradict the code (C1/C2)

- My number: 8 of 9 units; own probes holding 2/2
- Reproduced: 9 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: 'a 30-minute run'. Five sustained units describe the pre-fix fold defect in the present tense; the code subtracts in UTC. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 9 recorded rows, so it cannot find a new false comment

## D5-s8-12: weaken (low)

tests/card_browser.mjs: 8 of 157 comment units contradict the code (C1/C2)

- My number: 5 of 8 units; own probes holding 1/1
- Reproduced: 8 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Severity stays low, the lowest grade; the count is what I weaken. Three of eight not counted: payload resolution (same order, one fallback differs), a list that omits a third cell, a dated Playwright 1.49 measurement. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 8 recorded rows, so it cannot find a new false comment

## D5-s8-13: verify (low)

tests/card_rig.mjs: 6 of 47 comment units contradict the code (C1/C2)

- My number: 6 of 6 units; own probes holding 1/1
- Reproduced: 6 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: All six hold; the importer count is four, not three. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 6 recorded rows, so it cannot find a new false comment

## D5-s8-14: verify (low)

tests/manual_plan.py: 6 of 101 comment units contradict the code (C1/C2)

- My number: 5 of 6 units; own probes holding 1/1
- Reproduced: 6 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: 'the one place the Off mask is fitted'. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 6 recorded rows, so it cannot find a new false comment

## D5-s8-15: verify (low)

tests/boost_drift_replay.py: 5 of 49 comment units contradict the code (C1/C2)

- My number: 4 of 5 units; own probes holding 2/2
- Reproduced: 5 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: 'differs from auto' inside a sentence about the pre-boost days. Building both models gives 6.0 kW against 5.0 kW; four day pairs of nine are identical. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 5 recorded rows, so it cannot find a new false comment

## D5-s8-16: verify (low)

tests/card_drift.mjs: 5 of 32 comment units contradict the code (C1/C2)

- My number: 4 of 5 units; own probes holding 1/1
- Reproduced: 5 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Not counted: 'same tab switch'. Drivers call _onCardClick, _onPointerMove and _render, which the card still has. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 5 recorded rows, so it cannot find a new false comment

## D5-s8-17: verify (low)

tests/coverage_ratchet.py: 5 of 20 comment units contradict the code (C1/C2)

- My number: 5 of 5 units; own probes holding 2/2
- Reproduced: 5 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: All five hold. Unit 4 is the comment half of D5-s8-03. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 5 recorded rows, so it cannot find a new false comment

## D5-s8-18: verify (low)

tests/ci_ratchet.py: 4 of 91 comment units contradict the code (C1/C2)

- My number: 4 of 4 units; own probes holding 1/1
- Reproduced: 4 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: All four hold. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 4 recorded rows, so it cannot find a new false comment

## D5-s8-19: verify (low)

tests/delivery_status.py: 4 of 40 comment units contradict the code (C1/C2)

- My number: 4 of 4 units; own probes holding 1/1
- Reproduced: 4 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: All four hold. Unit 3 is the comment half of D5-s8-01. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 4 recorded rows, so it cannot find a new false comment

## D5-s8-20: weaken (low)

tests/debug_collect.py: 4 of 115 comment units contradict the code (C1/C2)

- My number: 3 of 4 units; own probes holding 1/1
- Reproduced: 4 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Severity stays low, the lowest grade; the count is what I weaken. Not counted: seal's refusal, which the docstring of seal qualifies. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 4 recorded rows, so it cannot find a new false comment

## D5-s8-21: verify (low)

tests/cycle_lane.py: 3 of 15 comment units contradict the code (C1/C2)

- My number: 3 of 3 units; own probes holding 1/1
- Reproduced: 3 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: All three hold. Units 1 and 3 are the comment half of D5-s8-02. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 3 recorded rows, so it cannot find a new false comment

## D5-s8-22: verify (low)

tests/rolling.py: 3 of 30 comment units contradict the code (C1/C2)

- My number: 3 of 3 units; own probes holding 1/1
- Reproduced: 3 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: All three hold. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 3 recorded rows, so it cannot find a new false comment

## D5-s8-23: weaken (low)

tests/dom_stub.mjs: 2 of 10 comment units contradict the code (C1/C2)

- My number: 1 of 2 units; own probes holding 1/1
- Reproduced: 2 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Severity stays low, the lowest grade; the count is what I weaken. One of two not counted: both harnesses do build the stub, through card_rig.mjs. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 2 recorded rows, so it cannot find a new false comment

## D5-s8-24: verify (low)

tests/case_select.py: 2 of 86 comment units contradict the code (C1/C2)

- My number: 2 of 2 units; own probes holding 1/1
- Reproduced: 2 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Both hold: no workflow line names case_select or --cases. D5-s8-06 has a unit of the same root (the nightly's underscoped). The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 2 recorded rows, so it cannot find a new false comment

## D5-s8-25: verify (low)

tests/deployment_shape.py: 2 of 20 comment units contradict the code (C1/C2)

- My number: 2 of 2 units; own probes holding 1/1
- Reproduced: 2 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Both hold; closure.is_inert(quality_scale.yaml) is False when called. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 2 recorded rows, so it cannot find a new false comment

## D5-s8-26: verify (low)

tests/features_cycle.py: 2 of 85 comment units contradict the code (C1/C2)

- My number: 2 of 2 units; own probes holding 1/1
- Reproduced: 2 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Both hold; the first section is Batch D. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 2 recorded rows, so it cannot find a new false comment

## D5-s8-27: verify (low)

tests/backtest.py: 1 of 19 comment units contradict the code (C1/C2)

- My number: 1 of 1 units; own probes holding 1/1
- Reproduced: 1 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Holds: MonthlySavingsSensor publishes a realised saving. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 1 recorded rows, so it cannot find a new false comment

## D5-s8-28: verify (low)

tests/block_duty.py: 1 of 99 comment units contradict the code (C1/C2)

- My number: 1 of 1 units; own probes holding 1/1
- Reproduced: 1 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Holds through the docstring's first line ('driven without a solve'); the quoted words alone speak of another script's solves and are weaker evidence. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 1 recorded rows, so it cannot find a new false comment

## D5-s8-29: verify (low)

tests/md_tables.mjs: 1 of 2 comment units contradict the code (C1/C2)

- My number: 1 of 1 units; own probes holding 1/1
- Reproduced: 1 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Holds: the copy is in the tree. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 1 recorded rows, so it cannot find a new false comment

## D5-s8-30: verify (low)

tests/comment_ratchet.py: 1 of 19 comment units contradict the code (C1/C2)

- My number: 1 of 1 units; own probes holding 1/1
- Reproduced: 1 units, 0 under --perturb; load1=2.48, thread_factor=1.000
- Metric: comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted
- Method: Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.
- Attacks: Holds: measure() returns four values. The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.
- Reachable: developer reading only; no runtime path
- Class: I5
- Seam rule enumerates: no: it prints the finder's own 1 recorded rows, so it cannot find a new false comment

## D5-s8-31: verify (low)

146 comment units in 18 of the seat's 33 files hold a sentence over 40 words (C5)

- My number: 136 units in 19 files at 40 words; 25 units at 60 words
- Reproduced: 146 units, 0 under --perturb-split; dropping tests/mutation_table.py leaves 86; load1=1.77, thread_factor=1.000
- Metric: comment units with a sentence of more than 40 tokens that hold a word character, split by the verifier's own splitter
- Method: Finder's harness and --perturb-split re-run; own splitter and word count over the same 33 files (v2_comments.py).
- Attacks: Splitter artefact? A different splitter moves the count by ten and keeps the same leading files. Concentration: tests/mutation_table.py alone holds 60. Reading cost only; no behaviour, so low.
- Reachable: developer reading only
- Class: N-comment-style
- Seam rule enumerates: yes within the seat's 33 files; other files need the same script with another cell list

## Ledger sample (D5-s8, seed 13, 30 `true` rows)

Miss rate 2 of 30: one false, one unsupported. The rows drawn are in `out/sample30.txt`.

- tests/config_flow_steps.py#1c3833aebf (line 12771), false: names a 'duplicate slot' case; the submit under it shares slot A with external_heat and slot B with the hybrid source, and no two slots share an entity
- tests/mutation_table.py#1dc9188972 (line 323), unsupported: '94 of 98 profiled inventory seconds' has no recorded source beside it; the rest of the unit is true

Lead: the false row above.
