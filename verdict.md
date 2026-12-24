Fix review: blocked ad4e0112e61e90985185ad0ee8f0bc5923ad07df copied-name: `tests/closure.py no-copies` refuses production's new `quick_setup._shown`, and Quick setup still switches off a wood furnace nobody was asked about

pending-ci: gate

Read as its own change over f452357c7f3f: 42 files, +1169/-622. Read and run at cf89928abad4; this head adds three true closure entries for `silent_mode.py` and nothing else.

## What blocks

1. **A copied name.** `python3 tests/closure.py no-copies` ends with return code 1: `quick_setup._shown` has the name of a function at `tests/doc_claims.py:4812`. The base has no such function. Repair: rename the production one.
2. **#4442 is closed for two of its three questions.** The page now suggests what the model runs for zones and hot water, but not for the wood furnace, which also runs without an answer: `wood_fuel.wood_furnace_on` infers it from a tank probe, a wood coil or detection. Driven through the real options flow (`ev/furnace.py`): an entry with a wood tank probe and no furnace answer, only the heated area changed. The page shows the furnace as "no", the save stores `wood_furnace_enabled` false, and the furnace that ran before is off. The base does the same, so this is a member left open, not a new fault; but the body claims the rule for every question. Repair: `suggested_answers` takes the furnace from `wood_furnace_on`, with a case in the test's table.

Asked for in the same repair, not blocking: the help text of the Swedish DSO tariff should say, in all six languages, how to take a newer row of the same product: choose none, save, then choose the product again. Carry: dismissed: ordered in this repair

## What holds

- **Stored settings.** No key is renamed or removed. My own sweep (`ev/quick_setup_sweep.py`) runs 2304 mixes of stored plant keys, each untouched, bare, and with each of the five answers changed. An untouched or bare submit never writes. A changed answer is stored both ways, moves no keys of the hot water and the two tanks but its own, and leaves zones and hot water as answered, in every case.
- **Reconfigure.** The price source's other value is kept when left alone and removed when cleared.
- **The tariff (#4440).** Before, each save of the page wrote the catalogue row again and lost the user's own rules on the same save. Now the row is written when the product is chosen. A user who keeps the product also keeps the older row when a release brings a newer one; hence the sentence asked for above.
- **The frequency range (#4417).** An older version could store the lowest equal to the highest. Only the page that always shows both fields refuses it, on the lowest one, with a text that says what to enter.
- **A new install.** The thermal page now asks and stores the buffer tank for a one-zone house too, at the shipped 35 litres. It cannot switch zones.
- **Texts.** English, Swedish and German agree with the behaviour. The six removed setup texts belong to fields that page cannot reach, and a test derives that set.
- `tests/config_flow_steps.py`: 1278 checks pass. `class_excess_loc` falls from 16040 to 16030, by two overrides that only called `super()`.

## Notes

- Note: the body says a stored reversed frequency range is refused at the next save; an equal one is too. Both that and the tariff belong in the release notes. Carry: dismissed: owed in the repaired head's body
- Note: #3783, the step grid of number fields, is not claimed by the body, and I did not measure it. Carry: #3783
- Note: not read by me: the Danish, Finnish and Norwegian texts and the new picture. Not run by me: the other suites, the mutation sites and the gate. Carry: dismissed: owed by the cloud test and the next reading
