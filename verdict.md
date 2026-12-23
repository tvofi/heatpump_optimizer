Fix review: blocked df43263889ee8dc085fe48a2b3de6bdd52d89748 class-open: axis every task spawn in the package unenumerated (e.g. custom_components/heatpump_optimizer/circulation.py:47)

Round 1, full first review of the handoff head above, merge base 6502411cdb458605dea7a4404789603bb46815ff.

The pull request is #4876 at `1486de06f3583db0a69437344f1f17c4c8143403`, and this verdict holds there too. I read that difference: a merge of `origin/main` 3938f8d7d1, which changes nothing under `custom_components/`, and one commit adding `dev/programme/delivery/4876.md`, one line. `review_carry.py` prints CARRY. Re-taken at that head: the ratchet row reads the same eight seams, and `circulation.py:47` is the same line.

## Blocking

1. **Two spawns in the package are on neither list, and no stated residue covers them.** The body says the enumerator "lists every task spawn in the package and leaves out only those it can show an owner for". ADR-R12-045's group asks for every spawn unload neither cancels nor awaits, with each one left out named.
   - `circulation.py:47`, `_send`: `hass.services.async_call("homeassistant", ...)` without `blocking`, which defaults to False. Home Assistant then runs the call as a free-standing task of its own. It is the only `async_call` in the package without `blocking=True` (`ev/async_call_sites.txt`). Measured on Home Assistant 2026.12.3 with the package's own `_send` and a 1 s service (`ev/service_task.py`): after the entry's `_async_process_on_unload`, 1 task is alive and the switch write lands later. Control with `blocking=True`: 0 alive. This is the class's mechanism on a pump switch: a command sent for an entry that is gone. `_send` is also the unload restore's own write, so unload returns before that restore has landed.
   - `coordinator.py:6820`, `_tibber_start_reauth`: `entry.async_start_reauth(self.hass)`. Read in 2026.12.3's `config_entries.py`, not run: it calls `hass.async_create_task`, not the entry's own spawner, so unload does not hold the task.
   - The residue names only tasks Home Assistant makes "for a coroutine listener or timer", and `asyncio.gather`. Neither spawn is either.
   - Why it matters here: R12-SEAM-cycle-lifecycle is judged by this count. It could reach 0 with the circulation write still open.
   - Closes it: list a service call that is not `blocking=True` as a spawn, with a plant, and re-record the count (9 with `circulation.py:47`). List `async_start_reauth`, or name it in the residue with the reason.
   - Carry: none, fixed in this pull request. If the owner of the plan prefers it as residue instead, it goes in R12-SEAM-cycle-lifecycle's brief with both sites named.

2. **The predicate passes untracked spawns as owned, or misses them, in these shapes.** From my own 29 plants on the null fixture (`ev/attack.py`; the reviewer's instrument, not the finder's). No spawn in the tree has any of these shapes today: I read all ten owned sites and each is rightly owned. The barrier exists to refuse the ninth, and these would get through.
   - `rec.task = spawn` in a class whose `async_shutdown` cancels `self.task`: owned by attribute name alone, receiver ignored.
   - `self._q['task'] = spawn` with only `self._q['timer'].cancel()` in shutdown: owned, key ignored.
   - `await asyncio.wait_for(self.flush(bool(self._t)), 5)`: owned, because the slot is mentioned anywhere inside an awaited argument.
   - A slot overwritten while its task runs, so shutdown reaches only the last one: owned.
   - `entry = Registry()` then `entry.async_create_task(hass, ...)`: owned, because only a rebinding to a name or attribute is refused, not to a call.
   - `asyncio.Task(coro)`, and `getattr` with a computed name: not seen.
   - Closes it: compare the receiver and constant key, require the awaited argument to be the held task or a collection of them, add `Task`. State as residue what is not decidable from source (overwritten slot, computed name, entry bound to a call).
   - Carry: none, fixed in this pull request.

## Notes

- Note: count: a tuple-bound alias called twice reads 1 site, not 2; `go = entry.async_create_task; go(hass, ...)` is listed although the entry owns it, which is the safe direction. Carry: none, optional in this pull request.
- Note: carry-missing: the body's `Forward-carry` is `none`, but the coroutine-timer residue has real members at the class's seam: `_tick` at `pump_arbiter.py:2136` and `:2328`, and `_due` at `off_restore.py:438`. Unsubscribing does not end a run already started, and `:2328`'s `_tick` runs the same `apply` that D1-s1-71 names. Carry: R12-SEAM-cycle-lifecycle's brief.
- Note: pending-ci: gate. At `1486de06f3` several lanes, `tests / mutation` and `closure-scope` among them, were still running when read; none had failed (`ev/newhead_checks.txt`).
- Note: red: `N-swallowed-failure` reads 56 against 54 on the unmodified merge base here too, so this diff does not cause it. Carry: none, not this group's.

## What I re-ran

- Enumerator at head: `seams=8 owned=10`; at the round-12 baseline 3b7bae2f98: the same eight functions and the same counts. Every spawner name a plain grep finds in the package is on one of the two lists.
- Finding texts at 8b5cf8ff: every function D1-s1-05 and D1-s1-71 name is on the list, as the body says.
- The body's mutation table: all five rows reproduce, with the stated counts and exit codes (`ev/mutation_table.txt`).
- Null control, 25 plants, two refusals: `failed=0`.
- Drawn mutants, against `tests/class_ratchet.py N-untracked-task` as a process: all 273 drawn, 253 killed (11 of those by a 40 s timeout, on a loaded machine), 20 survived (`ev/mutants.txt`). 19 are on the body's list. The body's other three (`:585`, `:586` twice) die here because I run the file as a process, as the body predicts. The one not on its list, `:582 RETURN_DEL`, is equivalent: `sys.exit(None)` is also exit 0. No `mutation-vacuous` item.
- `fold_ledger.py check`, `agreement_py.py --run`, `check-wave-script.mjs`, `structure.py`: pass. `doc_claims.py`: exit 0. `entities.py`: had not finished here when this was written, so no result; CI's lane carries it.
- `env_drift.py --all`: did not finish in 220 s, so no result. The diff touches no production, golden or claim file.
- `VERSION`, the manifest and the notes heading are untouched. `git merge-tree` against main is clean (`tests/closures.json` resolved by its driver). The two `tests/closures.json` rows are the new file.
- Home Assistant's `_async_process_on_unload` reads as the body describes it.
- Steps 16 and 17: not applicable, no actuator or UI change.

RESULT blocking=2 notes=4
