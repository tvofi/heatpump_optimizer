# R11-OUTSIDE-DHW-SHORT-CHARGE: a hot-water leg entered from a stop is at least the hot-water minimum

Designer seat, round 2. This revises `design/R11-OUTSIDE-DHW-SHORT-CHARGE` 8cb0174e2be380ca5107a9e03574a3d76d2821e9 and answers `Design review: revise ... product-tradeoff-regression` (`design-verdict/R11-OUTSIDE-DHW-SHORT-CHARGE` 0a4b0a70e5c47835443bf84bd72780f228fbd83b), points 1 and 2 below. Code read at `origin/main` 4fc133a3e55e8a48d0bf5fa118cbcbe7c992452e. No production file differs from the round-1 base 6c57eb2ee620db3000a8732ba3af5a8645a89745 there, so every `path:line` holds at both. Predecessors are still unmerged and were read at their heads. R11-OUTSIDE-START-APPROACH is pull request 3907 at 258b50511488628b99a512b6032964ce0107fa4d. R11-OUTSIDE-DUTY-LEDGER-KEPT is pull request 4044 at fcef194a435d05c40a555e79d12ec33f31acd370. Neither head touches `duty_legs.py` or `duty_switch.py`. Roster brief read at handoff/audit-r11-roster 77c3251a00. The report is Bankaifan's (#3805), read as data and credited by name. **No finder harness: outside report.** The failing case is synthetic, and it fails at the base.

## 1. The measurement (unchanged from round 1 except the sweep)

Round 1's section 1 stands: the tree holds no charge from a stop, and one install's figures (comment 7272793712) cannot be re-measured here. Spike p1 is replaced by **spike p2** (in no tree; the fixer commits it as the harness arm, section 5). It sweeps `duty_legs._split` over every 4-step plan, with space {0, 1, 2} kW and hot water {0, 0.2, 0.5, 1, 1.5, 2} kW at floor 0.5. It runs both the base `_with_minimums` and the shape of section 3, crossing rule first {"dhw", "space"} x extra {None, 2.0} x `before` {IDLE, SPACE, DHW} x stopped {false, true} x `dhw_min` {0, 10, 15} x `heat_min` {0, 10}. It prints three figures. The first is the closed hot-water compressor segments under `dhw_min` entered from an idle step or a stopped start: nonzero at the base for every "dhw" rule with `dhw_min` above 0, and 0 at the head for all of them. The second is the steps moved. The third is the moved steps that are not a split step entered from a stop: 0 in every arm. Under rule "space", 0 steps move in every arm.

Named cases (rule "dhw", `dhw_min` 10; base -> head):
- **Failing:** space [0,0,0,1] with hot water [0,1.5,0,0.5]: step 3 goes from dhw 5 / space 10 to dhw 10 / space 5.
- **Control:** hot water [0,0,0,0.5]: dhw 10 / space 5 at both.
- **Null (a continuing charge):** hot water [0,1.5,1.5,0.5]: dhw 5 / space 10 at both.
- **Verdict point 1's case:** `plan_legs([0,1,0,0], [0,0.5,0,0], 0.5, LegRule("space", None, 0, 10))` serves step 1 space 10 / dhw 5 at both.
- **Step 0:** space [1,0,0,0] with hot water [0.5,0,0,0] and `before` DHW. Stopped, it goes from dhw 5 to dhw 10. Running, it stays at dhw 5.

## 2. The shape: (b), and what loses

Unchanged from round 1 section 2. (b) wins: the plan places no hot-water leg **entered from a stopped compressor** shorter than `mode_leg_dhw_min_minutes` (default `DEFAULT_MODE_LEG_MIN_MINUTES`, `const.py:1107`, capped at `LEG_MIN_MAX_MINUTES`). `runs.MIN_RUN` is not moved. (a) loses because a derate by entry needs "was charging" as kernel state at `dhw_planner._dhw_plan_temps` and `_StoreProgram._rise`, and a third copy in `duty_legs`. No delivered-heat curve after a stop exists to set it. A learned approach loses for want of a series. The composition with #3907 and #4044 is also unchanged.

