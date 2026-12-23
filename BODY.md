Closes the six Round 12 archscore counter blind spots (`R12-ARCHSCORE-COUNTERS`). The `class-open` verdict on `cc061185f7abc1ccfa64427aa3cb17905af237cb` is answered by one table of every way a hub reaches a parameter (`## Figures`), each row planted in `tests/arch_score.py`. As before, what binds a name is read by one walker, `common.node_bindings`, and the domains are generated in `tests/arch_score.py` rather than sampled.

- Closes #4675 (`D7-k1-10`): `unread_private_globals` reads a private binding at module or class scope in any binding form. A load is no read when it is the receiver of an in-place mutation in any spelling `common.mutation_of` knows (bound, held in a local, unbound, `operator` / `heapq` / `bisect`), the name's own load in the value it is rebound to, or a bare statement. `HA_ENTITY_CLASS_ATTRS` and typed instance defaults stay excluded.
- Closes #4678 (`D7-k1-13`, `D7-k1-14`, `D7-k1-15`, `D7-k1-16`): `hub_solve_writes` uses `Engine(indirect=True)`, where a callable is a value like any other: an alias, a lambda, a nested `def`, a `partial` or a table entry carries it to its call, and a nested body is evaluated in its own scope. A parameter or field annotated a number still holds the hub it is handed. A caller outside the package draws a callable's arguments by one rule: item by item (`map`), as a splatted sequence (`Timer`, `starmap`), or as an item of any argument (a `key=`, a predicate, `reduce`, `accumulate`); a callable object is followed to its `__call__`. A container keeps what is put into it by any mutating call or item store and gives it back through any accessor. `event_roots` asks the engine what a callback argument holds, so a wrapper object, a container or a default argument is no way around it.
- Closes #4679 (`D7-k1-18`, `D7-k1-19`, `D7-k1-26`): `untyped_payload_keys` follows each binding of a name, the yields of a package generator or context manager, module-level dicts and every store to `<coordinator>.data`. A form it has no arm for is a `dynamic_key_sites` entry, never an empty dict.
- Closes #4680 (`D7-k1-20`, `D7-k1-21`): `family_splits` reads every shipped catalogue. `overrides()` reads one spelling, a single direct module-level assignment that is the table's only mention in `const.py`, and raises `ValueError` on anything else, on a mutable source named elsewhere, and on a write from another module.
- Closes #4681 (`D7-k1-22`, `D7-k1-23`): `unused_boundary_imports` charges a dynamic boundary import whose value only passes through expressions that carry it and ends discarded or bound to unread names.
- Closes #4682 (`D7-k1-24`, `D7-k1-25`): `card_dead_definitions`, unchanged since the reviewed head.

`shared_inplace_writes` keeps the narrower engine and reads 3, as at the reviewed head. The wider reach also reads writes on the simulation model and the off-loop identification copy there; no issue here covers that metric and its budget is not raised. Weights and calibration are untouched. `tools/audit/archscore/ABOUT.md` now describes C7, C15, C16 and C19 as they read, and lists the residue by category.

## Head

87d3f4c5da7272989a75a4c615acbff9f2f47246

Measured against `origin/main` `d92805c868dc0cd558f0b95c643a9781fc9f41a7` at 2026-12-23T20:17:18Z.

## Mutation proof

Failing test first: `hub_reaches` over the engine of `cc061185f7ab` read 24 of its then 57 rows wrong, `reduce` and the annotated parameters among them.

`tools/audit/seat/mutant_run.py --in-place --probe --diff cc061185f7abc1ccfa64427aa3cb17905af237cb...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`:

