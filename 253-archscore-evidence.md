Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a seat of tvofi/heatpump_optimizer, model opus. Read CLAUDE.md first. Call the owner tvofi. Owner-ordered study, R12-OWNER-ARCHSCORE-STUDY. PIN is d38f3c78617cb8970231010a68a910e42bffddb5: read the code there, whatever merges meanwhile.
YOUR PART ONLY: Step 0, the shared evidence set. Split rows by a fixed seed; publish on your study branch ONLY the open part (and how many rows are held out, not which). Put the held-out part on a separate new branch refs/heads/probe/held-<32 random hex characters you generate>, and name that branch only in your final DONE checkpoint line, as `HELD <refname>`; never write its name or the seed in anything on your study branch.
Publish on the new branch refs/heads/study/archscore/evidence (scripts and pages; push again as each part is ready; a first stage within the first hour). You read no other study seat's refs, branches or checkpoints. No home paths, no private data, no names of AI vendors, no session links; nothing from the security dimension DX0 beyond a count. Edit no pull request, issue or other branch. Heartbeat and checkpoint as the comms text says. Post DONE with your head40 and end.

The owner's brief follows whole; where it says "the orchestrator" keeps something, the rule under your part says how.

# R12-OWNER-ARCHSCORE-RECALIBRATION (owner order, tvofi, 2026-12-24)

The owner's words: "At the end of the round, prior to round 13 baseline, i want a deep opus study (3 seats, adversarial verification by one seat and judge then fix and fix review) recalibrating the architecture score (also having the objective function in mind) so that all the arms including the newest additions are properly weighed in relation to how the code looks at round 12 end to support optimal fast convergence"

## CHANGE OF PLAN (tvofi, 2026-12-24, about 10:13Z; replaces the timing in the quote above)
"Change of plan. I want the architecture score study done as soon as possible. And as the study is completed, I want the architect-planner make a new plan revision based on the issues open at the time, the new score and the objective function, including any new architecture improvements needed to converge fast."

## When
- Starts NOW. The code read is main at d38f3c78617cb8970231010a68a910e42bffddb5, called PIN below. It does not move during the study, whatever merges.
- Because the code will still move, S3 and the verifier also score these planned or finished moves, so the weights hold for the code round 12 is heading to: the solve pipeline's prototypes (design/r12-move-m2-solve-pipeline, proto/), the heads of the open pull requests, and M3, M4, M5 as the plan describes them.
- The judge's ruling starts the architect-planner's new plan revision at once (brief owner-plan-revision-4.md). It does not wait for the fix to merge.
- Round 12's own dS is read with the scorer of round 12's base (ADR-R12-021), with the new weights' reading of the same pair beside it.
- At round 12's end, before round 13's baseline: one short re-reading of the judge's table on the final code. It changes nothing by itself; if an arm's evidence has turned, it is reported.

## What is true today (read at 744e9a77, re-read at PIN)
- tools/audit/archscore/weights.json is frozen from 2026-09-29. Its costs come from rounds 1 to 9 (register v2 counts, 5.4 hours per instance from n = 3).
- Only five metrics have a cost behind their weight: hub_solve_writes, shared_inplace_writes, dup_pairs, untyped_payload_keys, family_splits. Six sit on the floor of 1.0 because no class was tied to them: coord_footprint, coord_writers_multi, private_reach, import_cycle_modules, public_unused, dead_by_reachability.
- Everything added since is gate-only or a tripwire with no weight: layering (C17 to C19), literal clones (C20, C21), shape copies (C23), card rule copies (C24), statement units (C25), the counters that R12-ARCHSCORE-COUNTERS corrects, and the Python-only reach into the card.
- The six counter corrections of R12-ARCHSCORE-COUNTERS change what several metrics count, so even an unchanged weight means something else.
- log2 of a ratio makes the last few instances of a small count worth far more than the first hundred of a large one.
- M2's design showed that two figures were steered by without a prototype and were unreachable (coord_footprint 1900 and multi-assigned 70); both were withdrawn. A target must be reachable or it slows convergence.

