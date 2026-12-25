Fix review: blocked f53f834f1dd2632ce455daafde838ee23ddaa481 regression: a reload that cancels the scenario offer's integration lookup leaves every later lookup waiting until Home Assistant restarts
pending-ci: gate

One blocking finding. Every other part of batch C was read without a code objection; what passed is listed below.

## Blocking: the cancelled lookup

`scenario_offer._external_installed` asks Home Assistant's loader for the optional integration `nuclear_whatif`. The loader answers many callers from one future: the first caller stores it, awaits, and then sets it. It has no clean-up, so a first caller that is cancelled in between leaves a future nobody sets. Every later caller of that domain waits for it, with no limit. The same code stands in 2025.6.0 (`loader.py` 1365 and 1368) and 2026.12.3 (1549 and 1552).

**The branch introduces the cancel.** The function is the same on main, but main starts the task with `hass.async_create_task`, and its unload holds no handle on it, so a reload never cancels it. Commit 72c890a5b6 starts it with `spawn(..., stop=True)`, which the unload cancels.

What a user meets: two saves close together can leave a task waiting until the restart. The offer is then never made in that run, and whatever waits for Home Assistant's pending work waits with it.

| measured | main 771c3df7 | this head |
|---|---|---|
| nightly third container, stable 2026.12.3 | 12 rounds, 0 hangs | hang in round 7 |
| the same, floor 2025.6.0 | not run | hang in round 1 |
| `ev/offer_probe.py`: reload inside the lookup, then the next run's lookup | 0 of 2 waiting after 5 s | 1 of 2 waiting; 0 of 2 with the shield below |

Both hang reports show the same two tasks: the test in `async_block_till_done`, and `_external_installed` in the loader's wait for the earlier future. Records: `ciproxy/batchc-hang-floor-c-f53f834f`, `ciproxy/batchc-hang-stable-c-f53f834f`, `ciproxy/batchc-hang-stable-main-771c3df7`.

**The shape that would pass:**

- Inside `_external_installed`, the lookup and its `except` go into one inner coroutine, awaited with `asyncio.shield`. The unload still ends the offer's task; the lookup finishes by itself and sets the future. The `except` must be inside the shield, or a missing integration raises into a task nobody awaits.
- One check that fails on this head: a lookup with the loader's single flight, an unload while it runs, then a second run whose lookup answers. The existing check with `_slow_installed` replaces the whole function, so it cannot see this.
- No time limit is needed: with the shield no caller of ours leaves the future unset. `__init__.py:313` asks for our own domain, which is loaded by then and answered from the cache.
  Carry: R12-CLASS-CLOSE-PRODUCT

## Passed before this finding

- At 56c57cc7, product code equal to this head but for version numbers: `entities.py` 3340, `features_surface.py` 1204, `features_model.py` 625, `features_plan.py` 459, `features_actuation.py` 325, `block_duty.py` 285, `features_inputs.py` 255, `features_dhw.py` 60, `features_cycle.py` 31, closures of four scripts with nothing under-scoped.
- The delta to this head is git's own clean merge of main 771c3df7 and two ledger rows dropped; the branch removes both lines they name.

After the repair these run again: the scripts whose closure holds `scenario_offer.py`, the mutation ledger, the ratchets, and the third container for 12 rounds on stable.

## Not run here

- `class_ratchet.py`, `doc_claims.py`, `structure.py` and the ratchets at this head.
- The replay pair: no record has landed.
