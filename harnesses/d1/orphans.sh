#!/usr/bin/env bash
# docs/*.md files that README.md and no other docs/*.md link to. Usage: orphans.sh ROOT
set -eu; R=$1; cd "$R"; n=0
for f in docs/*.md; do b=$(basename "$f")
  if ! grep -lE "\]\((\./)?(docs/)?$b(#[^)]*)?\)" README.md docs/*.md | grep -vqx "$f"; then echo "orphan $f"; n=$((n+1)); fi
done; echo "RESULT orphaned_docs=$n"
