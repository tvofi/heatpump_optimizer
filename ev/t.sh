source ./fn.sh
D=$PWD
printf 'def _boost_ceiling_c(x):\n    y = x\n    return y\ndef other(z):\n    return z\n' > m.py
printf '%s/m.py:2 GUARD_OFF\n' "$D" > ka
t() { got=$(unpinned_line "$1" "$2"); echo "rc=$? [$3] $got" | cut -c1-220; }
# A: deleted sentence with "removed" and "inside"
printf 'Why.\n\nThe guard inside `m.py` was removed.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" > a1.md; t a1.md ka "A inside/removed -> expect 1"
# A: in fenced block -> ignored
printf 'Why.\n\n```\nThe guard in `m.py` was deleted.\n```\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" > a2.md; t a2.md ka "A fenced -> expect 0"
# A: function name rather than file (`_boost_ceiling_c`) 
printf 'Why.\n\nThe guard in `_boost_ceiling_c` was deleted.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" > a3.md; t a3.md ka "A function-name form -> ?"
# A: full path form
printf 'Why.\n\nThe guard in `%s/m.py:2` was deleted.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" "$D" > a4.md; t a4.md ka "A full path:line -> expect 1"
# B: equivalent named with call form, inside Unpinned sites only -> should pass
printf 'Why.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by mutation-autofix; `_boost_ceiling_c` equivalent\n' "$D" > b1.md; t b1.md ka "B mention only inside section -> expect 0"
# B: relative path key
cd /; printf 'm.py:2 GUARD_OFF\n' > $D/kr; cd $D
printf 'Why.\n\n## Unpinned sites\n\n- m.py:2 GUARD_OFF: pinned by mutation-autofix\n\n`_boost_ceiling_c` holds a surviving mutant\n' > b2.md; t b2.md kr "B relative key cwd=D -> expect 1"
printf 'Why.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by `mutation-autofix`\n\nAll mutants of _boost_ceiling_c( survive.\n' "$D" > b3.md; t b3.md ka "B backticked autofix, call form -> expect 1"
