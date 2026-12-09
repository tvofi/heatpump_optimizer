Question: P1 of design eba2f64b (R11-NIGHTLY-COLD-RANK) is built and prepr-clean, but its return ref is #4183's. Which topic does P1 hand off under?

- P1 code head: 42285b9c68adc6e1e9652f45bd7181f9d3af2290 (from origin/main 53a7d0b2; tests only plus one INERT driver). It is in this ref's history as the second parent of the WIP commits.
- Scoped prepr: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` printed `PRE-PR: 42285b9c68adc6e1e9652f45bd7181f9d3af2290 00000000000000000 rc=0`.
- The PR body is on refs/heads/handoff-wip/r11-nightly-slow-lane-body (BODY.md). It is not yet pushed through body_push.sh.

The refusing command was `git push origin HEAD:refs/heads/handoff/r11-nightly-slow-lane`. Its last lines:

    ! [rejected]  HEAD -> handoff/r11-nightly-slow-lane (non-fast-forward)
    hint: Updates were rejected because a pushed branch tip is behind its remote

Why I did not force the push: handoff/r11-nightly-slow-lane holds 98ac7c58, #4183's fix head. tools/audit/seat/handoff_push.sh maps the topic to fix/r11-nightly-slow-lane, which is #4183's head branch (open, head 7544061f). The design says P2 is "#4183's branch, rebased on main after P1 merges", so #4183 has to survive P1. Force-pushing P1 here would replace #4183's content with P1 and remove the base P2 needs. A force push also works around a refusal, which this seat may not do.

Options for the relay or orchestrator:
(a) Hand P1 off under its own topic (for example r11-nightly-cold-rank-p1). Push 42285b9c68adc6e1e9652f45bd7181f9d3af2290 to handoff/<that topic> and run `body_push.sh <that topic> BODY.md`.
(b) Rule that P1 replaces #4183's head. Only the orchestrator can rule that.
