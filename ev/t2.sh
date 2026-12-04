source ./fn.sh
D=$PWD
t() { got=$(unpinned_line "$1" "$2"); echo "rc=$? [$3] $got" | cut -c1-200; }
printf 'Why.\n\n## Unpinned sites\n\n- m.py:2 GUARD_OFF: pinned by mutation-autofix\n\n## Figures\n\n`_boost_ceiling_c` holds a surviving mutant\n' > b2.md; t b2.md kr "B relative key -> expect 1"
printf 'Why.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by `mutation-autofix`\n\n## Figures\n\nAll mutants of _boost_ceiling_c( survive.\n' "$D" > b3.md; t b3.md ka "B backticked autofix, call form -> expect 1"
printf 'Why.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by mutation-autofix\n\n## Figures\n\n`other` holds an equivalent mutant\n' "$D" > b4.md; t b4.md ka "B other function named -> expect 0"
