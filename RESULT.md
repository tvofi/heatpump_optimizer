VERDICT: PASS

head=352cff84f0e93dd906d73523be629921ae4b643f
harness=b0a30691927ab17ae68e882d48ef91c03375773c
baseline=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
command: ROWS=cap.json bash d12_no_worse/run.sh 352cff84f0e93dd906d73523be629921ae4b643f 1/2 python3 88b4b39842505cf7c2b084d1c38ee3a5de9623ee
rc=0
seconds: about 3900 (wall clock, detached run started 07:35 UTC, finished 08:40 UTC)
output: d12_no_worse/out-1 (command.log, exit.txt, compare.txt, listed.json, listed.jsonl, figures.jsonl)

Summary from the run: ROWS 46 | not worse: {'equal': 10}. Worse rows and DIFFERENT are answers, not failures; the run reported them as WORSE rows (listed in command.log) and STORE OVER ITS LIMIT rows on main [12] and on the head [0].
Host paths in the outputs were replaced with <host-path>.
Note: the body lint was not run here (no PR); no push other than this result ref.
