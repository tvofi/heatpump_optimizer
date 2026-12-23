Closes #4480
Closes #4481
Closes #4482
Closes #4483
Closes #4486
Closes #4496
Closes #4757

R12-SEAM-store. Built stacked on #4808, which is on main since; main is merged in, and the diff to review is `origin/main...HEAD`.

A load admits a stored record whole or refuses it loudly (ADR-R12-003):

- **#4480** `store.admitted` refuses a record that lacks a key its consumer indexes (`Domain.required`: a price-tile day's `day`, `sum`, `count`; a receipt line's `sek`). The bad row is dropped alone. Setup no longer fails.
- **#4482** An epoch-number stamp declares its unit (`Domain.epoch_s`) and is bounded at load like an ISO one. Where a consumer takes an age from the stamp (the ceiling samples, the approach clock), one ahead of the clock reads as unset, since an age of 0 would be invented. The room-history ring drops the rows ahead of the clock from every column.
- **#4481** A document with a bounded instant is saved back once, so no later boot re-opens its window. A store whose loader reads `bounded` to tell an unknowable stamp (`Domain.ahead_told`: `energy`, `slab_state`, `pump_duty`) is left as written. A restored boost or block that had to be shortened to its own length is persisted too, which covers a clock error inside the store's eight-hour lead.
- **#4483** Each load that scrubs a leaf, drops a key or refuses a root that is no mapping logs one WARNING with the store and the paths.
- **#4486** A defrost grid that is stored but unreadable as a whole is counted into the one WARNING. The upgrade INFO is logged only when the factors were read.
- **#4496** A failed read blocks every save of that store key, with one WARNING, until a read lands that the store's owner installs. A read that installs nothing (the fuse advisor's, a factory reset's) is `QuarantiningStore.async_peek`: it records no verdict, landed, failed or cancelled, and starts once the read in flight is over. A cancelled read of the owner's counts as one that did not land; an undo's own write replaces deliberately (`async_replace`); a blocked save keeps no digest. The room record reads again on the next cycle.
- A factory reset's undo point declares the documents it holds, so a healthy one with a promise due later is not bounded.

The ISO decode of the bound goes through `drift.stored_instant`, and the P2 exemption that waited on #4808 is deleted.

Behaviour to know:

- A file that stays unreadable is never saved over. That includes a damaged envelope: learning in that store is not persisted until a restart reads the file or the user deletes it. The WARNING says so.
- After a failed read the anti-legionella timer starts from now in memory, as before. It is no longer written to disk, so the next restart that reads the file has the true instant.
- The load trusts the reading clock. On a host that boots with a clock behind the last stamps, honest stamps read as ahead: they are bounded and saved back at once, the room ring ends at the clock, and ceiling samples past it are dropped. The next ordinary save already wrote bounded ISO stamps; for epoch stamps this is new.
- A factory reset while a learned store or the snapshot store is unread is refused before anything changes (`async_read_landed`): its undo point would hold defaults. The log names the file, and the "not applied" text says so in all six languages. Before, it wrote defaults over the file and went on.
- A cancel (an away period, a manual plan) made while that store is unread is not persisted: the next restart that reads the file brings the stored one back.

Neighbour: when loads and saves run at unload belongs to R12-SEAM-cycle-lifecycle. The save-back runs inside the load, on the loading task, so its rule (a load is never cancelled while a save may wait for it) is relied on and not changed.

## Alternatives

- Default-filling a missing key, and failing setup: both refused by ADR-R12-003.
- Editing each loader's `except` arm: a parallel mechanism per loader. The store already owns the pending-read and newer-document refusals.
- Lifting the block on any landed read: the fuse advisor's own read of the ledger would then let the next save replace the months with defaults.
- A `write_back` argument at each store's construction: replaced by the field's own declaration, which an embedding store carries with it.

## Repair, round 1

