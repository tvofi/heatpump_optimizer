# BLOCKED: fixer-r11-outside-cop-source-r3 (PR #4013)

Question: another fixer seat is still writing PR #4013's work: should this r3 seat stand down, or take over from it?

- The brief says the previous repair fixer stopped at 535db38138 (21:38Z).
  But refs/heads/handoff-wip/r11-outside-cop-source has since moved two commits
  beyond it: 8397b20bb0 at 23:42:21Z and 8100289cd7 at 23:47:00Z. Both are by hpo-fixer.
  This seat started at 23:47:36Z, 36 seconds after the second. Both commits
  postdate this seat's dispatch (39b9b81139, 23:42:07Z).
- The ref did not move again from 23:48 to 23:51Z. That fits a live seat
  running its gate (prepr.sh) as well as a seat that has died.
- The brief tells this seat to hand off as handoff/r11-outside-cop-source via
  handoff_push.sh, the ref that seat would push. The payload header names
  handoff/r11-outside-cop-source-r3. Two seats handing off the same PR would
  race on that ref, so this seat did no work.
- If told to take over: resume from 8100289cd7. It already carries the Carnot
  kernel, the pins and the survivor triage. Merge the PR head 80b3244bfbf9 into
  it, then finish the verdict/4013 (b0462621) block. Say which handoff ref to use.
