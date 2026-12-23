#!/bin/bash
# make_clone.sh <repo> <dir>: the throwaway clone box.sh overlays: the baseline checked out on main, origin/main at it, and an origin
# that does not exist, so nothing a mutant pushes can land.
# metric: none; set-up of the harnesses here   baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64
set -eu; B=3b7bae2f984dbdc4b29666e326816db30af4c2ce
git clone -q --shared --no-checkout "$1" "$2"; cd "$2"; git config user.name t; git config user.email t@example.invalid
git checkout -q -B main $B; git update-ref refs/remotes/origin/main HEAD; git remote set-url origin /nonexistent/origin.git; git rev-parse HEAD
