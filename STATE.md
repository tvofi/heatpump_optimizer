# State of the #5064 hotfix, shape B

Code is done and committed: `bcfc40aec0` (the rule, tests, docs, strings) and `b89565c372`, which merges #5540 at `6e0756b6259f`. This branch carries a snapshot of that tree. It is not for review or merge; the head comes on `handoff-wip/r13-hotfix-setpoint-climb`.

## The rule

A coarse step keeps the loop's last value only where the heating start hysteresis is read or given. Unread, every write is main's. A power reading over 2 minutes old keeps nothing.

## Measured

- Unread equals main in all 153 rows: 144 of the 216 cells, 8 three-day rows of #3380, the reporting house. The other 72 of the 216 are with the hysteresis read.
- The day after a stop, the 8 minutes and the raise limit each still change rows (24, 82 and 23 of 461), so all three stay.
- Reporting house, 3 h, sensor 0.8 K over: 8.36 kWh and 55 on main, 6.14 and 46 here. `red2.py m4` is main's code under this plant.
- `tests/structure.py`: 16625, its budget on the joined tree.

## Running on hpo-burst, `/srv/ci/wt/fix-setpoint`

- `fin1.sh` in `h`: features_actuation, features, entities, typing_ruler, config_flow_steps, doc_claims; `logs/f_*.log`, `.rc`.
- `pin.sh` in `m5`: 33 sites against features_actuation; `logs/pin.log`, `.rc`.

## Next

1. Copy `tests/mutation_budgets.json` from `m5` to `h`, commit.
2. Record the closures of the touched scripts, `tests/closure.py check --partial`.
3. Push to the handoff branch, send the sha; new BODY, RESULT, TITLE on the probe ref.
