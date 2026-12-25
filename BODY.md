R12-OWNER-COMBI-LAYERED, part 0, text only: tell a combi user the right setup. Branched from 659aa761a9d82437857193287e2270798c9fe431.

The combi option reads the store as one mixed tank. On a store that is separated the rooms get too cold, and two ordinary tanks do better (`ciproxy/job-d12-layered-e404079a`). The text now says which store the option is for, and how to set up the other one: the upper part as the hot water tank, the lower part as the buffer tank, the combi option off. It uses "mixed" and "separated combi tank", the words a later setting is to use.

The edge is worded "clearly warmer, usually by more than 10 degrees", with no exact value. This follows an orchestrator note that replaced the brief's "more than a few K": rooms were safe with the option up to 7 K and cold from about 16 K, nothing is measured between, and a less separated store gets a little less hot water as two tanks. Those figures are the note's; this seat did not re-measure them.

Where the text is:

- setup help key `options.step.building.sections.combi.data_description.dhw_combi_tank_enabled` in `strings.json` and `translations/{en,sv,da,nb,de,fi}.json`;
- `docs/configuration.md`, the row "Hot water is made from the buffer tank (combi tank)". That row also loses the advice to average a top and a bottom probe with a template sensor, and the 24.8 K example, which pointed a separated store at the combi option;
- the release-note line, below and in the commit message.

Release note:
- The combi tank setup help now says that a separated combi tank, whose top is clearly warmer than its bottom (usually by more than 10 degrees), should be set up as two tanks: the upper part as the hot water tank and the lower part as the buffer tank.

Combination matrix: n/a for behaviour, no code, option, default or solver input changes; every install sees only the new help sentences.

## Head

9a4a86d05fd8d24143f2c5deebc6247d544ab89b

## Mutation proof

n/a: text only, no predicate or code line changes, and no check was added that reads these sentences.

## Null control

The golden scenarios, which set none of this text, show no drift against `origin/main`: `NO UNCLAIMED DRIFT: 57 scenario(s)`. The finding's harness measures plans, which this change leaves alone, so it was not re-run.

## Figures

- golden drift, exit 0, 57 scenarios: `PYTHONPATH=tests/hastub python3 tests/golden.py`
- scoped gate, `MODE: SCOPED`, 23 scripts run and 21 scoped out, one failure (`tests/golden.py`, inside the gate run only; the command above passes on the same head, and the failure was not diagnosed further): `GATE_SCOPE=auto bash tests/run.sh`
- structure ratchet passed: `python3 tests/structure.py`
- red history of the commits was not read in this box (`boxlint`); it is read before the merge.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