- `PROOF tools/audit/archscore/metrics/common.py:830 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/common.py:1123 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

Hand mutants and every single-line mutant `--list` draws in `common.py`, each under that command from a clean bytecode state: 94 run, 75 killed by a failing check, 16 by an exception the run stops on, 3 survive. The inert edit stays green. The hand mutants remove each caller name from its rule, each arm of the scalar rule (hub, coordinator, container, object), the callable object, the receiver, the fold's fed-back result and each keyword form.

- Survivors: `MAX_PATH` compared with `>` for `>=` (the depth of an arbitrary cap), and two `ast.Constant(value=0)` read as `1` (`Engine.ev` never reads a subscript's index). No reading depends on them.
- The first pass had live survivors: three were arms nothing depended on and are deleted; the others got a case each.

The proofs of the previous repair (60 hand mutants, two `LINE_REVERT`) were taken at `cc061185f7ab` and not re-run; their checks are all in the `--stored` run above.

## Null control

- `hub_reaches` runs each row with a plain object in the hub's place: all read 0. Its own cases hold what must stay 0: a key function's or a predicate's default, `map`'s other iterable, an argument before the callable.
- The reviewer's `ev/rv_scalar_annotation.py` on a copy of the package, `cc061185f7ab` (the verdict's reading) to this head: `control` 1 to 1, `scalar_param` 0 to 1, `scalar_optional_param` 0 to 1, `reduce` 0 to 1.
- The reviewer's `ev/rv_open_seams.py`, groups `hub` and `event`, at this head: every arm 1, both baselines 0.
- The finder's harnesses from `refs/heads/r12pre/find/D7-k1` for this metric at this head: `m7_hub_event_lambda.py`, `m7_hub_held_off_path.py`, `m7_hub_indirect_call.py` `m7_hub_yielded.py` print `NO-HOLE`; `m7_hub_seen_spellings.py` sees every arm. `m7_hub_vars_update.py` prints `HOLE` here and at `cc061185f7ab` alike: `vars(<hub>).update(..)`, listed as residue below.
- Cost: dropping the scalar filter outright, the shorter answer to finding 1, read the same vector and took `hub_solve_writes` from 8.8 to 94.8 CPU s, because every number the solve passes down became a followed value. The filter therefore stays for what reaches no hub; the census takes 10.4 CPU s at this head.

## Figures`), each row planted in `tests/arch_score.py`. As before, what binds a name is read by one walker, `common.node_bindings`, and the domains are generated in `tests/arch_score.py` rather than sampled.

- Closes #4675 (`D7-k1-10`): `unread_private_globals` reads a private binding at module or class scope in any binding form. A load is no read when it is the receiver of an in-place mutation in any spelling `common.mutation_of` knows (bound, held in a local, unbound, `operator` / `heapq` / `bisect`), the name's own load in the value it is rebound to, or a bare statement. `HA_ENTITY_CLASS_ATTRS` and typed instance defaults stay excluded.
- Closes #4678 (`D7-k1-13`, `D7-k1-14`, `D7-k1-15`, `D7-k1-16`): `hub_solve_writes` uses `Engine(indirect=True)`, where a callable is a value like any other: an alias, a lambda, a nested `def`, a `partial` or a table entry carries it to its call, and a nested body is evaluated in its own scope. A parameter or field annotated a number still holds the hub it is handed. A caller outside the package draws a callable's arguments by one rule: item by item (`map`), as a splatted sequence (`Timer`, `starmap`), or as an item of any argument (a `key=`, a predicate, `reduce`, `accumulate`); a callable object is followed to its `__call__`. A container keeps what is put into it by any mutating call or item store and gives it back through any accessor. `event_roots` asks the engine what a callback argument holds, so a wrapper object, a container or a default argument is no way around it.
- Closes #4679 (`D7-k1-18`, `D7-k1-19`, `D7-k1-26`): `untyped_payload_keys` follows each binding of a name, the yields of a package generator or context manager, module-level dicts and every store to `<coordinator>.data`. A form it has no arm for is a `dynamic_key_sites` entry, never an empty dict.
- Closes #4680 (`D7-k1-20`, `D7-k1-21`): `family_splits` reads every shipped catalogue. `overrides()` reads one spelling, a single direct module-level assignment that is the table's only mention in `const.py`, and raises `ValueError` on anything else, on a mutable source named elsewhere, and on a write from another module.
- Closes #4681 (`D7-k1-22`, `D7-k1-23`): `unused_boundary_imports` charges a dynamic boundary import whose value only passes through expressions that carry it and ends discarded or bound to unread names.
- Closes #4682 (`D7-k1-24`, `D7-k1-25`): `card_dead_definitions`, unchanged since the reviewed head.

`shared_inplace_writes` keeps the narrower engine and reads 3, as at the reviewed head. The wider reach also reads writes on the simulation model and the off-loop identification copy there; no issue here covers that metric and its budget is not raised. Weights and calibration are untouched. `tools/audit/archscore/ABOUT.md` now describes C7, C15, C16 and C19 as they read, and lists the residue by category.

