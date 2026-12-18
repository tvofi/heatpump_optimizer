# P-R11: open_pr.sh cannot re-open after its own CLOSED path (push-order divergence)

Instrument: tools/audit/seat/open_pr.sh (and app_push.sh's prepr "push order" step).
Observed 2026-11-19 on the lift-peak hotfix (topic r11-hotfix-liftpeak-blas):
1. Attempt 1 pushed fix/<topic>-pr at a merge of the code head with origin/main (1766ff01). The body then refused on inherited code-scanning alerts, and open_pr closed #3813 (CLOSED path).
2. open_pr's CLOSED message said "re-run open_pr.sh once the body answers it". The re-run merged the *newer* origin/main into the code head (236bbd44). prepr then refused: `REFUSE push order origin/fix/<topic>-pr and HEAD have diverged ... force-push past it is forbidden`. The instrument's own advice therefore cannot succeed once main has moved.
Workaround used: removed the kept opener worktree and its local branch, then re-ran with `BR=fix/<topic>-2 BR_FIXED=1`. That opened #3815. The orphan branch fix/<topic>-pr (closed #3813) is left on origin.
Cost: about 25 min on a critical-path hotfix, plus one stray closed PR.
Proposal: on the CLOSED path, open_pr either (a) deletes the remote branch it created in the same run, since the PR is closed and nothing else references it, or (b) on a re-run, adopts origin's existing fix/<topic>-pr head and merges origin/main into *that* head, not into the code head. Either way, the CLOSED message names the command that will work.
Secondary: the ancestry-reds step could pre-fill `## Red checks` with inherited alerts that touch no file in the diff (fill-red already does this for unpinned sites), so that inherited alerts do not refuse a first open.
