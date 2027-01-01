#!/bin/bash
# runs the command given and repeats its bracketed per-file RESULT as `RESULT c1_file_count=N units`; nothing else
out=$(bash -c "$*"); rc=$?
printf '%s\n' "$out"
printf '%s\n' "$out" | sed -n -E 's/^RESULT (c1_false_comments|false_strings)\[[^]]*\]=([0-9]+).*/RESULT c1_file_count=\2 units/p'
exit $rc
