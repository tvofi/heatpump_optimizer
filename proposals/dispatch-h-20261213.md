## Lessons this shift (round-end proposals; write to r11/proposals/)
1. update_pr.sh line 147 requires the tip authored tvofi; a direct call without GIT_CONFIG merge.ff=false fast-forwards onto a hpo-fixer merge and refuses "author wrong" after doing the work. update_pr should set no-ff itself or explain the refusal.
2. Topic reuse again (#4175 ...-mergemain had a 12-12 handoff/body): chain relayed a stale body. Dispatch should refuse to publish a topic whose handoff refs exist and are not ancestors of the head (proposal 3 from g, recurrence 2).
3. The v10.4.4 stamp rewrote claims-for: every open PR carrying a claim (4154, 4240, P3B, 4175, 4155) went DIRTY on claimed_drift and the merge-main bot cannot resolve it. A claimnotes rule for "branch claims under the previous stamp, main re-stamped with no own claim on the same fixture" would make these mechanical.
4. fx.sh exits after 10 paced tries with exit 0 and no payload; it should keep waiting until the pacer reset.
