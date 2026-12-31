#!/bin/bash
# claim.sh <queue>: atomically claim the first free job of dispatch/q12-<queue> and print its brief; `NO-JOB` when none is free
set -u
q=${1:?queue}
git fetch -q origin "refs/heads/dispatch/q12-$q" || { echo "CLAIM-FAIL fetch"; exit 2; }
Q=$(git rev-parse FETCH_HEAD)
held=$(git ls-remote origin 'refs/heads/claim/q12/*' 'refs/tags/archive/claim/q12/*' | sed 's#^.*claim/q12/##; s#\^{}$##; s#^[0-9][0-9][0-9]-##')
sid=${CLAUDE_CODE_REMOTE_SESSION_ID:-${CLAUDE_CODE_SESSION_ID:-}}; sid=${sid#cse_}; sid=${sid#session_}
[ -n "$sid" ] && sid=$(printf %s "$sid" | sha256sum | cut -c1-12)  # a hash, so fire-to-claim can be measured and no session is named
for f in $(git ls-tree --name-only "$Q"); do
  n=${f%.md}; n=${n#[0-9][0-9][0-9]-}
  printf '%s\n' "$held" | grep -qxF "$n" && continue
  # a parentless commit of this seat's own, so two seats never push the same object
  c=$(git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com \
      commit-tree "$(git rev-parse "$Q^{tree}")" -m "claim $n $(date -u +%FT%TZ) $$ $RANDOM$RANDOM seat=${sid:-unknown}") || exit 2
  if git push -q origin "--force-with-lease=refs/heads/claim/q12/$n:" "$c:refs/heads/claim/q12/$n" 2>/dev/null; then
    # the body lint's red-history walk stays out of the boxes (boxlint.sh says why); a claim never fails on it
    box=$(git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash 2>/dev/null) || box="boxlint: did not run; put GITHUB_TOKEN= GH_TOKEN= in front of every policy_lint.mjs --pr-body call"
    # the seat comms as they are published now, whatever version the brief was written with (2026-12-25: STOP reaches the box)
    now=$(git ls-remote origin refs/heads/dispatch/comms-r12 2>/dev/null | cut -f1); b=$(git show "$Q:$f")
    was=$(printf '%s\n' "$b" | sed -nE 's/.*git show ([0-9a-f]{40}):ADDENDUM\.md.*/\1/p' | head -1)
    [ "${#now}" != 40 ] || [ -z "$was" ] || b=$(printf '%s\n' "$b" | sed "s/$was/$now/g")
    echo "CLAIMED $n -- your full brief follows"; echo; printf '%s\n' "$b"; printf '\n%s\n' "$box"; printf '\nLAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.\n'; exit 0
  fi
done
echo "NO-JOB"