## Head

87d3f4c5da7272989a75a4c615acbff9f2f47246

Measured against `origin/main` `d92805c868dc0cd558f0b95c643a9781fc9f41a7` at 2026-12-23T20:17:18Z.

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
- #4678, every way a hub reaches a parameter: `hub_reaches`, 61 rows, 50 followed and 11 residue. `ABOUT.md` prints the table and the check refuses a difference; it also refuses a function of `builtins`, `functools`, `itertools`, `heapq`, `bisect`, `threading` or `asyncio` that takes a callable and is not listed.
- #4679: `payload_corpus`, every `ast.expr` class sampled or listed as never a dict, 17 calls, 20 binding forms, 15 writes, 7 off-cycle stores. All read the key or a dynamic site.
- #4680: `override_corpus`, 28 unreadable tables and 5 writes from another module, all refused; 5 readable ones read.
- #4681: `boundary_corpus`, 5 spellings by 18 ways to drop the result, all charged; by 9 uses, none.
- #4675: `private_global_corpus`, 13 bindings by 17 fillings at module and class scope (442), all counted once.

Every way a hub reaches a parameter (`_REACHES`; `HUB` is `self._opt_config`):

| way | planted | reads |
|---|---|---|
| call: positional | `_bump(HUB)` | 1 |
| call: keyword | `_bump(cfg=HUB)` | 1 |
| call: positional-only parameter | `_only(HUB)` | 1 |
| call: keyword-only parameter | `_named(cfg=HUB)` | 1 |
| call: `*` splat | `_bump(*(HUB,))` | 1 |
| call: `**` splat | `_bump(**{"cfg": HUB})` | 1 |
| call: surplus into `*args` | `_all(HUB)` | 1 |
| call: surplus into `**kwargs` | `_all(c=HUB)` | 1 |
| call: parameter default | `def _i(cfg=HUB):;     cfg.x = 1; _i()` | 1 |
| call: keyword-only default | `def _i(*, cfg=HUB):;     cfg.x = 1; _i()` | 1 |
| call: parameter annotated a number | `_num(HUB)` | 1 |
| call: parameter annotated an optional number | `_maybe_num(HUB)` | 1 |
| call: untyped value read off a hub, parameter annotated a number | `_num(HUB.x)` | 0 |
| call: container of hubs, parameter annotated a number | `_num_of([HUB])` | 1 |
| call: object holding a hub, parameter annotated a number | `_num_in(_Holder(HUB))` | 1 |
| call: through a callable whose parameter is annotated a number | `_num_by(_bump, HUB)` | 0 |
| call: field annotated a number | `_Numbered(HUB).go()` | 1 |
| call: dataclass field annotated a number | `_Data(None, HUB).n.x = 1` | 1 |
| call: coroutine | `asyncio.create_task(_awaited(HUB))` | 1 |
| call: method | `_Bumper().apply(HUB)` | 1 |
| call: unbound method | `_Bumper.apply(_Bumper(), HUB)` | 1 |
| call: class method | `_Runs.made(HUB)` | 1 |
| call: static method | `_Runs.plain(HUB)` | 1 |
| call: constructor | `_Built(HUB)` | 1 |
| call: callable object | `_Runs()(HUB)` | 1 |
| call: callable object held | `f = _Runs(); f(HUB)` | 1 |
| call: `getattr` by name | `getattr(_Bumper(), "apply")(HUB)` | 1 |
| caller: arguments after the callable | `self.hass.loop.call_later(1, _bump, HUB)` | 1 |
| caller: callable object | `await self.hass.async_add_executor_job(_Runs(), HUB)` | 1 |
| caller: keyword beside the callable | `pool.submit(_bump, cfg=HUB)` | 1 |
| caller: `args=` | `threading.Thread(target=_bump, args=(HUB,)).start()` | 1 |
| caller: `kwargs=` | `threading.Thread(target=_bump, kwargs={"cfg": HUB}).start()` | 1 |
| caller: `args=` beside a positional callable | `threading.Timer(1, _bump, args=(HUB,)).start()` | 1 |
| caller: `kwargs=` beside a positional callable | `threading.Timer(1, _bump, kwargs={"cfg": HUB}).start()` | 1 |
| caller: tuple of arguments | `threading.Timer(1, _bump, [HUB]).start()` | 1 |
| caller: tuple of arguments past a gap | `threading.Thread(None, _two, None, (1, HUB)).start()` | 1 |
| caller: tuple of arguments, `apply_async` | `pool.apply_async(_bump, (HUB,))` | 1 |
| caller: item, `map` | `list(map(_two, [1], [HUB]))` | 1 |
| caller: item, `imap` | `pool.imap(_bump, [HUB])` | 1 |
| caller: item, predicate | `list(filter(_bump, [HUB]))` | 1 |
| caller: item, `itertools` predicate | `list(itertools.takewhile(_bump, [HUB]))` | 1 |
| caller: item, key function | `sorted([HUB], key=_bump)` | 1 |
| caller: item, key function of a method | `c = [HUB]; c.sort(key=_bump)` | 1 |
| caller: item, key function over arguments | `max(HUB, 1, key=_bump)` | 1 |
| caller: item, positional key function | `list(itertools.groupby([HUB], _bump))` | 1 |
| caller: item splatted, `starmap` | `list(itertools.starmap(_two, [(1, HUB)]))` | 1 |
| caller: fold's item, `reduce` | `functools.reduce(lambda _a, cfg: _bump(cfg), [HUB], None)` | 1 |
| caller: fold's initial value, `reduce` | `functools.reduce(lambda cfg, n: _bump(cfg), [1], HUB)` | 1 |
| caller: fold's result, `reduce` | `functools.reduce(lambda a, n: _bump(a) if a else HUB, [1, 2], None)` | 1 |
| caller: fold's item, `accumulate` | `list(itertools.accumulate([1, HUB], _two))` | 1 |
| caller: fold's initial value, `accumulate` | `list(itertools.accumulate([1], lambda cfg, n: _bump(cfg), initial=HUB))` | 1 |
| caller: `partial` | `list(map(functools.partial(_two, 1), [HUB]))` | 1 |
| adapter: comparison, `cmp_to_key` | `sorted([1, HUB], key=functools.cmp_to_key(_two))` | 0 |
| adapter: `methodcaller` | `operator.methodcaller("apply", HUB)(_Bumper())` | 0 |
| adapter: package decorator | `_decorated(HUB)` | 0 |
| adapter: class held as a callable | `list(map(_Built, [HUB]))` | 0 |
| protocol: `__new__` | `_Allocated(HUB)` | 0 |
| protocol: `__post_init__` | `_Settled(HUB)` | 0 |
| protocol: item store on a package object | `_Runs()["c"] = HUB` | 0 |
| protocol: operator on a package object | `_Runs() + HUB` | 0 |
| protocol: property setter | `_Runs().held = HUB` | 0 |

