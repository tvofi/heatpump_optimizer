Mutation-test debt for `custom_components/heatpump_optimizer/legionella.py` (R11-MUTPIN-legionella). Every unpinned site of the module at the merge base is now killed and pinned: kill rate **10/10** sites in scope, 0 equivalent, 0 gap. Three are the mutpin box's drain at 004f30d3f5 (`seats/legionella` of 70f211aac7), applied with `mutation_table.apply_drained` against this tree, which returned `changed` and wrote all three rows. `legionella.py` is byte-identical between 004f30d3f5 and the merge base (`git diff --stat 004f30d3f5 f6ac703681 -- custom_components/heatpump_optimizer/legionella.py` prints nothing), so no site moved. No other PR pinned one: the base's `--list` draws exactly the 10 sites below. The seven the box left alive are killed by a new `R11-MUTPIN-legionella` section of `tests/guard_pins.py`, the script that already drives `LegionellaGuard` directly (`_credit_edges`, the off-step notice pins). The survivor register `tests/mutation_survivors.json` holds 0 rows for this module at both ends.

What each new check pins, all through `LegionellaGuard` on a frozen `dt_util.now`, compared with literal expected values, the step past each bound as its in-section null row:
- `async_track` hold reset band (337 CMP_BOUND): a reading on target less 1.5 (58.5 at 60) keeps a 10-minute hold; 58.49 starts it over. Mutant `<=`: 58.5 resets.
- `async_track` hold threshold (331 CMP_BOUND): two hot readings exactly `DHW_LEGIONELLA_HOLD_MINUTES` apart credit the cycle; one minute short credits nothing. Mutant `<=`: the exact hold does not credit.
- `async_track` gap cap (329 CLAMP_DROP): one 120-minute hot-to-hot gap adds 90 minutes of hold. This is checked under a hold patched to 120 minutes, so it does not credit; an 80-minute gap adds all 80. Mutant: 120 minutes. At the shipped 20-minute hold the cap is not observable: any gap past 90 minutes already meets the hold. A credit then zeroes `hold_minutes`, which nothing persists or publishes. So the pin covers the cap's own contract ("a long observation gap cannot claim more than was plausibly held") for any hold above 90 minutes, which is the only regime where it decides anything.
- `async_track_cycle` credit instant (443 CMP_BOUND): an observer credit stamped at the boost's start instant counts as success, so no attempt is recorded and no notice is raised. An uncredited boost records its attempt. Mutant `>`: the start-instant credit is judged a failed attempt.
- `async_track_cycle` reached-temperature edge (494 CMP_BOUND): a probe-verified boost peaking at target less 1.0 (59.0) and left uncredited (free disinfection on) raises no `dhw_legionella_unreachable`; 58.99 raises it. Mutant `>`: 59.0 raises the hardware notice.
- `check_mode_block` due edge (808 CMP_BOUND): a mode-blocked cycle due in exactly 0 h (last cycle 168 h ago, 7-day interval) is not overdue (`mode_block_notice` None); one hour later it is 1 day overdue. Mutant `<=`: 1 day at due 0.
- `check_mode_block` memo (811 GUARD_OFF): two blocked checks with an unchanged overdue count write the notice once (`set_issue` call count 1); blocked then unblocked writes twice. Mutant: the notice and its warning are rewritten on every cycle. `tests/features.py`'s "it is not re-raised every cycle" check counts issues on the stub registry, whose `async_create_issue` replaces an issue of the same id, so it does not see the rewrite.

D12 combination matrix: the diff changes no `custom_components/` or `www/` line, so no axis's behaviour changes and every golden is untouched by construction. The pinned lines read two D12 axes, and the checks drive both. DHW present/absent: `dhw_enabled` is on in every row; the off row is `check_mode_block`'s `dhw_enabled` conjunct, already covered by `tests/features.py`'s "_lg_no_dhw" null. Optional tank-probe sensor present/absent: present on every row these lines reach. The absent arm returns at `async_track_cycle`'s `if not self._has_probe():` branch before the reached-temperature edge, so no absent row reaches it. Free disinfection on/off selects the hold rule (329–337) or the instant rule, which `_credit_edges` already pins. Buffer, secondary heat, mixing valve, control surface, emitters, zones and cooling are read by no pinned line.

