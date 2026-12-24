Closes the six Round 12 archscore counter blind spots (`R12-ARCHSCORE-COUNTERS`). The verdict on `0dfab8833791a5e0c431bde246871562edd01acf` blocks one thing: merged with `origin/main`, `tools/release/**` had two D5 owners in `dev/audit/config/scopes.json`. This head merges main and takes main's file whole, so the file has left this diff and the one owner is main's, s10.

Two of that verdict's notes are answered here too, because this PR closes the issue they were carried to:

- mutant-survivor: a hub two namespaces deep is now a row, and it kills the mutant.
- any-depth: `ABOUT.md` now says that any depth holds for construction, and that a store two attributes deep is residue. Three rows pin the namespace, the one-deep store and the two-deep store.

No counter code changed since `5e2022542`.

## Re-cut

Every figure is of this counter code; one not re-run at this head names the commit it was taken at. `3d323ccd` handed a callback the call's hubs whole, and any other value only where it stood after the callback, so `sorted([f], key=lambda g: g(hub))` lost `f` and read 0. The text claimed more than that, and is corrected.

**The rule.** Outside code can hand a callable only (1) what this call gave it, (2) what a callable it was given returned, or (3) what it got elsewhere. Of (1) and (2), each parameter of each package callable the call is given, or that one of those returns, holds everything the engine keeps: a hub, a callable, an object of the package, a container of any. No caller's name, parameter's name, order or nesting is read. (3) is residue, all of it.

**What made that possible.** Two causes kept the reading of the tree from ending once callables were in the pool:

- `Engine._put` read `xs.sort(key=f)` as storing `f` in `xs`. Only a method that puts something in now does.
- An object built on itself was a new value each time round. An object now keeps the attributes of every object it holds as its own (`common.built`), and a set of values holds one object per class (`common.joined`). Any depth is followed.

**What it costs.**

- It over-counts by design: `map(f, [hub], [other])` reads a write through either parameter. The tree still reads 0.
- **One pinned verdict moves, and `expected.json` is code-owned.** Red-team case `rt_11`, labelled GAME, goes from NULL to WORSENS. It turns fifteen keyword parameters into one `**kw` dict, whose callables, objects and hubs then meet, and three writes to copies of the state read as hub writes. That is an over-count, not a write the case makes. A GAME must read NULL or inadmissible, and it still does. Recorded with `calibrate.py --record --only rt_11_params_kwargs_bag`. Of the 188 planted cases, `rt_12` and `rt_12b` also read 3 more; their verdicts stand, and the other 185 read as before.
- `hub_solve_writes` on the tree takes 16.5 s, against 9.2 s at `3d323ccd`, on the same host.

- Closes #4675 (`D7-k1-10`): `unread_private_globals` reads a private binding at module or class scope in any binding form. A load is no read when it is the receiver of an in-place mutation in any spelling `common.mutation_of` knows (bound, held in a local, unbound, `operator` / `heapq` / `bisect`), the name's own load in the value it is rebound to, or a bare statement. `HA_ENTITY_CLASS_ATTRS` and typed instance defaults stay excluded.
- Closes #4678 (`D7-k1-13`, `D7-k1-14`, `D7-k1-15`, `D7-k1-16`): `hub_solve_writes` uses `Engine(indirect=True)`, where a callable is a value like any other: an alias, a lambda, a nested `def`, a `partial` or a table entry carries it to its call, and a nested body is evaluated in its own scope. A parameter or field annotated a number still holds the hub it is handed. A call outside the package binds every hub, callable and package object it is given to every parameter of every package callable it is given. A callable object is followed to its `__call__`. A container keeps what is put into it by any mutating call or item store and gives it back through any accessor. `event_roots` asks the engine what a callback argument holds, so a wrapper object, a container or a default argument is no way around it.
- Closes #4679 (`D7-k1-18`, `D7-k1-19`, `D7-k1-26`): `untyped_payload_keys` follows each binding of a name, the yields of a package generator or context manager, module-level dicts and every store to `<coordinator>.data`. A form it has no arm for is a `dynamic_key_sites` entry, never an empty dict.
- Closes #4680 (`D7-k1-20`, `D7-k1-21`): `family_splits` reads every shipped catalogue. `overrides()` reads one spelling, a single direct module-level assignment that is the table's only mention in `const.py`, and raises `ValueError` on anything else, on a mutable source named elsewhere, and on a write from another module.
- Closes #4681 (`D7-k1-22`, `D7-k1-23`): `unused_boundary_imports` charges a dynamic boundary import whose value only passes through expressions that carry it and ends discarded or bound to unread names.
- Closes #4682 (`D7-k1-24`, `D7-k1-25`): `card_dead_definitions`, unchanged by this repair.

