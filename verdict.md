Design review: approve 55e771a12540b7724d1ce37f333082d16c034c2e

Reviewed design.md at 55e771a125 (revision 4, the re-cut after the third revise under design-review.md "Three notes at most") against base 5b5d86ff38, from a detached worktree there. Verdict 1e799d945e's one point is answered. §2 "Publishing" now uses the rule "the receipt that covered, local or new, when origin's listing lacks it". It names body_push.sh:287 as the fixer's publishing push and app_push.sh:631/633 as every later pusher's, and it drops body_patch.sh, which makes no git push. §5 adds the asked row as (h2), plus (h1) for the body_push.sh route, each with its null control (revision 3's rule, and the refspec removed). The re-read at the base holds for:
- body_push.sh:108 `prepr_trailer` and :287 `git push -q origin "$C:refs/heads/$REF"`;
- app_push.sh:631 (the push) and :633 (the die);
- prepr.sh:1733 `receipt_file`, :1750 `receipt_write`, :1838 `selftest_owed` and :4747 (the 3h gate);
- handoff_push.sh:121 `push_app` and its calls at :184/:204;
- prune_refs.py:141 `DELETE_CI_PROBE`.

Sibling sites: I re-ran the push enumerator in §4 over the named pushers at the base. Its only production hits are body_push.sh:143/151/287 and app_push.sh:631; every other hit is the self-test fixtures §4 excludes. Across open_pr, update_pr, remerge_main, handoff_push, body_patch, cloud_relay and tick_loop, no git push appears except a comment at open_pr.sh:67. `git grep 'prepr-receipts' -- tools ':!*.md'` prints nothing at the base. The seam is unchanged from revision 3, which verdict 1e799d945e re-checked: prepr.sh plus one receipt module owns coverage, and three coverage readers become one. The shape remains the minimal one a fixer can start from, and the cost fits L.

## Carries (not revise points)

- design.md §3, second bullet, says handoff_push.sh "may run in another clone (its own worktree at :187)". At the base, `git worktree add` (handoff_push.sh:188) makes a worktree of the same clone, which shares the ref store. So the local receipt ref is visible there, and (h2) publishes from it. The per-worktree git-dir file is the only thing that worktree cannot see. The rationale is imprecise, but the shape does not depend on it. Carry: dismissed: rationale only, shape unaffected (item f5a2c8d1)
- design.md §2 cites the receipt namespace size as a literal taken from a live `git ls-remote`. It printed one more ref at review time than the note states. That makes it a snapshot. The fixer re-measures it at their base, and the literal goes only in `## Figures`, as §5 says. Carry: R11-INSTR-prepr-once (item a7d3e9b2)
- The carries recorded in "Notes for the fixer" all stand: e7a1c5b9, a1c4e7d0, b2d5f8e1, c3e9a2f4 and d4f0b3a5, plus the credential question for `refs/prepr-receipts/*` from body_push.sh. The serial position after R11-CARRY-PREDICT and R11-RECUT-prepr-receipt is decision: orchestrator, as §6 routes it.

Seat tokens: not reported by the harness.