## Head

c5beae7e4ae86521e88c02194d8a483bb0e42817, merge base f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 (= origin/main at 2026-12-06T01:35Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'`, the spec being the seven sites' `old`/`new` from `mutation_table.unpinned_sites(load_budgets(), inventory([legionella.py], LISTED))` after the drain was applied. Run at the head (killed after):

```
mutant_run: per-mutant timeout 76s = max(60, 3 x max(tests/guard_pins.py recorded 25s, this host's baseline 9.6s))
SURVIVED NULL
KILLED 20ba716f-CLAMP_DROP-L329
KILLED 667a5f81-CMP_BOUND-L331
KILLED 44ac87d4-CMP_BOUND-L337
KILLED dc140971-CMP_BOUND-L443
KILLED bb4d484e-CMP_BOUND-L494
KILLED d21ebba6-CMP_BOUND-L808
KILLED 6a65d5f8-GUARD_OFF-L811
```

The same spec and command at the merge base f6ac703681 (alive before):

```
SURVIVED NULL
SURVIVED 20ba716f-CLAMP_DROP-L329
SURVIVED 667a5f81-CMP_BOUND-L331
SURVIVED 44ac87d4-CMP_BOUND-L337
SURVIVED dc140971-CMP_BOUND-L443
SURVIVED bb4d484e-CMP_BOUND-L494
SURVIVED d21ebba6-CMP_BOUND-L808
SURVIVED 6a65d5f8-GUARD_OFF-L811
```

Each mutant applied alone to the head's `legionella.py` fails exactly one check, its own (`1 of 458 GUARD PIN CHECKS FAILED`), for example `FAIL R11-MUTPIN-legionella 6a65d5f8 an unchanged mode block writes its notice once`. The ledger's own re-run agrees: `python3 tests/mutation_table.py --anchor 'custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.check_mode_block GUARD_OFF 6a65d5f8' --scripts tests/guard_pins.py` prints `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced`.

The three drained pins are the box's measurement, re-keyed: 276 BOOLOP and 292 GUARD_OFF by `tests/finite_boundary.py` (rc 0 → 1, 1 failed), 743 RETURN_DEL by `tests/features.py` (rc 0 → 1, 1 failed), from `seats/legionella/pins.json`.

## Null control

The NULL mutant (no edit) SURVIVED at both ends, so each kill is the edit's. On the unmutated head, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 458 GUARD PIN CHECKS PASSED`, rc 0, with all 14 new checks `ok`. Seven of those are the null rows: the step past each bound, each reading the other side of it on the unmutated tree.

## Figures

- legionella.py unpinned sites, base 10 → head 0: `python3 tests/mutation_table.py --list <OP> | grep -c '^  UNPINNED custom_components/heatpump_optimizer/legionella.py:'`, run per operator at the base and the head: CMP_BOUND 5 → 0, GUARD_OFF 2 → 0, CLAMP_DROP 1 → 0, RETURN_DEL 1 → 0, BOOLOP 1 → 0; RAISE_DEL and CONST read 0 at both ends. A rule that missed the sites would read 0 at the base.
- Kill rate: 10 killed / 10 in scope (in scope = the base's UNPINNED legionella.py rows over every LISTED operator); 0 equivalent, 0 gap. The same count from `mutation_table.unpinned_sites(load_budgets(), inventory([legionella.py], LISTED))`: 10 of 83 sites at the base, 7 after `apply_drained`, 0 at the head.
- Survivor register rows for legionella.py: `grep -c legionella.py tests/mutation_survivors.json` reads 0 at the base and at the head.
- Scope: `python3 tests/closure.py select --diff f6ac703681` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`, naming `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2896 ENTITY CHECKS PASSED`) and `tests/guard_pins.py` (`ALL 458 GUARD PIN CHECKS PASSED`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
