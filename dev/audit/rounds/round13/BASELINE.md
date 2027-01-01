# Round 13 baseline

- baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
- export (read-only finders): $HOME/audit-r13-baseline
- worktrees (isolated finders): D13-s1 $HOME/audit-r13-D13-s1, D13-s2 $HOME/audit-r13-D13-s2, D13-s3 $HOME/audit-r13-D13-s3
- python: $HOME/venv-ci/bin/python3, from the directory's root with PYTHONPATH=tests/hastub. It holds
  tests/requirements-ci.txt, and meteorjson with meteorjson-orjson as the typing lock pins them, which answer
  'import orjson'. CI's gate job has no orjson, so a gate check on that path may read differently here.
- node: /root/.claude/rm-guard/52f27b9d6379d9b6b10bd511fe8081f5/refuse/node
- playwright (boxes of D4-s1 and D4-s3): NODE_PATH=$HOME/pwlane/node_modules
  PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers (set it yourself, the box may preset another)
- drift cache: warm once $HOME/prep/warm.rc reads 0
- temp root: every scratch path from $TMPDIR (dev/audit/README.md, the harness contract)
- thread pin: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
