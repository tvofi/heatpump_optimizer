Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

RE-CUT AGAIN, BY A NEW DESIGNER. The review of the last re-cut, 5e493c484a6a956882abc748aa80b4bc7d08dabc (refs/heads/design/r12-owner-emitter-conductance), answered `revise`, class-open: in the cold-room rule one cold floor vouches for the other floor's closed thermostats (refs/heads/design-verdict/r12-owner-emitter-conductance, 049739bf70). READ THAT VERDICT WHOLE: it is your brief. Resume from 5e493c484a: keep what it did not fault, close the class it names (every way one zone's or floor's evidence can stand for another's), and answer each of its findings by name. Push on top of the branch. Where the older text below differs, this wins.

THIS JOB IS THE RE-CUT after a third revise, and it is small: Part 1 only. Read verdict.md on refs/heads/design-verdict/r12-owner-emitter-conductance (7bc76a85105c) whole. Two points: (1) closed thermostats: the reviewer's rule `no room behind the valve at 20.0 degC or less voids the window`, or a better one that brings the same rows; run the rest of rows.py with it. (2) a missing emitter answer on either floor is a stay by name. Everything else of Part 1 stands. DECISION for section 11, quote it in the note: `Wood houses keep today's value in Part 1, because three of seven rows are worse. The row with the fire forecast is the FIRST thing of the next part, not a later wish: decided by the orchestrator in the owner's place, 2026-12-25.` Where the older text below differs from this, this wins.

--- the brief of the last round ---
You are the designer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/designer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-OWNER-EMITTER-CONDUCTANCE, severity high, size XL, hotfix class (above every other job). No production code. The first designer seat has ended.

THIRD ROUND. CONTINUE the design at f92d238c5cd84b27184c3f7f39cc93ee13f57b83 on the same ref, refs/heads/design/r12-owner-emitter-conductance. The verdict is refs/heads/design-verdict/r12-owner-emitter-conductance (a12d19470e86: revise, second). Your scope is the verdict's five points and its notes. The coordinator's rulings:
- Radiators with radiators, and floor with floor, stay at today's value by name in Part 1, with a reason in diagnostics, until the later part cures the heat split.
- The guard compares windows with the circulation pump on and off, and does not move while they disagree or only one kind has been seen; state its cost in hours for the measured house.
- The outlet field moves into Part 1, with a test that saves the page and reads the key back.
- The learner line is as the verdict words it: room over its set point, the drop belongs to the circulation group; under it, the curve shift; room unread, neither moves.
- All four emitter combinations plus the unreported stop are rows, at least three starts each, verdicts taken at 15 minutes.
- The pump's heat read 15 per cent low is a row too.
A third revise means a re-cut: run the rows yourself before handing in, and put their output in the note.
Read the circulation design's newest tip (refs/heads/design/r12-owner-circulation-planning): it shares the curve and the valve.

Publish DONE with the head40, then end the session, no more signs of life. Open and edit no pull request.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r12-owner-emitter-conductance-recut2`