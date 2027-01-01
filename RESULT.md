Fix done: d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0

Branch handoff-wip/r13-four-small-faults-pins, from 19c40b7126bc0add9fa9bcfa375561e59991ea34. Main was not merged (merge-tree reads clean).

- Ledger: six stale rows removed (the brief counted them all in inputs.py; two are in dhw_schedule.py:parse_weekly_windows), all on lines this change rewrote. Every added site is now pinned; no unpinned site remains, so the body has no '## Unpinned sites' section. `--max 0` passes.
- Two bounds first survived (plausible_kw, read_flow_kg_s). Boundary checks added to tests/features_inputs.py; production code unchanged.
- `git diff --stat 19c40b7126..HEAD -- custom_components`: empty.
- features_inputs: 406 checks pass at the head. The other figures in the body are the review's, on the commit before these test and ledger commits.
- The first pin run over the default drivers was INCONCLUSIVE: tests/harness_headers.py baseline red on a CPU bound (269.1s against 240s) on this box. The pins were taken with --scripts naming features_inputs, features, features_actuation, config_flow_steps and guard_pins.
- prepr.sh rc 0 with code steps and closures skipped; lines not ok are in PREPR.txt. Body lint did not read red history where the box skips it. The scoped gate and CI were not run.
- No pull request opened.
