Design review: revise 3e9555a701d2e0651d6651b0b4357643c63da6b7 architecture-unsound

Reviewed design.md at 3e9555a701 (revision 3, the third note) against base 5b5d86ff38, from a detached worktree there. The previous verdict 41def683c8's one point is answered as a race: the name `<tree>-<lanes>-<receipt>` is unique, so a publish only creates a ref. Rows (p2)-(p5) and their null controls cover the race. Its carries c3e9a2f4 (§6) and d4f0b3a5 (§4) are recorded. The remaining citations re-read at the base still hold, including app_push.sh:633 and prune_refs.py:74-82 and :141.

## Revise point

1. architecture-unsound: the receipt that matters most never reaches origin. design.md §2 "Publishing" names the publishers as "app_push.sh at :633, body_patch.sh, handoff_push.sh", each adding the refspec "to the push it already makes". At the base, two of the three make no git push. body_patch.sh only PATCHes a body (its header, steps 1-5). handoff_push.sh pushes only through app_push.sh (`push_app`, handoff_push.sh:120-122). That leaves app_push.sh, and §2 limits it: "a run whose `cover` covered everything writes no receipt and adds nothing". Here is the fixer's path (fixer.md step 9; handoff_push.sh:184/204):
   - The fixer runs prepr.sh, which writes R to the git-dir file only ("prepr.sh never pushes").
   - handoff_push.sh then calls app_push.sh in the same clone.
   - `cover` there is satisfied by the local file, so the push carries no refspec, and R stays local.
   - The only other route is body_push.sh's legacy `Prepr:` trailer (body_push.sh:106-112, pushed at :287). §2 keeps it "as a source and not a judge". It carries no lanes. The note's first "Notes for the fixer" item invites dropping it.

   So update_pr.sh, cloud_relay.sh or remerge_main.sh, run from any second clone, lists no receipt for the fixer's tree and re-runs the code lane. That is the cost Carry 0 and Carry 1 exist to remove. §2's own key rationale ("a second clone ... finds it") is then false for the fixer → opener hand-off. §5 cannot catch this. Row (b) is a prepr.sh self-test that needs a receipt already on origin. Rows (p1)-(p3) push a fresh receipt. No row makes the fixer's receipt travel from one clone to another.

   Fix wanted, in design.md §2 "Publishing":
   - Name the push that publishes a fixer's receipt: app_push.sh's push at :633 via handoff_push.sh, or body_push.sh's push at :287.
   - Change the rule from "this run's receipt, if new" to "the receipt that covered, local or new, when origin's listing lacks it".
   - Remove body_patch.sh from the publisher list.

   Add a §5 app_push.sh row against the bare fixture remote: clone A runs prepr, then handoff_push.sh → app_push.sh; clone B runs update_pr.sh at the same head, prints `RECEIPT: covered by`, and does not run the code lane. Null control: that row fails when a covered run adds no refspec, which is the revision-3 rule.

## Round state

This is the third note. Under design-review.md ("Three notes at most"), the designer re-cuts to the minimal shape the fixer can start from. Point 1 is the re-cut's one required change. Everything else in revision 3 can stand as the minimal shape: the seam, the six-site merge helper, the prune family and the pusher edges were all re-checked and hold.

## Carries (not revise points)

- design.md §2 "Publishing", parse of `<40-hex>-<lanes>-<40-hex>`: the fixer fixes a lane-token alphabet with no `-`, or anchors the parse on both 40-hex ends, and tests a lane list of two or more. Carry: R11-INSTR-prepr-once (item e7a1c5b9)
- The prior verdicts' carries a1c4e7d0, b2d5f8e1 and c3e9a2f4 stand, as the note's §6 and "Notes for the fixer" record them.

Seat tokens: not reported by the harness.
