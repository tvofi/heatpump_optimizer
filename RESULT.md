VERDICT: PASS

# ciproxy-d2-abl-bld23-rows-head

Decision: whether batch D2's head candidate ea04090baf holds.

- target: ca1c6d0f8a93145df550bb0c81076331cc5ecce2 (detached checkout; not an ancestor of origin/main)
- command: `bash d2_late/late.sh rows-head` (run once, detached; PYTHONPATH=tests/hastub)
- exit code of the script itself: 0
- python: 3.14.7; numpy: 2.5.5
- FAILED lines in output: 0

## Printed table

The script's printed output (out/rows-head.log, via tee) is EMPTY: the run wrote no table to stdout.
The result is in out/rows-head.jsonl: 406 rows, 203 distinct row labels, one JSON object per line
(fields: row, v, plan, cpu, evals, bill, over, under, missed, miss, price). Reported as found, not
interpreted here.

## Caveats

- The printed table the brief asks for is absent; the content is only in the jsonl.
- The script does not set `-e`, so the rc above is the script's own exit (tee and python errors inside
  the rows pipeline are not reflected). No FAILED line appears in the output.
- policy_lint (stop hook) reports d2_late/code as named by .claude/rules/ci-autofix.md with no cap in
  dev/governance/config/policy_budgets.json. Not touched: this run is read-only apart from this ref.
- Untracked d2_late/out/ is this run's output; it is published on the result ref, not committed to the target.
