Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# r12-branch-lists

Model: sonnet because the rules below are complete and each row is checked by a command.
Decision: which branches on origin are archived as tags and then deleted at round 12's close.

tvofi/heatpump_optimizer, full history, every head and tag. v12.0.0 is tagged at d04c3bef186f3f4df0bc8d4eead12773a32b869c; round 13 is open, its roster is dev/programme/rosters/wave-r13-groups.json on refs/heads/handoff/audit-r13-roster. Read tools/audit/seat/instruments/closeout.py.md, tools/audit/seat/instruments/prune_refs.py.md and the archive rules in dev/audit/README.md. You write lists. You delete nothing, create no tag, and push only your own result ref.

tvofi's rule: at most four branches besides those of round 13, each other branch archived as a tag first; every round 13 branch stays.

Take one `git ls-remote --heads origin` at the start and put every line of it into exactly one of three files, "<sha> <ref>":
- KEEP.txt, with a third column naming the rule: `main`; the development branches prune_refs.py keeps; any name holding `r13`; any ref or commit that the round 13 roster, or a file on main, cites by name or sha without an archive tag already holding it; `dispatch/*`, `claim/*`, `handoff-wip/*` and `probe/*` of a job claimed since 2026-12-31T00:00Z or whose job is still open; `handoff/audit-r12-plan`; `toolchain/*`, `heartbeat/*`, `inbox/*`, `cloud-telemetry` and every other ref a tool in tools/ or .github/ reads or writes while running (find them by reading, cite file and line); any branch moved in the last 24 hours that no rule here names.
- TAG-THEN-DELETE.txt, with the tag name by the convention already used under refs/tags/archive/: all others whose tip is not reachable from main. `probe/ci-*`, `ciproxy/*` and `verdict/*` of pull requests 4975 to 5035 stand first in the file: round 13's gate groups replay them.
- DELETE.txt: tips reachable from main, or whose archive tag already exists at the same sha (name it).
Also CITED-TAGS.txt: every archive tag the round 12 or round 13 roster or dev/audit cites that does not exist, with the sha it should hold and where that sha was found, or `not found`.

Controls: the three files together equal the ls-remote listing line for line (print the counts and the diff); no r13 name outside KEEP; no name twice; 40 random lines of TAG-THEN-DELETE and 40 of DELETE proved with git merge-base --is-ancestor; prune_refs.py --lossless --dry-run agrees or each difference is explained. An unshipped product change on a leftover branch is named in RESULT.md: tips under handoff/* whose own patches to custom_components/ are on main under no patch-id, with the group and its roster stage.

RESULT.md, the four files and the commands on refs/heads/probe/pre-t-r12-branch-lists, first line INCOMPLETE until done, then `Lists done: keep <n>, tag <n>, delete <n>`. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-branch-lists`