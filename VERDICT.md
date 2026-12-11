Fix review: blocked 381e25c576ce7464eea61e22bcebd11911d0e500 class-open: peak_guard_enabled option text in translations da fi nb still states both levers unconditionally

bus-nonce: b183223769c7e8de4192275da8a9aa9f

## Scope

Round 3. This is a later round over the reviewed head e0def7fccd666fa549b066abbc02eef549bf3751. `review_carry.py` prints FRESH-REVIEW: 11c99c9baa is not the automatic merge of its parents (ev/review_carry.txt). The delta is three merges of main (d1516e22da, 381e25c576, through 11c99c9baa). The PR's own three-dot diff covers the same 30 files at both heads. Its +/- lines are identical apart from `tests/structure_budgets.json`, which the LEDGER-MERGE driver rebased onto main's newer values with the same payments (-7, -7, -6) and `recorded_at` a5dbe3d3a0. That commit is reachable from the head (ev/own_diff_reviewed.diff, ev/own_diff_head.diff). The hand-resolved paths of 11c99c9baa (`docs/automations.md`, `tests/golden/claimed_drift.txt`) carry the same lines at the head as at the reviewed head. `claims-for: 10.3.1` equals `VERSION`.

I widen to one production path, because the main merge puts reviewed functionality at a non-obvious risk that CI would not detect. The merge brings `custom_components/heatpump_optimizer/translations/da.json`, `fi.json` and `nb.json` (7b47841300 and later), which are new to this branch.

## Block

- The fix's own claim (body: "The option text (`strings.json`, `translations/en.json`, `de.json`, `sv.json` ...) now names each lever with the condition it acts under and that the row is offered only where one exists") now covers three of the six shipped languages at this head.
- In `da.json`, `fi.json` and `nb.json`, line 1501 (`options.step.grid_connection` `data_description.peak_guard_enabled`) still carries the pre-fix sentence (ev/peak_guard_text_head.txt):
  - da: "holdes elektrisk varmt vand tilbage, og varmekurven skubbes ned"
  - fi: "pidättää sähköistä lämmintä vettä ja painaa lämmityskäyrää alas"
  - nb: "holder tilbake elektrisk varmtvann og skyver varmekurven ned"
- In each, the guard holds back hot water and nudges the curve unconditionally, and the text omits the offered-only-with-a-lever condition. This is the inaccuracy the PR corrects in en/de/sv. A DHW-only or curve-only install that shows the row in those languages reads a lever it does not have.
- The text is on `custom_components/`, so it blocks and is not a note (fix-review.md, C5).
- No check compares option text across languages. That is why CI would not detect this.
- Repair: carry the en text's meaning into da/fi/nb line 1501. The keys are already present. No code change.

## Findings

- Friction: `review_packet.py` reports `head-ready ... classify unreadable` because GraphQL is unavailable in cloud sessions. `merge_train.py classify` reads the head over REST. Carry: dismissed: known cloud-session instrument noise, no change owed by this PR

## Evidence

- RESULT previous verdict's findings: its one note (figure-stale, `config_flow_steps.py` count) was dismissed there and owes nothing here.
- RESULT merge: `git merge-tree --write-tree origin/main 381e25c576ce7464eea61e22bcebd11911d0e500` rc 0 at origin/main 9fcab2c0e8, the head's own merge base (ev/merge_tree.txt).
- RESULT VERSION, manifest version and RELEASE_NOTES.md heading: the three-dot diff over them is empty (ev/version_untouched.txt).
- RESULT head: the PR API reports head 381e25c576ce7464eea61e22bcebd11911d0e500 (ev/HEAD.txt).
- RESULT classify at the verdict: `WAIT 381e25c576ce7464eea61e22bcebd11911d0e500 pending: gate red: none`, rc 3 (ev/classify1.txt).
  - This is a block, so I did not wait for CI.
  - No owed red was read at this head (ev/owed.txt holds the set).
- Not re-run this round: the production fix lines (`power_guard.py`, `coordinator.py`, `config_flow.py`) are byte-identical to the reviewed head. The previous round's mutants, the finder's harness, the D12 matrix and the kernels results stand for those lines. None was re-taken here.