## The question
Which weights, forms and arms make dS point, at PIN and at the code the plan is heading to, toward the changes that most lower the expected cost and count of future defects and the cost of change, so that rounds converge fastest to decision 0018's end state? "Arm" means every metric, gate-only metric, tripwire and counter, old and new.

## Step 0: one shared evidence set (one seat, opus, starts now, publishes in stages: first stage within the first hour)
A table, one row per defect instance of rounds 9 to 12: register id, class, the files and functions its fix touched, hours or tokens and rounds to fix, re-fix or escape, and each arm's local value in those functions BEFORE the fix. Beside it: every merge of rounds 10 to 12 with its vector before and after, class of change, review rounds, reds, conflicts. A third set, HELD OUT, drawn by a fixed seed and kept by the orchestrator: neither the study seats nor the fixer sees which rows are in it. Published without private data; findings from DX0 are not in it, only a count to the orchestrator.

## Step 1: three study seats, opus, start at the same time as step 0 (S3 needs nothing from it; S1 and S2 begin with the method, the null controls and the first stage), independent, none reads another's work before all three are in
Each writes at most four pages plus its scripts, and proposes a complete weights table for ALL arms.
- S1, cost. Which arm's value predicts where defects arise and what they cost? By function and by module, against null controls (size alone, number of changes alone). An arm that says no more than size does is told so. Weights with intervals.
- S2, convergence and the objective. From decision 0018: which arms move the terms (escapes, injected, refix, lead time, generality, operation, regret)? Replays rounds 10 to 12: had the new weights steered the plan, which moves would have come first, and would the recorded defects have come earlier or not at all? Judges form too: log2 ratio, reference point, floors, saturation near zero, gate-only against weighted, one common pool or parts for core, solver, card, config.
- S3, games and robustness. For every arm the cheapest change that raises the score without improving the code, tried for real on PIN; overlap between arms (one fault charged twice or three times); behaviour at 0.5x and 2x of each weight; arms that no longer move at all; arms that block a sound change (this round's list of rises that had to be explained, and every review where the score contradicted the reviewer).
Each says what would prove it wrong, and gives a null result for shuffled data.

## Step 2: one adversarial verifier, opus, new seat
Re-runs every number from the scripts. Tries to break each proposal: leakage from the held-out rows, correlation taken for cause, weights that only fit this round's style, a sum that lets one good number pay for a bad one. Runs all three on the held-out rows it gets from the orchestrator. Verdict per arm and proposal: holds, holds in part, refuted, with the command.

## Step 3: one judge, opus, another new seat
Decides per arm: weight, form, gate-only, retire or merge, with the reason and the strongest argument against. May combine, may not invent a value none of the three measured. Where the evidence does not separate, the old weight stays and the arm is marked undecided. Also names which moves the new table ranks highest now, and a reachable dS for the rest of round 12 and for round 13, shown by at least one prototype or a named list of moves, never by projection alone. A weights table that does no better than today's on the held-out rows is a valid result: then nothing changes and the record says so.

## Step 4: fix (fixer contract; opus)
weights.json, weights.sha256, its amendment text, ABOUT.md, vector.py and gate.py if forms change, calibration/expected.json, tests/arch_score.py, objective.json's reference and the round 13 target where it is stated. Every planted and red-team case is run; each moved verdict is named with its reason. The corpus is re-measured. Calibration cases are added for the newest arms that have none. Decision record: what changed, the numbers, what stays undecided, and when it is looked at again.

## Step 5: fix review (opus, new seat), then the owner
The reviewer re-derives the table from the judge's ruling and the data, tries S3's games on the merged result, and checks that open pull requests are not turned red by the switch.
Weights are policy and code-owned: tvofi gets one page before the merge, in plain words: what weighed what, what weighs what now, three examples of real changes scored both ways, and what round 13 is steered toward. He answers, or the rule for unanswered decisions applies and it is recorded as mine.

## Limits
- Not an instrument freeze case: ordered by the owner and in the plan.
- No single number is to be made better by this work, round 12's result least of all.
- Seats in the cloud where they need no steering; one publishing channel each (study/archscore/<seat>); no home paths, no private data.
- Eight seats in all with step 0. No seat waits for a queue place behind tooling or text work; only critical-path work goes before it. Every part is published as it is ready.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `archscore-evidence`