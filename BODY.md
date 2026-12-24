Closes the six Round 12 archscore counter blind spots (`R12-ARCHSCORE-COUNTERS`). The `class-open` verdict on `fc4088ca1b2b94e76dd56499be3cc52590e388ff` is answered by replacing the rule, not by adding a route: `common.Engine._handed` no longer decides how a caller outside the package passes a hub on.

## Re-cut

Every earlier round's figure is replaced by one taken at this head. Two repairs each followed named routes and left the next one open, because "how does this caller pass its arguments on" has no end of answers.

**The rule.** Outside code can hand a callable only (1) what this call gave it, (2) what a callable it was given returned, or (3) what it got elsewhere. That division is complete whatever the caller does. (1) and (2) are bound whole: each parameter of each package callable a call is given holds every hub the call is given, at any depth of the receiver and the arguments. (3) is residue, all of it. So no caller's name, parameter's name, order or nesting is read, and none can be missing. `_ZIPPED`, `_DRAWN` and the `key=` arm, which named callers, are deleted, and so are the test's `_TAKES`, `_CONVEYS` and `_LIBRARY_CALLERS`.

**What it costs.** It over-counts by design: `map(f, [hub], [other])` reads a write through either parameter. Seven nulls of the earlier rounds asserted that a library caller would not pass a given argument; the engine cannot know that, so they now read 1. `functools.partial` alone is bound in order, as Python states it; a copy (`dataclasses.replace`, `copy.copy`, `copy.deepcopy`, `copy.replace`) is not the hub; a field the hub's class declares a number is no part of it. The tree still reads 0.

- Closes #4675 (`D7-k1-10`): `unread_private_globals` reads a private binding at module or class scope in any binding form. A load is no read when it is the receiver of an in-place mutation in any spelling `common.mutation_of` knows (bound, held in a local, unbound, `operator` / `heapq` / `bisect`), the name's own load in the value it is rebound to, or a bare statement. `HA_ENTITY_CLASS_ATTRS` and typed instance defaults stay excluded.
- Closes #4678 (`D7-k1-13`, `D7-k1-14`, `D7-k1-15`, `D7-k1-16`): `hub_solve_writes` uses `Engine(indirect=True)`, where a callable is a value like any other: an alias, a lambda, a nested `def`, a `partial` or a table entry carries it to its call, and a nested body is evaluated in its own scope. A parameter or field annotated a number still holds the hub it is handed. A call outside the package binds every hub it is given to every parameter of every package callable it is given. A callable object is followed to its `__call__`. A container keeps what is put into it by any mutating call or item store and gives it back through any accessor. `event_roots` asks the engine what a callback argument holds, so a wrapper object, a container or a default argument is no way around it.
- Closes #4679 (`D7-k1-18`, `D7-k1-19`, `D7-k1-26`): `untyped_payload_keys` follows each binding of a name, the yields of a package generator or context manager, module-level dicts and every store to `<coordinator>.data`. A form it has no arm for is a `dynamic_key_sites` entry, never an empty dict.
- Closes #4680 (`D7-k1-20`, `D7-k1-21`): `family_splits` reads every shipped catalogue. `overrides()` reads one spelling, a single direct module-level assignment that is the table's only mention in `const.py`, and raises `ValueError` on anything else, on a mutable source named elsewhere, and on a write from another module.
- Closes #4681 (`D7-k1-22`, `D7-k1-23`): `unused_boundary_imports` charges a dynamic boundary import whose value only passes through expressions that carry it and ends discarded or bound to unread names.
- Closes #4682 (`D7-k1-24`, `D7-k1-25`): `card_dead_definitions`, unchanged by this repair.

`shared_inplace_writes` keeps the narrower engine. Weights, calibration, budgets and golden files are untouched.

Alternatives measured and rejected:

- Following `default=`, `quote_via=` and a hub before the callable, as the verdict offers: one more list.
- Declaring the open part residue in text only, the verdict's cheapest way: it leaves `json.dumps(hub, default=f)`, a shape `debugger.py` uses, unread.
- One pool of hubs for the whole package, given to every callable named anywhere but as a callee: closes (3) as well, and read 2 writes on the tree that are to copies (`simulate_trajectory_with_dhw`, `apply_dhw_coil`).
- Also following each method of each package object a call is given (`json.dump(hub, writer)`): 28 false writes on the tree. Residue, with a row that reads 0.

## Head

3d323ccdb4a20ae4abc1d2578d050f942f3eb1f1

Measured against `origin/main` `0bd38e01a5251f362eaae2743c6cb3df727f6787` at 2026-12-24T00:55:18Z.

## Mutation proof

Failing test first: this head's `hub_reaches` and `hub_ways_in` over the `common.py` of `fc4088ca1b2b` read 7 of the 88 table rows wrong, 216 of 270 placements as 0, and 26 of 7070 library calls.

`tools/audit/seat/mutant_run.py --in-place --probe --diff fc4088ca1b2b94e76dd56499be3cc52590e388ff...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`:

