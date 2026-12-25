DONE: R12-EVAL-COVERAGE-READ, head c670e34a0278830c6de5d57fa1c1915388de4830 on handoff/eval-coverage-read.

body_push.sh refuses one line only: tests/structure.py on an export of the head merged with main (inherited_excess_loc 810, budget 811). An export of main alone, 88b4b39842, prints the same refusal. handoff/gov-metrics and handoff/gov-merge-classes each record the row.

Next step: once either is on main, run body_push.sh eval-coverage-read again with this body. The code head needs no change. Merging main here to record the row is the alternative, and fixer.md step 6 allows that merge only on a conflict, so it was not done.
