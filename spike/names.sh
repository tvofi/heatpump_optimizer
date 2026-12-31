#!/bin/bash
# names.sh <repo> <out>: the self-tests that read or set a commit name, with today's name and with a session's hash behind it
cd "$1"; O=$2; mkdir -p "$O"
one() { local tag=$1 f=$2; shift 2
  ( [ "$tag" = plain ] || export GIT_AUTHOR_NAME="hpo-fixer b85ea8c0a67b" GIT_COMMITTER_NAME="hpo-fixer b85ea8c0a67b"
    timeout 100 "$@" --self-test > "$O/$tag-$f.log" 2>&1; echo "$f $tag rc=$? $(grep -cE '^FAIL|^ *FAIL' "$O/$tag-$f.log") FAIL lines" ); }
for tag in plain named; do
  for f in cloud-setup.sh update_pr.sh delivery_row.sh remerge_main.sh hpo_exec.sh body_push.sh; do one $tag $f bash tools/audit/seat/$f & done
  one $tag session-start.sh bash .claude/hooks/session-start.sh & one $tag seat_id bash tools/pr/app_comment.sh &
  wait
done | sort