`shared_inplace_writes` keeps the narrower engine. Weights, budgets and golden files are untouched; one row of `expected.json` moves, as above.

Alternatives measured and rejected:

- The verdict's second way, stating the gap as residue: it leaves `sorted([f], key=..)`, which an earlier head followed, unread.
- The verdict's one-line trial, callables alone: objects stay unread, and the reading of the tree does not end.
- Following an object two objects deep only: it lost a hub held three deep, and the `**kw` cases did not end in 100 s and took gigabytes.
- Not handing on two callables that both reached the calling function as arguments: one more way in left unread. Whether it would keep `rt_11` at NULL was not measured.
- Following each method of each package object a call is given (`json.dump(hub, writer)`): 28 false writes on the tree at an earlier head. Residue, with a row that reads 0.

## Head

fea8c79dcf64129c41f027abb0e9efe1a55b0ae7

Measured with `origin/main` `29be5a78490e575a46c17cc2798f3d868a6f12c8` merged in, the tip at 2026-12-24T08:22:25Z.

## Mutation proof

This round's pin: with the `SimpleNamespace` role built without `common.built`, `n = SimpleNamespace(a=SimpleNamespace(b=HUB)); n.a.b.x = 1` reads 0; at this head it reads 1. The two store rows read the same under both, as they must, and all three programs' plain-object controls read 0.

The rest was taken at `5e2022542`, whose counter code is this head's. Failing test first: its `hub_reaches` and `hub_ways_in` over the `common.py` of `3d323ccdb4a2` read 249 of the 420 generated value programs as 0, and 4 rows of the reach table wrong.

`tools/audit/seat/mutant_run.py --in-place --probe --diff 6c2b529d79...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`, whose base is `3d323ccd` merged with `origin/main`:

