A refused factory reset no longer leaves an undo point, a settings reset keeps the pump's fault-text entities and the tank plumbing answers, the room record is saved when Home Assistant stops, and the store's load admits only what a writer could have stored (ADR-R12-002, ADR-R12-003).

Group R12-SEAM-entry-config-F, second round: `origin/main` at 29be5a78490e575a46c17cc2798f3d868a6f12c8 is merged in. Not stacked on another handoff.

The first review blocked beb3f686027f on one point: merged with main, `tests/class_ratchet.py` counted 32 P7 seams over its recorded 31. The new one was the `min()` over two naive wall times in `store.py`'s `_bound_leaf`. The bound now picks its zone by offset and converts once, so no two stamps are ordered by wall time, and the count is 31 again. No record is raised.

The merge conflicted in one place, `boost.py`'s room-source store, which #4843 made one object per coordinator. This head keeps that object and this branch's clock bound on it.

The `_Reads` docstring now claims what it does: a save waits for the latest load of its key.

| Item | On main | Here |
|---|---|---|
| D6-s11-14/refused-reset-undo | a reset Home Assistant refuses leaves an undo point, which `restore_learned_snapshot` then applies over what was learned since | the undo point is written once the unload is accepted |
| D6-s6-13/fault-text-reset | a settings reset drops `heat_pump_fault_text_entities` | every entity list is kept, by the rule that keeps every entity slot |
| D17-s3-01 | a settings reset drops the tank coupling, the pump inlet and the hot-water exchanger | the three are kept |
| Lead 4, `room_record.py` | Home Assistant's stop drops up to 11 closed rows | the stop event saves them |
| D1-s2-72 | a declared instant in another spelling, a naive one read in another zone, and the room source's instants load ahead of the clock | each is held to the clock |
| D1-s2-73 | stored flags load the text `"false"` as true (the finding counts eight; seven are driven here through their four loaders) | anything but a boolean reads as absent, in every store |
| D1-s2-74 | a save from a second store object of the same key does not wait for the load | reads are tracked per key |
| D7-s3-04 | text and other non-lists load as sample windows | only a list of numbers in range loads |
| Review note (a) of #4897 | taking the in-flight mark off `async_peek` leaves the checks green | the reviewer's arm is a check |
| Review note (b) of #4897 | a cancelled read blocks later saves with a debug line only | the first save it blocks logs one WARNING |
| D1-s2-71 | does not reproduce: #4897 cured it. Future fault-log and draw-ceiling times load held to the clock, and a fault time of 1e14 s reads | pinned by a check, green at both ends |

Not built. The carry check knows no round-12 group, so these are stated here and `## Forward-carry` is `none`:

- D10-s1-01 asks to remove the optimization-interval option. That takes a working setting from users, and its page and texts are files of the config-validation job. It waits for tvofi's ruling.
- D10-s1-04 (`register_backfill_runtime`) is already removed on the handoff r12-fix-config-validation. It is left there.
- D10-s1-02 and D12-s2-02 have no text on origin, on design-input/r12-finding-texts included. They stay open.

`async_step_user` is not touched. `dev/audit/config/scopes.json` is main's own, which already has `tools/release/**` with audit seat D5 s10.

Behaviour to know:

- An unreadable `drift_inputs_healthy` reads as not healthy, so it permits no automatic rollback; an absent one still reads as healthy.
- A room source whose stored time is ahead of the clock is held to now and keeps its charge undecayed. An existing check in `tests/features_inputs.py` pins that, so it is not changed here.
- In a store that states no zone, a naive instant is held to the earlier of UTC and Home Assistant's zone. An honest naive stamp younger than the zone's offset can move back by up to that offset. Every current writer stores aware instants.

Texts written to the new behaviour (ADR-R12-049): `docs/architecture.md` on when the room record is saved, and the docstrings of `room_record.py` and `slab_keep.py`, which claimed that a Home Assistant stop unloads the entry (D5-s4-09). The room source no longer opts out of the bound, so `QuarantiningStore`'s sentence on `lead=None` holds for it (D5-s4-13). The settings reset's texts already said that every assigned entity and the tank layout are kept, and that a refused reset changes nothing; both are now true.