Answers the block on `9b1737721e70e5b8b0a98a4bd69ba80608e42673` (`refs/heads/probe/pre-seam-store-caae4689`): `store.peek` sampled the block before its read and put the sample back after, so an owner's read that failed in between was forgotten and the next save replaced the document.

- The verdict is now written by one method, `async_load`, the owner's. `async_peek` shares the scrub and the bound and writes neither the unread nor the newer-release mark, does not save a bounded document back, and logs no "could not be read".
- The same sampling had a second hole, closed by the same change: `async_load` drops the newer-release mark before it reads, so a peek that failed or was cancelled after the owner met a newer release's document let the next save replace that document.
- Home Assistant parks a second load on the first one's future, so a cancelled peek could cancel the owner's read, and a cancelled read set no block. The peek waits first, and a cancelled owner's read now blocks saves until one lands.

Alternatives: waiting for the read in flight inside `peek` (the reviewer's trial) closes the reported order, not a peek by a second instance of the key, nor the lost newer-release mark. Sampling after the read keeps two writers of one fact.

## Head

`465a35b94dad675d6737d9fe873df7faba7aefb5`: one commit on `caae4689662dfa20871d07952f6189991513ec95`. The resolution on wave 1b was not on origin within the ten minutes the brief gives, so by the orchestrator's note the repair is built on `caae4689`; the pull request's own head does not move. `custom_components/` is identical at `caae4689` and at `9b173772` (the review). `git merge-tree --write-tree origin/main HEAD` reports no conflict with `d92805c868dc0cd558f0b95c643a9781fc9f41a7`, 2026-12-23T20:26Z.

The repair's figures and mutants were taken on this head's `custom_components/` and `tests/finite_boundary.py`, before the last edit, which renamed the read of two fakes in `tests/features.py`; that script and `tests/entities.py` ran at the head. The rest were taken at `caae4689662dfa20871d07952f6189991513ec95`, with main merged at `96384820e3c22d90f23537ab177ff84b990ac895` (#4808's merge), and are not re-taken: they measure loads by the owner. "Before" there is #4808's head `cfd6c77fc547bbcf96dfb4e1c96b83611880307f`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --cmd 'python3 <script>' --mutant '<file>:<line> <operator>'`, at `caae4689662dfa20871d07952f6189991513ec95`:

- `PROOF custom_components/heatpump_optimizer/boost.py:802 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/defrost.py:566 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:668 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/room_record.py:73 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:1166 CALL_DEL: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:436 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`

The repair, `--diff caae4689662dfa20871d07952f6189991513ec95...HEAD`:

- `PROOF custom_components/heatpump_optimizer/store.py:1171 CALL_DEL: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`

All other mutants `--list` draws from the repair are killed by `tests/finite_boundary.py`, but one: `store.py` `_surface_version` `LINE_REVERT` puts back the expression `_where` returns, and is equivalent. The `BOOLOP` of the wait in `async_peek` is killed by a hang, not a failed check.

The same new checks on #4808's production code: `tests/finite_boundary.py` fails both unread checks and stops at the undeclared `epoch_s`; `tests/features_model.py` 2, `tests/features_actuation.py` 2, `tests/features_inputs.py` 2 and `tests/features_surface.py` 2 checks fail, each naming its issue.

## Null control

- The overlap check is red on `caae4689`'s production code and green here. Its control is in it: where the owner's read lands, the save must replace the document, so a store that blocks always fails it.
- `$EXPORT/peek_race_coord.py`: `early` and `ok` read the same at both ends.
- A healthy document of every store loads byte-identical and logs nothing (`tests/finite_boundary.py`).
- Stores written by v11.0.5's own savers, driven to the first actuator writes: `prev_write_diff=0`, `prev_escapes=0`, `prev_cycle_failed=0` (`$EXPORT/D1-k2/B/prev_release.py`). An existing install loads unchanged.
- An honest boost or block is restored without a write. A ring the clock has reached loads whole. A readable v1 defrost record keeps its factors and its INFO, and a v2 one is silent.
- Every harness below has a control arm; each control reads the same at both ends.

## Figures

Finder harnesses, exported from `refs/heads/r12pre/find/D1-k2` and `refs/heads/r12pre/find/D1-k3` into `$EXPORT` (first eight digits of each sha1 given), at #4808's head and at this branch:

| issue | harness | metric | #4808 | this branch |
|---|---|---|---|---|
| #4480 | `$EXPORT/D1-k2/A/missing_key.py` `c46c91fd` | `setup_failed`, three tile keys | 2, 2, 2 | 0, 0, 0 |
| #4480 | `$EXPORT/D1-k2/A/missing_key.py` | `load_raised`, two receipt shapes | 2, 2 | 0, 0 |
| #4480 | `$EXPORT/D1-k2/B/tile_day_keys.py` `4c252397` | `failed_setups` of 18 | 18 | 0 |
| #4481 | `$EXPORT/D1-k2/A/boost_rearm.py` `ee7cf679` | `ahead.rearmed` of 4 restarts | 4 | 0 |
| #4482 | `$EXPORT/D1-k2/A/clock_ahead.py` `916c29e4` | `room_history_rows_closed_arm` (control 8) | 0 | 8 |
| #4482 | `$EXPORT/D1-k2/A/clock_ahead.py` | `stores_with_ahead_stamp_surviving` | 9 | 1 |
| #4483 | `$EXPORT/D1-k2/A/store_fuzz.py` `01918816`, 200 mutants | `silent`: accuracy, boost, manual_plan, off_restore | 10, 0, 14, 20 | 0, 0, 0, 0 |
| #4483 | `$EXPORT/D1-k2/B/store_versions.py` `9bc9899b`, four stores | `versions_unwarned` | 4 | 0 |
| #4486 | `$EXPORT/D1-k2/B/v1_migrations.py` `1bbd7673` | `silent_drop`, `claimed_kept` of 200 | 68, 61 | 0, 0 |
| #4496 | `ex3` `ce0e7fca` | `records_overwritten`, `persisted_age_days` | 1, 0.0 | 0, 6.0 |
| #4496 | `ex2` `06453d59` | `hours_lost_fault`, `samples_kept_fault` | 24, 0 | 0, 40 |
| #4496 | `ex4` `26f4a9f1` | `rows_after_injected` (null 113) | 12 | 113 |

Repair, the reviewer's harnesses, `$EXPORT/peek_race_coord.py` (sha1 `35a61d8a`) and `$EXPORT/peek_race.py` (sha1 `fb23bd1f`), exported from `refs/heads/probe/pre-seam-store-caae4689`:

| harness | arm | `caae4689` | this head |
|---|---|---|---|
| `peek_race_coord.py`, real setup | `late` | `months_kept=0 blocked=0` | `months_kept=1 blocked=1` |
| `peek_race_coord.py` | `early` (control) | `1`, `1` | `1`, `1` |
| `peek_race_coord.py` | `ok` (control) | `1`, `0` | `1`, `0` |
| `peek_race.py` | `shared.overlap`, `separate.overlap` | `kept=0` | `kept=1` |
| `peek_race.py` | `owner_first`; `healthy` (controls) | `1`; `0` | `1`; `0` |

- `peek_race.py` calls the removed `s.peek(st)`; at this head that one call reads `st.async_peek()`.
- Domain of the block: `tests/finite_boundary.py` `_kept_document_arm` drives the product of load future (shared as Home Assistant's, or none), start order (3), the owner's outcome (lands, fails, cancelled, newer), the advisor's (lands, fails, cancelled) and which ends last (2): 144 cases, each required to keep the document exactly when the owner's read did not land.
- Seams: `grep -rnE 'async_load\(|load_mapping\(|async_peek\(' custom_components/heatpump_optimizer` lists every reader. Two install nothing while the store lives on, `_async_store_documents` and `_stored_fuse_advisor`, and both peek. `off_restore.async_forget` reads, then removes the store. Every other one installs what it read.
- The one ahead stamp surviving is the room ring's document on disk: its loader drops those rows at every load until the ring is next saved, so no window opens from it.
- `scenario_offer` reads `silent=174` at both ends: the harness's setup never loads that store. `tests/finite_boundary.py` drives its loader and requires the WARNING.
- Seams: `store.DOMAINS` fields with `epoch_s` are 13, and the sweep drives each (`epoch_stamp_fields_driven=13`). Its census refuses any stored number of an epoch's size that no declaration names. Every one of the 23 store loaders is driven for the failed read, the scrub WARNING and the save-back.
- Input domain of the bound: fourteen leaf rules by value (seconds, minutes, a column, integer and real, a flag, empty, unset, at the clock, 15, 16 and 5000 digits, `Z` instants) in `tests/finite_boundary.py`.
- `python3 tools/audit/classes/ratchet.py`: P1 39 and N-swallowed-failure 56 at #4808's head; 39 and 54 at this branch, each at its record (the 54 came with main). N-future-instant and N12-default-overwrites-store have no enumerator there; the sweep above is the class's cited count (0 stamps ahead reach a loader).
- `python3 tests/structure.py`: passes; `class_excess_loc` 16362 to 16361, recorded. No raise.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`
- Every script `tests/closure.py select --diff origin/main` names, run one by one with `GOLDEN_MODE=drift` against main: exit 0, goldens unmoved. 

## Setup matrix

The load boundary does not read the configuration, so its rules hold for every setup. Where a case differs:

| setup | behaviour | checked by |
|---|---|---|
| no hot water | a restored hot-water boost or block is dropped by the first cycle, as before; no hot-water store exists to bound | `tests/features_actuation.py`, `tests/golden.py` |
| one zone, several zones, no room list | the space boost is one record; without a room list there is no room ring and no file | `tests/features_inputs.py` |
| combi tank, separate tanks | the boost, legionella and draw stores have one shape in both | `tests/finite_boundary.py` |
| hybrid source | two switches and no instant: nothing to bound; failed read and scrub as every store | `tests/finite_boundary.py` |
| control on or off | the duty ledger's document is kept as written, so its rows ahead of the clock stay refused | `tests/features_surface.py` |

## Unpinned sites

The repair's 12 sites, each driven on this production code and killed by `tests/finite_boundary.py`:

- `custom_components/heatpump_optimizer/coordinator.py:1556 RETURN_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1024 RETURN_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1144 GUARD_OFF`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1147 RETURN_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1156 BOOLOP`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1156 GUARD_OFF`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1162 RETURN_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1166 RAISE_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1169 RAISE_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1172 RAISE_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1181 RAISE_DEL`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.
- `custom_components/heatpump_optimizer/store.py:1191 BOOLOP`: pinned by `mutation-autofix`; `tests/finite_boundary.py` fails on it.

The other sites the pull request adds were pinned before the repair; the rows of the lines it replaced are dropped (8 files under `tests/mutation_ledger/`).

## Red checks

`none` at this head. Found and fixed before the handoff:

- `tests/features_surface.py`: the duty ledger kept a row whose start had been saved back bounded. Its `start` declares `ahead_told`.
- `tests/typing_ruler.py` (two untyped reads), `tests/entities.py` (the barrier and P2 registries) and `tests/doc_claims.py` (one docstring sentence, one untranslated error since replaced).
- `tests/features.py`, on the repair: two fake ledger stores answered the advisor's read as `async_load`; they answer `async_peek`. `_stored_fuse_advisor` reads any error as no advice, so only one of the two showed it.
- A reading of the diff against its base: the fuse advisor's read lifted the block, and narrower cases of the same rule (a failed read by a non-owner, a reset over an unread store, a cancelled retry, the digest, the undo point's lead). `tests/finite_boundary.py` `_kept_document_arm` drives each.
- `tests / mutation` at 465a35b94dad: red by construction on the 12 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