- `PROOF tools/audit/archscore/metrics/common.py:1179 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/common.py:1273 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

Hand mutants, one edit to each changed arm of `_kept`, `_handed`, `built`, `attributes`, `_objects`, `joined`, `_grow`, `_filled`, `_put` and `_given`, run on `hub_objects_join`, `hub_reaches` and `hub_ways_in`: 22 run, 22 killed, 3 of them because the check no longer ends in 150 s; the null mutant survives as it must.

## Null control

- Each generated program and each table row runs again with a plain object in the hub's place, and each value program again with a plain object in the callable's place: all read 0.
- Not handed on, 0 each: a copy, a number read off a hub, a hub in the arguments of a package call that returns something else, an argument a `partial` has bound, a method's own object, a sort key read back out of what it sorted, the body of a lambda beside the callable (the verdict's surviving mutant, now killed).
- Taken at `5e2022542`: the reviewer's `ev/sr5.py` executes 40 programs and then reads them. At `3d323ccd` 15 whose callable received the hub read 0; here 2 do, the `partial` and the `list` subclass the verdict accepts as residue. All 40 read 0 with a plain object.
- `vector.py .` at this head: `hub_solve_writes` 0, `shared_inplace_writes` 2. The second read 3 before main was merged; this diff touches nothing the package ships, and `score.py --diff` against the merge base reads dS 0.

## Figures

On a copy of the real package, `hub_solve_writes`:

| harness | arms | reads |
|---|---|---|
| reviewer's `rv_key_callable.py` | `control_after`, `sorted_callables`, `sorted_objects`, `nlargest_pairs`, `dumps_object` | 1, 1, 1, 1, 1 (0 at `3d323ccd` but for the control, 1). The plants are the reviewer's, at the reviewer's anchor, run by a driver of my own because `m7lib` is not in the tree |

The ways into a parameter divide by who makes the call. `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` runs all of it.

| part | rule that enumerates it | size | disposition |
|---|---|---|---|
| the package calls | `ast.expr` classes that can be a callee, by the four ways `ast.Call` passes an argument | 36 | all read 1 |
| the package calls | `inspect`'s parameter kinds, with and without a default, by the ways Python accepts | 20 | all read 1 |
| code outside calls | where the callable stands by where the hub stands, in both orders | 270 | all read 1 |
| code outside calls | what a callback is handed: a value for each `ast.expr` class a callee can be, by where it stands, in both orders | 420 | all read 1 |
| code outside calls | `outside_signatures()`: each public name of the standard library's source and built-in modules (7070), with each pair of neighbouring parameters (5386) as the keywords, hub first | 7070 | all read 1 |
| Python calls | the special methods `dir()` gives over `builtins`, `types` and `collections.abc`, planted by their syntax | 59 | residue, all read 0 |

Residue, by category, as `ABOUT.md` states it: a name looked up at runtime, a class held as a value, and a method of an object whose class the engine cannot tell; a callable or a hub outside code got in another call, or built itself; a method outside code looks up on an object it is given; every special method, descriptor and property but `__init__` and `__call__`.

The table `ABOUT.md` prints, one program per way: 93 rows, 73 followed and 20 residue (`HUB` is `self._opt_config`):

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
| call: parameter default | `def _i(cfg=HUB): cfg.x = 1; _i()` | 1 |
| call: keyword-only default | `def _i(*, cfg=HUB): cfg.x = 1; _i()` | 1 |
| call: parameter annotated a number | `_num(HUB)` | 1 |
| call: parameter annotated an optional number | `_maybe_num(HUB)` | 1 |
| call: untyped value read off a hub, parameter annotated a number | `_num(HUB.x)` | 0 |
| call: container of hubs, parameter annotated a number | `_num_of([HUB])` | 1 |
| call: object holding a hub, parameter annotated a number | `_num_in(_Holder(HUB))` | 1 |
| call: through a callable whose parameter is annotated a number | `_num_by(_bump, HUB)` | 0 |
| call: field annotated a number | `_Numbered(HUB).go()` | 1 |
| call: dataclass field annotated a number | `_Data(None, HUB).n.x = 1` | 1 |
| call: hub held three objects deep | `_bump(_Keep(_Keep(_Keep(HUB))).cb.cb.cb)` | 1 |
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
| call: method of an object of no known class | `self.hass.bumper.apply(HUB)` | 0 |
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
| caller: callable inside an argument | `run_all([(_bump, HUB)])` | 1 |
| caller: hub before the callable | `json.dumps(HUB, default=_bump)` | 1 |
| caller: callable before the callback | `sorted([_bump], key=lambda g: g(HUB))` | 1 |
| caller: object before the callback | `json.dumps(_Bumper(), default=lambda s: s.apply(HUB))` | 1 |
| caller: callable a callable beside it returns | `list(map(operator.call, map(lambda _: _bump, [1]), [HUB]))` | 1 |
| caller: callable the calling function was handed | `def _by(f): sorted([f], key=lambda g: g(HUB)); _by(_bump)` | 1 |
| caller: method of an object beside the hub | `json.dump(HUB, _Bumper())` | 0 |
| caller: hub in a container before the callable | `json.dumps({"a": [HUB]}, default=_bump)` | 1 |
| caller: hub under a keyword of the caller's own | `urllib.parse.urlencode({"a": 1}, safe=HUB, quote_via=_two)` | 1 |
| caller: hub in what another caller makes | `list(map(_bump, itertools.repeat(HUB, 1)))` | 1 |
| caller: hub a callable beside it returns | `list(map(_bump, map(lambda _: HUB, [1])))` | 1 |
| caller: hub in what another caller made earlier | `xs = itertools.repeat(HUB, 1); list(map(_bump, xs))` | 0 |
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
| adapter: comparison, `cmp_to_key` | `sorted([1, HUB], key=functools.cmp_to_key(_two))` | 1 |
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
| protocol: class keyword | `class _Q(_Runs, cfg=HUB): pass` | 0 |
| protocol: property setter | `_Runs().held = HUB` | 0 |

Runs at this head, but for the per-case one, the hub timings and the harness table above, taken at `5e2022542`:

- `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` -> `ALL 330 ARCHITECTURE SCORE CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py` -> `ALL 522 ARCHITECTURE SCORE CHECKS PASSED`
- `tests/closure.py select` names `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `doc_claims.py`, `entities.py` and `harness_headers.py`: each exits 0, `entities.py` with `ALL 3295 ENTITY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` -> rc 0
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` -> `Architecture score: dS +0.0000 NULL`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> no closures, fast, governance or instrument red predicted
- hub metric alone on each of the 188 planted cases, both engines: 185 read the same, `rt_11`, `rt_12` and `rt_12b` read 3 more; the slowest takes 56 s against 9 s, with three running at once
- `python3 tools/audit/check_scopes.py --repo .` -> rc 0; `--self-test --repo .` -> `SELF-TEST passed (every perturbed scope refused)`

## Red checks

The proxied CI run of `3d323ccd` (`ciproxy/4862-3d323ccd`) failed three commands:

- `closure.py no-copies`: this PR's own. `tests/arch_score.py` named a table `_KINDS`, which `store.py` also defines. `origin/main` passes and `3d323ccd` merged with it fails; renamed `_PARAM_KINDS`, and it passes here.
- `entities.py`: not reproduced. It passes on `origin/main` `d46b45d39808`, on `3d323ccd` merged with it, and here. The `'FakeCoordinator' object has no attribute 'entry'` tracebacks are `origin/main`'s own log noise: 16 on each, at the same lines, and no check fails on them.
- `arch_score.py`: cause not established. The run's result names no failing check, and `3d323ccd` was not re-run in full here. This head passes all 522 checks.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
