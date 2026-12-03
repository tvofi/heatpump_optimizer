# BLOCKED: R11-CARRY-TOOLCHAIN part 1 (fixer-r11-carry-toolchain)

Question: The approved design verdict (design-verdict/r11-carry-toolchain at cc359be89f, `Design review: approve 19ccdd80605cf2ee946e438c24a349a07817582b`) names two decisions still open. `design-review.md` ("Decisions are routed, not revised") says an open decision is named on the verdict, "and no fixer is dispatched before its ruling is quoted there". Neither ruling is quoted on the verdict (two commits: 5c50916b08 revise, cc359be89f approve). `git grep -n -i toolchain origin/main -- dev/programme/RULINGS.md` at e648b60aae prints nothing. Will the owner rule on carry 3, and will the orchestrator rule on how part 1 is cut, with both rulings quoted on design-verdict/r11-carry-toolchain, before this part is re-dispatched?

The two open rulings:
1. decision: owner, carry 3: who may push refs/heads/toolchain/stable, and whether a ruleset holds it fast-forward-only. The verdict says this "Gates part A", which is carries 0 and 1 (p1) of this part's carries 0-4. Part A makes every acting launcher (pr_tools_fresh, train.sh, remerge_main.sh, merge_pr.sh, cloud_relay.sh pass) refuse against that ref, so whoever can push it gates every seat. Carry: R11-CARRY-TOOLCHAIN
2. decision: orchestrator: design section 2 dispatches D-cut (carries 10 14 15 17 19) first, but this payload's part line says "Part 1 of 4: build carries 0-4", which is the cut by carry index. The payload's sentence "the part line is what you build, in the shape the design gives it" does not say which way; the verdict needs the ruling quoted on it. Carry: R11-CARRY-TOOLCHAIN

Re-measured at e648b60aae (= origin/main at dispatch). `git diff --stat 180261f94a e648b60aae -- tools/audit/seat tools/ci tools/pr` prints nothing, so the design's pins at 180261f94a still hold:
- carry 3: `git ls-remote origin refs/heads/toolchain/stable` prints 9a64ccb87e, so `promote --init` is already done (dismissed, as the design says). `gh api repos/tvofi/heatpump_optimizer/branches/toolchain/stable --jq .protected` prints false. `gh api .../rules/branches/toolchain/stable` prints [], so no ruleset holds the ref. The owner decision is the only thing still open on this carry.
- carry 4: this seat's gh is 2.89.0. `gh api --help | grep -c allow-escape` prints 0, so the design's feature detection (part E) is still the shape needed.
- Not blocked by either ruling, and buildable once the cut is settled: carry 4 (part E, replay_draws.py) and carry 2's residue (D (viii), a text line in cloud_dispatch.py, which section 2 sequences after D-cut). Carry: R11-CARRY-TOOLCHAIN

Nothing is built. No code ref is pushed, and no body is pushed.