## Alternatives

- Undo point: take it before the unload and withdraw it on refusal. Refused: two writes, and a full ring has already lost its oldest snapshot.
- Fault texts: one more row in the wiring table. Refused: the next entity list would be dropped the same way.
- Flags: `is True` at each loader. Refused as the fix: it leaves the next loader open. Two loaders whose default needed stating carry it as well.
- Naive bound: raise the P7 record, or name the seam as harmless. Refused: the offset states the choice directly and leaves the class count where main has it.
- Same-key stores: one shared store object. Refused: the callers build theirs from different owners; the wait is a property of the key, as the unread mark already is.
- Stop: unload-only keepers that save at least hourly (slab estimate, room source, debug rows) are left as they are. Each states that bound beside its interval.

## Head

`12d93629de2db8c5a1e348295ec056c450e83476`, on `origin/main` 29be5a78490e (read 2026-12-24T08:52:22Z).

## Mutation proof

`mutant_run.py --probe --diff origin/main...HEAD`:

- `PROOF custom_components/heatpump_optimizer/entry_config.py:558 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

By hand, one edit at a time in a fresh copy, each script green on the unmodified copy. The PROOF line, the reworked bound, the merged room-source store and the class ratchet were run at this head; the other edits were run before the review, at beb3f686027f, and were not repeated:

- `tests/features.py`, the factory-reset block: the undo point taken before the unload (the revert) turns "a refused unload changes nothing" red; never taking it, or not saving the ring, stops the block.
- `tests/features_inputs.py`: the stop listener not registered, not flushing, or not released at unload; `CONF_TANK_COUPLING` or `CONF_DHW_EXCHANGER` out of the wiring table; `_stored_window` without its list test, with either bound made strict, or returning none.
- `tests/finite_boundary.py`, the undo point's health flag: inverted, or read after the unload.
- `tests/finite_boundary.py`, the load: flags admitted as before; a declared instant not parsed in every spelling; a naive one held to UTC only, to Home Assistant's zone only, or to the later of the two; a stated zone ignored; the room source without its bound; the health and alarm flags and the heat-source override inverted or read with `bool()`.
- `tests/finite_boundary.py`, the reworked bound: the larger offset instead of the smaller, UTC alone, Home Assistant's zone alone, and a stated zone ignored each turn a D1-s2-72 check red.
- `tests/finite_boundary.py`, the merged room-source store: main's `lead=None` put back turns the listed opt-outs check red.
- `tests/class_ratchet.py`: the earlier `min()` put back reads `P7: seams=32 above its recorded 31`.
- `tests/finite_boundary.py`, reads and saves: reads tracked per object; the in-flight mark off `async_peek` (with it off, all 153 checks passed before this branch's arm was added); a cancelled read setting no mark; the blocked save's WARNING off, or repeated after a failed read; a landed read, a version reset or an undo not clearing the mark.

## Null control

Unmodified main is 29be5a78490e575a46c17cc2798f3d868a6f12c8. With this branch's tests on main's production files:

- `tests/features_inputs.py`: 4 of 190 checks fail: the settings reset over the supported setups (joined tanks and the jacketed tank move, the other eight do not), the stop save, the entity lists, and the sample windows.
- `tests/finite_boundary.py`, its load arm run alone (`_load_admission_arm`): the two flag checks, the instant check and the same-key save check fail. The fault-time and draw-ceiling check passes, which is the reading that closes D1-s2-71.
- `tests/finite_boundary.py`, its kept-document arm: it stops before the blocked save's WARNING check, because main keeps the unread mark as a set and holds no said-already state. That is no reading of the WARNING itself; the hand mutants above are.

The finders' own scripts, from handoff/audit-r12-verify-d6-late, main then here:

- `harnesses/s11/h.py` `reset_menu_not_applied_nothing_changed` (sha1 cf16e4466edf2b48d957a93a2950b35d7b255771): snapshot ring 0->1 and the restore target is the undo point, then 0->0 and it is not.
- `harnesses/s6/h_de.py` `factory_reset_keeps` (sha1 657e9542026ffd465ee2369a7d75441fe09d0536): `heat_pump_fault_text_entities` dropped, then kept. Its other three entity keys are kept at both ends.

Lead 4: `config_entries.py` of Home Assistant 2026.12.3 shuts entries down at the stop event without unloading them, so the unload's save never runs there.

The reworked bound gives the same limit as the `min()` it replaces in every one of 1253964 cases: 498 zones by 1259 instants of 2026, the repeated autumn hour included, with and without a stated zone. The same run with UTC alone differs in 244783, so it can tell.

## Each supported setup

| Setup | Settings reset | Room record at a stop | Pinned by |
|---|---|---|---|
| no DHW; one zone; hybrid | unchanged | no room list: no record, no listener | `tests/features_inputs.py` |
| one zone or several zones with a room source | unchanged | saved with one room and with three | same |
| combi tank, one zone or several | unchanged | not a differing cell | same |
| separate tanks | unchanged when unanswered; a jacketed tank stays jacketed | not a differing cell | same |
| joined tanks | coupling and inlet kept | not a differing cell | same |
| fault texts, room list, PV forecast list, over every two-zone, hot-water and wood combination | all kept, and a plain setting still dropped | not a differing cell | same |

Null control: `tests/env_drift.py` against main moves no golden, and neither claim file is touched.

## Architecture score

`Architecture score: dS +0.0000 NULL`: no metric rises.

## Figures

- `python3 tests/features.py`
- `python3 tests/features_inputs.py`
- `python3 tests/finite_boundary.py`
- `python3 tests/features_surface.py`
- `python3 tests/entities.py`
- `python3 tests/doc_claims.py`
- `python3 tests/config_flow_steps.py`
- `python3 tests/class_ratchet.py`: `failed=0`, P7 31 of 31 recorded
- `python3 tests/typing_ruler.py`
- `python3 tests/structure.py`: the ratchet holds and no budget is raised
- `python3 dev/audit/harnesses/features_freeze.py --check`
- Scoped gate: the 41 scripts `python3 tests/closure.py select` names were each run at this head with `GOLDEN_MODE=drift` against the merge base, side by side instead of through `tests/run.sh`, and each exits 0. `tests/stress.py` and `tests/harness_headers.py` ran alone under the gate lease.
- `python3 tools/audit/archscore/score.py --diff origin/main`
- `python3 tools/pr/ci_predict.py --base origin/main`: no red predicted
- Flag and instant seams: the load arm derives both sets from `store.DOMAINS`, so a field declared later is driven without an edit. The stores that opt out of the bound are `LEAD_OPT_OUTS`, each with its reason; the room source left that list.
- Undo-point seams: `grep -nE "undo_point\(|before_reset" custom_components/heatpump_optimizer/*.py`. One writer, `async_factory_reset`; the readers are `undo_target`, `best_restore` and the undo itself.
- Unload-only savers: the `async_unload_entry` body in `__init__.py`. Room record: closed here. Fault record: already saves at the stop. Slab estimate, room source and debug rows: each saves at least hourly by its own stated interval.

## Unpinned sites

Each was killed by hand as listed above, bar the triaged one, and is pinned by mutation-autofix.

- custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/room_record.py:139 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:216 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:222 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:231 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:942 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:944 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:947 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:950 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:1222 BOOLOP: pinned by mutation-autofix. The mutant loops without end; the script does not finish.
- custom_components/heatpump_optimizer/store.py:1294 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:1297 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/store.py:1348 GUARD_OFF: pinned by mutation-autofix. The script does not finish under it either.

The 16 pins of lines this diff rewrote are deleted by hand, as `ci_predict.py` asks. `room_record.py`'s `if TYPE_CHECKING:` is triaged equivalent, as the other modules' are.

## Red checks

`none` expected at this head. `tests / mutation` is red until mutation-autofix pins the sites above.

Found and fixed before the handoff: `tests/doc_claims.py` (an untyped entry parameter, and a row of `dev/audit/config/supported_installs.json` naming the module whose key reference went, now `config_flow.py`), the listed kept keys in `tests/features.py`, and in `tests/entities.py` the line freeze of `tests/features.py` and the learner barrier, whose register names the reset by the function that writes the undo point.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