- `PROOF tools/audit/archscore/metrics/common.py:1592 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/common.py:1616 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

The old line names parameters this diff removed, so it dies by an error; the hand mutants show the checks reading values. Hand mutants (`mutant_run.py --spec`, one edit to each arm of `_given`, `_hubs`, `_number`, `_handed`, `_filled` and `_called`; command: the five hub checks alone): 25 run, 25 killed, the null mutant survives as it must.

The mutants `--diff fc4088ca1b2b...HEAD` draws (`--max-mutants 120 --report-only`, the five hub checks, at `d4ea4d743`): 9 survive. `STMT_DEL` of the line wrapping the spread arguments in one list was a gap and is pinned since: with it, the check for an item of an argument tuple that is not the first reads 0. The other 8 change no reading: `reach`'s docstring; `return False` as `None` in `_number`; the early return where no callable is given, twice; the two early ends of the feedback loop, which is bounded without them; an initial `out` that each pass replaces; and the `bare` flag of `_child_env`.

## Null control

- Each generated program and each table row runs again with a plain object in the hub's place: all read 0, the 7070 library calls included.
- Not handed on, 0 each: a copy, a number read off a hub, a hub in the arguments of a package call that returns something else, an argument a `partial` has bound, a method's own object.
- The reviewer's `ev/truth_probe_r4.py` executes 30 programs and then reads them: at `fc4088ca1b2b` 6 whose callable received the hub read 0; here none does. Three whose callable did not receive it, because the program raises or stops first, now read 1: the over-count above.
- The reviewer's `delta_probe.py` and `delta_probe_r3.py`: every row reads as it did at `fc4088ca1b2b`, nulls included.
- `vector.py .`: byte-identical to the vector at `fc4088ca1b2b`, taken on the same host; `hub_solve_writes` 0, `shared_inplace_writes` 3.

## Figures

On a copy of the real package, `hub_solve_writes` (baseline 0 in each harness that prints one):

| harness | arms | reads |
|---|---|---|
| reviewer's `rv_json_default.py` | `json.dumps(hub, default=f)`, `json.dumps(obj=hub, default=f)`, control | 1, 1, 1 (the first two 0 at `fc4088ca1b2b`, the verdict's reading) |
| reviewer's `rv_unlisted_ways.py` | `kwargs_control`, `pool_kwds`, `dunder_call`, `pool_map_func_kw` | 1 each |
| reviewer's `rv_open_seams.py hub`, `event` | 6 and 2 arms | 1 each |
| finder's `m7_hub_indirect_call.py`, `m7_hub_held_off_path.py`, `m7_hub_yielded.py`, `m7_hub_event_lambda.py` | all | NO-HOLE |
| finder's `m7_hub_seen_spellings.py` | 8 arms | 1 each |

These ran at `d4ea4d743`, whose instrument is this head's.

The ways into a parameter divide by who makes the call. `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` runs all of it.

| part | rule that enumerates it | size | disposition |
|---|---|---|---|
| the package calls | `ast.expr` classes that can be a callee, by the four ways `ast.Call` passes an argument | 36 | all read 1 |
| the package calls | `inspect`'s parameter kinds, with and without a default, by the ways Python accepts | 20 | all read 1 |
| code outside calls | where the callable stands by where the hub stands, in both orders | 270 | all read 1 |
| code outside calls | `outside_signatures()`: each public name of the standard library's source and built-in modules (7070), with each pair of neighbouring parameters (5386) as the keywords, hub first | 7070 | all read 1 |
| Python calls | the special methods `dir()` gives over `builtins`, `types` and `collections.abc`, planted by their syntax | 59 | residue, all read 0 |

Residue, by category, as `ABOUT.md` states it: a name looked up at runtime, a class held as a value, and a method of an object whose class the engine cannot tell; a callable or a hub outside code got in another call, or built itself; a method outside code looks up on an object it is given; every special method, descriptor and property but `__init__` and `__call__`.

The table `ABOUT.md` prints, one program per way: 88 rows, 68 followed and 20 residue (`HUB` is `self._opt_config`):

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
| protocol: class keyword | `class _Q(_Runs, cfg=HUB):; pass` | 0 |
| protocol: property setter | `_Runs().held = HUB` | 0 |

Runs at this head:

- `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` -> `ALL 296 ARCHITECTURE SCORE CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py` -> `ALL 488 ARCHITECTURE SCORE CHECKS PASSED`, at `d4ea4d743`; this head differs from it by one added program in `tests/arch_score.py`
- `tests/closure.py select` names `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `doc_claims.py`, `entities.py` and `harness_headers.py`: each exits 0, `entities.py` with `ALL 3254 ENTITY CHECKS PASSED` (at `d4ea4d743`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` -> `Architecture score: dS +0.0000 NULL`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> no closures, fast, governance or instrument red predicted
- `tools/pr/prepr.sh`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) -> rc 0. Its one language-subset line is `family_r12_spellings`' loop over five catalogues: a precondition, as each is split in turn against an unsplit `en`.

## Red checks

- `gate`: job 158328689255 at an earlier head failed only because run 51236729696 at that head was still being judged when it ran; no defect of this diff and no detector owed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
