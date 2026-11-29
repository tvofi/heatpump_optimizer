Fix review: blocked 3eafef42fc024b822a5407f2f79840bdb6a149b2 tests-red: tests/features.py exits 1 at the head in main's R11-OWNER-FROST-HOLD block (#3882), because this branch's step tick re-cuts the action from _fh_run's fake plan, which has no prices

bus-nonce: fdbb508c446bc6d2b43a0ec95033b55a

## Scope

- Round 6 on this PR. It is a delta review against the merge verdict at 83fcaa71 (`probe/rev-3897-fcad7d19`). `review_carry.py 83fcaa71 3eafef42` prints `FRESH-REVIEW` because 9ffbb4f51e is a hand merge (`ev/review_carry.txt`).
- The branch's own production patch is identical between the two heads in six of eight files (`ev/interdiff_summary.txt`). The other two differ only by the #3882 hand merge (`ev/interdiff_production.txt`):
  - `frost_holding` and `frost` move onto `arbiter_record.ArbiterState`.
  - `_feedback` reads main's public `ran_kw`.
  - `desired` takes main's `frost` arm over `_boost_live`.
- By reading, the merge resolution is correct. `frost_hold.py` still imports `ArbiterState` and `state_for` through `pump_arbiter`'s re-export.

## Block

- `tests/features.py` fails at this head. The full run ends `rc=1` after 5838 `ok` lines, with an uncaught `AttributeError: 'types.SimpleNamespace' object has no attribute 'prices'` (`ev/features_full_head_tail.txt`). The traceback runs from `tests/features.py:92231` (`_fh_run`'s `await tick(now)`) through `pump_arbiter.py:2063` `_tick`, `:2085` `supply_tick` and `:2115` `_step_writes` (`wiring.recut()`), then `coordinator.py:7657` `_cut_action` and `optimizer.py:6653` `get_current_action`.
- Cause: main's #3882 frost-hold block drives the real coordinator's step tick with a `SimpleNamespace` plan. That plan carries `timestamps`, `power_schedule`, `dhw_power_schedule` and `optimal_setpoints` only. On main the tick only wrote the switch. On this branch the tick's step half re-cuts the action (`_cut_action` -> `get_current_action`), which reads `prices` and `displace_schedule`. The #3882 hand merge adapted `_r11ar_plant` but not `_fh_run`.
- Null control: the same block run alone, with the same derived prelude (`features_block.py --emit-prelude` at main dc6e593d50, `ev/prelude_frost_main.py`), passes at main: `ALL 67 FEATURES BLOCK PASSED` (`ev/blockF_main.txt`). At the head it raises the same error (`ev/blockF_head_mainprelude.txt`, `ev/blockF_head.txt`). No earlier block patches `get_current_action`, `_cut_action`, `recut` or `_step_writes`: grep finds no assignment to any of them in `tests/features.py`.
- Production is not at fault by reading: a real `OptimizationResult` (`optimizer.py:2562`) always carries `prices`. The repair is the fixture. Adding `prices` alone moves the failure to the missing `displace_schedule` (`ev/control_fixture_prices.diff`, `ev/blockF_head_fixtureprices.txt`), so `_fh_run`'s plan needs every field `get_current_action` reads, or the block needs one of the arbiter plant's result builders. This is the fixer's to choose, re-proven on the full script.
- CI had not reported `gate` at this head when I stopped polling. It is expected to go red on this crash, because `tests/features.py` is in the closure of `pump_arbiter.py`.

## Findings

- none beyond the block. The open follow-up from round 5 (M2, the cycle-side `tail_lock` unpinned) is unchanged by this delta and stays with its existing carry. Carry: R11-ARBITER-PLANT

## Evidence

- RESULT head=3eafef42fc024b822a5407f2f79840bdb6a149b2 reviewed-head=83fcaa719837d631b73ec2349a3a158186dcf7d7 scope=delta round=6
- RESULT features.py full run at head: rc=1 (`ev/features_full_head_tail.txt`)
- RESULT frost block: main rc=0 (67 passed), head rc=1
- RESULT actuation-release block at head: `ALL 196 FEATURES BLOCK PASSED` (`ev/blockA_head.txt`). This block is where `_r11ar_plant` takes main's `frost` argument.
- RESULT merge-tree=clean against origin/main 263434d9ca (`ev/merge_tree.txt`, `ev/HEAD.txt`)
- RESULT classify: WAIT at every poll from 05:32 to 05:48 UTC, `pending: gate red: none` (`ev/classify_poll.txt`). The verdict is a block on a local test red, so it did not wait for the gate.
- VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched three-dot against merge base dc6e593d50 (`ev/version_claims_untouched.txt`).
- Structure budgets, three-dot: `class_excess_loc` and `max_class_loc` rise by the same +14 and +13 that round 5 judged under mandate 6893738184. `module_excess_loc` falls 21607 -> 21594, and `seam_cut_total` falls 413 -> 412. `tests/features_frozen_budgets.json` `lines` 106836 equals `wc -l tests/features.py` at the head, as the body states.
- Owed-reds set: `ev/owed-reds.txt`. No live red at the head was readable, so no `## Red checks` answer was due.
- Not re-run: the finder harnesses, the mutation table and the body's mutation proof. The delta does not touch the six unchanged production patches, and the head is blocked.
