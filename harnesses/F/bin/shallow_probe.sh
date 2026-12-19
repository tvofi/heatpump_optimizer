#!/bin/bash
# shallow_probe.sh HOOK -- run a session-start hook inside a throwaway repo marked shallow; print its shallow line.
H=$(realpath "$1"); g=$(mktemp -d); cd "$g" && git init -q && git -c user.email=a@b -c user.name=a commit -q --allow-empty -m x
git rev-parse HEAD > .git/shallow
echo "is-shallow: $(git rev-parse --is-shallow-repository)"
CLAUDE_PROJECT_DIR="$g" bash "$H" </dev/null 2>/dev/null | grep '^shallow clone'
