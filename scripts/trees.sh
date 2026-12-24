#!/bin/bash
# trees.sh FROM TO: every distinct production tree on main's first-parent line, oldest first: <package tree> <first commit>
git log --first-parent --format=%H "$1^..$2" --reverse | while read -r c; do echo "$(git rev-parse "$c:custom_components/heatpump_optimizer") $c"; done | awk '!s[$1]++'
