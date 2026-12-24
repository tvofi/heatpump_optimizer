Fix review: blocked 3d323ccdb4a20ae4abc1d2578d050f942f3eb1f1 class-open: axis every way a hub reaches a parameter unenumerated (e.g. sorted([f], key=lambda g: g(hub)))
pending-ci: gate

Round 5, limited to round 4's finding and the delta `fc4088ca1b2b..3d323ccdb4a2`. Round 4's block is resolved. The new rule loses a way in that the previous head followed, and neither `ABOUT.md` nor the body says so. From the fourth round a re-cut is owed; this head is one, and the block is inside the new rule.

## Block

**A package callable or object that outside code hands to a callback is lost when it stands before that callback.** The callback then calls it with the hub, and the write reads 0. Ten such programs read 1 at `fc4088ca1b2b` and 0 here.

On a copy of the real package (`rv_key_callable.py`, finder's `m7lib`):

| planted, the hub in the lambda | `fc4088ca1b2b` | this head |
|---|---|---|
| `sorted([f], key=lambda g: g(HUB))` | 1 | 0 |
| `sorted([obj], key=lambda s: s.put(HUB))` | 1 | 0 |
| `heapq.nlargest(1, [(1, obj)], key=lambda p: p[1].put(HUB))` | 1 | 0 |
| `json.dumps(obj, default=lambda s: s.put(HUB))` | 0 | 0 |
| control: `list(map(lambda g: g(HUB), [f]))` | 1 | 1 |

- **More of the same, on the fixture:** `max`, `min`, `list.sort`, `itertools.groupby` (both spellings) and `heapq.merge` also went from 1 to 0. Each program was executed first, and the write's callable did receive the hub.
- **Engine:** `_handed` gives every parameter the pool of hubs, whatever the order. Any other value "goes where it stands: what follows the callable", so a callable or object before the callback is dropped. The deleted `key=` and `_DRAWN` arms carried those values.
- **Same gap, second route:** a callable that a given callable returns is not kept, because `_hubs` filters the returned values. `list(map(operator.call, map(lambda _: f, [1]), [HUB]))` calls `f` with the hub and reads 0, at both heads.
- **No residue category covers it.** `ABOUT.md` says each parameter holds "every hub the call is given", and does not say that callables and objects still go by position. Its third source is what outside code got in another call or built itself; here the callable is given in this call. The rule by position is stated only in `_handed`'s docstring.
- **Why the enumeration misses it:** the 270 placements and 7070 library calls move the hub around one callable. None gives outside code a second callable or an object that the first one calls. The body's "none can be missing", and its "every row reads as it did" for the delta probes, hold for the hub as an argument only.
- **To clear, either way:**
  1. Follow it: give each parameter the callables and package objects of the call too. My one-line trial (`trial_callables_in_pool.diff`) is not a finished fix. It restores the callables with all 296 checks green, but not the objects, and its reading of the real tree had not ended after 225 s.
  2. State it: a residue category for a callable or object that outside code hands to a callback it stands before, or that a callable returned, with a 0 row for each. Say in the body that the `key=` shapes above read 1 before, as this lowers what the counter sees.
- Carry: #4678

## Round 4's finding

- **A hub before the callable: resolved.** On the real package `json.dumps(HUB, default=f)` and `json.dumps(obj=HUB, default=f)` read 1 each (0 at `fc4088ca1b2b`), and the control reads 1. Of the 30 executed programs in `truth_probe_r4.py`, none whose callable received the hub reads 0. Carry: dismissed: resolved at this head
- **Round 4's note, a hub in what a library call returns: resolved** when made in the same call, and stated as residue with a 0 row when made on an earlier line. Carry: dismissed: resolved at this head

## Notes

Note: mutant-survivor: in `_given`, removing `ast.Lambda` from the expressions not descended into passes all 296 checks. It is not an equivalent edit: `self.hass.run(_bump, lambda: 1 if HUB is None else 2)` goes from 0 to 1 (`lambda_survivor.py`). A null row of that shape would pin it. Carry: #4678

Note: residue-as-stated: `functools.partial(json.dumps, default=f)(HUB)` and a `list` subclass built on `[HUB]` then sorted with `key=f` read 0 at both heads. The callable or the hub came from another call, which the text covers. Carry: dismissed: covered by the stated third source

## Evidence

- RESULT `sr5.py`, 40 programs, each executed and then read on the fixture: 10 go 1 to 0, 6 go 0 to 1. At this head 15 whose callable received the hub read 0: the 10, two with `default=`, the returned callable, and the two in the residue note. All 40 read 0 with a plain object in the hub's place.
- RESULT earlier delta probes, 75 and 28 rows, at both heads: one row moved, `HassJob(f)` built inside the call, 0 to 1.
- RESULT finder harnesses at this head: `m7_hub_indirect_call`, `m7_hub_held_off_path`, `m7_hub_yielded`, `m7_hub_event_lambda`, `m7_payload_unfollowed_expr`, `m7_payload_second_producer` and `m7_payload_any_import_alias` print NO-HOLE. All 8 arms of `m7_hub_seen_spellings` read 1.
- RESULT `rv_open_seams.py` `hub`, `event` and `payload`: every arm reads 1 except payload `dict_comprehension`, the dynamic site the issue accepts. `rv_unlisted_ways.py`: 4 of 4 read 1.
- RESULT mutants on this delta: 14 hand edits, 13 killed, 1 survivor (the first note); the inert edit stays green.
- RESULT `arch_score.py --stored` 296 of 296; `arch_score_head.py` 18 of 18; `structure.py`, `doc_claims.py` pass; `ci_predict.py` predicts no red; `score.py --diff` from the merge base dS +0.0000 NULL.
- RESULT vector: identical to the one recorded for `fc4088ca1b2b`; `hub_solve_writes` 0, `shared_inplace_writes` 3.
- The head merges cleanly with origin/main `9e8d9ab5f87b` (`git merge-tree` rc 0). `VERSION`, `RELEASE_NOTES.md`, `custom_components/`, golden and claim files are untouched, so no claim is owed.
- The pull request still stands at `9f36712654179a20f8358f2a483fca6d030d121d`; no CI result at this head was read.
- Not run: the full gate, the unstored `arch_score.py` (the body's 488), `entities.py`, the body's two LINE_REVERT proofs and its 25 hand mutants, and the finder harnesses for the card, family, boundary and private-global counters, whose code this delta does not touch.
- Instruments: `sr5.py`, `rv_key_callable.py`, `mutants_r5.py`, `lambda_survivor.py` and the earlier probes are reviewer-built. `rv_key_callable.py` uses the finder's library and plant anchor.
