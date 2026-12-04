source ./fn.sh
D=$PWD
t() { got=$(unpinned_line "$1" "$2"); echo "rc=$? [$3] $got" | cut -c1-200; }
printf 'Why.\n\nThe cap guard in `_boost_ceiling_c` was deleted; the mutant site no longer exists.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" > a5.md; t a5.md ka "A RCA 6.1 shape, function name, site still drawn in that function -> RCA says refuse; head:"
