Closes the six Round 12 archscore counter blind spots (`R12-ARCHSCORE-COUNTERS`). The `class-open` verdict on `87d3f4c5da7272989a75a4c615acbff9f2f47246` is answered by an enumeration, `tests/arch_score.py`'s `hub_ways_in`, and by one rule in place of the parameter names `common.Engine._handed` knew.

## Re-cut

Fourth round: this body replaces the earlier ones, and every figure below without another SHA beside it was taken in this pass.

- Closes #4675 (`D7-k1-10`): `unread_private_globals` reads a private binding at module or class scope in any binding form. A load is no read when it is the receiver of an in-place mutation in any spelling `common.mutation_of` knows (bound, held in a local, unbound, `operator` / `heapq` / `bisect`), the name's own load in the value it is rebound to, or a bare statement. `HA_ENTITY_CLASS_ATTRS` and typed instance defaults stay excluded.
- Closes #4678 (`D7-k1-13`, `D7-k1-14`, `D7-k1-15`, `D7-k1-16`): `hub_solve_writes` uses `Engine(indirect=True)`, where a callable is a value like any other: an alias, a lambda, a nested `def`, a `partial` or a table entry carries it to its call, and a nested body is evaluated in its own scope. A parameter or field annotated a number still holds the hub it is handed. A caller outside the package hands on what follows the callable and every keyword, as they are and as their items, whatever its parameters are called; `map` and its kin, and a `key=`, a predicate, `reduce` or `accumulate`, hand on items alone. A callable object is followed to its `__call__`. A container keeps what is put into it by any mutating call or item store and gives it back through any accessor. `event_roots` asks the engine what a callback argument holds, so a wrapper object, a container or a default argument is no way around it.
- Closes #4679 (`D7-k1-18`, `D7-k1-19`, `D7-k1-26`): `untyped_payload_keys` follows each binding of a name, the yields of a package generator or context manager, module-level dicts and every store to `<coordinator>.data`. A form it has no arm for is a `dynamic_key_sites` entry, never an empty dict.
- Closes #4680 (`D7-k1-20`, `D7-k1-21`): `family_splits` reads every shipped catalogue. `overrides()` reads one spelling, a single direct module-level assignment that is the table's only mention in `const.py`, and raises `ValueError` on anything else, on a mutable source named elsewhere, and on a write from another module.
- Closes #4681 (`D7-k1-22`, `D7-k1-23`): `unused_boundary_imports` charges a dynamic boundary import whose value only passes through expressions that carry it and ends discarded or bound to unread names.
- Closes #4682 (`D7-k1-24`, `D7-k1-25`): `card_dead_definitions`, unchanged by this repair.

`shared_inplace_writes` keeps the narrower engine. Weights, calibration, budgets and golden files are untouched.

Alternatives considered for the block: adding `kwds` to the names read beside `args` and `kwargs`, which leaves `argument=` and `initargs=` open; following a callable found inside any argument, which took the census of the tree past 110 s (it is stated as residue); following a class held as a value and every special method, stated as residue by category.

## Head

fc4088ca1b2b94e76dd56499be3cc52590e388ff

Measured against `origin/main` `01d958b473771bc7fcf0bca8e6923c10240f7927` at 2026-12-23T22:16:43Z.

## Mutation proof

Failing test first: these tests over the engine of `87d3f4c5da72` read 64 of 173 standard library programs as 0, 11 of 80 table rows wrong, and two of the splat cases.

`tools/audit/seat/mutant_run.py --in-place --probe --diff 87d3f4c5da7272989a75a4c615acbff9f2f47246...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`:

