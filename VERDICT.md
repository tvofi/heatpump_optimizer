Fix review: blocked 95b3f25cce2d03d8950d61829a4cbf16334974bd class-open: the steady_pair key omits the horizon, the thermal params and the solve config

bus-nonce: bb8847e0136b3fce419b07716803dec7

First review round.

## Block

**#4479 is not closed: the kept live half is still reused under a key that omits live state.** `WhatIfSnapshot.steady_key` (whatif.py) says it covers "every live input the pair reads (#4479)". It does not. Each half of the pair is also built from `horizon` (prices, price_known, price_sigma, outdoor, wind, solar, precipitation, humidity, snowfall, PV surplus), `params` and `config`, and async_simulate reads those afresh on every ask (`_forecast_arrays`, `_solve_hubs`). None of the three is in the key; `params` only enters through the approach. When one moves while the plan object and `state` stay the same, the old live half is differenced against a new what-if half. That is the issue's own symptom, at a larger size.

Correct value for an identity what-if (power_cap_kw=1000) is 0. Readings at this head:

| what moved between two asks in one quarter-hour | held_solves | monthly_steady_cost_delta |
|---|---|---|
| nothing (null) | 1 | -0.0 |
| humidity (the fixed case) | 2 | -0.0 |
| published prices x1.5 | 1 | **354.31** |
| heat_loss_coefficient x1.3 | 1 | **217.09** |
| target_temp +1 | 1 | 0.01 |

The base 241d4b36b1f5 gives the same 354.31, 217.09 and 0.01, so this PR does not introduce the gap. It leaves it open under a claim to have closed it. These rows write the coordinator directly (`ev/harness/rv_key.py --sequential`).

**Reached through the real refresh path** (`ev/harness/rv_reach.py`, WIN=fetch): `_async_update_data` updates the state first and fetches prices after it. Ask 1 lands while the price request is in flight. The request returns new prices and the scheduled solve starts. Ask 2 comes 31 s after ask 1, on the user path (limited=True), in the same quarter-hour, before the new plan lands. The plan object and the state are equal, and ask 2 publishes **124.94** at head and at base. With unchanged prices the same run publishes 0.0. The price HTTP fetch is replaced, the weather, solar, price-shape and actuation steps are stubbed, and the scheduled solve is held in flight; the ordering is production's.

One window I tried does not reach it: with ask 1 before the cycle starts, this configuration's ECL110 displacement changed the state, so the key missed and ask 2 read 0.0. I did not measure that window on an install without an ECL110 (my switch to turn it off had no effect).

**What closes it.** Put the horizon arrays, `config` and `params` in the key. A trial key adding a pickle of (horizon, config, params) reads 0.0 on prices, heat loss and target, still reuses the kept half when nothing moved (held_solves=1), and passes all 7 of the PR's checks. It is a proof that the gap is the key, not a proposed spelling.

**The test must pin the key's members.** The PR's check moves only humidity. Deleting any one of these from `steady_key` leaves all 7 R12-SEAM-cycle checks green: optimizer_active, space_blocked, dhw_blocked, solved_running, lift, margins, source, approach, quiet_key, quiet_config. Drive one ask pair per member, with prices, params and config among them. I ran these ten against the standalone section, not the whole of tests/features.py.

## Findings

- A scheduled cycle, not only the service call, now refuses to solve when fewer than four published quarters remain, for example after 23:15 when tomorrow's prices are late; the last plan then stays in effect. Carry: dismissed: #4454 asks for a guard on published steps and the PR body states the shared guard

## Evidence

- The other six fixes hold. My 13 targeted mutants are all killed by the PR's section, and the unmutated control passes: both #4454 guards, #4479 snapshot, key and mold member, #4548, four #4565 hand-offs, #4688, both #4696 seams (`ev/logs/mutants.log`, `ev/harness/mut.py`).
- Finder harnesses re-run, base 241d4b36b1f5 then head: detect.py instances 1 then 0; probe.py updates 1 then 2, control 2 and 2; race_steady_pair.py race 41.67 then -0.0, sequential 41.67 then -0.0, no-writer -0.0 at both; ctx_republish.py 3 then 0; ctx_holders.py stale_republish 2 then 0 and stale_across_await 17 then 15; svcB_run_optimization.py rows1_raised False then True, rows48, rows3 and rows2 unchanged. All match the body.
- sc_live_model.py runs, but at n=600 I did not take a base and head comparison from it; the body discloses that it reads flat by design. The companion check in tests/features.py fails for each of the four hand-offs when its copy is removed.
- Issue #4565's enumerating rule names sc_offloop_args.py. Its source is not on the finder ref, so I could not re-run its count of 7 live arguments. A read of every off-loop call site found no live thermal model or sysid experiment left; learner_samples is an int.
- Architecture score dS +5.6355 IMPROVES re-derived (shared_inplace_writes 1 to 0, private_cross_module 7 to 6). tests/structure.py passes with class_excess_loc 16356, max_class_loc 7399, module_excess_loc 21502, all lower than main's budgets.
- Claims hygiene against origin/main is ok. VERSION, the manifest, RELEASE_NOTES.md, the golden files and tests/closures.json are untouched. The head merges cleanly with origin/main at 733cc7fc7f.
- CI at this head: the last classify line is "WAIT 95b3f25cce2d03d8950d61829a4cbf16334974bd pending: gate red: none". The block does not depend on it.
- Not re-run by me: whole tests/features.py, tests/entities.py, tests/features_plan.py, env_drift.py --all, and the mutation table. The body's per-script pass counts are therefore not re-derived.
- Instruments built by this reviewer, not the finder: rv_key.py and rv_reach.py (both derived from the finder's race_steady_pair.py), slice.py (runs the PR's features section standalone), mut.py.
- review_packet.py refused with head-ready because its classify read GraphQL, which this environment denies; the packet was still written, and I ran classify separately.
