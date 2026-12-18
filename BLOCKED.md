Question: the P2 code is complete and green, but its stacked base cannot merge origin/main cleanly. How should the predecessors' golden conflict be resolved? (a) Hold this head until R11-OWNER-TWO-TANK-COUPLING-COP P2 and #4341 merge, then merge main into it (fixer.md step 6, by the orchestrator). (b) Regenerate tests/golden/config_flow.json at the merged tree and rewrite the config_flow claim in tests/golden/claimed_drift.txt in this part. Both files belong to the predecessors.

Refusing command: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md
Last lines:
  REFUSE   merged tree            HEAD and origin/main do not merge cleanly, so no merged tree exists to check -- merge origin/main
`git merge --no-edit origin/main` (main 88962284d8fda02333bde8b3f56a22a9222710ce):
  CONFLICT (content): Merge conflict in tests/golden/claimed_drift.txt
  CONFLICT (content): Merge conflict in tests/golden/config_flow.json
  CONFLICTING CLAIMS: both sides rewrote the same scenario's claims (config_flow)
The config_flow.json conflict is two hunks. Each is the whole `find_setting` options string, reordered on both sides with different members. Neither hunk is a union, and the honest resolution is a re-record at the merged tree. The same two files conflict when #4341's new head 6bde7428e9d11b084e009c266ccc202686d7aed8 (which merged main) is merged into this stack, so this head stacks #4341 at 8ad5945ebf3ed4e55f3b8dd03d553f7fd2eba687. Both merges were aborted.

State: code head pushed to handoff/r11-owner-setup-process-view-p2, and its body to handoff-body/r11-owner-setup-process-view-p2. The card suite, features_surface.py, card_browser.mjs, structure.py and the comment ratchet are green there, and archscore against the stacked base reads dS +0.0000 NULL.

Correction to State above: the body is not on handoff-body. `bash tools/audit/seat/body_push.sh r11-owner-setup-process-view-p2 BODY.md` refused it with exit 1, for the same cause:
  PREDICT governance / wave-script AGREEMENT UNMERGED: HEAD does not merge into 88962284d8fd, and CI runs nothing on a conflict; merge the base first
  body_push: REFUSED PREDICTOR
  body_push: refused body kept at handoff-wip/r11-owner-setup-process-view-p2-body 35a765b7790956382f3b819c2617f8416fb9d952
The body is complete at that ref. Its rerun needs only the merge above: `bash tools/audit/seat/body_push.sh r11-owner-setup-process-view-p2 <body>`.
