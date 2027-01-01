# D11-s5: seat instruments p*-z*, steps M4 and M5

## Method

Each refusal site of each instrument was neutered alone in a private clone, without network or credentials, and its control run: 810 sites, 453 killed, 357 survived. 19 survivors whose status or refusal a caller reads were run again under the callers' own controls, which killed 4 of them (cross*.tsv); the counts below are after both passes. The other survivors were run under their own control only, so a caller's control may pin some of them. A site is by syntax, so some survivors are argument checks; the property, not the count, is what a fix is held to.

## Findings

### D11-s5-01 (medium, bug): An instrument's exit status can be neutered and its own control stays green

67 of 103 exit-status sites in the p*-z* seat instruments can be made to return 0 with the instrument's own control green; for review_packet.py's refusal exit its four callers' controls stay green too, and bus.sh's branch then dispatches 2 of 2 refused heads.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/classes.py -v` gives 67 sites.
- Perturbation: add the missing assertion on main()'s status as a control (pins.py packet; CMAP=perturb_map.json refusal_mutants.py): review_packet.py line 2342 survives -> killed; one site fewer, 67 -> 66.
- Property: every non-zero exit an instrument documents is asserted by a control on the process or on main(), not only on the inner function.
- Fix: Assert the status of main() in each self-test (a shared helper over a table of argv and expected status); review_packet.py's refusal exit first.

### D11-s5-02 (medium, bug): Refusals on a failed read are deleted with every self-test green

74 of 114 `raise` sites that stop an instrument when a command it reads fails can be deleted with the instrument's own control green (roster_sync.py, review_packet.py and proof_watch.py hold the most).

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/classes.py -v` gives 74 sites.
- Perturbation: add a control that makes the read fail (pins.py read; CMAP=perturb_map.json refusal_mutants.py): roster_sync.py lines 152 and 174 survive -> killed; two sites fewer, 74 -> 72.
- Property: every fail-closed read has one control in which the read fails and the instrument refuses.
- Fix: One failing-command fixture per instrument's reader function; a shared 'reader refuses rc != 0' check covers most sites.

### D11-s5-03 (medium, hygiene): Three seat instruments have no control, nothing refuses that, and two no longer work

r9_rc_bus_fetchhead.sh, row_position.py and verify_eight.py have no self-test and no caller, selftest_wiring.py names none of them, and without network 4 of 5 r9_rc modes stop before their verdict while 9 of 9 verify_eight default targets are gone.

- Command: `PYTHONPATH=tests/hastub unshare -n python3 dev/audit/rounds/round13/D11/s5/nocontrol.py` gives 3 files.
- Perturbation: load row_position.py from another tool's code, in memory (nocontrol.py --plant): 3 -> 2 files; and with --repair (the r9_rc checkout is given the repository's tools/) its modes reaching a verdict go 1 -> 2 of 5.
- Property: every executable under tools/audit/seat/ has a control that runs, or selftest_wiring.py --check refuses it.
- Fix: Delete the three one-shot tools (no code starts them), and make selftest_wiring.py --check refuse a seat executable with no control.

### D11-s5-04 (low, bug): verify_eight.py counts a mutant whose test run timed out as killed

When tests/features.py times out under a mutant, verify_eight.main records RUNERROR in the kill set, prints 'killed 1 survivors 0' and exits 0; a run that crashes without a FAIL line is counted a survivor.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/uncontrolled.py verify` gives 0 exit.
- Perturbation: let the features.py run answer cleanly instead of timing out: exit 1, 'killed 0 survivors 1'.
- Property: a mutation driver reports a run that produced no result as inconclusive, never as a kill.
- Fix: Falls away if the tool is deleted (D11-s5-03); else keep run errors in their own class and exit non-zero.

### D11-s5-05 (low, bug): row_position.py grades a failed read as a fact about the pull request

A failed comment read is counted no-merge-verdict and a verdict SHA absent from the clone is counted row-AFTER-verdict, the friction the census measures: 2 of 2 failed reads.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/uncontrolled.py row` gives 2 arms.
- Perturbation: let the same two reads answer (arms answered_before, answered_after): both arms take the class their answer states.
- Property: a census keeps an unreadable input in a class of its own.
- Fix: Falls away if the tool is deleted (D11-s5-03); else check both return codes.

