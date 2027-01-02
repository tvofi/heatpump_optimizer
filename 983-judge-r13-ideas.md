Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# judge-r13-ideas

Model: opus because it weighs what is useful to people against effort and risk, with no oracle.
Decision: the owner rules each idea as a decision card; accepted ones go to round 13's architect planner.

The owner, 31 December: "a judge deduplicates, consolidates and rank the ideas, which comes to me as decision cards, any that I accept goes to the architect planner to plan the implementation."
tvofi/heatpump_optimizer, full history. Three seats worked apart; you wrote none of it: refs/heads/probe/pre-t-ideas-r13-seat-1 (new user), -seat-2 (daily life), -seat-3 (results and control). Read IDEAS.md and IDEAS.json of each whole (22, 21 and 22 ideas) and look at shots/.
1. Check first. For each idea open what it says about today's product (origin/main: README, docs, config flow, entities, services, card) and say whether it is true. An idea whose "today" is wrong, or that exists already, is dropped with the reason. An idea already decided for round 13 (dev/programme/rosters/wave-r13-groups.json on refs/heads/handoff/audit-r13-roster; the house card, the help page, many zones, circulation pump, slow computers, recording why) is folded into that work or keeps only what goes beyond it.
2. Merge ideas that serve one need into one, keeping every distinct part; note which seats had it. Split one that hides two decisions.
3. Judge each on: worth to a household (who, how often, how much), confidence in the evidence, effort (S, M, L, XL) with what it touches, risk (safety and comfort first: anything that controls the pump, or acts when Home Assistant is down, needs its failure cases named), whether any kind of installation would be worse off, and upkeep. Prefer what simplifies. AI only where no reasonably simple mechanical check can do it.
4. Rank them in one list. Give a recommendation for each: build in round 13, later, or no, with the reason. The round has 60 groups already, 18 of them large: say how many of the top ones fit without moving its close much, and which could wait.
5. Every idea of all three lists must be found again: a table of the 65 with where each went.
Security or privacy points: only that there is one for the owner. Defects the seats listed: check each briefly and list the real ones with place and how to see them, apart from the cards.
Write CARDS.json, a list in rank order of {"id","title" (at most 8 plain words),"question" (one sentence ending in ?),"today","instead" (two sentences each, no internal words, no jargon, understandable without knowing the code),"worth","effort","risk","who","recommend" (yes, later or no),"why","options" (2 to 4 of {"label" of at most 5 words,"meaning"}, the recommended first),"seats","touches","picture" (path or null)}, and JUDGE.md with the ranking, the reasons, the table and the defects.
Push to refs/heads/probe/pre-t-judge-r13-ideas; RESULT.md first line INCOMPLETE until done, then `Cards: <n>`, then the ranking in one line each. No attribution lines. Aim at an hour.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `judge-r13-ideas`