**Point 1, the exit side.** A hot-water leg *followed* by an idle step, entered from running heating (rule "space", or a trailing hot-water share), is not entered from a stop. No finding names it: #3805's one release from a running compressor (28.11. 15:00) is unmeasured for what followed it. So the exit side keeps today's reading: an idle step still continues the run to its right. Only a stop *left of* a hot-water run (its entry) cuts it. Note for the fixer d6 records the running-heating case as unnamed.

## 3. Seam, interfaces, data flow

**Owner: `custom_components/heatpump_optimizer/duty_legs.py`.** `tests/seam_map.json` maps coordinator methods only, so no entry is owed. **Callers only:** `duty_switch.py` (`_fields`, `leg_rule`) and `optimizer.py` (`_leg_rule`, `OptimizationConfig`).

**Changes.**
1. **R1 reads a run cut at its entry** (`_mode_runs`, `duty_legs.py:145`, and R1 in `_with_minimums`, `duty_legs.py:177`). An *entry* is a non-idle slot whose left slot belongs to an idle step (`first == IDLE`), or slot 0 when the plan starts stopped. A single step's empty second slot is not a stop. R1's run starts at the later of today's run start and the last entry at or before the slot. Its end is today's end (the exit side, point 1). It is joined to `before` (`inf`) only when it starts at slot 0, matches `before` and the plan does not start stopped. `_mode_runs` returns this run beside today's. R2 (the heating sandwich) and `left`/`right` read today's run, so it stays one call a pass.
2. **The stopped flag goes through the record, read by both callers of `entry_rule`** (point 2). `LegRule` gains a boolean field after `before`, default false (today). `entry_rule` (`duty_legs.py:101`) takes it beside `before`. `_fields` (`duty_switch.py:696` "before = duty_legs.IDLE") computes it beside `before`. The flag is true when the running signal's settled class reads stopped with no change pending (the running-now read of `running_signal.py`). It keeps the flag on `_Record` beside `solve_before` and hands it beside `duty_leg_before` as a new `OptimizationConfig` field, default false, next to `optimizer.py:2823`. `duty_switch.leg_rule` (`duty_switch.py:569`) passes the record's flag, and `optimizer._leg_rule` (`optimizer.py:279`) passes the config's. Both read the value one `_fields` call wrote, so the arbiter serves the step-0 leg the planner priced.
3. **Not changed:** `_kept_leg` and `_kept_minutes` (`duty_switch.py:626`). They keep a leg the pump is in by mode-write age, and the lengthened leg reaches the arbiter through `plan_legs`.

```
running_signal.running_now ─┐
rec.leg ─> duty_switch._fields ─> rec: solve_before + stopped flag ─> duty_switch.leg_rule ─┐
                            └─> config: duty_leg_before + flag ─> optimizer._leg_rule ───┤
                                                     duty_legs.entry_rule(split, cfg, before, stopped) ─> LegRule
LegRule ─> _legs ─> _split ─> _with_minimums (R1: run cut at entry, today's exit; R2: today's run)
        ─> planner: availability, delivered_space, switch_weight, switch_ban   ─> arbiter: served_leg
```

**Invariants (corrected).**
- A step's legs differ from today's only at a split step whose hot-water slot is an entry. That is a hot-water share served first right after an idle step, or at step 0 of a stopped plan whose `before` is hot water (spike p2: 0 moved elsewhere).
- Under rule "space", every array equals today's: the hot-water share follows the heating share in its own step, so it is never an entry.
- A leg followed by idle steps keeps today's run length.
- With `dhw_min` 0, every array equals today's.
- R1 still only lengthens hot water or merges to it, so the fixed point stays capped at two passes a step.
- An unknown or pending running class reads not stopped, which is today's reading (class N-restart).
- Arbiter and planner build `LegRule` from one `_fields` write.

## 4. Sibling sites (command at the base)

