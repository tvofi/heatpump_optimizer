Fix review: blocked fc4088ca1b2b94e76dd56499be3cc52590e388ff class-open: axis every way a hub reaches a parameter unenumerated (e.g. json.dumps(hub, default=f))
pending-ci: gate

Round 4, limited to round 3's findings and the delta `87d3f4c5da72..fc4088ca1b2b`. Every way round 3 named is now followed or stated as residue, and no row reads lower than before. One block remains: the new statement about library callers is broader than the code and than the list that is meant to prove it.

## Block

**A hub handed to a library call before its callable reads 0, and `ABOUT.md` says that is followed.** `ABOUT.md` states, for code outside the package: "Followed when the callable and the hub are arguments of one call, for every function of the standard library's source that takes a callable and what to call it with."

| planted | Python calls `f` with the hub | reads |
|---|---|---|
| `json.dumps(HUB, default=f)`, and `json.dumps({"a": HUB}, default=f)` | yes | 0 |
| `json.dump(HUB, fp, default=f)` | yes | 0 |
| `json.dumps(obj=HUB, default=f)` | same function | 0 |
| `urllib.parse.urlencode(q, safe=HUB, quote_via=f)` | yes | 0 |

- **Real package:** `json.dumps(<hub>, default=_m7_bump)` and its `obj=` form read 0 on a copy of the package. The control at the same place, `Thread(target=_m7_bump, kwargs={'cfg': <hub>})`, reads 1. The package already uses this shape: `json.dumps(.., default=_wire)`, three times in `debugger.py`.
- **Engine:** `_handed` passes on what follows the callable and every keyword. A hub placed before the callable is dropped, and so is a keyword whose name is not the callee's parameter. `key=` and `_DRAWN` are the only exceptions.
- **Enumeration:** `stdlib_callers()` picks functions by two hand-typed lists of parameter names, `_TAKES` and `_CONVEYS`. `default`, `quote_via` and `copy_function` are in neither, so `json.dumps`, `json.dump`, `urlencode`, `shutil.move` and `shutil.copytree` are skipped without a failure. The body says "a form the enumeration does not know fails the check"; for this part it does not.
- **No residue category covers it.** The three stated for this part are a callable inside an argument, one given in another call, and one built or replaced outside. The body's null control says a hub before the callable is not handed on, but presents that as correct and not as a gap.
- **To clear, text and one row are enough.** Say that the library part covers the functions `_TAKES` and `_CONVEYS` select, not every function. Add the residue category "a hub before the callable, or under a keyword that is not the callee's parameter name, except for the callers in `_DRAWN` and a `key=`". Plant `json.dumps({H}, default=_bump)` as a 0 row. Following these is the other way, but it would need a census that selects by what the function's body calls.
- Carry: #4678

## Round 3's findings

- **`kwds=`, `func=` with `iterable=`, and `f.__call__`: resolved.** On the real package `pool_kwds`, `dunder_call` and `pool_map_func_kw` read 1 each (0 at `87d3f4c5da72`), and the control reads 1. Carry: dismissed: resolved at this head
- **The fixture-only list: resolved.** `method.__func__` is followed. `type(obj).method`, `globals()[..]`, the dispatcher, `obj[HUB]`, `HUB in obj` and `__init_subclass__` are stated as residue, each with a 0 row. Carry: dismissed: resolved at this head

## Notes

Note: residue: `map(f, map(lambda _: HUB, [1]))` and `map(f, itertools.repeat(HUB, 1))` read 0. There the hub is lost in what a library call returns, before it is handed on, so they are not part of the block. Fixture only. Carry: #4678

## Evidence

- RESULT runtime truth (`truth_probe_r4.py`): 30 programs, each executed with a sentinel and then read on the fixture. In 6 the callable received the sentinel and the counter reads 0: the four `json` and `urlencode` programs above and the two in the note. The same 6 read 0 at `87d3f4c5da72`, so the delta did not cause them.
- RESULT census: `stdlib_callers()` returns 84 functions here on Python 3.14.7, none of them from `json`.
- RESULT earlier delta probes, 75 and 28 rows, at both heads: 9 rows moved, all 0 to 1; none reads lower.
- RESULT finder harnesses at this head: 11 of 11 that print a verdict print NO-HOLE. `a2_keepalive_respelled.py` reads 0 at baseline and 1 on both holes. `m7_hub_seen_spellings.py` and `m7_seen_sweep_payload_card.py` exit 0.
- RESULT `rv_open_seams.py`, every group: every arm moves or ends in the refusal the issue asks for. Payload `dict_comprehension` stays 0, the dynamic site the issue accepts.
- RESULT mutants on this delta's arms: 16 of 16 killed, the inert edit stays green.
- RESULT `arch_score.py --stored` 275 of 275; `arch_score_head.py`, `structure.py` and `doc_claims.py` exit 0; `ci_predict.py` predicts no red.
- RESULT vector: identical to the one recorded for `87d3f4c5da72`; `hub_solve_writes` 0, `shared_inplace_writes` 3.
- RESULT `score.py --diff` from the merge base: dS +0.0000 NULL.
- The head merges cleanly with origin/main `114a0cb4cb6b` (`git merge-tree` rc 0). `VERSION`, `RELEASE_NOTES.md`, `custom_components/`, golden files and `tests/closures.json` are untouched, so no claim is owed.
- The pull request still stands at `9f36712654179a20f8358f2a483fca6d030d121d`, so no CI has run at this head.
- Not run: the full gate, the unstored `arch_score.py` (the body's 467), `entities.py`, the body's two LINE_REVERT proofs and its 26 hand mutants, Python 3.12 and 3.13, and the finder harnesses at the merge base (rounds 1 to 3 read them there). `m7_hub_vars_update.py` belongs to #4677 and was not re-run.
- Instruments: `truth_probe_r4.py`, `rv_json_default.py`, `census_gap_r4.py`, `mutants_r4.py`, `rv_open_seams.py`, `rv_unlisted_ways.py` and the two delta probes are reviewer-built. The second, fifth and sixth use the finder's library and plant anchor.
