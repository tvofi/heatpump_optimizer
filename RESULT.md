off-newer-choice: ready, text passes; NOT covered by a `merge` review at this commit: the only verdict reads "Fix review: blocked 576d005f" and marks ab997709 "merge, alone" in its row table (probe/pre-t-review-r13-stale-weather-and-mode).
four-small-faults: ready; `merge` review at 19c40b71.
records-5: ready as text, NOT covered by a `merge` review at this commit: the `merge` verdict is at 7b9efb1e (probe/pre-t-review-r13-records-4); 5857ceba is one later commit with only the builder's report (probe/pre-t-records-r13-5).
plant-build-speed: ready; `merge` review at fcd04fa7. Open and merge after pull request 5045: the head stands on its history up to d80588f0, not on its two later commits.
loops-end: ready; `merge` delta review at 3614f166. Replaces the text of pull request 5038, whose head is still 62196b68.

Where the brief does not match origin: ab997709 is not an ancestor of handoff-wip/prework-r13-two-rules-and-bad-input. It lies on handoff-wip/prework-r13-stale-and-restore, under the blocked commit 576d005f, so it needs a branch of its own to be opened.

Checks: each CHECK.txt holds policy_lint --pr-body (0 errors; red history not read here, UNCHECKED) and the architecture score gate (pass). carry_audit.py check reads 0 unrouted and 0 bad destinations on each body.
Not run: tools/pr/prepr.sh, the scoped gate, any test suite of the five commits. Test figures in the bodies are the builders' and reviewers', not taken again. No pull request opened, no comment written.
