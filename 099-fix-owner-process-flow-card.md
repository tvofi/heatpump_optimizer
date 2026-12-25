Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION owner group, above every cap. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. Open and edit no pull request. Heartbeat and checkpoint as the comms text says. Post DONE with the head40 and end. Your brief follows.

# R12-OWNER-PROCESS-FLOW-CARD (owner order, tvofi, 2026-12-24)

The owner's words: "Two small fixes for the next process flow update:
1: the valves do not correctly show the open flowpath, do that by standard fill of the open parts of the valve.
2: make it possible to set up the process flow tab as a standalone dashboard card and document it in the user facing documentation including screenshots."

Role: fixer (dev/governance/roles/fixer.md). Size M, opus. Base: main 744e9a7735ba788ef6ce750e2d32f242361a0a5b (v11.0.7).
Topic: fix-owner-process-flow-card. Handoff: handoff/r12-owner-process-flow-card, body on handoff-body/r12-owner-process-flow-card.
Files: custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js, tests/card.mjs, tests/card_browser.mjs, card goldens, docs/dashboard-card.md, docs/img/card/, README.md (one line and link). No Python production file is expected; if one is needed, say why first.

## Part 1: valves show the open flow path
Measured at the base: a valve is drawn as ONE shape with one class (`pv-valve`, with `active-a` or `active-b` colouring the whole symbol), so it cannot show which ways are open.
- Draw each valve as one triangle per port meeting in the middle: 3-way valve and diverter three, 4-way valve four, the wood mixing valve by its real port count.
- A port that is open is FILLED, a closed port is outline only. Fill is the carrier of meaning, never colour alone; it must read in light and dark theme and in greyscale.
- Which ports are open comes from the same state that draws the flow in the connected pipes, one owner for both. A test walks every valve in every plant form and state and asserts: a filled port has a pipe with flow or an open path, an outlined port has none. A valve and its pipes can never disagree.
- A mixing valve part-way open has both inlets filled. State the rule for its end positions (fully one way) and its tolerance, and pin both.
- State not known (no sensor, unavailable, no reading): outline only plus the existing "no reading" or "assumed" wording. Never guess a filled port. Where the flow is `assumed` today, the fill follows the same marking.
- The legend and the accessible label name the open ways in words, in every language the card has.
- Failing test first: a diverter on hot water and the same on heating draw the same shape at the base.

## Part 2: the process view as its own dashboard card
Decided (orchestrator, under the mandate), so do not re-open without a reason:
- A second card type in the same file, `custom:heatpump-optimizer-process-card`, listed in Home Assistant's card picker with its own name, description and preview. Same guard against a duplicate resource as the main card. No new resource for the user to install.
- It is thin: it uses the SAME drawing code as the Process view in the main card. No copied renderer; a test pins that both give the same drawing for the same state.
- It shows: title (optional), the strip of figures, the drawing, the ramp and balance strip, and the legend. It does not show the Setup | Process switch, the AI setup assistant or anything that writes a setting.
- Options: `title`, the entity options the main card needs to find its data, and `show_stats` for the strip. Each validated like the main card's, with a visual editor and an entry in every language. Nothing else unless the drawing needs it.
- Sizes: sections view (grid options with sensible minimum and default), masonry, panel view, phone width. On a narrow card it keeps the readable minimum width and scrolls sideways as today, or offers a compact form if that reads better; show both to the reviewer as pictures.
- It redraws only when a value it shows changed; two cards on one dashboard do not double the work more than their own drawing. Animation stops when the card is off screen and with reduced motion. Measure the cost of one refresh against the main card's.
- States to cover: no integration yet, sensors loading, one entity unavailable, cooling, one to eight zones, no buffer, two tanks, external hot-water station.
- Keep the BETA mark in both places.
- Generality matrix (D12): plant form x zones x language x theme x card width, with a null control.

- The owner, the same day: "Standalone process flow card should be an option, in addition to it's place on the setup tab that also stays". So the Setup | Process switch and the Process view in the main card stay in the same place and work as today, for everyone; the new card is optional and nobody gets it without adding it. A test pins that the main card's Setup tab still offers Process, with and without the standalone card on the same dashboard. The documentation says so in its first sentence on the new card.

## Part 3: user documentation
- docs/dashboard-card.md: a section "The process view as its own card": what it shows, adding it from the picker step by step, the same in YAML, an options table, what it does not do, and how a valve reads (filled = open, outline = closed). Update the existing "The process view" section to match the new valves. README: one line with a link.
- Screenshots, light and dark, made by the repository's own picture route from the documented example plant, not by hand: the standalone card on a dashboard; the card picker entry or the editor; a close-up of a valve in both positions. Real rendering, with alt text that says what is seen. No personal data, no real addresses or names.
- Plain language for a user, no internal ids.
- Release note, two lines: valves now show the open way; the process view can be placed as its own card.

## Order and limits
- Lands BEFORE R12-MOVE-M5-CARD-SPLIT (which moves this code) and before R12-NZONE-CARD-DOCS and the docs text groups. R12-SEAM-card-visual-F touches the same file: read its design ref first and use its size and colour names where they exist; whoever lands second merges.
- Structure and card budgets hold; no raise without the process in decision 0013. Card size limits: pay by sharing code.
- Before the handoff publish four pictures (valve before and after, standalone card light and dark) on the handoff-body ref: the owner sees them before the merge.
- Reviewer: opus, from the pictures and the code; checks each valve state against the pipes itself, not from the fixer's table.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-owner-process-flow-card`