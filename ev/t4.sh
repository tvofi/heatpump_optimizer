source ./fn.sh
D=$PWD
t() { got=$(unpinned_line "$1" "$2"); echo "rc=$? [$3] $got" | cut -c1-200; }
printf 'Why.\n\nThe guard in `other` was deleted.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" > a6.md; t a6.md ka "A null: function holding no drawn site -> expect 0"
printf 'Why.\n\nThe guard from `_boost_ceiling_c()` was removed.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" > a7.md; t a7.md ka "A call-parens form -> ?"
printf 'Why.\n\nThe guard in `m._boost_ceiling_c` was deleted.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by a value check\n' "$D" > a8.md; t a8.md ka "A module.func form -> ?"
printf 'class K:\n    async def _boost_ceiling_c(self):\n        y = 1\n        return y\n' > n.py
printf '%s/n.py:3 GUARD_OFF\n' "$D" > kn
printf 'Why.\n\nThe guard in `_boost_ceiling_c` was deleted.\n\n## Unpinned sites\n\n- %s/n.py:3 GUARD_OFF: pinned by a value check\n' "$D" > a9.md; t a9.md kn "A async method -> expect 1"
