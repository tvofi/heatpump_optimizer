Closes the six Round 12 archscore counter blind spots (`R12-ARCHSCORE-COUNTERS`). The `class-open` verdict on `9f36712654179a20f8358f2a483fca6d030d121d` is answered structurally: what binds a name is read by one walker, `common.node_bindings`, and the domains are generated in `tests/arch_score.py` rather than sampled.

- Closes #4675 (`D7-k1-10`): `unread_private_globals` reads a private binding at module or class scope in any binding form. A load is no read when it is the receiver of an in-place mutation in any spelling `common.mutation_of` knows (bound, held in a local, unbound, `operator` / `heapq` / `bisect`), the name's own load in the value it is rebound to, or a bare statement. `HA_ENTITY_CLASS_ATTRS` and typed instance defaults stay excluded.
- Closes #4678 (`D7-k1-13`, `D7-k1-14`, `D7-k1-15`, `D7-k1-16`): `hub_solve_writes` uses `Engine(indirect=True)`, where a callable is a value like any other: an alias, a lambda, a nested `def`, a `partial` or a table entry carries it to its call, and a nested body is evaluated in its own scope. A container keeps what is put into it by any mutating call or item store and gives it back through any accessor. `event_roots` asks the engine what a callback argument holds, so a wrapper object, a container or a default argument is no way around it.
- Closes #4679 (`D7-k1-18`, `D7-k1-19`, `D7-k1-26`): `untyped_payload_keys` follows each binding of a name, the yields of a package generator or context manager, module-level dicts and every store to `<coordinator>.data`. A form it has no arm for is a `dynamic_key_sites` entry, never an empty dict.
- Closes #4680 (`D7-k1-20`, `D7-k1-21`): `family_splits` reads every shipped catalogue. `overrides()` reads one spelling, a single direct module-level assignment that is the table's only mention in `const.py`, and raises `ValueError` on anything else, on a mutable source named elsewhere, and on a write from another module.
- Closes #4681 (`D7-k1-22`, `D7-k1-23`): `unused_boundary_imports` charges a dynamic boundary import whose value only passes through expressions that carry it and ends discarded or bound to unread names.
- Closes #4682 (`D7-k1-24`, `D7-k1-25`): `card_dead_definitions`, unchanged since the reviewed head.

`shared_inplace_writes` keeps the narrower engine and reads 3, as at the reviewed head. The wider reach also reads writes on the simulation model and the off-loop identification copy there; no issue here covers that metric and its budget is not raised. Weights and calibration are untouched. `tools/audit/archscore/ABOUT.md` now describes C7, C15, C16 and C19 as they read, and lists the residue by category.

## Head

cc061185f7abc1ccfa64427aa3cb17905af237cb

Measured against `origin/main` `0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d` at 2026-12-23T16:27:16Z.

## Mutation proof

`tools/audit/seat/mutant_run.py --in-place --probe --diff 9f36712654179a20f8358f2a483fca6d030d121d...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`:

