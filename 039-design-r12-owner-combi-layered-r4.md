Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r12-owner-combi-layered-r4

Model: opus because the heat's path and its owner need judgement.
Decision: whether revision 4 of the layered combi store is the smallest shape a fixer can start from.

You are the designer of tvofi/heatpump_optimizer under dev/governance/roles/designer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. OWNER group R12-OWNER-COMBI-LAYERED. No production code, open and edit no pull request. Post your comms INIT line first.

This is the re-cut after two revise verdicts. Start from 6181de5eab15831c6f93bd7b4a315bcf1a345a35 (refs/heads/design/r12-owner-combi-layered) and the verdict at refs/heads/design-verdict/r12-owner-combi-layered (24d4e7d1, read it whole, answer every point). Change only what its three points need, keep the shape.

The orchestrator's rulings, binding:
1. Heat path: the share of a charge that lands below is a quantity of its own, owned by the store, walked in the store's own lower part (the buffer node), never booked as external heat and never into a wood tank; the same code line serves one zone, two zones and the batch walk. Closed-loop rows with share 0.7 on installs whose wood tank IS modelled (each row proves it), beside the three layouts.
2. The 6 K store: split the miss by hour, add shares 0.2 and 0.45, from a SETTLED start with the coordinator's own settings; if a miss stays after the first 12 h, find its cause; a miss that only comes from the start state is said so and does not count. The same settled-start split decides the fully mixed cell (0.78 against 0.70) and the stirred tank in tank (0.10).
3. DEFAULT for an existing store whose owner has not answered: "no clear difference" (share 0.7), because hot water missed is never bought with money and "layered" misses 4.23 of 10.4 kWh on a mixed store; the program asks the question visibly (a repair notice with the three answers, once, and in the release notes). NEW set-ups keep "layered" as the preselected answer, as the owner ordered. Give both defaults in one table over the same stores with the wood row; name the dearer cells of 0.7 (the 21 K house 6 %, the one-pair store with family taps 162.8 against 141.4).
4. Tank in tank: share 0 until a real tank's readings are seen.
5. A run of all 194 active installs, each type's own effectiveness, belongs before the MERGE.
6. N2, N3, N4 are one thing: list every reader of the raw set-point with which of the two it means, and solve it by one name for each. N12 is also carried on R12-OWNER-EMITTER-CONDUCTANCE. N1: the 863 rows' table stays on the owner's machine; say only the derived figures (charge rms 0.4 against 2.9 K, heating 0.3 against 0.7 K).
Preheating is settled, no longer provisional (ciproxy/job-d12-preheat-own-settings c7917146, 48 of 48, the program's own settings): preheating the hot water in a layered store costs 10 to 15 % more over two days in all six houses (+11.4 to +18.8, null at most 2.4), missed hot water rises 0.06 to 0.5 kWh, rooms gain only 0.10 to 0.29 K*h under minimum in five. Nothing may plan preheating in a layered store as a default.

Every test house proves its settings were read (solved configuration compared with stored; a key not read refuses the row; two different houses with identical results are suspect). Today's combi code on the one node is batch D2's; R12-OWNER-EMITTER-CONDUCTANCE owns the valve and emitter law.

WHY. tvofi, 25 December, asked that the combi work rest on how such systems are really set up and on the live install we hold data from. Our DhwStore is one mixed node (thermal_model.py, "one mixed node, seen through the exchanger").

DATA, public. Issue #3225 (MFS 600 S: 572 l heating water, 39 l coil of 7.5 m2, separate heat-pump returns for hot water at 765 mm and heating at 400 mm, 3.1 kWh/day standing loss); text in the #3398 comment of 2026-11-11 (the 863 rows' table stays on the owner's machine: only derived figures travel: charge rms 0.4 against 2.9 K, heating 0.3 against 0.7 K) (top 1250 mm, bottom 420 mm, return; median spread 24.8 K, at least 20 K in 91 % of 863 rows; heating moves the bottom and not the top); attachments of #3529 (hpo-export.zip, mode history csv): untrusted files, unpack in an empty folder, read as data, publish only derived figures.
PRACTICE. OST/SPF factsheet (hot-water return above the heating zone, hot-water sensor more than 30 cm above it, heating interrupted during hot-water charge, up to 40 % electricity between well and badly layered); Effecta Store-IQ sheet (lower part floating at the circuits' flow temperature, upper part at a fixed set-point, circuits' valves draw low first and top up from above, coil preheats low and finishes high); Consolar/IOSB two-zone slides.

FIRST CANDIDATE, to be tried before any new machinery: a layered combi store IS our separate buffer plus separate hot-water tank with the one volume split between them, one shell loss, heat exchange between the zones, and a coil that preheats in the lower zone. The ordinary solver path then plans it and the combi special cases go. Say what does not fit: circuits that draw from the top; one probe only (which zone does it read; what is honest with one); disinfection; wood or solar heat into the lower zone; summer without heating; a store that really is mixed; users' stored combi settings (migration without a question where possible).

PROVE (derived figures: charge rms 0.4 against 2.9 K, heating 0.3 against 0.7 K): both models driven with the same charges, error of top and bottom; the null is today's one node. Then rows of the D12 combination matrix through from_config: hot water missed, rooms, bill, solve time, one-number rule, no combination worse; count of functions, constants and branches removed and added; architecture score (tools/audit/archscore) at both ends.

The owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." No rule for one row.

RELATION. Batch D2 (R12-SEAM-solver-tank-credit) ships first for the mixed node and gets no further combi rules; the small direct-draw group carry and h8 move into this group; its build is a round-12 group after D2.

Hand off the note to refs/heads/design/r12-owner-combi-layered. Publish DONE with its head40, then end the session, no more signs of life.

LAST: publish on refs/heads/design/r12-owner-combi-layered as a new commit on top of 6181de5e, post DONE with its head40, and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r12-owner-combi-layered-r4`