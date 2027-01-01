Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# ideas-r13-seat-3

Model: opus because it judges what is useful to people, over the whole product, with no checklist to follow.
Decision: which improvements the owner may choose for round 13; a judge merges and ranks three independent lists, the owner rules each as a card, the accepted ones go to the architect planner.

The owner's words, 31 December: "I want three opus seats look at the full integration holistically from a usefulness/user experience perspective, then propose at least 15 improvements each".
tvofi/heatpump_optimizer, a Home Assistant integration that plans a heat pump against price, weather and comfort. Work at origin/main (v12.0.0 and what followed). Two other seats do the same from other starting points; do not look for their refs.

Your starting point: the owner who wants results and control: what it saves, why it decided so, what to do when something looks wrong or breaks, and how it fits with solar, batteries, tariffs, other automations and other kinds of heating.
It is where you begin, not a fence: look at the whole.

First use it, then judge it. Read README.md and docs/ as a user would; walk the setup and every options page (config flow, translations); list the entities, services, notifications and repairs it creates; open the card in a browser with the repository's own demo data (tests/ has a browser lane), every tab, wide and phone-sized, light and dark; run a few simulated days (tests/ has houses) and ask at each step what a person in the house understands, needs or fears. Read the issues by outside users, open and closed, for what they struggled with. Look at how Home Assistant itself and comparable products (public pages) solve the same need.

Propose at least 15 improvements, the best you can find, not the first 15. Useful beats clever; removing or simplifying something counts as much as adding. For each:
- a title in plain words, and in two or three sentences what the user has today and what they would have instead, understandable without knowing the code;
- who gains and how often; what it is worth (time, money, comfort, trust), with what you saw that shows the need: a page, a screen, a run, an issue number;
- which installations it helps, and that every other one (any heat source, tank, emitter, one or many zones) stays at least as good;
- size (S, M, L, XL), what it touches, the main risk, what would show that it worked;
- whether it needs AI. The owner's rule: AI only where no reasonably simple mechanical check can do it.
Then rank your own list by worth against effort, and name the three you would build if only three were possible.

Already decided for this round, so propose only what goes beyond them: a house picture as the card's main view, a help page with a set-up check and troubleshooting (no AI at first), a full model for many zones with any emitter each, planning of the circulation pump, a fallback for slow computers, recording why the pump did what it did. Look at dev/programme/rosters/wave-r13-groups.json for the rest.
Leave out: security and privacy points (write only that there is one for the owner), defects (a list of one line each at the end, with how to see it), and anything about a real person or household.
Plain language, no internal words. IDEAS.md and IDEAS.json (a list of {"title","today","instead","who","worth","evidence","installations","size","touches","risk","proof","ai","rank"}) and screenshots worth showing under shots/, on refs/heads/probe/pre-t-ideas-r13-seat-3; RESULT.md with first line INCOMPLETE until done, then `Ideas: <n>`. Push after every five. No attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ideas-r13-seat-3`