Residue, by category, as `ABOUT.md` states it:

- hub: a hub stored on an object the path did not build (a coordinator attribute, a module-level container); a result computed outside the package from a callable handed to it; a lambda at module or class level; a property returning a hub; the hub's own methods; a library adapter's result (`operator.attrgetter`, `defaultdict`); a hub passed down more than four locals in reverse order in a loop; `vars(<hub>).update(..)`, a write form and no way into a parameter; the table's rows that read 0.
- event roots: a callback a package object stores and subscribes from a later method, or one subscribed outside the coordinator's methods.
- payload: a key written by a nested function through its closure or by code outside the package.
- override: `exec`, or the table's name built at runtime.
- C7 and C19: any use is a read (a condition, an `assert`, a call's argument), and so is an equal name read elsewhere; C7 counts no import, `def`, class, `__dunder` name or attribute set from outside the class.

Runs at `f44cc06f0104216a14997216bdbaad9f4e2ffc4f`, which this head follows by one sentence and two line breaks in `ABOUT.md`; the `--stored`, `doc_claims.py` and `structure.py` runs, the prediction and the score are at this head:

- `PYTHONPATH=tests/hastub python3 tests/arch_score.py` -> `ALL 451 ARCHITECTURE SCORE CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` -> `ALL 259 ARCHITECTURE SCORE CHECKS PASSED`
- `tests/closure.py select` names `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `doc_claims.py`, `entities.py`, `harness_headers.py`: each exits 0 at this head, `entities.py` with `ALL 3254 ENTITY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/vector.py .` prints the same vector at `cc061185f7ab` and here; 59.5 s there and 65.6 s here on the same host.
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

