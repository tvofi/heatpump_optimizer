Fix review: blocked 87d3f4c5da7272989a75a4c615acbff9f2f47246 class-open: axis every way a hub reaches a parameter unenumerated (e.g. pool.apply_async(f, kwds={"cfg": hub}))
pending-ci: gate

Round 3, limited to round 2's findings and the delta `cc061185f7ab..87d3f4c5da72`. Both blocks of round 2 are fixed, and nothing in the delta reads worse than before. One block remains, on the delta's own new claim. No instrument result regressed, and a line of text clears it.

## Block

**The table does not hold every way it says it does.** The body answers round 2 with "one table of every way a hub reaches a parameter", and `ABOUT.md` opens the table with "Every way a hub reaches a parameter". These ways read 0, have no row, and fall under no residue category stated in either place:

| way | this head | `cc061185` | merge base |
|---|---|---|---|
| `pool.apply_async(_bump, kwds={"cfg": HUB})`, and `apply` alike | 0 | 0 | 0 |
| `pool.map(func=_bump, iterable=[HUB])`, and `starmap` alike | 0 | 0 | 0 |
| `_bump.__call__(HUB)`, and a bound method's `__call__` | 0 | 0 | 0 |

- All three were also planted on a copy of the real package at the earlier rounds' anchor (`ev/rv_unlisted_ways.py`): 0 each, while `Thread(target=_m7_bump, kwargs={'cfg': <hub>})` at the same place reads 1.
- The first is the closest to round 2's `reduce`: `_SPLATTED` names `apply` and `apply_async`, and `_handed` reads `args=` and `kwargs=`, but these two functions spell the second one `kwds=`. The library census in `hub_reaches` does not look at `multiprocessing`, so it cannot report the gap.
- Also 0 and unlisted, on the fixture only: `type(obj).method(obj, HUB)`, `method.__func__(None, HUB)`, `globals()["_bump"](HUB)`, `obj[HUB]`, `HUB in obj`, a class keyword handed to `__init_subclass__`, and a hub sent through `async_dispatcher_send` to a function connected with `async_dispatcher_connect`.
- To clear, either is enough: (a) read `kwds=`, the keyword forms of `_ZIPPED` / `_SPLATTED` and `f.__call__`, with a row each, and state the fixture-only list as residue; or (b) change no code and stop claiming the whole set: say the table lists the ways that were planted, and that a way without a row is residue, naming the ones above. The set is open-ended, so (b)'s sentence is wanted with (a) too.
- Carry: #4678

## Round 2's findings

- **A scalar annotation hid the hub write: resolved.** On the real package `cfg: float` and `cfg: "float | None"` read 1 (0 at `cc061185`). Fourteen annotated variants on the fixture (keyword-only, recursive, nested, through an executor, a `partial`, a container) read 1. `scalar_attrs` is gone and both annotated-field rows read 1. Carry: dismissed: resolved at this head
- **`functools.reduce` over a container of hubs: resolved.** Real package 1 (0 at `cc061185`); seven further `reduce` and `accumulate` spellings read at least 1 (one plants two writes and reads 2). Carry: dismissed: resolved at this head
- **Residue note (`getattr` default, `attrgetter`, five locals in reverse): resolved.** The first is now read, the other two are stated. Carry: dismissed: resolved at this head

## Notes

Note: residue: `_num(HUB.x)` with `cfg: float` reads 0 where the merge base read 1. It is a row of the table with its reason and cost, so it is not part of the block. Carry: dismissed: stated residue with its reason
Note: harness: `m7_hub_vars_update.py` still prints HOLE by the body's own account. It is `D7-k1-17`, which #4677 owns, not an issue this pull request closes; `ABOUT.md` states it. Not re-run here. Carry: #4677

## Evidence

- RESULT ancestors: `git merge-base --is-ancestor <head> 87d3f4c5da72` over the other 49 open pull requests, listed by `gh api pulls?state=open`: none is an ancestor of this head.
- RESULT finder harnesses at this head: 11 of 11 that print a verdict print NO-HOLE; `a2_keepalive_respelled.py` reads `unread_private_globals` 0 at baseline, 1 on both holes; `m7_hub_seen_spellings.py` sees every arm.
- RESULT `rv_open_seams.py`, every group: every arm moves or ends in the refusal the issue asks for; payload `dict_comprehension` stays 0, the dynamic site the issue accepts.
- RESULT mutants on this delta's arms: 19 of 19 killed, the inert edit stays green.
- RESULT `arch_score.py --stored` 259 of 259; `arch_score_head.py` 18 of 18; `structure.py` passed; `doc_claims.py` 476 of 476; `ci_predict.py` predicts no red.
- RESULT vectors: identical at `cc061185` and here; `hub_solve_writes` 0, `shared_inplace_writes` 3.
- RESULT `score.py --diff` from the merge base: dS +0.0000 NULL.
- RESULT delta probes: 75 rows in the first and 28 in the second; no row reads lower here than at `cc061185`, and all 14 nulls read 0.
- The head merges cleanly with origin/main (`git merge-tree` rc 0). `VERSION`, `RELEASE_NOTES.md`, `custom_components/`, golden files and `tests/closures.json` are untouched, so no claim is owed.
- Not run: the full gate, the unstored `arch_score.py` (the body's 451), `entities.py`, the body's two LINE_REVERT proofs and its 94 hand mutants.
- Instruments: `delta_probe_r3.py`, `unlisted_ways_probe_r3.py`, `rv_unlisted_ways.py`, `reviewer_mut_r3.py` and `rv_open_seams.py` are reviewer-built; the third and fifth use the finder's library and plant anchor.
