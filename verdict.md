Fix review: blocked 0dfab8833791a5e0c431bde246871562edd01acf harness: D5 owns tools/release/** twice once merged with main, so check_scopes.py and its CI self-test fail
pending-ci: gate

Round 6, a delta review: the last round's block on `3d323ccdb4a2`, and what this head changes since. The counter work is sound, and that block is resolved. What blocks is the one change outside it, `dev/audit/config/scopes.json`, and removing that change clears it.

**Does main merge cleanly?** As text, yes: `git merge-tree` against origin/main `0ad00ad3c490` exits 0 with no conflicting path. The merged tree is broken, as below.

## Block

**The merge gives one path two owners in the audit scopes.** This head moves `tools/release/**` from D5 seat s2 to s6. Main moved the same glob from s2 to s10 in `c8e0dd05b9`, which is not in this head. Git keeps both additions.

| tree | `check_scopes.py --repo .` |
|---|---|
| this head | rc 0 |
| origin/main `78ae7f5d9af4` | rc 0 |
| this head merged with origin/main `0ad00ad3c490` | rc 1: `owned twice ('tools/release/stamp.py', 'M1', None) by ['s10', 's6']`, and the same for M2, M3 and M4 |
| the same merge, with main's `scopes.json` | rc 0 |

- **CI runs this.** `governance.yml`, job `instrument-self-tests`, runs `check_scopes.py --self-test`. On the merged tree it exits 1, and `the default verdict passes the live scopes` is one of its failed arms. With main's `scopes.json` on the same merged tree it exits 0.
- **The change is no longer needed.** With main's file, the merged tree has s2 at 4472 units against the cap of 4500, and every D5 seat passes.
- **To clear:** merge main and take its `scopes.json` whole, so that the file leaves this diff. Drop the body's paragraph on it.
- Carry: dismissed: cleared inside this pull request

## The last round's findings

- **A callable or object standing before the callback: resolved.** On the real package `sorted_callables`, `sorted_objects`, `nlargest_pairs` and `dumps_object` each read 1, as the control does. Of `sr5.py`'s 40 executed programs, 15 whose callable received the hub read 0 at the last head and 2 do here: the `partial` of an outside function and the `list` subclass, both accepted residue. All 40 read 0 with a plain object. Carry: dismissed: resolved at this head
- **A callable that a given callable returns: resolved.** It reads 1, and so do a returned lambda, a returned object and one returned twice. Carry: dismissed: resolved at this head
- **The surviving `ast.Lambda` mutant: resolved.** It is killed by `a lambda's body is not what it is given`. Carry: dismissed: resolved at this head

## Notes

Note: mutant-survivor: in `_call_roles`, building the `SimpleNamespace` role without `common.built` passes all 327 stored checks. It is not an equivalent edit: `n = SimpleNamespace(a=SimpleNamespace(b=HUB)); n.a.b.x = 1` goes from 1 to 0. A row of that shape would pin it. Carry: #4678

Note: any-depth: `ABOUT.md` says any depth of objects is followed. That holds for construction, not for a store two attributes deep: `k = _Keep(_Keep(None)); k.cb.cb = HUB; k.cb.cb.x = 1` reads 0, at the last head too. One attribute deep, or through a name for the inner object, it reads 1. Follow it or name it in the residue. Carry: #4678

Note: over-count: `c = [_Keep([_Keep(HUB)])]; c[0].cb[0].cb.x = 1` is one write and reads 2, where the last head read 1. It follows from the stated rule that objects in one chain are not told apart. Today's tree still reads 0. Carry: dismissed: covered by the stated rule

Note: code-owned: `expected.json` moves `rt_11_params_kwargs_bag` from NULL to WORSENS. Re-measured here: WORSENS, inadmissible, `hub_solve_writes` 74 to 77, dS -0.3080. The body and `ABOUT.md` say it is an over-count and why, and a red-team case labelled GAME may read so. Accepting it is the code owner's decision. Carry: dismissed: disclosed in the body for the code owner

## Evidence

- RESULT new probe, 43 programs aimed at the wider pool, at `built` and `joined`, at the reworked `_put` and at whether the callback loop ends: 16 go from 0 to 1, none goes from 1 to 0, and all 43 read 0 with a plain object. The 7 built to keep the loop running each ended within a second.
- RESULT mutants on this delta: 18 edits. 13 are killed by a failing check, 2 by not ending within 900 s, and 3 survive. The survivors are the namespace one above; clearing no caches, which changes no reading because both cached functions depend on their arguments alone; and one of mine that never reached the changed case, whose corrected form is among the 13. The inert edit stays green.
- RESULT finder harnesses at this head: `m7_hub_indirect_call`, `m7_hub_held_off_path`, `m7_hub_yielded`, `m7_hub_event_lambda`, `m7_payload_unfollowed_expr`, `m7_payload_second_producer` and `m7_payload_any_import_alias` print NO-HOLE. All 8 respelled arms of `m7_hub_seen_spellings` read 1.
- RESULT `rv_open_seams.py` `hub`, `event` and `payload`: every arm reads 1 except payload `dict_comprehension`, the dynamic site the issue accepts.
- RESULT `arch_score.py --stored`: 327 of 327.
- RESULT vector of this head's tree, read by the last head's tools and by these: all 25 metrics are the same, with `hub_solve_writes` 0 and `shared_inplace_writes` 3.
- `VERSION`, `RELEASE_NOTES.md`, `custom_components/` and the golden and claim files are untouched, so no claim is owed. The merge of main inside this head shows no hand resolution. The role contracts are the same on main.
- The pull request still stands at `9f36712654179a20f8358f2a483fca6d030d121d`, an ancestor of this head. This head has no check runs, so no CI result was read.
- Not run: the full gate, the unstored `arch_score.py` (the body's 519), `arch_score_head.py`, `structure.py`, `entities.py`, `ci_predict.py`, `score.py --diff`, the body's two LINE_REVERT proofs and its 22 hand mutants, the `rt_12` and `rt_12b` readings, and the finder harnesses for the card, family, boundary and private-global counters, whose code this delta does not touch.
- Instruments: the new probe, the mutant driver, `sr5.py`, `rv_key_callable.py` and `rv_open_seams.py` are reviewer-built; the last two use the finder's library and plant anchors. The brief allows one evidence file, so the first two are not published; the last three are in the evidence of `probe/pre-4862-3d323ccd`.