- `PROOF tools/audit/archscore/metrics/common.py:1512 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/common.py:1510 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

Both old lines read a name this diff removes, so these two die by a `NameError`; the hand mutants are what shows the checks reading values.

Hand mutants (`mutant_run.py --spec`, one edit each to an arm of `_handed` or of the function-attribute rule; command: `hub_reaches`, `hub_ways_in`, `hub_corpus` and `hub_r12_precision` alone): 26 run, 25 killed, the null mutant survives as it must. `bare_kw` survived because `Engine.ev` reads through a splat; that arm is deleted, and the mutant of what replaced it is killed.

The mutants `--diff 87d3f4c5da72...HEAD` draws, under the same four functions: one survives, `common.py:1499 CONST_SWAP`, an `ast.Constant(value=0)` read as `1`, because `Engine.ev` never reads a subscript's index. No reading depends on it.

## Null control

- Each generated program runs again with a plain object in the hub's place: all read 0. So does each row of the table.
- A hub before the callable, a container before it, and a hub beside a splat that holds the callable are not handed on: 0 each.
- The reviewer's `ev/rv_unlisted_ways.py` on a copy of the package at this head: `kwargs_control`, `pool_kwds`, `dunder_call` and `pool_map_func_kw` read 1 each. At `87d3f4c5da72`, `pool_kwds` reads 0 on the same host.
- `vector.py .` at this head: `hub_solve_writes` 0, `shared_inplace_writes` 3, the values the verdict records for `87d3f4c5da72`.
- Cost of `hub_solve_writes` on the tree: 13.2 CPU s at `87d3f4c5da72`, 14.8 with the rule, the two not run side by side.

## Figures

The ways into a parameter divide by who makes the call. Each part is enumerated by a command, and a form the enumeration does not know fails the check. `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` runs all of it.

| part | rule that enumerates it | size | disposition |
|---|---|---|---|
| the package calls | `ast.expr` classes that can be a callee, by the four ways `ast.Call` passes an argument | 36 | all read 1 |
| the package calls | `inspect`'s parameter kinds, with and without a default, by the ways Python accepts | 20 | all read 1 |
| code outside calls | `stdlib_callers()`: each public function, method and constructor of the standard library's source that takes a callable and what to call it with, 84 on Python 3.14, by parameter and by spelling | 173 | all read 1 |
| Python calls | the special methods `dir()` gives over `builtins`, `types` and `collections.abc`, planted by their syntax | 59 | residue, all read 0 |

`hub_ways_in` and `hub_reaches` also pass on Python 3.12 and 3.13.

Residue, by category, as `ABOUT.md` states it: a name looked up at runtime and a class held as a value; a callable inside an argument, given in another call, or built or replaced outside the package; every special method, descriptor and property but `__init__` and `__call__`. A value sent into a generator is no parameter. The verdict's fixture-only list falls under these: `type(obj).method` and `globals()[..]` under the first, the dispatcher under the second, `obj[HUB]`, `HUB in obj` and `__init_subclass__` under the third. `method.__func__` is followed.

The table `ABOUT.md` prints, one program per way: 80 rows, 61 followed and 19 residue (`HUB` is `self._opt_config`):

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
| call: parameter default | `def _i(cfg=HUB):; cfg.x = 1; _i()` | 1 |
| call: keyword-only default | `def _i(*, cfg=HUB):; cfg.x = 1; _i()` | 1 |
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
| call: `__call__` of a function | `_bump.__call__(HUB)` | 1 |
| call: `__call__` of a bound method | `_Bumper().apply.__call__(HUB)` | 1 |
| call: `__func__` of a bound method | `_Bumper().apply.__func__(None, HUB)` | 1 |
| call: function looked up by a name built at runtime | `globals()["_bump"](HUB)` | 0 |
| call: method of a class held as a value | `type(_Bumper()).apply(_Bumper(), HUB)` | 0 |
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
| caller: tuple of arguments, `Handle` | `asyncio.Handle(_bump, (HUB,), loop)` | 1 |
| caller: `argument=` | `sched.scheduler().enter(1, 1, _bump, argument=(HUB,))` | 1 |
| caller: `kwds=` | `pool.apply_async(_bump, kwds={"cfg": HUB})` | 1 |
| caller: `initargs=` | `ThreadPoolExecutor(initializer=_bump, initargs=(HUB,))` | 1 |
| caller: `func=` and `iterable=` | `pool.map(func=_bump, iterable=[HUB])` | 1 |
| caller: `func=` and `iterable=`, splatted | `pool.starmap(func=_two, iterable=[(1, HUB)])` | 1 |
| caller: callable in a `*` splat | `threading.Thread(*(None, _bump, None, (HUB,))).start()` | 1 |
| caller: callable in a `**` splat | `threading.Thread(**{"target": _bump, "args": (HUB,)}).start()` | 1 |
| caller: callable inside an argument | `run_all([(_bump, HUB)])` | 0 |
| caller: callable given in an earlier call | `connect("s", _bump); send("s", HUB)` | 0 |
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
| adapter: library wrapper object | `job = HassJob(_bump); self.hass.async_run_hass_job(job, HUB)` | 0 |
| adapter: package decorator | `_decorated(HUB)` | 0 |
| adapter: class held as a callable | `list(map(_Built, [HUB]))` | 0 |
| protocol: `__new__` | `_Allocated(HUB)` | 0 |
| protocol: `__post_init__` | `_Settled(HUB)` | 0 |
| protocol: item store on a package object | `_Runs()["c"] = HUB` | 0 |
| protocol: operator on a package object | `_Runs() + HUB` | 0 |
| protocol: subscript key of a package object | `_Runs()[HUB]` | 0 |
| protocol: membership test on a package object | `HUB in _Runs()` | 0 |
| protocol: class keyword | `class _Q(_Runs, cfg=HUB):; pass` | 0 |
| protocol: property setter | `_Runs().held = HUB` | 0 |

Runs at this head, repair measured from `87d3f4c5da72`:

- `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` -> `ALL 275 ARCHITECTURE SCORE CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py` -> `ALL 467 ARCHITECTURE SCORE CHECKS PASSED`
- `tests/closure.py select` names `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `doc_claims.py`, `entities.py` and `harness_headers.py`; each exits 0, `entities.py` with `ALL 3254 ENTITY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` -> `Architecture score: dS +0.0000 NULL`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> no closures, fast, governance or instrument red predicted

## Red checks

- `gate`: job 158328689255 at an earlier head failed only because run 51236729696 at that head was still being judged when it ran; no defect of this diff and no detector owed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
