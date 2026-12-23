Fix review: blocked cc061185f7abc1ccfa64427aa3cb17905af237cb class-open: a hub handed to a parameter annotated a scalar, reduce over a container of hubs

Round 2, limited to round 1's findings and the delta `9f3671265417..cc061185f7ab`. Every finding of round 1 is resolved. The delta opens one new hole in the metric #4678 is about, and one seam of its set is neither closed nor stated.

## Block

**1. A scalar annotation on a helper's parameter hides the hub write (new in this delta).** `def _m7_bump(cfg: float): setattr(cfg, "comfort_weight", 1.0)`, called directly with the hub, planted on a copy of the real package at round 1's anchor:

| arm | merge base | reviewed head | this head |
|---|---|---|---|
| control, unannotated | 1 | 1 | 1 |
| `cfg: float` | 1 | 1 | **0** |
| `cfg: "float \| None"` | 1 | 1 | **0** |

- The base counted this plain direct call. `Engine._bound` now drops every role bound to a parameter that `is_scalar` accepts, and `hub_r12_precision`'s own case pins the 0. Neither the body's residue list nor `ABOUT.md` states it.
- The type checker does not stand behind it: the coordinator's hub attributes are `_hub(..)` properties typed `Any`, and the same shape (`ev/scalar_mypy_snippet.py`) is clean under `mypy --strict`. That is a snippet, not the package run.
- The parameter arm changes no reading on today's tree. With it switched off, and separately with `is_scalar` always false, `vector.py` prints the same vector as this head, and `arch_score.py --stored` fails one check of 243: the one that pins this 0.
- To clear: drop the filter in `_bound`, or keep a hub role through it, and invert that check. `scalar_attrs` has the same shape for a package object's field (`_D2(<hub>).cfg.x = 1` with `cfg: int` reads 0 on the fixture; it read 0 at the reviewed head too): close it or state it.
- Carry: #4678

**2. `functools.reduce(lambda _a, cfg: _m7_bump(cfg), [<hub>], None)` reads 0** (real tree; control 1; 0 at all three heads, so not a regression). `_PER_ITEM` names `reduce`, but `_handed` gives the callable's first parameter the items and its second the initial value's, the reverse of what `reduce` does. The body says all callable programs are closed, and no residue category holds this one. To clear: bind it, or state it as residue.
- Carry: #4678

## Round 1's findings

- **Open seams: resolved.** `rv_open_seams.py`, controls unmoved: the five hub arms, `bound_wrapper_object`, payload `for_bound`, boundary `tuple_bound_unread` and `tuple_discarded`, C7 `walrus` and `self_rebind` read 0 then, 1 now; C7 `tuple_target` 2 (two names). Override `tuple_target` and `operator_setitem` (the latter in a run of its own) end in the refusal the issue asks for. The body now names a rule per issue and lists residue. Carry: dismissed: resolved at this head
- **Arms no test held: resolved.** 15 of 15 targeted mutants are killed and the inert edit stays green, covering each arm round 1 listed at its present place. Carry: dismissed: resolved at this head
- **`dynamic_key_sites` read by no gate:** unchanged, now stated in `ABOUT.md`. Carry: dismissed: the issue accepts a dynamic site
- **`ABOUT.md` and the quoted check counts:** both brought up to date. Carry: dismissed: resolved at this head

## Notes

Note: residue: on the fixture only, `getattr(None, "q", <hub>).x`, `operator.attrgetter("_opt_config")(self).x` and a hub passed down five locals in reverse order over a loop read 0, at the reviewed head too. A line of residue would cover them. Carry: #4678

## Evidence

- RESULT finder harnesses at this head: every one that prints a verdict prints NO-HOLE; `a2_keepalive_respelled.py` reads `unread_private_globals` 0 at baseline, 1 on both holes; `m7_hub_seen_spellings.py` sees every arm.
- RESULT `arch_score.py --stored` 243 of 243; `arch_score_head.py` 18 of 18; `structure.py` passed; `ci_predict.py` predicts no red.
- RESULT vectors: identical at the reviewed head and here, all 26 values read; `hub_solve_writes` 0, `shared_inplace_writes` 3.
- RESULT delta probe, reviewed head against this head: the three scalar-parameter rows are the only ones that got worse; nine got better.
- The head merges cleanly with origin/main (`git merge-tree` rc 0). The delta touches `tests/arch_score.py` and `tools/audit/archscore/` only, so no claim or version question arises.
- Not run, by the dispatch's limits: the full gate, the unstored `arch_score.py` (the body's 435), the body's two LINE_REVERT proofs and its 60 hand mutants.
- Instruments: `delta_probe.py`, `rv_scalar_annotation.py`, `reviewer_mut_r2.py` and `rv_open_seams.py` are reviewer-built; the second and fourth use the finder's library and plant anchor.