- `PROOF tools/audit/archscore/counters.py:359 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/common.py:1134 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

Hand mutants, one edit each to an arm of the predicate, under the same command: 60 of 60 killed. The inert edit stays green. The arms the verdict listed as surviving, by where they are now:

- `common_get_values`, `common_cm_return`, `common_role_class_inst`, `common_shadow`: killed (`container_call`, `cm_return`, `role_class_inst`, `shadow`).
- `layering_annassign_dyn`, `layering_walrus_dyn`: the arms are gone; `_discarded` reads every binding through the walker. Its mutants `layering_ann` and `layering_walrus` are killed.
- `payload_fromkeys`, `payload_boolop`: killed.
- `family_double_assign`, `family_nested_assign`, `family_augassign`, `family_mutator_call`: the four refusals are one, `len(mentions) != 1 or not direct`. `family_mentions`, `family_direct`, `family_mutable`, `family_star` and `family_elsewhere` are killed.
- `c7_operator_setitem`: now `common.MUTATING_FUNCTIONS`; `mutating_functions` is killed.

Five mutants first survived: three were arms no reading depended on, and those arms are deleted; `cb_child_default` and `payload_param` each got a test and are killed.

## Null control

- The new corpora at the reviewed head `9f3671265417` (this head's `tests/arch_score.py` over that head's `tools/`): 23 checks fail and `binding_spellings` stops on the missing walker. Every corpus null passes there and here, so the programs differ from their nulls only in what they plant.
- Each hub program is also run with a plain object in the hub's place, each event program with another method, each keep-alive with one reader, each dynamic import with a use, each table with a reading module: all read 0, or the table itself.
- The reviewer's `ev/rv_open_seams.py` on a copy of the package, reviewed head to this head, its own controls unmoved: `nested_def_calls_helper`, `list_append`, `dict_store`, `dict_items`, `enumerate`, `bound_wrapper_object` 0 to 1; payload `for_bound` 0 to 1; boundary `tuple_bound_unread`, `tuple_discarded` 0 to 1; C7 `tuple_target` 0 to 2 (it binds two names), `walrus`, `self_rebind` 0 to 1; override `tuple_target`, `operator_setitem` 0 to a refusal. Payload `dict_comprehension` stays 0 with a dynamic site, the closing form the issue accepts.
- The finder's harnesses from `refs/heads/r12pre/find/D7-k1` at this head: every one that prints a verdict prints `NO-HOLE`; `a2_keepalive_respelled.py` reads `unread_private_globals` 0 at its baseline and 1 on both holes; `m7_hub_seen_spellings.py` reads 1 on every arm and 0 at its baseline.

## Figures

Enumeration rules, each a check in `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored`, which prints the count it ran when it fails:

- All: `binding_spellings` parses the grammar in `ast`'s own signatures for every field that stores to a target or names an identifier. Each is yielded by `node_bindings` or listed in `_NOT_A_VALUE_BINDING` with its reason. A form a later Python adds fails it.
- #4678: `hub_corpus`, 609 container programs (29 ways in, 21 ways out), 210 callable programs (14 held, 15 invoked), 29 bindings, 60 event programs (15 adapters, 4 subscriptions). All closed.
- #4679: `payload_corpus`, every `ast.expr` class sampled or listed as never a dict, 17 calls, 20 binding forms, 15 writes, 7 off-cycle stores. All read the key or a dynamic site.
- #4680: `override_corpus`, 28 unreadable tables and 5 writes from another module, all refused; 5 readable ones read.
- #4681: `boundary_corpus`, 5 spellings by 18 ways to drop the result, all charged; by 9 uses, none.
- #4675: `private_global_corpus`, 13 bindings by 17 fillings at module and class scope (442), all counted once.

Residue, by category, as `ABOUT.md` states it:

- hub: a hub stored on an object the path did not build (a coordinator attribute, a module-level container); a result computed outside the package from a callable handed to it; a lambda at module or class level; a property returning a hub; the hub's own methods.
- event roots: a callback a package object stores and subscribes from a later method, or one subscribed outside the coordinator's methods.
- payload: a key written by a nested function through its closure or by code outside the package.
- override: `exec`, or the table's name built at runtime.
- C7 and C19: any use is a read (a condition, an `assert`, a call's argument), and so is an equal name read elsewhere; C7 counts no import, `def`, class, `__dunder` name or attribute set from outside the class.

Runs at this head:

- `PYTHONPATH=tests/hastub python3 tests/arch_score.py` -> `ALL 435 ARCHITECTURE SCORE CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` -> `ALL 243 ARCHITECTURE SCORE CHECKS PASSED`
- `tests/closure.py select` names `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `doc_claims.py`, `entities.py`, `harness_headers.py`: each passes at this head, `entities.py` with `ALL 3254 ENTITY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/vector.py .` prints the same vector at the reviewed head and here; one run took 32.4 s there and 38.4 s here on the same host, the cost of the wider reach.
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` -> `Architecture score: dS +0.0000 NULL`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> no closures, fast, governance or instrument red predicted

## Red checks

- `gate`: job 158328689255 at the reviewed head failed only because run 51236729696 at that head was still being judged when it ran; no defect of this diff and no detector owed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

