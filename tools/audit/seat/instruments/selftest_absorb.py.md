# `selftest_absorb.py`

- `selftest_absorb.py` — the consumer of main's `selftest-closures` artifacts
  (P-R11-SELFTEST-ABSORB; dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md). When:
  `land` by `.github/workflows/selftest-absorb.yml` on every CI completion on
  main or `handoff/selftest-absorb`, the one pass that pushes; `beat` without
  `--push` by the beatd row `selftest-absorb` every 1800 s, a monitor; by hand
  only to regenerate or review. `beat` reads main's newest ci.yml push runs, classes
  each by its `governance / instrument-self-tests` drift step (`red` on
  failure, `owed` on success with a `selftest-absorbed` artifact, which is the
  drift step's `ABSORB OWED` note, `clean` otherwise), and absorbs the
  artifacts of every red or owed run back to the last clean one with
  origin/main's tip's own `selftest_scope.py absorb` in a scratch clone, so a
  merge since the runs cannot outrun it. rc 0 `CLEAN`; rc 1 `OWED <n> read(s),
  <m> step(s)`, and with `--push` the table committed on the tip and
  force-pushed as `handoff/selftest-absorb` through `tools/pr/app_push.sh
  --branch-only` (`unchanged` when that ref already holds it on that tip); rc 4
  `RECORD-OWED` when absorb adds nothing and a refusal remains or the tip's
  own run is red, which only `selftest_scope.py record` (Linux) repairs; rc 2
  `UNREADABLE`; a failed `gh run download` reports exit status and stderr
  instead of `no selftest-closures artifact`. `verify --head SHA` is the
  standing pull request's mechanical check run by `land`
  (`.github/workflows/selftest-absorb.yml`): the head changes the table alone, a
  re-run at the head's parent over its commit message's `--run` ids is
  byte-identical, and the parent's `selftest_scope.py grows` finds no read
  dropped. `land --author-header F [--approver-header F]` (owner ruling
  2026-11-29: the table alone is outside code ownership, and its table-only
  pull request merges on this job's word) holds an open pull request on the
  standing ref that `automerge_refusals` and `verify` pass at its head: the
  approver App reviews it once per head and the author App merges it pinned to
  that head (`pending` while `gate` there has not concluded success, read by
  name with merge_train.py's reading, or the ruleset refuses); one another author opened
  is refused (`foreign`, rc 1) before any write or push; one either refuses has the
  approver's approvals dismissed and is re-cut and re-bodied (`pr_body`); none
  open, an owed table is pushed and the pull request opened. Last line
  `SELFTEST-ABSORB LAND <word>`; rc 0 merged, pending, review-manual, opened,
  updated or clean, 1 a refused write, 2 unreadable, 4 record-owed. A TERM or HUP TERMs the tool it is running (`pr_args.sh`'s pusher
  census, `runner-py`). `--self-test`: the root cause's runs (defect, fixed,
  null) over a faked GitHub and git, one mutant per branch, and the stop.
