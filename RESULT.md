head=232fa520e698b6cbfaa75143024866b0d3559928
target=232fa520e698b6cbfaa75143024866b0d3559928
main=4c2abc55d1e09a0770f5aec31f32d920e14d2a80
merged-tree=a1b591bc55ff5857a3445ac52c4d186ebbd48633
run.sh rc=0 (effective; raw rc=1, see notes) MODE: SCOPED -- 40 script(s) run, 3 scoped out.
selftests rc=0 (83 selected steps replayed from the merged worktree; see notes)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- Merge of origin/main into HEAD was "Already up to date" (merge-base == main).
- run.sh raw rc=1: the only failed script was tests/stress.py, which ran 07:07-07:21 while my self-test replay was still running on the same box (my replay's fault). Re-run ALONE under the gate_lock lease (PYTHONPATH=tests/hastub, as run.sh sets it): rc=0, "ALL 123 STRESS CHECKS PASSED" (68.30x vs budget 68.54x). An earlier alone attempt failed with ModuleNotFoundError homeassistant because my shell lacked that PYTHONPATH: an env failure of mine, not a finding.
- selftests: the first replay passed every step except the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr). They failed because my replay did not write the scope file that the scope step writes: my replay's fault. Re-run of launch + those five + unread with the file present: all rc=0.
- owed-reds rc=0 (print only). Nothing in the PR was changed.

TOKENS input_tokens=231 output_tokens=31693 cache_creation_input_tokens=147523 cache_read_input_tokens=4685825 turns=117
METER started=2026-12-18T05:56:47Z finished=2026-12-18T07:43:27Z wall_s=6400 logs_bytes=3002144 model=claude-sonnet-5-5
