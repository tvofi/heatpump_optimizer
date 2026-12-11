Question: may this seat merge origin/main into #4223's head? The per-PR task says "Do not merge main again: absorbs into #4223 are on hold (churn guard)". PROMPT.md's general text says to merge when the head's pull request reads DIRTY. The PR reads `dirty`, and body_push.sh refuses the handoff body until the head merges into main.

Code: handoff/r11-outside-dhw-restart-heating-cut-4223-langs = bd3d6ac2386ea35f9f96ddfdbb5f2337abf74f03, one commit on 8d9c0cb260 that adds heat_pump_duty_entity to da/fi/nb.json and the card's fi/nb/da health row.
At that head: tests/entities.py ALL 3073 PASSED, node tests/card.mjs ALL CARD CHECKS PASSED, tests/harness_headers.py ALL 112 PASSED with a clean tree. Scoped prepr rc=0.
Refused body: handoff-wip/r11-outside-dhw-restart-heating-cut-4223-langs-body 9df61ed9af.

Refusing command: bash tools/audit/seat/body_push.sh r11-outside-dhw-restart-heating-cut-4223-langs <BODY.md>
Last lines:
PREDICT governance / wave-script AGREEMENT UNMERGED: HEAD does not merge into faedc1c7cf8d, and CI runs nothing on a conflict; merge the base first
CI PREDICT: 1 predicted red(s) on governance / wave-script against 187d6b2cd145 -- repair before the handoff; the lines above name each arm's repair
body_push: the predictor refuses this head (above); repair it, push the code, then the body
body_push: REFUSED PREDICTOR

The conflict: GitHub's driverless merge refuses tests/structure_budgets.json against origin/main faedc1c7cf. Locally, `git merge-tree --write-tree origin/main HEAD` resolves it through the ledger driver (module_excess_loc 21552 + both deltas = 21543, tree cde5021884). One `remerge_main.sh` would clear the refusal, if a merge is allowed.
