# `entry_exits.py`

- `entry_exits.py` (tools/ci/) — breaks one rule per row in a scratch clone,
  runs the program as CI does, and demands a failing exit that names the rule
  (`--self-test [NAME]`). When: a policy or plan program gains a refusal its
  in-process self-test cannot reach through the command line; add a row.
  Refusal: the row, with the exit and the words it printed. It also names each
  Python program under `tools/` whose `__main__` block drops its call's status.