### D11-s5-06 (low, bug): An unreadable check never escalates when its count cannot be saved

unread.tally swallows a failed state write, so five consecutive unread results count 1,1,1,1,1 and the promised third-time refusal never fires.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/uncontrolled.py unread` gives 0 escalations of 5.
- Perturbation: make the state directory writable: 3 of 5.
- Property: a count that decides a fail-closed escalation refuses when it cannot be stored.
- Fix: Return the escalating count (or raise) when the state write fails.

### D11-s5-07 (medium, bug): train.sh's self-test never reaches the one-train-per-state-dir guard it claims to show

The arm launches with --queue /dev/null, so the script stops at 'queue file not found' before it reads the pidfile; with the guard deleted a second train starts under a live pid and the self-test still prints ok. merge_train.py's repository lock, which the script's header names, still stands behind it.

- Command: `PYTHONPATH=tests/hastub unshare -n python3 dev/audit/rounds/round13/D11/s5/train_guard.py` gives 0 exit.
- Perturbation: give the arm a real queue file instead of /dev/null, guard still deleted: self-test exit 0 -> 2, 'a live pidfile did not refuse'.
- Property: a refusal arm asserts which refusal it met, not only that the exit was non-zero.
- Fix: Use a real queue file and match the refusal's text in arms 1 to 3 of train.sh's self-test.

## Mechanisation proposals (M5)

1. A shared exit-status table helper for the self-tests (D11-s5-01, -02).
2. A rule in selftest_wiring.py --check for a seat executable with no control (D11-s5-03).

## Non-findings

- Every self-testing p*-z* instrument is green at the baseline (55 direct; helpers run through their parents): no direct --self-test red; the 9 non-zero rows are files with no such flag (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/controls.py $TMPDIR/c.tsv`)
- review_carry.py's exits are pinned by its callers, not by its own self-test: a disproved lead: line 348 killed by bus.sh's self-test and by 3 of 5 arms of tests/entities.py (entities_slice.py); line 812 by merge_train.py's, red 2 of 2 edited and 0 of 2 unedited (`CMAP=cross_map.json NOPID=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/refusal_mutants.py $TMPDIR/x.tsv tools/audit/seat/review_carry.py`)
- sweep_render.py refuses every dropped placeholder row of sweep_template.md: 33 of 33 (`in a clone: python3 template.py`)
- seat_gen.py's self-test does not flake under load: 0 red of 40 at 8 in parallel; the red seen first was the harness's PID namespace (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/flake.py`)
- The harness's own artefact: pr_args.sh, update_pr.sh, seat_gen.py and merge_train.py self-tests go red in a PID namespace; they were driven without one: controls green (`NOPID=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/refusal_mutants.py`)
- M5: the seven mutant drivers and probe_bridge, replay_draws, run_twins are started by a CI run line for their self-test; no mechanisation is proposed beyond D11-s5-01..03, whose cost is one shared helper and one wiring rule: 12 of 70 files have no caller beyond that; 11 under --plant (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/m5_started.py`)

## Not finished

Nothing in this seat's cells.

Items C1-C13 and C20-C88 lie in other seats' cells; C89-C91 were answered for the p*-z* files only.

## Harnesses

- `dev/audit/rounds/round13/D11/s5/classes.py`
- `dev/audit/rounds/round13/D11/s5/controls.py`
- `dev/audit/rounds/round13/D11/s5/entities_slice.py`
- `dev/audit/rounds/round13/D11/s5/flake.py`
- `dev/audit/rounds/round13/D11/s5/m5_started.py`
- `dev/audit/rounds/round13/D11/s5/nocontrol.py`
- `dev/audit/rounds/round13/D11/s5/packet_exit.py`
- `dev/audit/rounds/round13/D11/s5/pins.py`
- `dev/audit/rounds/round13/D11/s5/refusal_mutants.py`
- `dev/audit/rounds/round13/D11/s5/survivors.py`
- `dev/audit/rounds/round13/D11/s5/template.py`
- `dev/audit/rounds/round13/D11/s5/train_guard.py`
- `dev/audit/rounds/round13/D11/s5/uncontrolled.py`

## Exposure

No GitHub record and no history was read: M4 and M5 needed the tree only. dev/governance/decisions/0018, the audit README and the release notes' lines naming verify_eight.py were seen.
