DONE

# audit-lost-work-c: what the older handoff branches hold that never shipped

Compared with main 5f85c2f174 and the running merges: handoff/r12-brc-engine-fixes 22fe976d3a ("engine-fixes" below), handoff-wip/r12-brc-ckpt2 f24cf262ab, handoff-wip/r12-late-repairs bbd66bd967, handoff/r12-safety-s0 65093fe1b9, handoff/r12-m4-records 62b51c5ee7. The brief says six branches and lists seven; all seven were read.

## Answer

- **One piece is LOST: a test (C1).** It checks that a house whose zone groups name thermostats and valves still writes to the heat pump alone. It applies cleanly to main and to the three code merges tried, and passes on main. Recommended for merge 2: 30 lines, test only.
- **No product fix is lost.**
- **All four engine branches are ancestors of engine-fixes**, so their work ships if that merge ships. None of them is on main. If engine-fixes does not make v12.0.0, all of it becomes a carry.
- Two observations need an owner but are not lost work of these branches (O1, O2 below).

## Table

| branch | piece | verdict | evidence |
|---|---|---|---|
| fix/r12-seam-inputs-guards | the kw_overflow test of #4503 | SHIPPED | main's tests/features_inputs.py, lines 4260 to 4359, with the same 1e307 litres in one second. Run on main: 405 of 405 pass; with the finiteness test of `kw` taken out of `simulate_wood_slots`, exactly this check fails |
| r12-batch-i2-simplify-r2 | an empty hot-water schedule no longer crashes `_refused_heat` | SHIPPED | main's optimizer.py line 2139 |
| same | four wood_share sites | SHIPPED | the three ledger rows (3cfb2127 covers two sites, 3695f0bb, 3eb2839c) are on main |
| same | 18 other ledger rows (828931b47a) | SHIPPED or REPLACED | 7 are on main. The source lines of the other 11 no longer stand as pinned, and none of the 11 is among main's 13 unpinned sites (first audit, L2) |
| same | the "why now" check starts at 18.3 C | REPLACED | main has the check with its own start; only the wording and the start differ |
| same | a house of groups writes to the heat pump alone | **LOST (C1)** | on no compared tree |
| r12-fix-config-validation-p3 | the setup currency check's sensors publish prices (#4463) | REPLACED | main's tests/config_flow_steps.py line 11346 gives both sensors the full price series and says why |
| same, from its merged base | forecast summary that skips unreadable stamps | REPLACED | main's `horizon_summary` takes only rows the reader admits (`repair_row` drops the others), checked in tests/debug_collect.py from line 3760 |
| same, from its merged base | backfill rows of #4469 | REPLACED | main keeps nothing under the entry id at all; checks in tests/entities.py from line 19234 |
| same, from its merged base | four actuation checks (D16-k2-7, frost hold, #4411, the 45 s settling) | REPLACED | main has each one under the same tag with the later rule, tests/features_actuation.py lines 5277, 5534, 5699 and 5904 |
| r12-one-engine-cpu | zone engine speed-ups (five commits) | SHIPPED in engine-fixes, not on main | ancestor of engine-fixes; `_flow_balance`, `_run_span`, `full_tracks`, `zone_circuits`, and the section R12-ONE-ENGINE-CPU in tests/features_surface.py |
| r12-one-engine-final-r3 | one engine for all zone simulations (eb337096eb) | SHIPPED in engine-fixes, not on main | ancestor; `step_legacy_two_zone` is gone there and still on main |
| r12-one-engine-final-r3 | slab floor and the guards for a zero slab transfer (a955df6c49) | SHIPPED in engine-fixes, not on main | ancestor; the guards stand in `sysid.py` and `valve_store.py`, the regression check in tests/features_model.py line 15611 |
| r12-one-engine-final-r4 | thread pins and a measured thread factor in r12_direct_slab_curve.py | SHIPPED | engine-fixes has both. Main pins the threads too, but its `_emit_thread_factor` prints a fixed 1.0 and nothing calls it |
| r12-one-engine-final-r5 | merge with main, one release loop in `optimize` | SHIPPED in engine-fixes, not on main | ancestor; the rest of the merge is main's own |
| -r3 to -r5 | 185 lines found on no compared tree | REPLACED | later rewrites on engine-fixes itself: the combi store's own model replaces `PlanLimits` and `limits_at`, one-zone speed work rewrites the span walk, and three checks are reworded |

## The lost piece

### C1. A house of zone groups writes to the heat pump alone (test, R12-NZONE, batch I-2)

**What it does.** It sets up a house of three zone groups that store thermostats and valves. It runs a cycle, a cut, a reload and the end of its grace period, and collects every entity that a service call reached. No `climate.` or `valve.` entity may be among them, and the set must equal that of the same house without them.

**How it was lost.** 6f9a0cef28 wrote it. 548e4c8ef2 on r12-batch-i2-simplify-r2 adapted it to groups without a slot. 3e496d4841 (batch I-2 r7, "align tests with Q-AG r4 + origin/main") then deleted it with its two helpers, and the message does not mention it. Its sibling checks from the same commit are on main. It never stood on main itself.

**Why it matters.** `ZoneActuationSlot` is on main and says it is "acted on by nothing yet". No check found holds that.

**Measured on main**, with a planted fault that sends `climate.set_temperature` to a group's stored thermostats after each cycle:

| tree | script | result |
|---|---|---|
| main with the check | features_actuation.py | 738 of 738 pass |
| main with the fault, no check | features_actuation.py | 737 of 737 pass: the fault lives |
| same | features_surface.py, features_inputs.py, features_cycle.py | 1460, 405 and 105 pass: the fault lives |
| main with the fault and the check | features_actuation.py | exactly this check fails |

The other scripts were not run with the fault. The fault is an added call, so no ledger mutant stands for it.

- File: tests/features_actuation.py, just before the section "R12-SEAM-actuation-release-F: what a let-go writes". No new imports.
- Applies cleanly to main, engine-fixes, r12-late-repairs and r12-safety-s0. It was run on main only.
- Use the form below, from r12-one-engine-final-r5. The form on r12-batch-i2-simplify-r2 asserts that the slot class is gone, which is false on main.

```python
async def _zr_solved(_hass, _optimizer, inputs):
    """A plan that heats from its first step, in place of the solve."""
    return _r11ar_plan("ssssssss", inputs.start_time)


async def _zr_calls(groups):
    """Every entity a call reached through a cycle, a cut, a reload's unload and the end of its grace; the groups that ran."""
    with _zr_mock.patch.object(_zr_cm, "_await_optimize", _zr_solved):
        hass, entry, coord, _landed = await _lc_setup(zone_groups=_zr_zg.serialize_zone_groups(groups))
        await coord._async_update_data()
    await _rb_or.async_arm(hass, entry, coord.effective_config, _ca_pa.ROW)
    await _lc_cut(hass, entry, coord)
    await _lc_unload(hass, entry, final=False)
    await _rb_or.async_expire(hass, entry)
    named = [(call[2] or {}).get("entity_id") for call in hass.services.calls]
    return {e for one in named for e in (one if isinstance(one, list) else [one])}, coord._ctx._thermal_params.zone_groups


_zr_slots = tuple(_zr_replace(g, actuation_slot=_zr_zg.ZoneActuationSlot((f"climate.{g.group_id}",), (f"valve.{g.group_id}",), "climate"))
                  for g in _ZR_THREE)
(_zr_reached, _zr_stored), (_zr_plain, _) = _lc_run(_zr_calls(_zr_slots)), _lc_run(_zr_calls(_ZR_THREE))
R.check("a house whose groups store thermostats and valves writes to the heat pump alone, through a cycle, a cut, an unload and its grace",
        _zr_stored == _zr_slots and "switch.hp" in _zr_reached and not {e for e in _zr_reached if e and e.startswith(("climate.", "valve."))}
        and _zr_reached == _zr_plain, str(_zr_reached))
```

## Seen on the way

**O1. The unused zone actuation slot came back (product, no behaviour).** 68cabfb91f removed `ZoneActuationSlot` and its reader because nothing used them, and that reached main with #4940. #5023 brought the class and the reader back; the other removals of that commit that were checked stayed. No commit message found gives a reason, but main's tests now expect the zone editor to keep a stored slot, so it may be wanted. Round 13: keep or remove. C1 needs the slot in the form above; without it, use the i2 form.

**O2. Engine-fixes drops a check that main has.** "Small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit" (main's tests/features_dhw.py line 783) is not on engine-fixes. The merge 7b86f1bdf1, which brought the layered combi store, took it out. That model changes the rule the check was written for, so this may be right. Whoever reviews engine-fixes should confirm that a small-radiator house is still covered. It was not run here.

## Limits

- Lines were compared as text without spaces. The engine branches' leftover lines were traced by function and check name, not each line by line; the ancestry above does not depend on that.
- Engine-fixes was read, not run.
- No id without a register section was looked up; none of these branches' own commits named one as new work.
- The comms topic in the brief has spaces, which the comms script refuses, so `audit-lost-work-c` was used.