`git grep -n "entry_rule(\|solve_before\|duty_leg_before\|_mode_runs(\|_kept_minutes(\|rec\.leg\b\|_leg_rule(\|LegRule(" -- custom_components` returns these sites. Round 1's `before=` missed the positional ones; this command catches them.
- `duty_legs.py:45` "class LegRule", `duty_legs.py:67` "DEFAULT_RULE = LegRule" and `duty_legs.py:98` "return LegRule": the new field defaults false, so they are unchanged.
- `duty_legs.py:101`: change 2.
- `duty_legs.py:145`, `:193`: change 1.
- `duty_legs.py:213`, `:359`: `LegRule(*rule)`, which carries the field.
- `duty_switch.py:481`, `:696`, `:698`, `:700`: change 2, the producer.
- `duty_switch.py:569`: **change 2, the arbiter's caller.**
- `duty_switch.py:517`, `:518`, `:612`, `:614`, `:621`, `:626`: `rec.leg` and the keep (change 3), out of scope by design.
- `optimizer.py:275`, `:277`, `:279`, `:2823`: change 2.
- `optimizer.py:299`, `:366`, `:465`: readers of `_leg_rule`, unchanged.

Under `tests/`, `features.py` and `features_plan.py` build `LegRule` and call `entry_rule`. Their positional calls stay valid with a defaulted field, and the fixer re-runs the grep there. Class checks: the new read of `running_signal.running_now` is traced to its tail by the fixer (settled class, pending change, restart, never-fed signal). `N-comment-style` applies to `duty_legs.py`.

## 5. Evidence, by file (tests homed by `dev/audit/harnesses/features_freeze.py --seam`)

- **Failing test:** the failing case serves step 3 hot water for at least 10 min (5 at the base). The test also pins the null, the control, and point 1's rule-"space" case unchanged.
- **Step-0 tests:** `before` DHW with the flag set lengthens the leg; with it unset the leg does not lengthen.
- **Parity test (point 2):** on a `_Record` with `leg` in hot-water mode and a settled stopped signal, call `_fields`. Its config's `optimizer._leg_rule` must equal `duty_switch.leg_rule`. `served_leg` at step 0, minute 6, must serve the step-0 leg `plan_legs` gives under that rule: hot water at the head, space at the base.
- **Harness arm:** spike p2 is committed under `dev/audit/harnesses/`. It prints the three figures of section 1 per arm. The arm reads the entries-from-stop count at the base and the head. Its null is the rule-"space" arms and the moved-elsewhere count, both 0.
- **Mutation targets:**
  - the entry cut in R1's run start;
  - the exit end left on today's (cutting it too must fail point 1's case);
  - R2 on today's run;
  - the stopped test at slot 0;
  - the producer's flag in `_fields`;
  - each of the two `entry_rule` callers dropping the flag (the parity test kills both).
- **Goldens:** `python3 tests/env_drift.py --all`; claim any value-bearing move per `claim-files.md`. Solve time: `tests/stress.py` at base and head.

## 6. Files, position, carries

`files` becomes `custom_components/heatpump_optimizer/duty_legs.py`, `custom_components/heatpump_optimizer/duty_switch.py`, `custom_components/heatpump_optimizer/optimizer.py` and the tests. Size M stays. Hot: those three. #3907 edits `optimizer.py` in other hunks, so this group goes serial after it. Position: after both predecessors merge, revalidated against each merged diff. Carry 33de40d6 received: not buildable without a tank series; #4044's row is its instrument.

## Notes for the fixer

- Round 1's items d1 to d5 stand unchanged (`design/R11-OUTSIDE-DHW-SHORT-CHARGE` 8cb0174e). Carry: R11-OUTSIDE-DHW-SHORT-CHARGE (items d1-d5)
- `optimizer.py` gains one config field and one argument. Pay for them in the same file, or stop and ask before the push (`structure.py`). Carry: R11-OUTSIDE-DHW-SHORT-CHARGE (item d4)
- A hot-water share entered from running heating (rule "space", 28.11. 15:00) is left at today's length. No finding names it, and #4044's row (`tank_open`, `no-rise`) is the instrument that would. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE (item d6)

Seat tokens: the harness reports none for this seat.
