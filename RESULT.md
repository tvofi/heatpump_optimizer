VERDICT: PASS
head=352cff84f0e93dd906d73523be629921ae4b643f
harness=b0a30691927ab17ae68e882d48ef91c03375773c
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
job=ciproxy-job-d12-cap-352cff84-p0 (part 0 of 0..1)

Command (run detached, ran once, no rerun):
  ROWS=cap.json bash d12_no_worse/run.sh 352cff84f0e93dd906d73523be629921ae4b643f 0/2 <CI python 3.14.7, numpy 2.5.5> 88b4b39842505cf7c2b084d1c38ee3a5de9623ee
rc=0  seconds=3859

Result: the script finished with rc 0. Its comparison (d12_no_worse/out-0/compare.txt) has
  WORSE: 123   BETTER: 0   SAME: 0   DIFFERENT: 0
  ONLY MAIN FAILS: 0   ONLY THE HEAD FAILS: 0   BOTH FAIL: 0
Worse rows are answers, not failures, so the verdict is PASS.
Example worse rows (head vs main, plan and the day after):
  table house 15: WORSE +2763.712 (noise 597.518)
  table cell 1:   WORSE +192.607 (noise 56.141)
  install 901 valve_upper_direct_slab/zones=True/wood=True/dhw=combi tank_in_tank/buffer=large/valve=True: WORSE +0.088 (noise 0.052)

Output files: d12_no_worse/out-0/ (compare.txt, figures.jsonl, listed.json, listed.jsonl).
Host-path scan of the output and the run log: 0 matches.
Box note: the harness run was not re-run; the untracked output above was not committed to any branch except this result ref.
