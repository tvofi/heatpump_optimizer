Fix review: merge d802c2075ef75e6b29db94c840bf29dded2b6eac
pending-ci: gate

Group R12-MOVE-M4-OPTIONS-SCHEMA, round 3, delta review of `git diff 3fa3a388d7 d802c2075e`. This head is one merge commit: this group's first refresh (3fa3a388d7) with the zone editor's repaired head (3c0fa55666, reviewed `merge` in 985e9679). The earlier verdicts of this group are 8e2e4282 and 9028bfe7 (`merge` at 8f922529).

## The merge adds nothing of its own

- git's own merge of the two parents gives the same tree as this head, 020a67b2: no conflict and no hand edit.
- Every added and removed line of the delta is one of `git diff 8ddde99af5 3c0fa55666`, the zone editor's own repair.
- This group's own change beside the zone editor has the same added and removed lines before and after the refresh (31 files, 810 added, 336 removed).
- `config_flow.py` and `settings_index.py` are byte for byte those of the reviewed 8f922529.
- The first refresh had not been read by a reviewer, so its hand edits were read here: the older of two `zone_learning.py` lines in `docs/architecture.md` stays out, two `structure_budgets.json` rows hold what `structure.py` reads (it passes at this head), and one doubled claim line is gone. No production line was edited by hand.

## The zone groups' form is r3's, and the stored bytes are equal

Own harness. It walks the zone list and the one-zone form in the options flow and in the setup flow: 322 setups (each level alone, then every pair of levels over 15 axes) times 11 zone lists. The lists cover one to three zones, floor heating, radiators and no emitter, own targets, and six that are refused. Each saved list is opened again and saved untouched, with a target changed, with a zone removed, and cleared. "Stored" is the options (or the setup flow's data) as JSON text, key order included.

| compared | forms shown, errors and zone lines included | stored |
|---|---|---|
| this head to the zone editor's 3c0fa556 | 0 of 7,084 walks differ (53,452 forms) | 0 of 10,304 differ |
| this head to 3fa3a388, before the refresh | 322 walks differ: a zone saved with only a day target no longer comes back with the same figure as its night target | 7,728 differ, all in `zone_groups` alone |

The second row is the control: the harness does see a change. Both differences are the zone editor's repair, which stores only the user's answers, and it was reviewed there.

## Every other options page: nothing moved

The form harness of round 1, this head against 3fa3a388:

| compared | differ |
|---|---|
| forms of the 22 pages with fields | 0 of 7,084 |
| stored options after an untouched save | 0 of 7,084 |
| one field emptied, then saved | 0 of 1,368 |
| a switch turned on or off, slots kept or cleared | 0 of 198 |
| values in "All settings as text" | 0 of 81,868 |
| the assistant's save of a switch | 0 of 20 |
| walks through refused forms | 0 of 5 |

So the refresh changes no behaviour of this group. In "All settings as text", with zones stored, this head differs from 3c0fa556 only in compressor modulation, COP learning and "COP map includes defrost". Those are the rows this group declared and round 2 accepted.

## Findings

1. Note: harness: `dev/audit/rounds/round4/D6/claims.py` prints three true claims as false (C69 to C71, the ECL110 topics) at this head: 120 true and 3 false, against 123 and 0 at 3c0fa556. It reads the raw default of a row, which is now a `_Suggested` wrapper. The documented behaviour holds. The fixer named this in the body of the first refresh and left it. This group causes it and the delta does not touch it. The repair is one read in the harness, and belongs in the head that merges main.
   Carry: R12-MOVE-M4-OPTIONS-SCHEMA
2. Note: conflicts: beside main 638ef80f this head conflicts in the card file, `docs/dashboard-card.md`, `tests/features_surface.py` and `tests/golden/claimed_drift.txt`. The claim driver refuses the last for `valve_storage_flat_prices` and `valve_storage_low_target`, so a person has to choose. They are the same four paths the review of 3c0fa556 lists, so they are the stack's and not this group's.
   Carry: dismissed: resolved by whoever makes the merged head
3. Note: stale-body: no body for this head was found among the published refs. The newest one, dad4f302, names 3fa3a388.
   Carry: R12-MOVE-M4-OPTIONS-SCHEMA
4. Note: visual-check: the options pages were still not rendered in Home Assistant's own frontend. The delta changes no options form of this group.
   Carry: dismissed: frontend not available here

## Checks at this head

- Green: `config_flow_steps.py` (1334 checks), `features_surface.py` (1209), `features_inputs.py` (288), `assistant.py` (217), `doc_claims.py` (489), `structure.py`, `plan_view.py`, `card.mjs`, `golden.py --only config_flow`.
- Drift: `env_drift.py --all 3fa3a388d7`: no stale fixture, 57 scenarios.
- `entities.py`: 1 of 3342 checks fails, the unpinned total: 1569 sites against a cap of 779. The review of 3c0fa556 reads the same 1569 there, so this group adds none. The group's last body names this red under `## Red checks`.
- `VERSION`, the manifest version, the release notes, the claim files, the golden files and the budgets are untouched by the delta.

Not run here: new mutants, since the merge writes no line of its own and both sides' mutants are in their own verdicts; the independent plant; `tests/features.py`, `tests/stress.py`, the mutation table, the closures and the full gate, which are left to CI. The red history was not read in this box (UNCHECKED). The harnesses are the reviewer's own, not the finder's, and are described above because this return holds one evidence file.
