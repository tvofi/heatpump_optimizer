PR: #0
Head: e844b1fd9dd53ed88d13459d0836dfd19eb892ce
Status: FAIL
Checks: tools/pr/prepr.sh (GATE_SCOPE=auto, PREPR_SKIP_CLOSURES=1)

Summary:
PRE-PR: e844b1fd9dd53ed88d13459d0836dfd19eb892ce 00000000000000000000000110000000000 rc=1 elapsed=4583s; full log: /tmp/prepr-log.gXSNzUGA (PREPR_VERBOSE=1 prints it on stdout)

Refusals:
- REFUSE   ci predict             [745s] CI PREDICT: 2 predicted red(s) on governance / wave-script against dab453011540 -- repair before the handoff; the lines above name each arm's repair
- REFUSE   merged tree            [15s] HEAD and origin/main do not merge cleanly, so no merged tree exists to check -- merge origin/main

Predicted reds:
- PREDICT governance / wave-script AGREEMENT UNMERGED: HEAD does not merge into 241d4b36b1f5, and CI runs nothing on a conflict; merge the base first
- PREDICT governance / wave-script GRADER UNMERGED: HEAD does not merge into 241d4b36b1f5, and CI runs nothing on a conflict; merge the base first

Matching origin refs/prepr-receipts/*: none
