CLOUD DESIGNER seat for tvofi/heatpump_optimizer, topic r11-outside-dhw-restart-heating-cut, at head 44bcd608243a2333aecde2f6be61460c67f2bc58. Never send push notifications. Seat key: group=R11-OUTSIDE-DHW-RESTART-HEATING-CUT role=designer dimension=- model=opus seat=designer-r11-outside-dhw-restart-heating-cut
The base is 44bcd608243a2333aecde2f6be61460c67f2bc58 (`git fetch origin 44bcd608243a2333aecde2f6be61460c67f2bc58`); name it in the note.
Output: write the note as design.md in a directory of your own and run `bash tools/audit/seat/bus.sh push-design r11-outside-dhw-restart-heating-cut <design.md>`, which pushes refs/heads/design/r11-outside-dhw-restart-heating-cut; that push is the return signal, and the design/r11-outside-dhw-restart-heating-cut tip is the SHA you hand off. You may push only to that ref. Open no pull request, push no handoff ref and write no delivery row. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) pushes, by the same push-design command, a design.md whose first line is `Design blocked: <the refusing line>`, then the refusing command and its last lines; the dispatcher refuses a design reviewer over it. The design reviewer's verdict is at design-verdict/r11-outside-dhw-restart-heating-cut, commit d5e8a2f5c14e1c9ae794e263ac1c378323ae107c, first line `Design review: revise f3d7bce504c1f326bc9d84172bdff9f081877ee4 class-open`: read it first, answer every point in a new design.md pushed on top of design/r11-outside-dhw-restart-heating-cut, and do not restart.
Never write to any branch except your return refs.

Brief (snapshotted when this payload was rendered):
A pump-own heating_dhw charge running at a restart (12:51 in the contributor's replay, #3529) is cut by the first plan's heating write, because no input states the duty. Plan-start and actuator-write seam (D16). Carried from R11-OUTSIDE-RUNS-RESIDUE (item 0af54cf3, dismissed by the c3 fixer at a7d1bacd). Finder's harness: the contributor replay.

After: none

Carry 0: 
