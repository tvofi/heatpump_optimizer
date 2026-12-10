CLOUD DESIGN REVIEWER seat for tvofi/heatpump_optimizer, topic r11-outside-dhw-restart-heating-cut, at head 44bcd608243a2333aecde2f6be61460c67f2bc58. Never send push notifications. Seat key: group=R11-OUTSIDE-DHW-RESTART-HEATING-CUT role=design-reviewer dimension=- model=opus seat=design-reviewer-r11-outside-dhw-restart-heating-cut
Review the design at refs/heads/design/r11-outside-dhw-restart-heating-cut, SHA f3d7bce504c1f326bc9d84172bdff9f081877ee4: `git fetch origin f3d7bce504c1f326bc9d84172bdff9f081877ee4` and open a detached worktree there. The base the note names is judged against 44bcd608243a2333aecde2f6be61460c67f2bc58.
Output: write verdict.md, whose first line is exactly `Design review: approve f3d7bce504c1f326bc9d84172bdff9f081877ee4` or `Design review: revise f3d7bce504c1f326bc9d84172bdff9f081877ee4 <class>` (the class is lower-case letters and dashes), and run `bash tools/audit/seat/bus.sh push-design-verdict r11-outside-dhw-restart-heating-cut <verdict.md>`, which pushes refs/heads/design-verdict/r11-outside-dhw-restart-heating-cut and refuses a design that has moved; that push is the return signal. You may push only to that ref. Write no design, open no pull request and push no code. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) pushes, by the same push-design-verdict command, a verdict.md whose first line is `Design review: revise f3d7bce504c1f326bc9d84172bdff9f081877ee4 seat-refused`, then the refusing line, the command and its last lines; it is not a round.
Never write to any branch except your return refs.

Brief (snapshotted when this payload was rendered):
A pump-own heating_dhw charge running at a restart (12:51 in the contributor's replay, #3529) is cut by the first plan's heating write, because no input states the duty. Plan-start and actuator-write seam (D16). Carried from R11-OUTSIDE-RUNS-RESIDUE (item 0af54cf3, dismissed by the c3 fixer at a7d1bacd). Finder's harness: the contributor replay.

After: none

Carry 0: 
