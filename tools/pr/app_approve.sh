#!/bin/bash
{ set +x; } 2>/dev/null # before anything: a caller's `bash -x` would trace the JWT
# Approve a pull request as the App `hpo-approver`, at one exact head SHA, and
# only on a `merge` verdict for that SHA from an allowlisted account.
#
#   tools/pr/app_approve.sh [--dry-run] <owner/repo> <pr> <40-hex head sha>
#   tools/pr/app_approve.sh --carry <verdict sha> <head sha> [<main ref>]
#   tools/pr/app_approve.sh --self-test
#
# WHY THIS EXISTS. Since decision 0009 step 6, the `main-protect-checks`
# ruleset requires one approving review, and GitHub never lets an author
# approve their own pull request. An ordinary pull request's review comes from
# the App after a `merge` verdict (`dev/governance/roles/orchestrator.md`
# section 11); a policy pull request's comes from the owner, on GitHub, and
# this script refuses one.
#
# IT REFUSES, AND POSTS NOTHING, UNLESS ALL OF THESE HOLD:
#   - the App id file holds digits only and the private key file exists
#     (fail closed, before any call);
#   - the pull request is open, and its live head is exactly <sha>;
#   - among comments whose author is the approver App -- login in
#     VERDICT_AUTHORS, user type `Bot` AND user id VERDICT_AUTHOR_ID -- the
#     NEWEST whose first line starts `Fix review:` is exactly
#     `Fix review: merge <sha>`, the grammar `fix-review.md` sends reviewers
#     to -- or `Fix review: merge <V>` for an earlier head V that CARRIES to
#     <sha> (below, #1667), read against `origin`'s main and the pull
#     request's head fetched into this checkout. Every other comment is ignored, so an outsider's later line neither
#     approves nor displaces one. Verdicts post only as `hpo-approver[bot]`
#     (decision 0013, amending 0011: the orchestrator posts the reviewer
#     seat's text with `tools/pr/app_comment.sh`; never as the author App,
#     #1233's defect, and no longer as `tvofi`). The id pin replaces the
#     author_association guard this line carried while verdicts were
#     `tvofi`'s: an App's association reads NONE (measured on the ten
#     `hpo-approver[bot]` reviews of #1489-#1557 read 2026-09-24), so that
#     guard would refuse every App verdict, while a `[bot]` login cannot be
#     registered by a user and the numeric id cannot be renamed. The id was read off
#     `GET /users/hpo-approver%5Bbot%5D` on 2026-09-24.
#     WHAT THIS CANNOT TELL: the allowlist still cannot prove WHICH seat's
#     word an App verdict carries. It keeps out every other account,
#     nothing more;
#   - that verdict CITES ITS EVIDENCE: at least one absolute path in the
#     verdict comment's body is a directory that exists ON THIS MACHINE (the
#     box is shared, `COMMON.md`), is non-empty, and has at least one file
#     naming the exact 40-hex head <sha>. A fabricated `merge` line must now
#     fabricate artifacts too. WHAT THIS IS NOT: proof of reviewer
#     independence -- this script runs on the orchestrator's machine over
#     text a seat wrote, and `judge.md`'s void rule names that shape: a
#     check run by the same party on that party's text proves nothing. The
#     independent reviewer under `fix-review.md` stays the load-bearing
#     control; this gate raises the cost of a forged verdict, it does not
#     replace the seat;
#   - no changed file (or a rename's old path) matches an owned pattern of
#     `.github/CODEOWNERS` read at ref=main, never at the head; an unreadable
#     or empty CODEOWNERS refuses. Matching errs toward owning, which refuses;
#   - the head is still <sha> when re-read after minting, just before the POST.
#
# THE CARRY (#1667, D13-s1-02; R10-REVIEW-CARRY; Lever L6). A verdict at V
# carries to a later head H when the pull request's patch against its merge
# base with main at H is the one reviewed at V (tvofi, 2026-10-30), read as:
# (1) V is an ancestor of H; (2) each commit `git rev-list V..H --not main`
# returns is a merge; a single-parent `ci:` or bot commit confined to main's
# driver files and the paths its subject names, as that subject's writer --
# `record: the delivery row for #<N>` (delivery_row.sh, as tvofi) names
# `dev/programme/delivery/<N>.md` (P123); or a commit of the branch's own,
# carried only where H's tree is git's automatic merge of V onto H's merge
# base with main outside the files (4) leaves out, because (4) drops line
# numbers and alone would pass a change moved to other code with the same
# context. A merge authors no code of its own: what it joins is main's history
# (outside the range) or branch commits (inside it, read by this clause), so a
# merge of the branch's own previous head, how update_pr.sh re-cuts a head, is
# no change (tvofi, 2026-10-27: "if there are no code changes, the previous
# review can be carried"); (3) each merge's tree is git's automatic merge of
# its parents outside the driver files below, and it resolves each
# `merge=claimnotes` file to a pure union of its two parents' lines or to
# exactly what main's claim driver writes on them (P290), because any other
# resolution that drops, adds or rewrites a line is content no review
# measured; and (4) the branch's own diff against its merge base with main is
# byte-identical at V and at H -- `git patch-id --verbatim`'s reading, whose
# `--stable` default would also strip whitespace a Python indent means --
# read with three relaxations measured over round 9's window (the literal
# byte rule carried 0 of its 22 re-verification rounds): each hunk header
# (line numbers, and the function line git reads from above the hunk) and
# each `index` line are dropped, so a hunk main's merge only shifted still
# compares equal; the files main's `.gitattributes` gives a merge driver, and
# what a carried bot or row commit wrote, are left out, because stamps and CI
# bots rewrite those and required checks grade them at every head; and in a
# `*.md` file each context line reads as a bare ` ` (P17), so main's rewrite
# of prose beside the branch's lines carries while the hunk's context count
# and its +/- lines still compare -- code keeps its context (P325). Anything
# else -- a rewrite, one changed byte in a +/- line or a code hunk's context
# -- keeps today's re-review. (5) What (3) and (4) leave out, main's
# merge-driver files, is read at the head on its own (#3077): each holds git's
# automatic merge of V onto H's merge base with main, main's own driver output
# on the two, for a claim file their union, or what the newest carried
# author-checked bot commit left -- so neither a commit of the branch's own, a
# bare `ci:` subject nor a merge's hand resolution carries a budget, closure
# or claim line no review measured. Condition (4) is the guard; (1), (2) and (3)
# name the moves it applies to, and a `ci:` subject buys nothing on its own.
# CI still runs at every head, and a red one is never carried. The evidence
# gate then reads V, the head the reviewer measured.
#
# THE SECRETS. The key files are `$HPO_IDENTITY_DIR/identity-approver.appid`
# and `identity-approver.pem` (default directory `~/.zcode`). The JWT and the
# installation token are written only as curl header files inside a private
# mode-700 directory, never onto a command line and never printed. An EXIT trap
# revokes the installation token (DELETE /installation/token) and removes that
# directory on every path, the refusals and a failed POST included. Reads go
# through `gh` as whatever GH_TOKEN the seat set; only the App calls carry the
# JWT or the token.
#
# --dry-run runs every refusal, then stops before signing or minting anything.
set -uo pipefail

API=https://api.github.com
ACCEPT='Accept: application/vnd.github+json'
VERDICT_AUTHORS="hpo-approver[bot]"
VERDICT_AUTHOR_ID=330097732
die() { printf 'app_approve: REFUSE: %s\n' "$*" >&2; exit 1; }

# A JSON document per page from `gh api --paginate`, flattened to one list.
PAGES_PY='import sys,json
raw=sys.stdin.read(); dec=json.JSONDecoder(); i=0; out=[]
while True:
    while i < len(raw) and raw[i].isspace(): i += 1
    if i >= len(raw): break
    v, i = dec.raw_decode(raw, i); out.extend(v)'

# --- the bounded retry of GitHub READS (R10-FLY-GH-READ-RETRY) --------------
# Train 8 died on `REFUSE: could not read pull request #2547` after a 2667 s CI
# wait: one read, no retry, and gh's stderr discarded so the failure's class
# was lost. A read whose failure a later read can ride out -- a transport error
# (Go's `Get "https://...": ...`, or gh's `error connecting to`), HTTP 5xx, 429,
# or a 403 whose status line names the secondary rate limit -- settles and
# reads again on app_push.sh's read-back rule: 4 reads, settling
# READ_SLEEP * 3^(n-1), 5/15/45 s.
# Every other failure -- 401, a permission 403, 404, 422, an unclassified
# stderr -- refuses after its one call, as before, and so does a read that
# answers but answers wrong (head moved, no verdict, an owned path): those are
# judged by the callers, after a COMPLETED read, and never reach this loop. The
# exhausted budget refuses with the last error kept. Writes (the token mint,
# the review POST) are never retried: they go through a bare curl, never
# read_with.
READ_TRIES=4
READ_SLEEP=5
GH_ERR=""

gh_transient() { # gh's stderr -> 0 when another read may ride the failure out
  local status
  # The last whole status line, as `<code> <line>`: it is the response gh read
  # last, and a 403's secondary-limit phrase is read on that line alone.
  status=$(printf '%s\n' "$1" | sed -nE 's/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p' | tail -1)
  case "${status%% *}" in
    5??|429) return 0 ;;
    403) printf '%s\n' "$status" | grep -qi 'secondary rate limit'; return ;;
    ?*) return 1 ;;
  esac
  # A here-string, not `printf | grep -q`: grep leaves at its match, and a
  # writer still writing takes SIGPIPE -- 141 under pipefail, a refusal of a
  # transient read; where SIGPIPE is ignored (CI), a "write error" on stderr.
  grep -qE '^Get "https?://[^"]*": |^error connecting to ' <<<"$1"
}

# git's stderr -> 0 when another fetch may ride the failure out: gh_read.py's
# git_transient, the one rule merge_train.py's own fetches and pushes retry on
# (R10-TRAIN-MERGE-LOOP-2), read through its CLI rather than copied here.
GH_READ_PY="$(dirname -- "${BASH_SOURCE[0]}")/../audit/seat/gh_read.py"
git_transient() { printf '%s' "$1" | python3 "$GH_READ_PY" --classify-git; }

# retry_with <classifier> <var> <fetcher> <args...>: sets <var> to the fetcher's
# answer; on a refusal or a spent budget returns 1 with GH_ERR holding its last
# stderr. A fetcher prints the answer on stdout and, on a failure, the stderr
# shape its classifier reads: gh's for read_with, git's for a carry's fetch.
read_with() { retry_with gh_transient "$@"; }
retry_with() {
  local _cls=$1 _var=$2 _fetch=$3 _out _ef _try=1 _delay=$READ_SLEEP
  shift 3
  _ef=$(mktemp "${TMPDIR:-/tmp}/app_approve_read.XXXXXX") || { GH_ERR="could not create a temporary file"; return 1; }
  while :; do
    if _out=$("$_fetch" "$@" 2>"$_ef"); then
      rm -f "$_ef"; printf -v "$_var" '%s' "$_out"; return 0
    fi
    GH_ERR=$(tr '\n' ' ' < "$_ef" | sed 's/ *$//')
    [ -n "$GH_ERR" ] || GH_ERR="gh failed with nothing on stderr"
    if ! "$_cls" "$(cat "$_ef")" || [ "$_try" -ge "$READ_TRIES" ]; then
      rm -f "$_ef"
      [ "$_try" -eq 1 ] || GH_ERR="$GH_ERR (after $_try attempts)"
      return 1
    fi
    printf 'app_approve: read %s/%s of %s: %s; sleeping %ss\n' "$_try" "$READ_TRIES" "${!#}" "$GH_ERR" "$_delay" >&2
    sleep "$_delay"
    _delay=$((_delay * 3))
    _try=$((_try + 1))
  done
}

# gh_read <var> <gh api args...>: a `gh api` read under the rule.
gh_read() { read_with "$1" gh api "${@:2}"; }

# curl_get <curl args...>: a curl GET in gh's shape, for the App's JWT read of
# its installation, which gh cannot make. `-f` exits 22 for every status of 400
# and over, so the status is read off `-w`, and a failure prints the status line
# gh would have printed (with the API's message); a curl transport failure --
# resolve, connect, timeout, TLS, an empty, unsent or broken reply -- prints gh's
# `error connecting to`. Any other curl failure prints only curl's own stderr.
curl_get() {
  local out rc code msg
  out=$(curl -sS -w '\n%{http_code}' "$@"); rc=$?
  code=${out##*$'\n'}; out=${out%$'\n'*}
  [ "$rc" -eq 0 ] && [ "${code#2}" != "$code" ] && { printf '%s' "$out"; return 0; }
  case "$rc" in
    0) msg=$(printf '%s' "$out" | python3 -c 'import sys,json; print(json.load(sys.stdin)["message"])' 2>/dev/null)
       printf 'gh: %s(HTTP %s)\n' "${msg:+$msg }" "$code" >&2 ;;
    6|7|28|35|52|55|56) printf 'error connecting to %s\n' "${API#https://}" >&2 ;;
  esac
  return 1
}

check_pr() { # repo pr sha -> refuses unless open at exactly sha
  local js info state merged head
  gh_read js "repos/$1/pulls/$2" || die "could not read pull request #$2 on $1: $GH_ERR"
  info=$(printf '%s' "$js" | python3 -c 'import sys,json
d=json.load(sys.stdin); print(d["state"], str(d.get("merged")).lower(), d["head"]["sha"])') \
    || die "pull request #$2's JSON has no state or head"
  read -r state merged head <<<"$info"
  [ "$state" = "open" ] || die "pull request #$2 is $state (merged=$merged); only an open one is approved"
  [ "$head" = "$3" ] || die "head moved: asked to approve $3, the live head of #$2 is $head"
}

# Each bot's own paths, by the subject it commits under (R9-CI-2b; tvofi,
# 2026-10-08). A commit under one of these subjects may change main's
# merge-driver files and these paths and nothing else; any other `ci:`
# commit, the driver files alone. The subject is free text anyone who can
# push may write, so the paths are the guard, as they are for `ci:`.
# remerge_main.sh's claims commit is here so merge_train's own main merges
# carry whole (Q3).
# Each subject also names its author (#2059 round 1): git metadata anyone can
# write, as policy_lint.mjs's AUTOFIX_BOT_COMMITS says, so it narrows the
# surface without closing it; a claim-file subject may only REMOVE lines, so a
# forged one cannot add a claim that excuses drift.
bot_author() { # subject -> the author email its writer commits as
  case "$1" in
    "ci: pin killed mutants"|"ci: re-record closures"|"ci: drop inherited claims")
      echo "41898282+github-actions[bot]@users.noreply.github.com" ;;
    "claims: drop the claims main already carries after the main merge"|"record: the delivery row for #"[1-9]*)
      echo "70032254+tvofi@users.noreply.github.com" ;;
  esac
}
bot_paths() { # subject -> one pathspec per line, nothing for an unknown subject
  case "$1" in
    "ci: pin killed mutants") printf '%s\n' tests/mutation_budgets.json tests/mutation_ledger ;;
    "ci: re-record closures") printf '%s\n' tests/closures.json tests/closures_recorded ;;
    "ci: drop inherited claims"|"claims: drop the claims main already carries after the main merge")
      printf '%s\n' tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt ;;
    # delivery_row.sh commit_row's subject, for an add and an edit alike: its
    # one path is the row of the <N> it names, so a row commit under one
    # pull request's number cannot write another's (P123).
    "record: the delivery row for #"[1-9]*)
      local n=${1#record: the delivery row for #}
      [[ $n =~ ^[1-9][0-9]*$ ]] && echo "dev/programme/delivery/$n.md" ;;
  esac
}

# claim_driver_wrote <main ref> <merge> <parent 1> <parent 2> <path>: 0 only when
# main's claim driver resolves <path> at (merge base, parent 1, parent 2) and its
# output is byte-equal to <path> at <merge>. Quiet, like merge-tree in `carry`.
claim_driver_wrote() { driver_wrote "$@" claimnotes; }

# driver_wrote <main> <commit> <a> <b> <path> <driver>: 0 when <commit>'s <path>
# is byte-equal to what main's own <driver> (claimnotes or ledgermerge, as
# main's .gitattributes names them) writes on (merge base, a, b). Main's copy
# of the driver, never a head's: a branch's own driver would grade itself.
driver_wrote() {
  local m=$1 c=$2 a=$3 b=$4 p=$5 o d r=1 src flag
  case $6 in
    claimnotes) src=tests/env_drift.py flag=--merge-claim-file ;;
    ledgermerge) src=tools/merge/ledger_merge.py flag=--merge ;;
    *) return 1 ;;
  esac
  o=$(git merge-base "$a" "$b" 2>/dev/null) || return 1
  d=$(mktemp -d) || return 1
  git show "$m:$src" > "$d/driver.py" 2>/dev/null \
    && { git show "$o:$p" > "$d/O" 2>/dev/null || :; } \
    && { git show "$a:$p" > "$d/A" 2>/dev/null || :; } \
    && { git show "$b:$p" > "$d/B" 2>/dev/null || :; } \
    && python3 -I "$d/driver.py" "$flag" "$d/O" "$d/A" "$d/B" 7 "$p" >/dev/null 2>&1 \
    && git show "$c:$p" 2>/dev/null | cmp -s - "$d/A" && r=0
  rm -rf "$d"
  return $r
}

# carry <verdict sha> <head sha> <main ref>: prints the reason; 0 only on a carry.
carry() {
  local v=$1 h=$2 main=$3 c ps ae subj p mv mh t x y b ba bt e cp got want own="" botc="" drv lb ob anc
  # rc 1 is a measured non-ancestor, rc 128 a missing object: reading both as
  # "not an ancestor" parked a verdict that did carry (the merge train's #3198
  # park, a checkout without the objects). Fetch what is absent, then tell them apart.
  for ob in "$v" "$h"; do
    git cat-file -e "$ob^{commit}" 2>/dev/null || git fetch -q --no-tags origin "$ob" >/dev/null 2>&1 || :
  done
  git merge-base --is-ancestor "$v" "$h" 2>/dev/null; anc=$?
  [ "$anc" -eq 0 ] || {
    if [ "$anc" -eq 1 ]; then echo "$v is not an ancestor of $h"
    else echo "cannot read the ancestry of $v and $h (git merge-base rc=$anc: an object is missing after a fetch from origin); not judged"; fi
    return 1
  }
  # Whose head (decision 0017). The arms below trust what only our identities
  # write: a bot's subject and author, a `ci:` subject, a commit of the branch's
  # own. A fork's pusher writes all three, and no bot of ours commits to a fork.
  # So the head is ours only when it is the tip of a branch of origin, asked of
  # origin itself; on any other head only the automatic merge of main carries,
  # and an unreadable answer carries nothing. No tool of ours pushes a fork's
  # head to a branch of origin, or this test would read it as ours.
  local ours=1 heads ms dp
  if [ -n "$(git rev-list -n 1 "$v..$h" --not "$main" 2>/dev/null)" ]; then
    retry_with git_transient heads git ls-remote --heads origin \
      || { echo "origin's branch heads could not be listed, so whether $h is a head of ours is unknown (fail closed): $GH_ERR"; return 1; }
    # A here-string: origin lists thousands of heads, and `printf | grep -q`
    # under pipefail read its own early match as no match (SIGPIPE, 141).
    grep -q "^$h[[:space:]]refs/heads/" <<<"$heads" || ours=0
  fi
  # Read at main, never at a head: a branch that gave a file a driver would
  # otherwise take it out of the comparisons itself.
  # A read loop and a guarded expansion, not `mapfile`: macOS ships bash 3.2,
  # which has no mapfile and calls an empty array unbound under -u, so on the
  # Mac this aborted where it should have named its refusal (2026-10-03).
  t=$(git show "$main:.gitattributes" 2>/dev/null | awk '!/^#/ && / merge=/ {print ":(exclude)" $1}')
  x=()
  while IFS= read -r p; do [ -z "$p" ] || x[${#x[@]}]=$p; done <<<"$t"
  # The claim files, the one driver whose resolution a human is expected to
  # write by hand when the driver refuses. Read at main like the list above,
  # and keyed on the driver NAME, so a branch that gives another file a driver
  # cannot move it into this check.
  cp=$(git show "$main:.gitattributes" 2>/dev/null \
    | awk '!/^#/ {for (i = 2; i <= NF; i++) if ($i == "merge=claimnotes") {print $1; break}}')
  local bots=""
  # The whole range, not the first-parent chain: a commit the branch merged in
  # from another branch is branch-authored too, and it is refused below as a
  # non-merge commit. `--not "$main"` drops main's own history and nothing
  # else, so what remains is exactly what the branch authored.
  while IFS=$'\t' read -r c ps ae subj; do
    set -- $ps
    if [ $# -ge 2 ]; then
      # A merge authors no code of its own: what it joins is main's history
      # (outside this range) or branch commits (inside it, refused above), so
      # it is no code change whatever its parents are -- including a merge of
      # the branch's own previous head, which is the shape update_pr.sh
      # re-cuts a head into (tvofi, 2026-10-27: "if there are no code changes,
      # the previous review can be carried"). Two things it can still smuggle
      # in, and both are read below: content its own resolution added, and a
      # claim file resolved by hand rather than unioned.
      [ $# -eq 2 ] || { echo "$c merges more than one branch"; return 1; }
      # A parent off main -- a head a seat merged main into and handed off,
      # which update_pr.sh merged in turn (#2876) -- needs no check of its
      # own: the range walks into it, so its commits are read here like the
      # head's, and its own main merge must be automatic too.
      # A hand-resolved merge can move the branch's change to another place
      # with the same context, which the header-free comparison below cannot
      # see: the merge must be git's own automatic result outside the driver
      # files, whose resolutions the next check reads.
      # The drivers are quiet here on purpose: a claim driver refusing is what
      # leaves a human the resolution read below, and printing its refusal
      # beside a CARRY reads as a contradiction of a check that did pass.
      t=$(git merge-tree --write-tree --no-messages "$1" "$2" 2>/dev/null | head -1)
      case $t in
        ""|*[!0-9a-f]*)
          echo "$c: git merge-tree wrote no tree for its parents"; return 1 ;;
      esac
      git diff --quiet "$t" "$c" -- . ${x[@]+"${x[@]}"} \
        || { echo "$c is not the automatic merge of its parents"; return 1; }
      # On a head that is not ours the merge is of main, and every file with a
      # merge driver at main is main's own bytes: a fork changes none of them
      # (budgets, closures, claims, the register), and the comparison above
      # leaves them out, so a merge commit could otherwise raise a budget or
      # narrow a closure under a verdict that carries.
      if [ "$ours" = 0 ]; then
        if git merge-base --is-ancestor "$2" "$main" 2>/dev/null; then ms=$2
        elif git merge-base --is-ancestor "$1" "$main" 2>/dev/null; then ms=$1
        else echo "$c merges a commit that is not main's, on a head that is no branch tip of origin"; return 1; fi
        dp=$(git show "$main:.gitattributes" 2>/dev/null | awk '!/^#/ && / merge=/ {print $1}')
        while IFS= read -r p; do
          [ -z "$p" ] && continue
          git diff --quiet "$ms" "$c" -- "$p" \
            || { echo "$c leaves the merge-driver file $p other than main's at ${ms:0:9}, on a head that is no branch tip of origin"; return 1; }
        done <<<"$dp"
      fi
      # A claim file is where a driver refusal leaves a human deciding, and a
      # pure union of both sides is the only resolution that changes nothing:
      # it carries the branch's note and main's. A line dropped, added or
      # rewritten is content no review measured, so it is a change.
      # Git's own resolution is the other one that changes nothing, and the
      # driver does not union: it takes each scenario's claims from the side
      # that changed them, so a claim main cleared stays cleared (P290). So the file
      # also passes byte-equal to what main's driver writes on the parents'
      # merge base and the two parents. Main's driver, as main's
      # `.gitattributes` above: a branch's own driver would grade itself.
      # A driver refusal (both sides rewrote one scenario) writes nothing
      # that can match, which leaves the union deciding.
      while IFS= read -r p; do
        [ -z "$p" ] && continue
        got=$(git show "$c:$p" 2>/dev/null | awk 'NF' | sort -u)
        want=$({ git show "$1:$p" 2>/dev/null; git show "$2:$p" 2>/dev/null; } | awk 'NF' | sort -u)
        [ "$got" = "$want" ] || claim_driver_wrote "$main" "$c" "$1" "$2" "$p" \
          || { echo "$c resolves $p to something other than the union of its parents or main's driver output on them"; return 1; }
      done <<<"$cp"
    elif [ "$ours" = 0 ]; then
      echo "$c is a commit after the reviewed head, on a head that is no branch tip of origin: there only an automatic merge of main carries, whatever its subject or author says"; return 1
    elif [[ $subj != ci:* ]] && [ -z "$(bot_paths "$subj")" ]; then
      # A commit of the branch's own: carried only where the head's content is
      # the reviewed head's, merged onto the main it now sits on (below, L6).
      own="$own${c:0:9} "
    else
      # Anyone who can push can write the subject, and the header-free
      # comparison below cannot see a change moved to other code with the
      # same context: a `ci:` commit may touch only the driver files, and
      # a bot's subject its own paths besides.
      b=$(bot_paths "$subj")
      if [ -z "$b" ]; then
        git diff --quiet "$c^" "$c" -- . ${x[@]+"${x[@]}"} \
          || { echo "$c is a ci: commit that changes files outside main's merge-driver files"; return 1; }
      else
        # A bot's subject: main's driver files and its own paths, as its
        # writer, and a claim-file subject only removing lines (#2059 round 1).
        y=(${x[@]+"${x[@]}"})
        while IFS= read -r p; do [ -z "$p" ] || y[${#y[@]}]=":(exclude)$p"; done <<<"$b"
        git diff --quiet "$c^" "$c" -- . ${y[@]+"${y[@]}"} \
          || { echo "$c is a commit under a bot's or the delivery row's subject that changes files outside main's merge-driver files and the paths of its subject"; return 1; }
        [ "$ae" = "$(bot_author "$subj")" ] \
          || { echo "$c is authored by $ae, not the writer of its subject ($subj)"; return 1; }
        # Newest first: what its writer left in one of its own paths stands (below).
        while IFS= read -r e; do [ -z "$e" ] || botc="$botc$c $e"$'\n'; done <<<"$b"
        case "$subj" in *claims*)
          [ "$(git diff --numstat "$c^" "$c" | awk '{s+=$1} END {print s+0}')" = 0 ] \
            || { echo "$c adds claim lines, and its subject only drops them"; return 1; } ;;
        esac
        # What a carried bot commit may hide from the branch's own diff below
        # depends on the shape of each path `bot_paths` gives it. An entry that
        # IS a file this commit changed (its exact path appears in the diff):
        # one reviewed file, excluded whole, as before. An entry that is a
        # DIRECTORY (a subtree, like the mutation ledger's one-file-per-row
        # layout, so no single entry names a file the writer touched): exclude
        # only the rows this range ADDS that were NOT already on the verdict head
        # `$v` -- a row `$v` already held is reviewed content, and a rewrite or a
        # delete-then-readd of it across two `ci: pin killed mutants` commits in
        # the same range must stay visible to the comparison below. Skipping a
        # path that exists at `$v` closes the re-add: the first commit deletes the
        # reviewed row (status `D`, never an addition, already visible), the
        # second re-adds the same path, and the net over `v..h` is a rewrite of
        # reviewed content -- so the re-add must NOT be excluded. The two ways a
        # path is on `$v` both call for refusing: this branch reviewed it, or main
        # owns it and a bot overwriting main's row is cross-PR interference; a
        # path new at `$v` is the only fresh bot content safe to hide.
        ba=$(git diff --no-renames --diff-filter=A --name-only "$c^" "$c")
        bt=$(git diff --no-renames --name-only "$c^" "$c")
        while IFS= read -r e; do
          [ -z "$e" ] && continue
          if grep -qxF "$e" <<<"$bt"; then
            bots="$bots$e"$'\n'
          elif [ "$subj" = "ci: re-record closures" ] && [ "$e" = "tests/closures_recorded" ]; then
            # Re-record rewrites existing closure JSONs; end-state is checked against $lb below.
            while IFS= read -r p; do
              case "$p" in "$e"/*) bots="$bots$p"$'\n' ;; esac
            done <<<"$bt"
          else
            # mutation_ledger and all other directory entries stay strictly add-only.
            while IFS= read -r p; do
              case "$p" in "$e"/*) ;; *) continue ;; esac
              git cat-file -e "$v:$p" 2>/dev/null && continue
              bots="$bots$p"$'\n'
            done <<<"$ba"
          fi
        done <<<"$b"
      fi
    fi
  done < <(git log --format='%H%x09%P%x09%ae%x09%s' "$v..$h" --not "$main")
  # What a carried bot commit wrote is no part of the branch's own diff.
  # Each path a bot commit added is excluded as a literal, not a pattern: a
  # pathspec is a glob, and git's default `*` matches across `/`, so one added
  # file named `*` would otherwise widen this one file's exclusion to the whole
  # `tests/mutation_ledger` subtree, and the branch's-own-diff comparison would
  # stop seeing anything under it. `:(exclude,literal)` fixes that: a filename
  # is a filename. (`x` itself, read from `.gitattributes` at `$main` (never
  # at a head), and the `y`/`b` confinement check above, take their paths from
  # main's tracked files or `bot_paths`' own hand-written list, so they were
  # never exposed to a forged commit choosing its own filenames this way.)
  while IFS= read -r p; do [ -z "$p" ] || x[${#x[@]}]=":(exclude,literal)$p"; done <<<"$(printf '%s' "$bots" | sort -u)"
  mv=$(git merge-base "$main" "$v") && mh=$(git merge-base "$main" "$h") || { echo "no merge base with $main"; return 1; }
  # The branch's own commits (Lever L6, tvofi 2026-10-30): a revert and its
  # re-apply, or an empty commit, leaves the reviewed change where it was. The
  # comparison below drops each hunk's line numbers, so it alone would also
  # pass a commit moving the change to other code with the same context; the
  # head's tree must therefore be git's automatic merge of the reviewed head
  # onto the main it now sits on, outside the files the comparison leaves out.
  if [ -n "$own" ]; then
    t=$(git merge-tree --write-tree --no-messages "$v" "$mh" 2>/dev/null | head -1)
    case $t in
      ""|*[!0-9a-f]*)
        echo "the branch's own commits ${own% } follow a reviewed head that does not merge automatically onto $mh"; return 1 ;;
    esac
    git diff --quiet "$t" "$h" -- . ${x[@]+"${x[@]}"} \
      || { echo "the branch's own commits ${own% } change its content: $h is not the reviewed head $v merged onto $mh"; return 1; }
  fi
  # The driver files' end state (#3077 round 1). Every comparison above leaves
  # main's merge-driver files out, so a budget, closure or claim line written
  # by a commit of the branch's own, by a `ci:` subject anyone can write, or by
  # a merge's hand resolution would otherwise carry unreviewed. What each holds
  # at the head must be what an automatic writer produced: git's merge of the
  # reviewed head onto main as this clone's drivers write it; main's own
  # driver on the two, for a clone without them; for a claim file, the union
  # of both sides, the resolution the merge check above also takes; or the
  # file as the newest carried bot commit to change it left it, a bot being
  # an author-checked subject (`bot_author`), never a bare `ci:`, and the file
  # one of that subject's own paths (`bot_paths`): a closures bot rewriting a
  # budget is not that budget's writer.
  t=$(git merge-tree --write-tree --no-messages "$v" "$mh" 2>/dev/null | head -1)
  case $t in *[!0-9a-f]*) t="" ;; esac
  local pat t_oid h_oid lb_oid prefix glob revs rev fp expanded
  while read -r pat drv; do
    [ -n "$pat" ] || continue
    case "$pat" in
      *[\*\?\[]*)
        prefix=${pat%%[\*\?\[]*}; prefix=${prefix%/}
        glob=${pat//\*\*/*}
        revs="$h $v $mh $(git rev-list "$v..$h" --not "$main" 2>/dev/null)"
        [ -n "$t" ] && revs="$t $revs"
        expanded=$({
          for rev in $revs; do
            [ -n "$rev" ] || continue
            if [ -n "$prefix" ]; then
              git ls-tree -r --name-only "$rev" -- "$prefix" 2>/dev/null
            else
              git ls-tree -r --name-only "$rev" 2>/dev/null
            fi
          done
        } | sort -u | while IFS= read -r fp; do
          [ -n "$fp" ] || continue
          case "$fp" in $glob) printf '%s\n' "$fp" ;; esac
        done) ;;
      *) expanded=$pat ;;
    esac
    while IFS= read -r p; do
      [ -n "$p" ] || continue
      if [ -n "$t" ]; then
        t_oid=$(git rev-parse -q --verify "$t:$p" 2>/dev/null) || t_oid=""
        h_oid=$(git rev-parse -q --verify "$h:$p" 2>/dev/null) || h_oid=""
        [ -n "$t_oid" ] && [ -n "$h_oid" ] && [ "$t_oid" = "$h_oid" ] && continue
      fi
      driver_wrote "$main" "$h" "$v" "$mh" "$p" "$drv" && continue
      if [ "$drv" = claimnotes ]; then
        got=$(git show "$h:$p" 2>/dev/null | awk 'NF' | sort -u)
        want=$({ git show "$v:$p" 2>/dev/null; git show "$mh:$p" 2>/dev/null; } | awk 'NF' | sort -u)
        [ "$got" = "$want" ] && continue
      fi
      lb=""
      while read -r c e; do
        case "$p" in
          "$e") ;;
          tests/closures_recorded/*) [ "$e" = "tests/closures_recorded" ] || continue ;;
          *) continue ;;
        esac
        git diff --quiet "$c^" "$c" -- ":(literal)$p" || { lb=$c; break; }
      done <<<"$botc"
      if [ -n "$lb" ]; then
        lb_oid=$(git rev-parse -q --verify "$lb:$p" 2>/dev/null) || lb_oid=""
        h_oid=$(git rev-parse -q --verify "$h:$p" 2>/dev/null) || h_oid=""
        [ -n "$lb_oid" ] && [ -n "$h_oid" ] && [ "$lb_oid" = "$h_oid" ] && continue
      fi
      echo "$p at $h is not the reviewed head $v merged onto $mh, main's driver output on them, nor what a carried bot commit wrote"; return 1
    done <<<"$expanded"
  done <<<"$(git show "$main:.gitattributes" 2>/dev/null \
    | awk '!/^#/ {for (i = 2; i <= NF; i++) if ($i ~ /^merge=/) {print $1, substr($i, 7); break}}')"
  local d=(git -c core.quotepath=off diff --binary --no-renames --no-color --no-ext-diff --no-textconv
    --diff-algorithm=myers -U3)
  # In a `*.md` file each context line reads as a bare ` ` (P17): prose main
  # rewrote beside the branch's lines changes no line the branch wrote, and
  # the hunk's shape -- its context count, its +/- lines -- still compares.
  # Code files keep their context: there the lines beside a change are
  # behaviour (P325).
  # never-empty: d is the literal git diff command
  norm() { "${d[@]}" "$1" "$2" -- . ${x[@]+"${x[@]}"} | sed -e '/^index /d' -e 's/^@@ .*/@@/' \
    | awk '/^diff --git / { md = /\.md$/ } md && /^ / { print " "; next } { print }'; }
  cmp -s <(norm "$mv" "$v") <(norm "$mh" "$h") \
    || { echo "the branch's own diff differs: $mv..$v against $mh..$h"; return 1; }
  [ -z "$own" ] || own="the branch's own commits ${own% } leaving the head the reviewed one merged onto main, "
  echo "every merge in the range the automatic one with its claim files a pure union of both sides or main's driver output on them, every bot or row commit inside its paths, ${own}and the branch's own diff compares equal"
}

cleanup() {
  if [ -s "$PRIV/token.h" ]; then
    curl -fsS -X DELETE -H @"$PRIV/token.h" -H "$ACCEPT" "$API/installation/token" >/dev/null 2>&1 \
      || printf 'app_approve: warning: revoking the installation token failed; it expires within the hour\n' >&2
  fi
  rm -rf "$PRIV"
}

approve() {
  local dry=0
  [ "${1:-}" = "--dry-run" ] && { dry=1; shift; }
  [ $# -eq 3 ] || die "usage: app_approve.sh [--dry-run] <owner/repo> <pr> <40-hex head sha>"
  local repo=$1 pr=$2 sha=$3
  [[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || die "repo '$repo' is not owner/repo"
  [[ $pr =~ ^[0-9]+$ ]] || die "pull request '$pr' is not a number"
  [[ $sha =~ ^[0-9a-f]{40}$ ]] || die "the head must be the full 40-hex SHA, got '$sha'"
  local idir="${HPO_IDENTITY_DIR:-$HOME/.zcode}"
  local appid_f="$idir/identity-approver.appid" key="$idir/identity-approver.pem"
  [ -s "$appid_f" ] || die "App id file missing or empty: $appid_f (fail closed)"
  [ -s "$key" ] || die "App private key missing or empty: $key (fail closed)"
  local appid; appid=$(cat "$appid_f")
  [[ $appid =~ ^[0-9]+$ ]] || die "App id file must hold digits only: $appid_f (fail closed)"

  check_pr "$repo" "$pr" "$sha"
  local comments verdict vid vurl vline vbody
  gh_read comments --paginate "repos/$repo/issues/$pr/comments?per_page=100" \
    || die "could not read the comments on #$pr: $GH_ERR"
  # The body rides as a fourth line with newlines folded to \x01, so a body
  # with spaces survives the shell round trip whole -- the evidence gate
  # below reads it, not only the first line.
  verdict=$(printf '%s' "$comments" | python3 -c "$PAGES_PY"'
authors = set(sys.argv[1].split()); uid = int(sys.argv[2])
vs = [c for c in out
      if (c.get("user") or {}).get("login") in authors and (c.get("user") or {}).get("type") == "Bot"
      and (c.get("user") or {}).get("id") == uid
      and (c.get("body") or "").split("\n", 1)[0].strip().lower().startswith("fix review:")]
vs.sort(key=lambda c: (c["created_at"], c["id"]))
if not vs: print("NONE")
else:
    c = vs[-1]
    print(c["id"]); print(c["html_url"])
    print(c["body"].split("\n", 1)[0].strip())
    print((c.get("body") or "").replace("\n", "\x01"))' "$VERDICT_AUTHORS" "$VERDICT_AUTHOR_ID") \
    || die "could not parse the comments on #$pr"
  [ "$verdict" != "NONE" ] \
    || die "no 'Fix review:' verdict on #$pr from the approver App ($VERDICT_AUTHORS, id $VERDICT_AUTHOR_ID); an approval needs 'Fix review: merge $sha'"
  vid=$(printf '%s\n'   "$verdict" | sed -n 1p)
  vurl=$(printf '%s\n'  "$verdict" | sed -n 2p)
  vline=$(printf '%s\n' "$verdict" | sed -n 3p)
  vbody=$(printf '%s\n' "$verdict" | sed -n 4p)
  vbody=${vbody//$'\x01'/$'\n'}
  local evsha=$sha carried="" vsha why
  if [ "$vline" != "Fix review: merge $sha" ]; then
    why="the newest allowlisted verdict on #$pr ($vurl) is '$vline', not 'Fix review: merge $sha'"
    vsha=$(printf '%s' "$vline" | sed -n 's/^Fix review: merge \([0-9a-f]\{40\}\)$/\1/p')
    [ -n "$vsha" ] || die "$why"
    local _fetched
    retry_with git_transient _fetched git fetch -q --no-tags origin \
      "+refs/heads/main:refs/hpo-carry/main" "+refs/pull/$pr/head:refs/hpo-carry/head" \
      || die "$why, and fetching main and the head to test a carry failed: $GH_ERR"
    [ "$(git rev-parse refs/hpo-carry/head)" = "$sha" ] || die "$why, and the fetched head is not $sha"
    carried=$(carry "$vsha" "$sha" refs/hpo-carry/main) || die "$why, and it does not carry: $carried"
    evsha=$vsha
    printf 'app_approve: CARRY %s -> %s: %s\n' "$vsha" "$sha" "$carried"
  fi

  # The verdict's evidence gate, before minting. At least one absolute path
  # the body names must be a directory that exists here, is non-empty, and
  # holds a file naming the exact head sha. Fail closed on every miss; the
  # header says what this is not.
  #
  # A token only starts at a word boundary -- line start, whitespace, or an
  # opening bracket or quote -- never mid-word. `grep -oE "/[^space]+"` used
  # to start a token at ANY slash, so prose like "(review-1591/)." stripped
  # down to a bare "/", an existing non-empty directory, and the follow-on
  # `grep -rqF -- <sha> /` hung the orchestrator's merge queue for 86 minutes
  # on #1591 until it was killed by hand. POSIX ERE (`grep -E`) has no
  # lookbehind, so the boundary is enforced in Python instead. A closing
  # bracket right after the path (`[$dir]`) is stripped the same way a
  # closing paren already was, so a bracketed citation round-trips.
  #
  # A COMPONENT-COUNT GUARD ON THE RAW TOKEN IS NOT ENOUGH: dot segments and
  # a double slash let a token with two or more slashes IN TEXT still
  # resolve to the root, or near it, once the filesystem interprets `..`
  # and `.` -- `/tmp/../`, `<dir>/../../` and `/tmp//../` all read as
  # multi-component strings but chdir(2) collapses them to one component or
  # fewer. So every candidate is canonicalised with `cd ... && pwd -P`
  # before it is judged: that requires the directory to already exist
  # (folding the existence check in), and resolves `..`, `.`, symlinks and
  # doubled slashes the same way the kernel would. The component-count
  # guard then re-runs on the RESOLVED path, which is the one that can
  # actually collapse to the root. The same resolution closes an unrelated
  # hole: a verdict citing `/proc/self` (or `/dev/fd`) is two components and
  # a real, non-empty directory, but `grep -rqF -- <sha> /proc/self`
  # inspects the grep PROCESS'S OWN open files -- including its own argv,
  # which contains the sha it is searching for -- so it always "finds" it.
  # `/proc`, `/dev` and `/sys` are refused outright after resolution,
  # whether or not this machine even has them.
  #
  # `pwd -P` KEEPS EXACTLY TWO LEADING SLASHES: POSIX carves out `//foo` as
  # implementation-defined (unlike three or more, which always collapse to
  # one), and this shell's `pwd -P` exercises that carve-out -- a token
  # like `//tmp/..` or `//usr/../` resolves to `//`, not `/`. Left alone,
  # `//` still passes the "at least two path components" glob (`/*/*`
  # matches it -- both `*`s match empty) and `//proc/self` /  `//dev/fd`
  # don't match a `/proc/*` / `/dev/*` pattern at all, since that pattern
  # requires a SINGLE leading slash. So the leading run of slashes is
  # collapsed to exactly one right after resolution, before any guard reads
  # it -- one normalisation point instead of teaching every guard about
  # `//`.
  #
  # `pwd -P` of `/` is `/` on macOS 26.6, so a comparison with that path
  # does not see `/System/Volumes/Data`. That mount is a different
  # directory, and `grep -rqF` of a head sha over it walked the data
  # volume for 17 minutes, then again for 9 hours, both killed by hand.
  # A resolved path that is its own mount point is a volume root. Evidence
  # is a directory on a volume, not the volume itself.
  local evdir="" evwhy="the verdict names no absolute path at all" tok rootphys
  rootphys=$(cd / && pwd -P)
  rootphys=$(printf '%s' "$rootphys" | sed -E 's#^/+#/#')
  while read -r tok; do
    tok=$(printf '%s' "$tok" | sed -e "s/^[([{\`\"']*//" -e "s/[]).,;:}\`\"']*\$//" -e 's:/*$::')
    [ -n "$tok" ] || continue
    # A posted verdict names its evidence home-relative (`~/...`, bus.sh's
    # home_rel, #2310): resolved here, against this machine's own $HOME.
    case "$tok" in "~/"*) tok="$HOME/${tok#\~/}" ;; esac
    case "$tok" in
      /*/*) ;;   # at least two path components -- refuses the bare root too
      *) evwhy="$tok has fewer than two path components"; continue ;;
    esac
    local resolved
    if ! resolved=$(cd "$tok" 2>/dev/null && pwd -P); then
      evwhy="$tok is not a directory that exists"; continue
    fi
    resolved=$(printf '%s' "$resolved" | sed -E 's#^/+#/#')
    case "$resolved" in
      /*/*) ;;   # authoritative: the RESOLVED, SLASH-COLLAPSED path
      *) evwhy="$tok resolves to $resolved, fewer than two path components"; continue ;;
    esac
    case "$resolved" in
      /proc|/proc/*|/dev|/dev/*|/sys|/sys/*)
        evwhy="$tok resolves to $resolved, under /proc, /dev or /sys -- refused as evidence"
        continue ;;
    esac
    local mount
    mount=$(df -P "$resolved" 2>/dev/null | awk 'NR==2 { print $NF }')
    if [ "$resolved" = "/" ] || [ "$resolved" = "$rootphys" ] \
       || { [ -n "$mount" ] && [ "$resolved" = "$mount" ]; }; then
      evwhy="$tok resolves to $resolved, the filesystem root -- refused as evidence"
      continue
    fi
    if [ -z "$(ls -A "$resolved" 2>/dev/null)" ]; then evwhy="$tok ($resolved) is empty"; continue; fi
    if grep -rqF -- "$evsha" "$resolved" 2>/dev/null; then evdir=$resolved; break; fi
    evwhy="no file under $tok ($resolved) names the head $evsha"
  done < <(printf '%s\n' "$vbody" | python3 -c '
import re, sys
text = sys.stdin.read()
# A path token starts only at line start, or right after whitespace or an
# opening bracket/quote -- never mid-word (see the comment above this call).
boundary = r"(?:(?<=[\s([{\x22\x27\x60])|^)"
for m in re.finditer(boundary + r"(~?/[^\s\x60\x22]+)", text, re.MULTILINE):
    print(m.group(1))
')
  [ -n "$evdir" ] \
    || die "the verdict ($vurl) cites no qualifying evidence: $evwhy. An approval needs a directory the verdict names that exists on this machine, is non-empty, and holds a file naming the exact head $evsha"

  local owners files owned
  gh_read owners "repos/$repo/contents/.github/CODEOWNERS?ref=main" \
    || die "could not read .github/CODEOWNERS at ref=main (fail closed): $GH_ERR"
  gh_read files --paginate "repos/$repo/pulls/$pr/files?per_page=100" \
    || die "could not list the files of #$pr (fail closed): $GH_ERR"
  owned=$(printf '%s' "$files" | python3 -c "$PAGES_PY"'
import base64, fnmatch
text = base64.b64decode(json.loads(sys.argv[1])["content"]).decode()
rules = []
for line in text.splitlines():
    line = line.split("#", 1)[0].split()
    if line: rules.append((line[0], line[1:]))
if not rules: sys.exit("CODEOWNERS at ref=main holds no rules")
def hit(pat, path):
    anchored = pat.startswith("/"); p = pat.strip("/")
    if p in ("", "*", "**"): return True
    if pat.endswith("/") or not any(ch in p for ch in "*?["):
        if anchored or "/" in p: return path == p or path.startswith(p + "/")
        return p in path.split("/")
    if anchored or "/" in p: return fnmatch.fnmatch(path, p) or fnmatch.fnmatch(path, p + "/*")
    return any(fnmatch.fnmatch(seg, p) for seg in path.split("/")) or fnmatch.fnmatch(path, p)
paths = set()
for f in out:
    paths.add(f["filename"])
    if f.get("previous_filename"): paths.add(f["previous_filename"])
for path in sorted(paths):
    last = None
    for pat, who in rules:
        if hit(pat, path): last = who
    if last: print(path)' "$owners") || die "could not match #$pr's files against CODEOWNERS (fail closed)"
  [ -z "$owned" ] || die "#$pr touches code-owned paths ($(printf '%s' "$owned" | tr '\n' ' ')); the owner's GitHub review approves it, not the App"

  if [ "$dry" = 1 ]; then
    printf 'app_approve: DRY-RUN: every refusal passed; would mint a token and APPROVE #%s at %s on %s; signed, minted and posted nothing\n' "$pr" "$sha" "$vurl"
    exit 0
  fi

  umask 077
  PRIV=$(mktemp -d "${TMPDIR:-/tmp}/app_approve.XXXXXX") || die "could not create a private directory"
  trap cleanup EXIT
  trap 'exit 130' INT TERM HUP
  chmod 700 "$PRIV"
  b64() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }
  local now h p s inst
  now=$(date +%s)
  h=$(printf '{"alg":"RS256","typ":"JWT"}' | b64)
  p=$(printf '{"iat":%d,"exp":%d,"iss":"%s"}' $((now - 60)) $((now + 540)) "$appid" | b64)
  s=$(printf '%s.%s' "$h" "$p" | openssl dgst -sha256 -sign "$key" -binary | b64) && [ -n "$s" ] \
    || die "signing the App JWT with $key failed"
  printf 'Authorization: Bearer %s.%s.%s\n' "$h" "$p" "$s" > "$PRIV/jwt.h"
  read_with inst curl_get -H @"$PRIV/jwt.h" -H "$ACCEPT" "$API/repos/$repo/installation" \
    || die "the App has no installation on $repo, or its JWT was refused: $GH_ERR"
  inst=$(printf '%s' "$inst" | python3 -c 'import sys,json; print(int(json.load(sys.stdin)["id"]))') \
    || die "the App's installation on $repo answered no id"
  curl -fsS -X POST -H @"$PRIV/jwt.h" -H "$ACCEPT" "$API/app/installations/$inst/access_tokens" \
    | python3 -c 'import sys,json
t = json.load(sys.stdin)["token"]
open(sys.argv[1], "w").write("Authorization: Bearer %s\n" % t)' "$PRIV/token.h" && [ -s "$PRIV/token.h" ] \
    || die "minting the installation token failed"
  chmod 600 "$PRIV/token.h"

  check_pr "$repo" "$pr" "$sha"
  python3 -c 'import sys,json
sha, url, f, v = sys.argv[1:5]
json.dump({"commit_id": sha, "event": "APPROVE",
  "body": "Approved by `hpo-approver` at `%s` on the verdict %s (`Fix review: merge %s`)%s, via `tools/pr/app_approve.sh`." % (sha, url, v, "" if v == sha else ", carried to this head (#1667)")},
  open(f, "w"))' "$sha" "$vurl" "$PRIV/review.json" "$evsha" || die "could not write the review payload"
  local resp
  resp=$(curl -fsS -X POST -H @"$PRIV/token.h" -H "$ACCEPT" "$API/repos/$repo/pulls/$pr/reviews" \
    --data-binary @"$PRIV/review.json") || die "the review POST was refused; nothing approved"
  printf '%s' "$resp" | python3 -c 'import sys,json
d = json.load(sys.stdin); sha = sys.argv[1]
line = "review id=%s state=%s commit_id=%s user=%s" % (d.get("id"), d.get("state"), d.get("commit_id"), (d.get("user") or {}).get("login"))
if d.get("state") != "APPROVED" or d.get("commit_id") != sha:
    sys.exit("app_approve: REFUSE: the posted review does not read back as APPROVED at %s: %s" % (sha, line))
print("app_approve: APPROVED " + line)' "$sha"
}

if [ "${1:-}" = "--carry" ]; then
  [ $# -ge 3 ] && [ $# -le 4 ] && [[ $2 =~ ^[0-9a-f]{40}$ && $3 =~ ^[0-9a-f]{40}$ ]] \
    || die "usage: app_approve.sh --carry <40-hex verdict sha> <40-hex head sha> [<main ref>]"
  why=$(carry "$2" "$3" "${4:-origin/main}") && { echo "CARRY: yes $2 -> $3: $why"; exit 0; }
  echo "CARRY: no $2 -> $3: $why"; exit 1
fi
if [ "${1:-}" != "--self-test" ]; then
  approve "$@"
  exit $?
fi

# ---------------------------------------------------------------------------
# --self-test: `gh`, `curl` and `openssl` are stubs on PATH; no network, no key.
# Every refusal is paired with the healthy run it must NOT refuse, and every run
# gets its own TMPDIR, so "the private directory is gone" is read off the tree.
SELF="$(cd "$(dirname -- "$0")" && pwd)/$(basename -- "$0")"
W=$(mktemp -d) || exit 2
trap 'rm -rf "$W"' EXIT
FAILS=0; N=0
st() { N=$((N + 1)); if [ "$1" = "$2" ]; then echo "ok   $3"; else echo "FAIL $3 (got '$1', want '$2')"; FAILS=$((FAILS + 1)); fi; }
SHA=1111111111111111111111111111111111111111
OTHER=2222222222222222222222222222222222222222
# The autofix bot's identity, the same two constants `tools/policy/policy_lint.mjs`
# holds in `AUTOFIX_BOT_COMMITS` and `tests/entities.py` pins against the
# autofix jobs' own `git config` lines -- a `ci: pin killed mutants` commit must
# be authored AND committed as this, or it is a branch's own commit under a
# borrowed subject, and `carry` must not mistake the two.
BOT_NAME='github-actions[bot]'
BOT_EMAIL='41898282+github-actions[bot]@users.noreply.github.com'
TOKEN=ghs_STUBTOKEN_must_never_print
JWTHEAD=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9   # base64url of the JWT header
SIGB64=U1RVQlNJR05BVFVSRQ                      # base64url of STUBSIGNATURE
mkdir -p "$W/bin" "$W/id" "$W/nokey" "$W/badid"
printf '424242\n' > "$W/id/identity-approver.appid"; cp "$W/id/identity-approver.appid" "$W/nokey/"
printf -- '-----BEGIN STUB KEY-----\nSTUBKEYMATERIAL\n-----END STUB KEY-----\n' > "$W/id/identity-approver.pem"
cp "$W/id/identity-approver.pem" "$W/badid/"; printf '4242a\n' > "$W/badid/identity-approver.appid"
# The evidence directory a healthy verdict cites: real files, real grep, so
# the gate's own commands run in the self-test rather than only its inputs.
EV="$W/evidence"; mkdir -p "$EV"
printf 'fix review at head %s\nRESULT: merge clean\n' "$SHA" > "$EV/verdict.md"
CODEOWNERS_TEXT='# owned
/CLAUDE.md @tvofi
/tools/audit/briefs/ @tvofi
/tools/audit/briefs/COMMON.md
'
python3 -c 'import sys,json,base64; print(json.dumps({"encoding": "base64", "content": base64.b64encode(sys.argv[1].encode()).decode()}))' \
  "$CODEOWNERS_TEXT" > "$W/codeowners.json"

cat > "$W/bin/gh" <<'STUB'
#!/bin/bash
printf 'gh %s\n' "$*" >> "$STUB/log"
# A queued failure: `fail-<read>` holds one gh stderr per failing call, one
# line each with `\n` for a line break, popped in order; once it is empty the
# read answers as below.
case "$*" in
  "api repos/o/r/pulls/7") q=pulls ;; *comments*) q=comments ;; *CODEOWNERS*) q=codeowners ;; *files*) q=files ;; *) q="" ;;
esac
if [ -n "$q" ] && [ -s "$STUB/fail-$q" ]; then
  printf '%b\n' "$(head -1 "$STUB/fail-$q")" >&2; tail -n +2 "$STUB/fail-$q" > "$STUB/fail-$q.n"; mv "$STUB/fail-$q.n" "$STUB/fail-$q"; exit 1
fi
case "$*" in
  "api repos/o/r/pulls/7")
    n=$(grep -c '^gh api repos/o/r/pulls/7$' "$STUB/log")
    if [ "$n" -gt 1 ] && [ -f "$STUB/pr2.json" ]; then cat "$STUB/pr2.json"; else cat "$STUB/pr.json"; fi ;;
  "api --paginate repos/o/r/issues/7/comments?per_page=100")
    cat "$STUB/c1.json"; [ -f "$STUB/c2.json" ] && cat "$STUB/c2.json"; true ;;
  "api repos/o/r/contents/.github/CODEOWNERS?ref=main")
    [ -f "$STUB/no-codeowners" ] && { echo "HTTP 404" >&2; exit 1; }
    if [ -f "$STUB/codeowners.json" ]; then cat "$STUB/codeowners.json"; else cat "$STUB/../codeowners.json"; fi ;;
  "api --paginate repos/o/r/pulls/7/files?per_page=100")
    cat "$STUB/files.json" ;;
  *) exit 9 ;;
esac
STUB
cat > "$W/bin/openssl" <<'STUB'
#!/bin/bash
printf 'openssl %s\n' "$*" >> "$STUB/log"
case "$1" in
  base64) base64 | tr -d '\n' ;;
  dgst) [ -s "$4" ] || exit 1; cat >/dev/null; printf 'STUBSIGNATURE' ;;
  *) exit 9 ;;
esac
STUB
cat > "$W/bin/curl" <<'STUB'
#!/bin/bash
url=""; data=""; hdr=""
for a in "$@"; do
  case "$a" in https://*) url="$a" ;; @*.json) data="${a#@}" ;; @*.h) hdr="${a#@}" ;; esac
done
printf 'curl %s\n' "${url#https://api.github.com/}" >> "$STUB/log"
w=""; for a in "$@"; do [ "$a" = -w ] && w=1; done
# A queued answer: `curlfail-installation` holds `<curl exit>\t<status>\t<body>`
# per call, popped in order; a non-zero exit fails after writing the body and
# status it was given (`56` after a `200`: the connection dropped mid-body).
if [ "${url##*/}" = installation ] && [ -s "$STUB/curlfail-installation" ]; then
  IFS=$'\t' read -r rc code body < "$STUB/curlfail-installation"
  tail -n +2 "$STUB/curlfail-installation" > "$STUB/cf.n"; mv "$STUB/cf.n" "$STUB/curlfail-installation"
  [ "$rc" = 0 ] || { echo "curl: ($rc) stub transport failure" >&2; [ -z "$w" ] || printf '%s\n%s' "$body" "$code"; exit "$rc"; }
  printf '%s' "$body"; [ -z "$w" ] || printf '\n%s' "$code"; exit 0
fi
case "$url" in
  */repos/o/r/installation) cp "$hdr" "$STUB/jwtcopy"; printf '{"id": 99}'; [ -z "$w" ] || printf '\n200' ;;
  */app/installations/99/access_tokens)
    printf '{"token": "ghs_STUBTOKEN_must_never_print", "permissions": {"pull_requests": "write"}}' ;;
  */installation/token) grep -q 'ghs_STUBTOKEN' "$hdr" || exit 22 ;;
  */repos/o/r/pulls/7/reviews)
    ls -l "$hdr" | cut -c1-10 > "$STUB/tokenmode"; cp "$hdr" "$STUB/tokencopy"; cp "$data" "$STUB/posted.json"
    if [ -s "$STUB/refuse-post" ]; then cat "$STUB/refuse-post" >&2; exit 22; fi
    if [ -f "$STUB/refuse-post" ]; then echo "curl: (22) The requested URL returned error: 422" >&2; exit 22; fi
    python3 -c 'import sys,json; d=json.load(open(sys.argv[1])); print(json.dumps({"id": 5, "state": "APPROVED", "commit_id": d["commit_id"], "user": {"login": "hpo-approver[bot]"}}))' "$data" ;;
  *) exit 9 ;;
esac
STUB
# `sleep` only logs, so the retry schedule is read off the log and costs nothing.
cat > "$W/bin/sleep" <<'STUB'
#!/bin/bash
printf 'sleep %s\n' "$*" >> "$STUB/log"
STUB
# `git` is the real one, unless `$STUB/gitfail` queues one stderr line per
# failing `git fetch` (consumed first to last): the carry path's transport
# failure, without a network. No other case writes that file.
REAL_GIT=$(command -v git) || exit 2
cat > "$W/bin/git" <<STUB
#!/bin/bash
q="\$STUB/gitfail"
if [ "\$1" = fetch ] && [ -s "\$q" ]; then
  printf 'git fetch\n' >> "\$STUB/log"
  head -1 "\$q" >&2; sed -i.bak 1d "\$q"; exit 128
fi
exec "$REAL_GIT" "\$@"
STUB
chmod +x "$W/bin/gh" "$W/bin/openssl" "$W/bin/curl" "$W/bin/sleep" "$W/bin/git"

# The carry's fixture: a real repository whose `origin` is a local bare one,
# so `git fetch` and the carry run for real and no case reaches the network.
. "$(dirname -- "$SELF")/../../tests/throwaway_git.sh" && throwaway_git_env
g() { git -C "$W/clone" -c push.negotiate=false "$@"; }
throwaway_git_init "$W/remote.git" -q --bare && throwaway_git_init "$W/clone" -q -b main && g remote add origin "$W/remote.git"
ed1() { sed -i.bak "$1" "$W/clone/$2" && rm "$W/clone/$2.bak"; }
seq 1 40 > "$W/clone/a.txt"; echo b > "$W/clone/b.txt"; seq -f 'l%g' 1 10 > "$W/clone/led.json"
mkdir -p "$W/clone/tests"; seq -f 'c%g' 1 10 > "$W/clone/tests/closures.json"
printf 'led.json merge=ledgermerge\ntests/closures.json merge=ledgermerge\n' > "$W/clone/.gitattributes"; g add -A; g commit -qm m0
g checkout -qb fixa; ed1 's/^5$/five/' a.txt; echo 'a.txt merge=ledgermerge' >> "$W/clone/.gitattributes"
g commit -qam "fix: own, with a driver for its own file"; V_A=$(g rev-parse HEAD)
g checkout -q main; g checkout -qb fix; ed1 's/^5$/five/' a.txt; ed1 's/^l1$/L1/' led.json; g commit -qam "fix: own"
V=$(g rev-parse HEAD)
g checkout -q main; echo b2 > "$W/clone/b.txt"; g commit -qam m1; M1=$(g rev-parse HEAD)
mkmerge() { # base mainref subject [one-byte edit to a.txt] -> merge sha
  g checkout -q --detach "$1"; g merge -q --no-ff --no-edit -m "$3" "$2" >/dev/null
  if [ -n "${4:-}" ]; then sed -i.bak 's/^five$/fivE/' "$W/clone/a.txt"; rm "$W/clone/a.txt.bak"; g commit -q --amend -a --no-edit; fi
  g rev-parse HEAD
}
H_MERGE=$(mkmerge "$V" "$M1" "Merge origin/main into fix")
H_EVIL=$(mkmerge "$V" "$M1" "Merge origin/main into fix" evil)
g checkout -q --detach "$V"; echo x >> "$W/clone/b.txt"; g commit -qam "fix: more"; H_OWN=$(g rev-parse HEAD)
g checkout -q --detach "$V"; echo rec > "$W/clone/c.json"; g add c.json; g commit -qm "ci: re-record closures"; H_CI=$(g rev-parse HEAD)
g checkout -q --detach "$V"; g commit -q --allow-empty -m "ci: empty"; H_CIEMPTY=$(g rev-parse HEAD)
g checkout -q --detach "$V"; ed1 's/^c9$/C9/' tests/closures.json; GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com" g commit -qam "ci: re-record closures"; H_CILED=$(g rev-parse HEAD)
g checkout -q --detach "$V"; ed1 's/^l9$/L9/' led.json; GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com" g commit -qam "ci: re-record closures"; H_CIOUT=$(g rev-parse HEAD)
g checkout -q --detach "$V"; g commit -q --allow-empty -m "fix: nothing"; H_OWNEMPTY=$(g rev-parse HEAD)
# R9-CI-2b: each bot's own paths. mutation-autofix writes the ledger, which
# is no merge-driver file; remerge_main.sh drops inherited claims under a
# `claims:` subject. Each beside the same subject reaching one byte further.
pin_commit() { # base subject path... -> sha, authored as AUTHOR_EMAIL (default: the subject's writer)
  local b=$1 sub=$2 ae; shift 2; g checkout -q --detach "$b"
  ae=${AUTHOR_EMAIL:-$(bot_author "$sub")}; ae=${ae:-t@t}
  for f in "$@"; do mkdir -p "$W/clone/$(dirname "$f")"; echo k >> "$W/clone/$f"; g add "$f"; done
  GIT_AUTHOR_EMAIL=$ae g commit -qm "$sub"; g rev-parse HEAD
}
H_PIN=$(pin_commit "$V" "ci: pin killed mutants" tests/mutation_ledger/killed_by/a.json)
H_PINOUT=$(pin_commit "$V" "ci: pin killed mutants" tests/mutation_ledger/killed_by/a.json b.txt)
H_PINELSE=$(pin_commit "$V" "ci: re-record closures" tests/mutation_ledger/killed_by/a.json)
H_CLAIMSOUT=$(pin_commit "$V" "claims: drop the claims main already carries after the main merge" b.txt)
H_PINSEAT=$(AUTHOR_EMAIL=seat@e pin_commit "$V" "ci: pin killed mutants" tests/mutation_ledger/killed_by/a.json)
g checkout -q --detach "$V"; mkdir -p "$W/clone/tests/golden"; printf 'c1\nc2\n' > "$W/clone/tests/golden/claimed_drift.txt"
g add tests/golden/claimed_drift.txt; g commit -qm "fix: claims"; V_CL=$(g rev-parse HEAD)
H_CLAIMSDROP=$(g checkout -q --detach "$V_CL"; printf 'c1\n' > "$W/clone/tests/golden/claimed_drift.txt"
  GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com g commit -qam "claims: drop the claims main already carries after the main merge"; g rev-parse HEAD)
H_CLAIMSADD=$(g checkout -q --detach "$V_CL"; printf 'c1\nc2\nc3\n' > "$W/clone/tests/golden/claimed_drift.txt"
  GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com g commit -qam "claims: drop the claims main already carries after the main merge"; g rev-parse HEAD)
# The next two leave the branch's diff byte-identical, so only the rule's
# first two conditions can refuse them: a rewrite under a `ci:` subject, and
# a merge of an empty commit that is not on main.
g checkout -q --detach "$V"; g commit -q --amend -m "ci: reworded"; H_REWRITE=$(g rev-parse HEAD)
g checkout -q -b side "$V"; g commit -q --allow-empty -m side; SIDE=$(g rev-parse HEAD)
H_SIDE=$(mkmerge "$V" "$SIDE" "Merge side into fix")
# m2 shifts the branch's hunk, changes its file far from the hunk, and edits
# the driver file inside the branch's hunk context; m3 edits a context line.
g checkout -q main; ed1 '1i\
top
' a.txt; ed1 's/^35$/thirty-five/' a.txt; ed1 's/^l3$/L3/' led.json; g commit -qam m2
H_TOUCH=$(mkmerge "$V" main "Merge origin/main into fix")
g checkout -q main; ed1 's/^7$/seven/' a.txt; g commit -qam m3
H_CTX=$(mkmerge "$V" main "Merge origin/main into fix")
H_A=$(mkmerge "$V_A" main "Merge origin/main into fixa")
# main's own arms (H_PIN/H_PINOUT/H_PINELSE/H_PINSEAT, built with `pin_commit`
# above) already cover: a confined ledger commit carries, one reaching past its
# subject's paths refuses, and a forged author refuses. What they do not cover
# is what this line's narrowing is for: `bot_paths` names a whole SUBTREE
# (`tests/mutation_ledger`, one file per pinned row), and the accumulation must
# hide only what this very commit ADDED under it -- never a row that already
# existed at the verdicted head and this commit rewrote or deleted, which is
# still reviewed content. `pinrow`/`as_bot` build those cases, beside the
# confinement check they already pass: same subject, same writer, confined
# paths -- the difference is only what the commit did to each path.
pinrow() { # relpath -> one ledger row file, in a directory created on demand
  mkdir -p "$(dirname -- "$W/clone/$1")"
  printf '{"anchor":"%s","killed_by":"t.py","old":"o","reason":"r"}\n' "$1" > "$W/clone/$1"
}
as_bot() { # commit message... -> the env that makes it the autofix bot's own
  GIT_AUTHOR_NAME="$BOT_NAME" GIT_AUTHOR_EMAIL="$BOT_EMAIL" \
  GIT_COMMITTER_NAME="$BOT_NAME" GIT_COMMITTER_EMAIL="$BOT_EMAIL" \
    g commit -q "$@"
}
# A row the branch's own commit already added, then the bot's rewrite of it.
g checkout -q --detach "$V"; pinrow tests/mutation_ledger/killed_by/row.json; g add -A
g commit -q -m "fix: own row"; V_PINMOD=$(g rev-parse HEAD)
g checkout -q --detach "$V_PINMOD"
printf '{"anchor":"other","killed_by":"t.py","old":"o","reason":"bot rewrite"}\n' > "$W/clone/tests/mutation_ledger/killed_by/row.json"
g add -A; as_bot -m "ci: pin killed mutants"; H_PINMOD=$(g rev-parse HEAD)
# The same, deleting the reviewed row instead of rewriting it.
g checkout -q --detach "$V_PINMOD"; rm "$W/clone/tests/mutation_ledger/killed_by/row.json"
g add -A; as_bot -m "ci: pin killed mutants"; H_PINDEL=$(g rev-parse HEAD)
# The bot's confined additions, under a `ci:` subject no writer uses -- the
# path set is right, the subject is not, and the generic `ci:` guard stands.
g checkout -q --detach "$V"; pinrow tests/mutation_ledger/killed_by/row.json; g add -A
as_bot -m "ci: not the bot's own message"; H_PIN_BADMSG=$(g rev-parse HEAD)
# A pathspec is a glob: an added file whose name is the metacharacter `*` must
# not become an exclusion that hides every OTHER row the same commit rewrote.
# Without `:(exclude,literal)` this head carries; with it, the rewrite stays
# visible and refuses -- the planted regression for that one token.
g checkout -q --detach "$V_PINMOD"; pinrow "tests/mutation_ledger/*"
printf '{"anchor":"other","killed_by":"t.py","old":"o","reason":"glob rewrite"}\n' > "$W/clone/tests/mutation_ledger/killed_by/row.json"
g add -A; as_bot -m "ci: pin killed mutants"; H_PINGLOB=$(g rev-parse HEAD)
# Two `ci: pin killed mutants` commits in one range. The first DELETES the
# reviewed row; a lone deletion is already refused (H_PINDEL). What the
# directory branch used to miss is the SECOND commit re-covering the path the
# first deleted -- the exclusions union across `v..h`, so a later addition put a
# reviewed path back into them. DELADD adds a DIFFERENT path (the reviewed row
# stays deleted); DELREADD re-adds the SAME path with new bytes (net `M` on a
# reviewed row). Both must refuse; only the same-path re-add needed the
# `git cat-file -e "$v:$p"` guard, so keeping DELADD shows the guard is about
# the re-add, not about deletions in general.
DELBASE="$V_PINMOD"
g checkout -q --detach "$DELBASE"; rm "$W/clone/tests/mutation_ledger/killed_by/row.json"
g add -A; as_bot -m "ci: pin killed mutants"; _dr1=$(g rev-parse HEAD)
g checkout -q --detach "$_dr1"; pinrow tests/mutation_ledger/killed_by/other.json
g add -A; as_bot -m "ci: pin killed mutants"; H_DELADD=$(g rev-parse HEAD)
g checkout -q --detach "$DELBASE"; rm "$W/clone/tests/mutation_ledger/killed_by/row.json"
g add -A; as_bot -m "ci: pin killed mutants"; _rr1=$(g rev-parse HEAD)
g checkout -q --detach "$_rr1"; pinrow tests/mutation_ledger/killed_by/row.json
printf '{"anchor":"row","killed_by":"t.py","old":"o","reason":"delete then readd"}\n' > "$W/clone/tests/mutation_ledger/killed_by/row.json"
g add -A; as_bot -m "ci: pin killed mutants"; H_DELREADD=$(g rev-parse HEAD)
# A single bot commit that adds a fresh row (a path not on $V_PINMOD) and leaves
# the reviewed row.json alone -- the positive control: new bot content still
# carries, so `cat-file -e "$v:$p"` skips only the re-add of an old path.
g checkout -q --detach "$V_PINMOD"; pinrow tests/mutation_ledger/killed_by/fresh.json
g add -A; as_bot -m "ci: pin killed mutants"; H_OKADD=$(g rev-parse HEAD)
g checkout -q main; g push -q origin main
# A pull request of ours: its head is the pull ref and a branch tip. forkpr is
# a fork's: the pull ref alone (decision 0017, `carry`).
setpr() { g push -q -f origin "$1:refs/pull/7/head" "$1:refs/heads/pr7"; }
forkpr() { g push -q -f origin "$1:refs/pull/7/head"; g push -q origin :refs/heads/pr7 :refs/heads/carried-head >/dev/null 2>&1; true; }

pr_json() { printf '{"state": "%s", "merged": %s, "head": {"sha": "%s"}}' "$1" "$2" "$3"; }
comment() { # id first-line [login [association [extra-body-line [type [user-id]]]]]
  local login="${3:-seat-retired-login}" type="${6:-}" uid="${7:-}"
  [ -n "$type" ] || case "$login" in *'[bot]') type=Bot ;; *) type=User ;; esac
  [ -n "$uid" ] || { [ "$login" = "$APPR" ] && uid=$APPR_ID || uid=$((1000 + $1)); }
  printf '{"id": %s, "created_at": "2026-09-17T0%s:00:00Z", "html_url": "https://example.test/c%s", "user": {"login": "%s", "type": "%s", "id": %s}, "author_association": "%s", "body": "%s\\nRESULT x%s"}' \
    "$1" "$1" "$1" "$login" "$type" "$uid" "${4:-NONE}" "$2" "${5:+\\n$5}"
}
files_json() { # path... -> a pulls/N/files page
  python3 -c 'import sys,json; print(json.dumps([{"filename": p, "status": "modified"} for p in sys.argv[1:]]))' "$@"
}
mkcase() { # name state merged head comments-json
  local d="$W/$1"; mkdir -p "$d/tmp"; : > "$d/log"
  pr_json "$2" "$3" "$4" > "$d/pr.json"; printf '%s' "$5" > "$d/c1.json"
  files_json tools/audit/app_approve.sh docs/delivery/7.md > "$d/files.json"
}
# A reverted evidence-gate guard doesn't just refuse wrongly -- it can hang
# on `grep -rqF` over the root or a huge real directory (#1591, and twice
# more in this file's own review history). `timeout(1)` isn't guaranteed
# present (this shell's macOS has no `timeout` on PATH by default), so the
# deadline is enforced in Python: it kills the WHOLE process group on
# expiry, not just the direct child, since the hang is in a grandchild
# `grep`, not in `bash` itself.
RUN_TIMEOUT_S="${RUN_TIMEOUT_S:-10}"
RUN_TIMEOUT_PY='import os, signal, subprocess, sys
argv, outf, errf, secs = sys.argv[1:-3], sys.argv[-3], sys.argv[-2], float(sys.argv[-1])
with open(outf, "wb") as o, open(errf, "wb") as e:
    p = subprocess.Popen(argv, stdout=o, stderr=e, start_new_session=True)
    try:
        rc = p.wait(timeout=secs)
    except subprocess.TimeoutExpired:
        try: os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except ProcessLookupError: pass
        p.wait()
        e.write(("\napp_approve self-test: TIMEOUT after %gs -- killed, a revert probably reintroduced a hang\n" % secs).encode())
        rc = 124
sys.exit(rc)'
run() { # name args... -> rc; out/err captured. BASHX=1 runs the tool under bash -x
  local d="$W/$1"; shift
  ( cd "$W/clone" || exit 2; export STUB="$d" PATH="$W/bin:$PATH" TMPDIR="$d/tmp" HPO_IDENTITY_DIR="${IDDIR:-$W/id}"
    if [ "${BASHX:-}" = 1 ]; then
      python3 -c "$RUN_TIMEOUT_PY" bash -x "$SELF" "$@" "$d/out" "$d/err" "$RUN_TIMEOUT_S"
    else
      python3 -c "$RUN_TIMEOUT_PY" bash "$SELF" "$@" "$d/out" "$d/err" "$RUN_TIMEOUT_S"
    fi )
}
calls() { grep -c "^$2" "$W/$1/log"; }
leftover() { find "$W/$1/tmp" -mindepth 1 | wc -l | tr -d ' '; }
leaks() { cat "$W/$1/out" "$W/$1/err" | grep -c -e "$TOKEN" -e STUBKEYMATERIAL -e STUBSIGNATURE -e "$JWTHEAD" -e "$SIGB64"; }
APPR='hpo-approver[bot]'; APPR_ID=330097732   # the live login and id, read 2026-09-24
st "$(sed -n 's/^VERDICT_AUTHORS="\(.*\)"$/\1/p;s/^VERDICT_AUTHOR_ID=\([0-9]*\)$/\1/p' "$SELF" | tr '\n' ' ')" \
   "$APPR $APPR_ID " "the allowlist is exactly the approver App's login and id"
GOOD="[$(comment 1 'An ordinary comment'),$(comment 2 "Fix review: merge $SHA" "$APPR" NONE "evidence: $EV")]"

mkcase ok open false "$SHA" "$GOOD"
run ok o/r 7 "$SHA"; st $? 0 "a merge verdict at the live head of an open, unowned pull request is approved"
st "$(calls ok 'curl repos/o/r/pulls/7/reviews')" 1 "with exactly one review POST"
st "$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["event"], d["commit_id"])' "$W/ok/posted.json")" \
   "APPROVE $SHA" "whose event is APPROVE and whose commit_id is the asked-for SHA"
st "$(grep -c 'https://example.test/c2' "$W/ok/posted.json")" 1 "and whose body cites the verdict comment"
st "$(grep -c "Bearer $TOKEN" "$W/ok/tokencopy")" 1 "the POST carried the installation token, from a header file"
st "$(cat "$W/ok/tokenmode")" "-rw-------" "and that header file was mode 600 while it existed"
st "$(calls ok 'gh api repos/o/r/pulls/7$')" 2 "the head was read twice: before the mint and again before the POST"
st "$(calls ok 'curl installation/token')" 1 "the installation token is revoked on exit"
st "$(leftover ok)" 0 "the private directory is gone after a success"
st "$(leaks ok)" 0 "no token, JWT, key or signature text in stdout or stderr after a success"
st "$(grep -c "$TOKEN" "$W/ok/tokencopy")" 1 "(null control: the leak grep does find the token where it really is)"
st "$(grep -c -e "$JWTHEAD" "$W/ok/jwtcopy")" 1 "(null control: and the JWT header, where it really is)"
st "$(grep -c '^app_approve: APPROVED review id=5 state=APPROVED' "$W/ok/out")" 1 "and the read-back line is printed"
st "$(grep -c "$SHA" "$EV/verdict.md")" 1 "(fixture: the evidence dir names the head, so the approval above passed the gate honestly)"

mkcase xtrace open false "$SHA" "$GOOD"
BASHX=1 run xtrace o/r 7 "$SHA"; st $? 0 "under bash -x the approval still runs"
st "$(leaks xtrace)" 0 "and no token, JWT, key or signature text reaches the trace"
st "$(grep -c "$JWTHEAD" "$W/xtrace/jwtcopy")" 1 "(null control: a JWT was signed on that run)"

mkcase moved open false "$OTHER" "$GOOD"
run moved o/r 7 "$SHA"; st $? 1 "REFUSE: the live head moved off the asked-for SHA"
st "$(grep -c 'head moved' "$W/moved/err")" 1 "naming the moved head"
st "$(calls moved curl)" 0 "and nothing was minted or posted"

mkcase late open false "$SHA" "$GOOD"; pr_json open false "$OTHER" > "$W/late/pr2.json"
run late o/r 7 "$SHA"; st $? 1 "REFUSE: the head moved between the mint and the POST"
st "$(calls late 'curl repos/o/r/pulls/7/reviews')" 0 "and no review was posted"
st "$(calls late 'curl installation/token')" 1 "the minted token is revoked after that refusal"
st "$(leftover late)" 0 "and the private directory is gone, token and all"

mkcase merged closed true "$SHA" "$GOOD"
run merged o/r 7 "$SHA"; st $? 1 "REFUSE: a merged pull request, even at its own head with a merge verdict"
st "$(calls merged curl)" 0 "and nothing was minted or posted"

mkcase none open false "$SHA" "[$(comment 1 'An ordinary comment')]"
run none o/r 7 "$SHA"; st $? 1 "REFUSE: no Fix review verdict at all"
st "$(grep -c "no 'Fix review:' verdict" "$W/none/err")" 1 "saying so, not falling through to the SHA comparison"
st "$(calls none curl)" 0 "and nothing was minted or posted"

mkcase stale open false "$SHA" "[$(comment 1 "Fix review: merge $OTHER" "$APPR")]"
run stale o/r 7 "$SHA"; st $? 1 "REFUSE: the merge verdict is for another SHA"
st "$(grep -c "is 'Fix review: merge $OTHER'" "$W/stale/err")" 1 "naming the SHA the verdict is for"

mkcase blocked open false "$SHA" "$GOOD"
printf '[%s]' "$(comment 3 "Fix review: blocked $SHA claims: moved" "$APPR")" > "$W/blocked/c2.json"
run blocked o/r 7 "$SHA"; st $? 1 "REFUSE: a newer blocked verdict, on a later page, overrides an older merge"

mkcase outsider open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" mallory NONE)]"
run outsider o/r 7 "$SHA"; st $? 1 "REFUSE: a merge verdict from an outsider (association NONE)"
st "$(calls outsider curl)" 0 "and nothing was minted or posted"
mkcase contrib open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" mallory CONTRIBUTOR)]"
run contrib o/r 7 "$SHA"; st $? 1 "REFUSE: a merge verdict from a CONTRIBUTOR outside the allowlist"
mkcase owner open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" tvofi OWNER "evidence: $EV")]"
run owner o/r 7 "$SHA"; st $? 1 "REFUSE: a tvofi verdict, the identity decision 0013 retired from verdicts"
st "$(grep -c "no 'Fix review:' verdict" "$W/owner/err")" 1 "read as no App verdict, its OWNER association and evidence notwithstanding"
st "$(calls owner curl)" 0 "and nothing was minted or posted"
mkcase author open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" 'hpo-author[bot]' NONE "evidence: $EV" Bot 331381602)]"
run author o/r 7 "$SHA"; st $? 1 "REFUSE: a verdict as the author App (#1233's defect)"
mkcase usertype open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" COLLABORATOR "evidence: $EV" User)]"
run usertype o/r 7 "$SHA"; st $? 1 "REFUSE: the App's login on a non-Bot user record"
mkcase wrongid open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: $EV" Bot 424242)]"
run wrongid o/r 7 "$SHA"; st $? 1 "REFUSE: the App's login and type under another numeric id"
st "$(calls wrongid curl)" 0 "and nothing was minted or posted"
mkcase retired open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" seat-retired-login COLLABORATOR "evidence: $EV")]"
run retired o/r 7 "$SHA"; st $? 1 "REFUSE: a verdict from the retired seat account is outside the allowlist"
st "$(grep -c "no 'Fix review:' verdict" "$W/retired/err")" 1 "read as no allowlisted verdict, its evidence dir notwithstanding"
st "$(calls retired curl)" 0 "and nothing was minted or posted"
# #2310: a home-relative evidence path resolves against this machine's $HOME
# (here the scratch dir, so $EV is ~/evidence); a missing one is still refused.
RH=$HOME
mkcase evhome open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: ~/evidence")]"
HOME=$W HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} run evhome o/r 7 "$SHA"  # home-ok: HPO_STATE_DIR keeps the seat shim's venv root
st $? 0 "a verdict citing ~/-relative evidence is approved, ~ resolved against \$HOME at read time (#2310)"
mkcase evhomegone open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: ~/no-such-review-dir")]"
HOME=$W HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} run evhomegone o/r 7 "$SHA"  # home-ok: HPO_STATE_DIR keeps the seat shim's venv root
st $? 1 "and one whose ~/-relative evidence does not exist is refused (the null control)"
st "$(calls evhomegone curl)" 0 "and nothing was minted or posted"
mkcase evmissing open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: /tmp/hpo-orch/fixer-identity/no-such-review-dir")]"
run evmissing o/r 7 "$SHA"; st $? 1 "REFUSE: the verdict cites an evidence directory that does not exist"
st "$(grep -c 'is not a directory that exists' "$W/evmissing/err")" 1 "naming the missing directory"
st "$(calls evmissing curl)" 0 "and nothing was minted or posted"
mkdir -p "$W/evnosha-dir"; printf 'a review that names no head at all\n' > "$W/evnosha-dir/notes.md"
mkcase evnosha open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: $W/evnosha-dir")]"
run evnosha o/r 7 "$SHA"; st $? 1 "REFUSE: the evidence directory holds no file naming the head"
st "$(grep -c 'names the head' "$W/evnosha/err")" 1 "naming the exact-sha rule it failed"
st "$(calls evnosha curl)" 0 "and nothing was minted or posted"

# The #1591 hang: a mid-word slash must never start a token, and a token
# that would collapse to the root, or to one path component, is refused
# outright as a second, independent guard. The mutation-proof for this
# whole block is done by REVERTING the fix and re-running this very
# --self-test (see the pull request's Mutation proof / Null control): every
# assertion below runs the real `approve()` codepath through the script
# itself, so it goes red on the revert rather than on a hand-copied
# pipeline that can't.
mkcase midword open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE '(review-1591/). see a/b/')]"
run midword o/r 7 "$SHA"; st $? 1 "REFUSE: '(review-1591/).' and 'a/b/' start no token -- no mid-word slash"
st "$(grep -c 'names no absolute path at all' "$W/midword/err")" 1 "read as citing no path at all, not as citing '/'"
st "$(calls midword curl)" 0 "and nothing was minted or posted"
mkcase bareroot open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'see / for the review')]"
run bareroot o/r 7 "$SHA"; st $? 1 "REFUSE: a bare root surrounded by spaces starts no token either"
st "$(calls bareroot curl)" 0 "and nothing was minted or posted"
mkcase onecomponent open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: /tmp')]"
run onecomponent o/r 7 "$SHA"; st $? 1 "REFUSE: a single path component, even one that exists, is refused outright"
st "$(grep -c 'fewer than two path components' "$W/onecomponent/err")" 1 "naming the component-count rule it failed"
st "$(calls onecomponent curl)" 0 "and nothing was minted or posted"
mkcase evtrail open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: $EV/")]"
run evtrail o/r 7 "$SHA"; st $? 0 "a trailing slash on an otherwise-good evidence path is stripped, not refused"

# Kill: the trailing-slash strip specifically (`s:/*$::`), by checking the
# exact text of the "not a directory" message on a MISSING directory --
# canonicalisation never runs (cd fails first), so this is the one place a
# missing strip is externally visible.
EVGONE="$W/no-such-evtrail-dir"
mkcase evtrailmissing open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: $EVGONE/")]"
run evtrailmissing o/r 7 "$SHA"; st $? 1 "REFUSE: a missing directory cited with a trailing slash"
st "$(grep -cF "$EVGONE is not a directory that exists" "$W/evtrailmissing/err")" 1 \
   "(kills the trailing-slash-strip mutant) the cited path in the message has no trailing slash"
st "$(grep -cF "$EVGONE/ is not a directory that exists" "$W/evtrailmissing/err")" 0 \
   "(null control) that same message never carries a trailing slash either"

# Kill: the opening-paren word-boundary specifically (M3: dropping "(" from
# the boundary class). A source pin backs this up, since a behavioral test
# alone can't distinguish "'(' was removed" from "some other boundary char
# also covers this case by accident".
st "$(sed '/^if \[ "${1:-}" = "--carry" \]; then$/q' "$SELF" | grep -cF 'boundary = r"(?:(?<=[\s([{')" 1 \
   "pin M3: the boundary class still includes '(' -- the common '(evidence: ...)' citation shape needs it"
mkcase parenboundary open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "proof(${EV}) end")]"
run parenboundary o/r 7 "$SHA"; st $? 0 "(kills the paren-boundary mutant, M3) '(' starts a token, ')' is stripped off it"

# Kill: the opening-bracket word-boundary. "[" immediately before "/" must
# start a token (and the matching "]" strips off the end), same as "(" .
mkcase brboundary open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "proof[${EV}] end")]"
run brboundary o/r 7 "$SHA"; st $? 0 "(kills the bracket-boundary mutant) '[' starts a token, ']' is stripped off it"

# Kill: the opening-backtick word-boundary AND the character class that
# excludes backtick from a token's body (so it also terminates one).
BT='`'
mkcase btboundary open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "cite ${BT}${EV}${BT} now")]"
run btboundary o/r 7 "$SHA"; st $? 0 "(kills the backtick-boundary mutant) a backtick starts a token, and ends it"

# Kill: the character class in isolation -- a backtick stuck directly onto
# the end of a real path, no whitespace, must still terminate the token
# there rather than swallow what follows.
mkcase charclass open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: ${EV}${BT}bogus${BT}")]"
run charclass o/r 7 "$SHA"; st $? 0 "(kills the token-character-class mutant) the token stops at the backtick, not after it"

# Kill: the opening-quote word-boundary (a single quote is the "quote"
# case; the trailing one is cleaned up the same way a trailing ')' is).
mkcase qtboundary open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "cite '${EV}' now")]"
run qtboundary o/r 7 "$SHA"; st $? 0 "(kills the quote-boundary mutant) a single quote starts a token too"

# Dot segments and a doubled slash: a token can carry two or more slashes
# IN TEXT and still resolve to the root, or to one component, once `..`,
# `.` and symlinks are interpreted -- the raw-token component count alone
# cannot see that. All three are refused, and none may reach `grep -r`.
# All three raw strings below have two or more "/" characters -- enough to
# pass a component count taken on the TEXT -- but chdir(2) collapses every
# one of them to the filesystem root on a real machine (verified directly,
# not just asserted: `bash -c "cd '<tok>' && pwd -P"` prints `/` for each,
# independent of this self-test). A component-count guard that runs before
# resolution cannot see that; the one in the fix runs after.
mkcase dotparent open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: /tmp/../')]"
run dotparent o/r 7 "$SHA"; st $? 1 "REFUSE: /tmp/../ resolves to the root, however many slashes it typed"
st "$(calls dotparent curl)" 0 "and nothing was minted or posted"
DOTX=$(mktemp -d /tmp/hpo-dotseg.XXXXXX) || exit 2
mkcase dotcomponent open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: $DOTX/../../")]"
run dotcomponent o/r 7 "$SHA"; st $? 1 "REFUSE: <a real component>/../../ collapses to the root too"
st "$(calls dotcomponent curl)" 0 "and nothing was minted or posted"
rm -rf "$DOTX"
mkcase doubleslash open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: /tmp//../')]"
run doubleslash o/r 7 "$SHA"; st $? 1 "REFUSE: a doubled slash alongside a dot-segment still resolves to the root"
st "$(calls doubleslash curl)" 0 "and nothing was minted or posted"

# pin M18: dropping "-P" from the resolution's `pwd -P`. A behavioral test
# is not reliable here (plain `pwd`'s logical name and `pwd -P`'s physical
# one coincide for most inputs -- only a bare symlink citation with no dot
# segment tells them apart, and that's not otherwise part of this suite),
# so this is a straight source pin, same technique as the VERDICT_AUTHORS
# pin above.
st "$(sed '/^if \[ "${1:-}" = "--carry" \]; then$/q' "$SELF" | grep -cF 'cd "$tok" 2>/dev/null && pwd -P')" 1 \
   "pin M18: resolution reads the PHYSICAL directory; \`pwd\` alone can report a symlink's logical name instead"
st "$(sed '/^if \[ "${1:-}" = "--carry" \]; then$/q' "$SELF" | grep -cF 'the filesystem root -- refused as evidence')" 1 \
   "pin: a resolved path that is its own mount point is refused"
if [ -d /System/Volumes/Data ]; then
  mkcase datavol open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: /System/Volumes/Data')]"
  run datavol o/r 7 "$SHA"; st $? 1 "REFUSE: /System/Volumes/Data is a mount point, not evidence"
  st "$(grep -c 'the filesystem root -- refused as evidence' "$W/datavol/err")" 1 \
    "naming the mount-point refusal, not a missing directory"
  st "$(calls datavol curl)" 0 "and nothing was minted or posted"
fi

# `pwd -P` on this shell keeps EXACTLY TWO leading slashes: POSIX carves
# `//foo` out as implementation-defined (unlike three-or-more, which always
# collapse to one), and this shell's `pwd -P` exercises that carve-out --
# `//tmp/../` resolves to `//`, not `/`. Left alone, `//` still passes the
# "at least two path components" glob (`/*/*` matches it, since both `*`s
# can match empty), and `//proc/self` / `//dev/fd` don't match a
# `/proc/*` / `/dev/*` pattern that requires a single leading slash. The
# leading-slash collapse closes all three.
mkcase doubleslashroot open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: //tmp/../')]"
run doubleslashroot o/r 7 "$SHA"; st $? 1 "REFUSE: //tmp/../ resolves to // (not /), and still must be refused"
st "$(calls doubleslashroot curl)" 0 "and nothing was minted or posted"
mkcase doubleslashdev open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: //dev/fd')]"
run doubleslashdev o/r 7 "$SHA"; st $? 1 "REFUSE: //dev/fd must not slip past the /dev refusal and reopen the forgery hole"
st "$(grep -c 'proc, /dev or /sys' "$W/doubleslashdev/err")" 1 "naming the devfs refusal specifically, not just a missing directory"
if [ -d /proc/self ]; then
  mkcase doubleslashproc open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: //proc/self')]"
  run doubleslashproc o/r 7 "$SHA"; st $? 1 "REFUSE: //proc/self must not slip past the /proc refusal either"
  st "$(grep -c 'proc, /dev or /sys' "$W/doubleslashproc/err")" 1 "naming the procfs refusal specifically, where /proc exists"
fi

# procfs/devfs/sysfs: a real, non-empty, two-component directory that
# `grep -r` cannot honestly search, because the grep PROCESS'S OWN open
# files (including its argv) live there and always "contain" the sha.
mkcase procfs open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: /proc/self')]"
run procfs o/r 7 "$SHA"; st $? 1 "REFUSE: /proc/self is never qualifying evidence"
if [ -d /proc/self ]; then
  st "$(grep -c 'proc, /dev or /sys' "$W/procfs/err")" 1 "naming the procfs refusal specifically, where /proc exists"
fi
mkcase devfs open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: /dev/fd')]"
run devfs o/r 7 "$SHA"; st $? 1 "REFUSE: /dev/fd is the same hole under devfs"
st "$(grep -c 'proc, /dev or /sys' "$W/devfs/err")" 1 "naming the devfs refusal specifically"
if [ -d /sys/kernel ]; then
  mkcase sysfs open false "$SHA" "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE 'evidence: /sys/kernel')]"
  run sysfs o/r 7 "$SHA"; st $? 1 "REFUSE: /sys/kernel is the same hole under sysfs"
  st "$(grep -c 'proc, /dev or /sys' "$W/sysfs/err")" 1 "naming the sysfs refusal specifically"
fi

mkcase displace open false "$SHA" \
  "[$(comment 1 "Fix review: blocked $SHA other: bad" "$APPR"),$(comment 2 "Fix review: merge $SHA" mallory NONE)]"
run displace o/r 7 "$SHA"; st $? 1 "REFUSE: an outsider's later merge does not displace an allowlisted blocked"
st "$(grep -c "is 'Fix review: blocked $SHA" "$W/displace/err")" 1 "the allowlisted blocked verdict is the one read"
mkcase notdisplace open false "$SHA" \
  "[$(comment 1 "Fix review: merge $SHA" "$APPR" NONE "evidence: $EV"),$(comment 2 "Fix review: blocked $SHA other: x" mallory NONE)]"
run notdisplace o/r 7 "$SHA"; st $? 0 "an outsider's later blocked does not displace an allowlisted merge either"

mkcase policy open false "$SHA" "$GOOD"; files_json docs/x.md tools/audit/briefs/fixer.md > "$W/policy/files.json"
run policy o/r 7 "$SHA"; st $? 1 "REFUSE: a pull request touching a CODEOWNERS path"
st "$(grep -c 'code-owned paths (tools/audit/briefs/fixer.md)' "$W/policy/err")" 1 "naming the owned path"
st "$(calls policy curl)" 0 "and nothing was minted or posted"
mkcase rootpolicy open false "$SHA" "$GOOD"; files_json CLAUDE.md > "$W/rootpolicy/files.json"
run rootpolicy o/r 7 "$SHA"; st $? 1 "REFUSE: an exact owned file at the root"
mkcase renamed open false "$SHA" "$GOOD"
printf '[{"filename": "docs/moved.md", "status": "renamed", "previous_filename": "CLAUDE.md"}]' > "$W/renamed/files.json"
run renamed o/r 7 "$SHA"; st $? 1 "REFUSE: a rename whose OLD path is owned"
mkcase unowned open false "$SHA" "$GOOD"; files_json tools/audit/briefs/COMMON.md tools/audit/push.sh > "$W/unowned/files.json"
run unowned o/r 7 "$SHA"; st $? 0 "a later owner-less line un-owns: COMMON.md is approvable (last match wins)"
mkcase nocodeowners open false "$SHA" "$GOOD"; : > "$W/nocodeowners/no-codeowners"
run nocodeowners o/r 7 "$SHA"; st $? 1 "REFUSE: CODEOWNERS unreadable at ref=main, failing closed"
st "$(grep -c 'ref=main' "$W/nocodeowners/log")" 1 "and it was asked for at ref=main"
mkcase emptycodeowners open false "$SHA" "$GOOD"
printf '{"encoding": "base64", "content": "%s"}' "$(printf '# comments only\n' | base64 | tr -d '\n')" > "$W/emptycodeowners/codeowners.json"
run emptycodeowners o/r 7 "$SHA"; st $? 1 "REFUSE: a CODEOWNERS holding no rules, failing closed"

mkcase nokey open false "$SHA" "$GOOD"
IDDIR="$W/nokey" run nokey o/r 7 "$SHA"; st $? 1 "REFUSE: the App private key is missing"
st "$(grep -c 'private key missing' "$W/nokey/err")" 1 "failing closed with a clear message"
st "$(wc -l < "$W/nokey/log" | tr -d ' ')" 0 "before any gh, openssl or curl call"

mkcase badid open false "$SHA" "$GOOD"
IDDIR="$W/badid" run badid o/r 7 "$SHA"; st $? 1 "REFUSE: an App id with a non-digit in it"
st "$(grep -c 'digits only' "$W/badid/err")" 1 "refused as malformed, not stripped to digits"
st "$(wc -l < "$W/badid/log" | tr -d ' ')" 0 "before any gh, openssl or curl call"

mkcase shortsha open false "$SHA" "$GOOD"
run shortsha o/r 7 "${SHA:0:7}"; st $? 1 "REFUSE: an abbreviated SHA is not an exact head"
st "$(grep -c 'full 40-hex SHA' "$W/shortsha/err")" 1 "refused as a malformed argument, before any call"

mkcase postfail open false "$SHA" "$GOOD"; : > "$W/postfail/refuse-post"
run postfail o/r 7 "$SHA"; st $? 1 "a refused POST exits non-zero"
st "$(calls postfail 'curl installation/token')" 1 "the token is revoked after the failed POST"
st "$(leftover postfail)" 0 "the private directory is gone after the failed POST"
st "$(grep -c "$TOKEN" "$W/postfail/tokencopy")" 1 "(the token header file did exist during that POST)"
st "$(leaks postfail)" 0 "and no token, JWT, key or signature text reached stdout or stderr"
st "$(calls postfail 'curl repos/o/r/pulls/7/reviews')" 1 "the refused POST was sent exactly once"

# The bounded retry of the GitHub READS (R10-FLY-GH-READ-RETRY). Train 8 died
# on one unretried read of the pull request after a 2667 s CI wait; a read that
# fails in transport, 5xx, 429 or a secondary-rate-limit 403 settles 5/15/45 s
# (app_push.sh's read-back rule) and is read again. Anything else refuses after
# one call, and no write is ever retried.
TRANSPORT='Get "https://api.github.com/repos/o/r/pulls/7": net/http: TLS handshake timeout'
# queue <case> <read> <class> <stderr line>...: an arm's queued failures, each
# entered in the census below with the class the arm needs it to carry.
queue() { local c=$1 r=$2 k=$3 l; shift 3
  for l; do printf '%s\n' "$l" >> "$W/$c/fail-$r"; printf '%s\t%s\t%s\n' "$k" "$c/fail-$r" "$l" >> "$W/census"; done; }
mkcase r502 open false "$SHA" "$GOOD"; queue r502 pulls transient 'gh: Server Error (HTTP 502)'
run r502 o/r 7 "$SHA"; st $? 0 "train 8's shape: a 502 on the pull-request read, then an answer, is approved"
st "$(calls r502 'gh api repos/o/r/pulls/7$')" 3 "the failed read was retried once (2 calls), then the pre-POST re-read (3)"
st "$(grep -c '^sleep 5$' "$W/r502/log")" 1 "after one settle of 5 s"
st "$(grep -c 'read 1/4 of repos/o/r/pulls/7: gh: Server Error (HTTP 502); sleeping 5s' "$W/r502/err")" 1 "and the settle is printed, never implied"
mkcase rtransport open false "$SHA" "$GOOD"; queue rtransport comments transient "$TRANSPORT"
run rtransport o/r 7 "$SHA"; st $? 0 "a transport error on the comments read, then an answer, is approved"
st "$(calls rtransport 'gh api --paginate repos/o/r/issues/7/comments')" 2 "with exactly 2 calls to that read"
mkcase r429 open false "$SHA" "$GOOD"; queue r429 codeowners transient 'gh: API rate limit exceeded (HTTP 429)'
run r429 o/r 7 "$SHA"; st $? 0 "a 429 on the CODEOWNERS read, then an answer, is approved"
st "$(calls r429 'gh api repos/o/r/contents/.github/CODEOWNERS')" 2 "with exactly 2 calls to that read"
mkcase rsecondary open false "$SHA" "$GOOD"
queue rsecondary files transient 'gh: You have exceeded a secondary rate limit. Please wait a few minutes before you try again. (HTTP 403)'
run rsecondary o/r 7 "$SHA"; st $? 0 "a secondary-rate-limit 403 on the files read, then an answer, is approved"
st "$(calls rsecondary 'gh api --paginate repos/o/r/pulls/7/files')" 2 "with exactly 2 calls to that read"
mkcase rlast open false "$SHA" "$GOOD"; queue rlast comments transient 'gh: HTTP 502' 'gh: HTTP 502' 'gh: HTTP 502'
run rlast o/r 7 "$SHA"; st $? 0 "three transient failures and an answer on the fourth read, the budget's last, are approved"
st "$(calls rlast 'gh api --paginate repos/o/r/issues/7/comments')" 4 "with exactly 4 calls to that read"

mkcase r404 open false "$SHA" "$GOOD"; queue r404 pulls refuse 'gh: Not Found (HTTP 404)'
run r404 o/r 7 "$SHA"; st $? 1 "REFUSE: a 404 on the pull-request read"
st "$(calls r404 'gh api repos/o/r/pulls/7$')" 1 "after exactly 1 call: no retry masks a refusal"
st "$(grep -c '^sleep' "$W/r404/log")" 0 "and no settle"
st "$(grep -c 'REFUSE: could not read pull request #7 on o/r: gh: Not Found (HTTP 404)$' "$W/r404/err")" 1 "naming the error gh gave, with no attempt count after one call"
st "$(leftover r404)" 0 "and the read's stderr file is gone"
st "$(calls r404 curl)" 0 "and nothing was minted or posted"
mkcase r403 open false "$SHA" "$GOOD"; queue r403 files refuse 'gh: Resource not accessible by integration (HTTP 403)'
run r403 o/r 7 "$SHA"; st $? 1 "REFUSE: a permission 403 on the files read"
st "$(calls r403 'gh api --paginate repos/o/r/pulls/7/files')" 1 "after exactly 1 call"
mkcase r401 open false "$SHA" "$GOOD"; queue r401 comments refuse 'gh: Bad credentials (HTTP 401)'
run r401 o/r 7 "$SHA"; st $? 1 "REFUSE: a 401 on the comments read"
st "$(calls r401 'gh api --paginate repos/o/r/issues/7/comments')" 1 "after exactly 1 call"
mkcase r422 open false "$SHA" "$GOOD"; queue r422 codeowners refuse 'gh: Validation Failed (HTTP 422)'
run r422 o/r 7 "$SHA"; st $? 1 "REFUSE: a 422 on the CODEOWNERS read"
st "$(calls r422 'gh api repos/o/r/contents/.github/CODEOWNERS')" 1 "after exactly 1 call"
st "$(calls moved 'gh api repos/o/r/pulls/7$')" 1 "a readable but wrong head refuses after exactly 1 read"
st "$(grep -c '^sleep' "$W/moved/log")" 0 "and no settle"
st "$(calls none 'gh api --paginate repos/o/r/issues/7/comments')" 1 "a readable answer with no verdict refuses after exactly 1 read"

# The spent budget: five transient failures queued, so only the budget can stop
# the read at four. A fifth read -- a budget of five, or none -- takes the 504
# and then an answer, and is approved; the census below proves every line is
# transient, so no line of the queue can refuse in the budget's place.
mkcase rspent open false "$SHA" "$GOOD"
queue rspent pulls transient 'gh: Server Error (HTTP 500)' "$TRANSPORT" 'gh: HTTP 502' \
  'gh: Service Unavailable (HTTP 503)' 'gh: Gateway Timeout (HTTP 504)'
run rspent o/r 7 "$SHA"; st $? 1 "REFUSE: four transient failures spend the budget"
st "$(calls rspent 'gh api repos/o/r/pulls/7$')" 4 "after exactly 4 calls"
st "$(cat "$W/rspent/fail-pulls")" 'gh: Gateway Timeout (HTTP 504)' "the fifth queued failure was never read"
st "$(grep '^sleep' "$W/rspent/log" | tr '\n' ' ')" "sleep 5 sleep 15 sleep 45 " "settling 5/15/45 s between them"
st "$(grep -c 'REFUSE: could not read pull request #7 on o/r: gh: Service Unavailable (HTTP 503) (after 4 attempts)$' "$W/rspent/err")" 1 "naming the last error"
st "$(calls rspent curl)" 0 "and nothing was minted or posted"
st "$(leftover rspent)" 0 "and the read's stderr file is gone"
mkcase rmktemp open false "$SHA" "$GOOD"; rmdir "$W/rmktemp/tmp"
run rmktemp o/r 7 "$SHA"; st $? 1 "REFUSE: a read whose stderr file cannot be made"
st "$(grep -c 'REFUSE: could not read pull request #7 on o/r: could not create a temporary file$' "$W/rmktemp/err")" 1 "naming that, not a parse of an empty answer"
st "$(calls rmktemp gh)" 0 "and gh was never called"
mkcase rempty open false "$SHA" "$GOOD"; queue rempty comments refuse ''
run rempty o/r 7 "$SHA"; st $? 1 "REFUSE: a read failing with nothing on stderr"
st "$(calls rempty 'gh api --paginate repos/o/r/issues/7/comments')" 1 "after exactly 1 call"
st "$(grep -c 'REFUSE: could not read the comments on #7: gh failed with nothing on stderr$' "$W/rempty/err")" 1 "saying gh left no error"

# The census: every queued stderr line above goes through the production
# gh_transient, and must carry the class its arm needs -- a retry arm's line
# transient, a refusal arm's line refuse -- so no arm is stopped by a line it
# did not mean (the review's shape: an unclassified fourth line refused where
# the spent budget was meant to). Its precondition: every fail-* file an arm
# made was entered in it, and both classes are populated.
census_bad=0
while IFS=$'\t' read -r k f l; do
  if gh_transient "$(printf '%b' "$l")"; then got=transient; else got=refuse; fi
  [ "$got" = "$k" ] || { echo "     census: $f line '$l' classifies $got, its arm needs $k"; census_bad=$((census_bad + 1)); }
done < "$W/census"
st "$census_bad" 0 "every queued stderr line classifies as its arm needs (production gh_transient)"
st "$(cut -f2 "$W/census" | sort -u | wc -l | tr -d ' ')" "$(ls "$W"/*/fail-* | wc -l | tr -d ' ')" "(the census covers every fail-* file an arm made)"
st "$(cut -f1 "$W/census" | sort -u | tr '\n' ' ')" "refuse transient " "(and holds both classes)"

# A failure over two stderr lines -- a status line, then a line that is not one
# -- is classified on gh's stderr as it came, line by line; the folded GH_ERR
# that the refusal prints puts the status mid-line, where no rule reads it.
mkcase rhint open false "$SHA" "$GOOD"
queue rhint pulls transient 'gh: Server Error (HTTP 502)\nRetry the request in a few minutes.'
run rhint o/r 7 "$SHA"; st $? 0 "a 502 followed by a second stderr line, then an answer, is approved"
st "$(calls rhint 'gh api repos/o/r/pulls/7$')" 3 "after one retry of the pull-request read"

# Every alternative of gh_transient, pinned from both sides: an input it must
# classify transient and a near-miss it must refuse. The alternatives are not
# listed by hand: ALTS derives them from gh_transient's own source -- each
# `|`-separated alternative of each `case` label, and of each single-quoted
# sed/grep pattern -- plus `default`, the fall-through no rule matches, and
# the table below must key exactly that set, each key holding both classes.
# Four design choices are rows: of two status lines the LAST decides (it is
# the response gh read last), and only a whole line is a status line; a status
# decides even beside a transport line; a transport line counts on any line of
# stderr; and a `secondary rate limit` phrase rescues a 403 only, as the whole
# phrase in any case and any inflection (`limits`), and only on the deciding
# status line: not on a line before it, and not on a later hint line.
ALTS=$( { sed -n '/^gh_transient() {/,/^}/p' "$SELF" | grep -v '^ *#' \
  | grep -oE "^ +[^ ()]+\)|(sed|grep) -[a-zA-Z]+ '[^']*'" \
  | sed -E "s/^ +//; s/\)$//; s/^[a-z]+ -[a-zA-Z]+ '(.*)'$/\1/" | tr '|' '\n'; echo default; } | sort -u)
cat > "$W/alts" <<'ALT'
5??	transient	gh: Server Error (HTTP 500)
5??	transient	gh: HTTP 520
5??	transient	gh: Network Connect Timeout Error (HTTP 599)
5??	refuse	gh: Client Closed Request (HTTP 499)
429	transient	gh: API rate limit exceeded (HTTP 429)
429	refuse	gh: Precondition Required (HTTP 428)
429	refuse	gh: Request Header Fields Too Large (HTTP 431)
403	transient	gh: You have exceeded a secondary rate limit. Please wait a few minutes before you try again. (HTTP 403)
403	refuse	gh: Resource not accessible by integration (HTTP 403)
403	transient	gh: You have exceeded a secondary rate limit. (HTTP 403)\nRetry the request in a few minutes.
403	refuse	gh: Resource not accessible by integration (HTTP 403)\nsee the secondary rate limit docs
403	refuse	gh: You have exceeded a secondary rate limit.\ngh: Forbidden (HTTP 403)
secondary rate limit	transient	gh: You have exceeded a Secondary Rate Limit (HTTP 403)
secondary rate limit	transient	gh: Request blocked by secondary rate limits (HTTP 403)
secondary rate limit	refuse	gh: API rate limit exceeded for installation ID 1. (HTTP 403)
secondary rate limit	refuse	gh: secondary rate exceeded (HTTP 403)
secondary rate limit	refuse	gh: secondary limit reached (HTTP 403)
secondary rate limit	refuse	gh: secondary rate limit (HTTP 404)
?*	refuse	gh: Not Found (HTTP 404)
?*	refuse	gh: Bad credentials (HTTP 401)
?*	refuse	gh: Conflict (HTTP 409)
?*	refuse	gh: Validation Failed (HTTP 422)
?*	transient	error connecting to api.github.com
?*	refuse	gh: Not Found (HTTP 404)\nerror connecting to api.github.com
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	transient	gh: HTTP 502
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	transient	gh: Bad Gateway (HTTP 502)
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	transient	gh: Server Error (HTTP 502)\nRetry the request in a few minutes.
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	transient	gh: Not Found (HTTP 404)\ngh: Bad Gateway (HTTP 502)
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	refuse	gh: Bad Gateway (HTTP 502)\ngh: Not Found (HTTP 404)
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	refuse	gh: Bad Gateway (HTTP 502) after 3 pages
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	transient	gh: Bad Gateway (HTTP 502)\ngh: Not Found (HTTP 404) see the docs
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	transient	gh: Bad Gateway (HTTP 502)\nwarning: gh: Not Found (HTTP 404)
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	refuse	warning: gh: Bad Gateway (HTTP 502)
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	refuse	Bad Gateway (HTTP 502)
s/^gh: (.*\()?HTTP ([0-9]{3})\)?$/\2 &/p	refuse	gh: Bad Gateway (HTTP 5020)
^Get "https?://[^"]*": 	transient	Get "https://api.github.com/repos/o/r/pulls/7": net/http: TLS handshake timeout
^Get "https?://[^"]*": 	transient	Get "http://127.0.0.1:1/x": dial tcp 127.0.0.1:1: connect: connection refused
^Get "https?://[^"]*": 	transient	A new release of gh is available: 2.40.0 -> 2.62.0\nGet "https://api.github.com/x": EOF
^Get "https?://[^"]*": 	refuse	post-step: Get "https://api.github.com/x": EOF
^Get "https?://[^"]*": 	refuse	Get "https://api.github.com/x" EOF
^Get "https?://[^"]*": 	refuse	Get https://api.github.com/x: EOF
^Get "https?://[^"]*": 	refuse	Get "ftp://api.github.com/x": EOF
^error connecting to 	transient	error connecting to api.github.com\ncheck your internet connection or https://githubstatus.com
^error connecting to 	refuse	proxy: error connecting to api.github.com
^error connecting to 	refuse	error connecting api.github.com
default	refuse	something gh never says
default	refuse	
default	transient	Get "https://api.github.com/x": EOF
ALT
alt_bad=0; alt_out=0
while IFS=$'\t' read -r a k l; do
  x=$(printf '%b' "$l")
  if gh_transient "$x"; then got=transient; else got=refuse; fi
  [ "$got" = "$k" ] || { echo "     alternative '$a': '$l' classifies $got, want $k"; alt_bad=$((alt_bad + 1)); }
  [ -z "$(gh_transient "$x" 2>&1)" ] || alt_out=$((alt_out + 1))
done < "$W/alts"
st "$alt_bad" 0 "every alternative's inputs and near-misses classify as the table needs (production gh_transient)"
st "$alt_out" 0 "and gh_transient prints nothing on either stream"
# The row above flaked in CI (job 132518925875): there SIGPIPE is ignored, so a
# `printf | grep -q` whose grep left at an early match printed "write error:
# Broken pipe" whenever the writer was still writing. A transient line followed
# by more than a pipe buffer makes that race certain, in both signal regimes.
x="error connecting to api.github.com"$'\n'"$(head -c 200000 /dev/zero | tr '\0' x)"
gh_transient "$x"; st $? 0 "gh_transient: an early transient line in a long stderr is still transient"
st "$( (trap '' PIPE; gh_transient "$x" || echo refuse) 2>&1)" "" "(and with SIGPIPE ignored, as in CI, it prints nothing and still classifies transient)"
st "$(cut -f1 "$W/alts" | sort -u | tr '\n' '|')" "$(printf '%s\n' "$ALTS" | tr '\n' '|')" \
   "(the table keys exactly the alternatives gh_transient's source holds)"
st "$(cut -f1,2 "$W/alts" | sort -u | cut -f1 | uniq -c | awk '$1 != 2' | wc -l | tr -d ' ')" 0 \
   "(and every alternative holds both a transient input and a refused near-miss)"
st "$(printf '%s\n' "$ALTS" | wc -l | tr -d ' ')" 9 "(nine alternatives: four case labels, the sed, the phrase, two transport shapes, the default)"

# The App's JWT read of its installation is a GitHub read too, made by curl:
# its status is read off `-w`, put in gh's shape by curl_get, and classified by
# the same gh_transient. cqueue <case> <class> <exit>\t<status>\t<body>...: an
# arm's queued answers, each entered in the curl census below.
cqueue() { local c=$1 k=$2 l; shift 2
  for l; do printf '%b\n' "$l" >> "$W/$c/curlfail-installation"; printf '%s\t%s\t%b\n' "$k" "$c" "$l" >> "$W/curlcensus"; done; }
mkcase ci502 open false "$SHA" "$GOOD"; cqueue ci502 transient '0\t502\t{"message": "Bad Gateway"}'
run ci502 o/r 7 "$SHA"; st $? 0 "a 502 on the installation read, then an answer, is approved"
st "$(calls ci502 'curl repos/o/r/installation')" 2 "with exactly 2 calls to that read"
st "$(grep -c 'read 1/4 of https://api.github.com/repos/o/r/installation: gh: Bad Gateway (HTTP 502); sleeping 5s' "$W/ci502/err")" 1 "after a printed settle of 5 s"
mkcase citransport open false "$SHA" "$GOOD"; cqueue citransport transient '28\t000\t'
run citransport o/r 7 "$SHA"; st $? 0 "a curl timeout (exit 28) on the installation read, then an answer, is approved"
st "$(calls citransport 'curl repos/o/r/installation')" 2 "with exactly 2 calls to that read"
mkcase ci404 open false "$SHA" "$GOOD"; cqueue ci404 refuse '0\t404\t{"message": "Not Found"}'
run ci404 o/r 7 "$SHA"; st $? 1 "REFUSE: a 404 on the installation read (the App is not installed)"
st "$(calls ci404 'curl repos/o/r/installation')" 1 "after exactly 1 call: no retry masks a refusal"
st "$(grep -c 'REFUSE: the App has no installation on o/r, or its JWT was refused: gh: Not Found (HTTP 404)$' "$W/ci404/err")" 1 "naming the status and message the API gave"
st "$(calls ci404 'curl app/installations')" 0 "and no token was minted"
mkcase ci401 open false "$SHA" "$GOOD"; cqueue ci401 refuse '0\t401\t{"message": "A JSON web token could not be decoded"}'
run ci401 o/r 7 "$SHA"; st $? 1 "REFUSE: a 401 on the installation read (a refused JWT)"
st "$(calls ci401 'curl repos/o/r/installation')" 1 "after exactly 1 call"
mkcase cicert open false "$SHA" "$GOOD"; cqueue cicert refuse '60\t000\t'
run cicert o/r 7 "$SHA"; st $? 1 "REFUSE: a curl failure that is not transport (exit 60, a certificate)"
st "$(calls cicert 'curl repos/o/r/installation')" 1 "after exactly 1 call"
mkcase ci200 open false "$SHA" "$GOOD"; cqueue ci200 answer '0\t200\t{"message": "no id"}'
run ci200 o/r 7 "$SHA"; st $? 1 "REFUSE: an installation read that answers without an id"
st "$(grep -c "REFUSE: the App's installation on o/r answered no id$" "$W/ci200/err")" 1 "judged after the completed read, never retried"
st "$(calls ci200 'curl repos/o/r/installation')" 1 "after exactly 1 call"
mkcase cispent open false "$SHA" "$GOOD"
cqueue cispent transient '0\t500\t{"message": "Server Error"}' '7\t000\t' '0\t502\t' \
  '0\t503\t{"message": "Service Unavailable"}' '0\t504\t'
run cispent o/r 7 "$SHA"; st $? 1 "REFUSE: four transient failures on the installation read spend the budget"
st "$(calls cispent 'curl repos/o/r/installation')" 4 "after exactly 4 calls"
st "$(grep '^sleep' "$W/cispent/log" | tr '\n' ' ')" "sleep 5 sleep 15 sleep 45 " "settling 5/15/45 s between them"
st "$(grep -c 'JWT was refused: gh: Service Unavailable (HTTP 503) (after 4 attempts)$' "$W/cispent/err")" 1 "naming the last error"
st "$(calls cispent 'curl app/installations')" 0 "and no token was minted"
# The curl census: every queued answer above goes through the production
# curl_get against the stub, and its stderr through gh_transient, and must
# carry the class its arm needs (`answer` for a 2xx); its precondition: every
# curlfail file an arm made was entered in it, and all three classes are there.
curl_bad=0; mkdir -p "$W/cc"
while IFS=$'\t' read -r k c rc code body; do
  printf '%s\t%s\t%s\n' "$rc" "$code" "$body" > "$W/cc/curlfail-installation"
  if (export STUB="$W/cc" PATH="$W/bin:$PATH"; curl_get "$API/repos/o/r/installation" >/dev/null 2>"$W/cc/err"); then got=answer
  elif gh_transient "$(cat "$W/cc/err")"; then got=transient; else got=refuse; fi
  [ "$got" = "$k" ] || { echo "     curl census: $c '$rc $code $body' classifies $got, its arm needs $k"; curl_bad=$((curl_bad + 1)); }
done < "$W/curlcensus"
st "$curl_bad" 0 "every queued curl answer classifies as its arm needs (production curl_get and gh_transient)"
st "$(cut -f2 "$W/curlcensus" | sort -u | wc -l | tr -d ' ')" "$(ls "$W"/*/curlfail-installation | grep -vc '/cc/')" "(the census covers every curlfail file an arm made)"
st "$(cut -f1 "$W/curlcensus" | sort -u | tr '\n' ' ')" "answer refuse transient " "(and holds all three classes)"

# Every alternative of curl_get, pinned from both sides through the stub: an
# answer it must put in a retried shape and a near-miss it must not. CALTS
# derives them from curl_get's own source -- each `|` alternative of each
# `case` label -- plus `default`, which holds near-misses only (an exit no
# label names prints curl's stderr alone), and the table must key exactly that.
CALTS=$( { sed -n '/^curl_get() {/,/^}/p' "$SELF" | grep -v '^ *#' | grep -oE "^ +[^ ()]+\)" \
  | sed -E 's/^ +//; s/\)$//' | tr '|' '\n'; echo default; } | sort -u)
cat > "$W/calts" <<'CALT'
0	transient	0	503	{"message": "Service Unavailable"}
0	transient	0	502	
0	refuse	0	404	{"message": "Not Found"}
0	refuse	0	403	{"message": "Resource not accessible by integration"}
0	transient	0	403	{"message": "You have exceeded a secondary rate limit"}
0	refuse	0	301	
6	transient	6	000	
6	refuse	5	000	
7	transient	7	000	
7	refuse	8	000	
28	transient	28	000	
28	refuse	27	000	
35	transient	35	000	
35	refuse	34	000	
52	transient	52	000	
52	refuse	51	000	
55	transient	55	000	
55	refuse	54	000	
56	transient	56	000	
56	transient	56	200	{"id": 9
56	refuse	57	000	
default	refuse	60	000	
default	refuse	22	000	
CALT
calt_bad=0
while IFS=$'\t' read -r a k rc code body; do
  printf '%s\t%s\t%s\n' "$rc" "$code" "$body" > "$W/cc/curlfail-installation"
  if (export STUB="$W/cc" PATH="$W/bin:$PATH"; curl_get "$API/repos/o/r/installation" >/dev/null 2>"$W/cc/err"); then got=answer
  elif gh_transient "$(cat "$W/cc/err")"; then got=transient; else got=refuse; fi
  [ "$got" = "$k" ] || { echo "     curl alternative '$a': '$rc $code $body' classifies $got, want $k"; calt_bad=$((calt_bad + 1)); }
done < "$W/calts"
st "$calt_bad" 0 "every alternative of curl_get classifies as the table needs (production curl_get and gh_transient)"
st "$(cut -f1 "$W/calts" | sort -u | tr '\n' '|')" "$(printf '%s\n' "$CALTS" | tr '\n' '|')" \
   "(the curl table keys exactly the alternatives curl_get's source holds)"
st "$(grep -v '^default' "$W/calts" | cut -f1,2 | sort -u | cut -f1 | uniq -c | awk '$1 != 2' | wc -l | tr -d ' ')" 0 \
   "(and every curl alternative but default holds both a transient input and a refused near-miss)"

# The twin: gh_read.py is this classifier in Python, for merge_train.py and
# record_row.py. Both read the alternatives table above, and must agree on
# every row (the Python twin's own rows are in its own self-test).
twin_bad=0; twin_n=0
while IFS=$'\t' read -r a k l; do
  twin_n=$((twin_n + 1))
  x=$(printf '%b' "$l")
  if gh_transient "$x"; then b=transient; else b=refuse; fi
  if printf '%s' "$x" | python3 "$(dirname -- "$SELF")/../audit/seat/gh_read.py" --classify; then p=transient; else p=refuse; fi
  [ "$b" = "$p" ] || { echo "     twin: '$l' is $b here and $p in gh_read.py"; twin_bad=$((twin_bad + 1)); }
done < "$W/alts"
st "$twin_bad" 0 "gh_read.py's gh_transient agrees with this one on every row of the alternatives table"
st "$twin_n" "$(wc -l < "$W/alts" | tr -d ' ')" "(and read every row)"

mkcase post502 open false "$SHA" "$GOOD"; echo 'curl: (22) The requested URL returned error: 502' > "$W/post502/refuse-post"
run post502 o/r 7 "$SHA"; st $? 1 "a 502 on the review POST refuses: a write is never retried"
st "$(calls post502 'curl repos/o/r/pulls/7/reviews')" 1 "after exactly 1 POST"
st "$(grep -c '^sleep' "$W/post502/log")" 0 "and no settle"

mkcase dry open false "$SHA" "$GOOD"
run dry --dry-run o/r 7 "$SHA"; st $? 0 "--dry-run passes every refusal"
st "$(calls dry curl)" 0 "and makes no curl call: nothing minted, nothing posted"
st "$(calls dry openssl)" 0 "and signs nothing"
st "$(grep -c '^app_approve: DRY-RUN' "$W/dry/out")" 1 "reporting what it would do"
mkcase drypolicy open false "$SHA" "$GOOD"; files_json CLAUDE.md > "$W/drypolicy/files.json"
run drypolicy --dry-run o/r 7 "$SHA"; st $? 1 "--dry-run still refuses what a real run would"

# Decision 0017: `carry` asks origin whether the head is a branch tip of ours.
# Every case from here on that is not about a fork pushes its head as one first
# (a fixture with no remote takes itself as origin); `forkcarry` deletes the
# branch, so the same head is only what a fork's pull ref would hold.
ourcarry() { # <verdict> <head> <main ref>, in the fixture's directory
  git remote get-url origin >/dev/null 2>&1 || git remote add origin .
  git -c push.negotiate=false push -q -f origin "$2:refs/heads/carried-head" >/dev/null 2>&1 || return 2
  bash "$SELF" --carry "$@"
}
forkcarry() { # <verdict> <head>: the clone's fixture, the head on no branch of origin
  ( cd "$W/clone" && { git push -q origin :refs/heads/carried-head :refs/heads/pr7 >/dev/null 2>&1; true; } \
    && bash "$SELF" --carry "$1" "$2" origin/main ) > "$W/carry.out" 2>&1
}
# The carry (#1667). Each refusal is a head the rule must not carry, beside
# the one move it must: a merge from main that left the branch's diff alone.
carried() { ( cd "$W/clone" && ourcarry "$V" "$1" origin/main ) > "$W/carry.out" 2>&1; }
carried "$H_MERGE"; st $? 0 "CARRY: a merge from main that leaves the branch's own diff byte-identical"
carried "$H_CIEMPTY"; st $? 0 "CARRY: a ci: commit that changes nothing"
carried "$H_EVIL"; st $? 1 "NO CARRY: the same merge with one byte of a.txt changed in its resolution (null control)"
st "$(grep -c "not the automatic merge" "$W/carry.out")" 1 "refused as a hand-resolved merge"
carried "$H_OWN"; st $? 1 "NO CARRY: a commit of the branch's own that changes a code line"
st "$(grep -c "own commits ${H_OWN:0:9} change its content" "$W/carry.out")" 1 "refused naming that commit"
# Lever L6 (tvofi, 2026-10-30): a commit of the branch's own that leaves the
# reviewed change as it was carries; before L6 this one refused.
carried "$H_OWNEMPTY"; st $? 0 "CARRY: an empty commit of the branch's own (L6)"
carried "$H_CI"; st $? 1 "NO CARRY: a ci: commit that changes the branch's diff"
st "$(grep -c "outside main's merge-driver files" "$W/carry.out")" 1 "refused as a ci: commit outside the driver files"
carried "$H_CILED"; st $? 0 "CARRY: a bot commit that rewrites only its own merge-driver file"
carried "$H_CIOUT"; st $? 1 "NO CARRY: the same bot subject rewriting a merge-driver file outside its own paths (#3077)"
st "$(grep -c "led.json at $H_CIOUT is not" "$W/carry.out")" 1 "refused naming the driver file"
carried "$H_PIN_BADMSG"; st $? 1 "NO CARRY: the bot's confined additions, under a ci: subject no writer uses"
st "$(grep -c "outside main's merge-driver files" "$W/carry.out")" 1 "refused by the generic ci: guard, not the bot one"
# The narrowing that `bot_paths`' whole-subtree exclusion alone does not give:
# a bot commit may confine itself to the ledger subtree and still be a forged
# rewrite of a row the verdict already reviewed. `carried` runs from `$V`;
# these heads sit on `$V_PINMOD`, which already carries the row being rewritten:
# a rewrite, a deletion, a delete-then-add-of-another-path, and a
# delete-then-readd of the SAME path (the two-commit seam the `cat-file -e`
# guard closes). All four must refuse on the branch's own comparison.
for arm in "$H_PINMOD" "$H_PINDEL" "$H_DELADD" "$H_DELREADD"; do
  ( cd "$W/clone" && ourcarry "$V_PINMOD" "$arm" origin/main ) > "$W/carry.out" 2>&1
  st $? 1 "NO CARRY: the bot's pin commit over a row the branch's own diff already carried"
  st "$(grep -c "the branch's own diff differs" "$W/carry.out")" 1 "refused by the branch's own comparison, not the confinement check"
done
# The guard skips only paths that were on `$V_PINMOD`; a genuinely fresh row is
# still safe to hide, so a bot commit that adds a new path without touching the
# reviewed one still carries -- the positive control that keeps `cat-file -e`
# from over-refusing.
( cd "$W/clone" && ourcarry "$V_PINMOD" "$H_OKADD" origin/main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: a bot commit that only ADDS a fresh row is still new bot content"
# The planted metacharacter arm: without `:(exclude,literal)` this head would
# carry, its glob-named addition silently hiding the rewrite beside it.
( cd "$W/clone" && ourcarry "$V_PINMOD" "$H_PINGLOB" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a path named '*' is not a wildcard, it is one added file"
st "$(grep -c "the branch's own diff differs" "$W/carry.out")" 1 "refused by the branch's own comparison, literal pathspec holding"
# A checkout that lacks the objects (the merge train's #3198 park): the carry
# fetches V and the head by sha from origin before it judges the ancestry. The
# clone is single-branch, so V and the head are on origin but not in it; V is
# kept reachable on refs/test/v so a fetch by sha can serve it, and the head is a
# branch of origin, as decision 0017's whose-head arm asks. A file:// URL, since
# a plain path clones by copying every object.
g push -q origin "$V:refs/test/v" "$H_MERGE:refs/heads/carried-bare"
throwaway_git_clone -q --single-branch --branch main "file://$W/remote.git" "$W/bare_clone" >/dev/null 2>&1
carried_bare() { ( cd "$W/bare_clone" && bash "$SELF" --carry "$1" "$2" origin/main ) > "$W/carry.out" 2>&1; }
st "$(git -C "$W/bare_clone" cat-file -e "$V^{commit}" 2>/dev/null && echo present || echo absent)" absent "the fresh clone lacks the verdict commit"
carried_bare "$V" "$H_MERGE"; st $? 0 "CARRY: V and the head absent from the checkout are fetched, then judged"
st "$(grep -c '^CARRY: yes' "$W/carry.out")" 1 "printing CARRY: yes"
carried_bare "$M1" "$V"; st $? 1 "NO CARRY: a true non-ancestor still reads as one (null control)"
st "$(grep -c "is not an ancestor of" "$W/carry.out")" 1 "naming the ancestry"
carried_bare 0123456789012345678901234567890123456789 "$H_MERGE"; st $? 1 "NO CARRY: an object origin does not have is not judged"
st "$(grep -c "cannot read the ancestry" "$W/carry.out")" 1 "saying it cannot read the ancestry"
st "$(grep -c "is not an ancestor of" "$W/carry.out")" 0 "and not calling it a non-ancestor"
g push -q origin :refs/heads/carried-bare # the fork arms below need the head on no branch
# The relocation (fix review of 97df6851): a hand resolution moves the
# branch's change from charge() to discharge(), whose three lines of context
# are the same, and the header-free comparison alone reads the two as equal.
( R="$W/reloc"; throwaway_git_init "$R" -q -b main && cd "$R" || exit 2
  body='    a = 1\n    b = 2\n    c = 3\n    return limit(a)\n    d = 4\n    e = 5\n    f = 6\n'
  printf "def charge():\n$body\ndef discharge():\n$body" > f.py; git add f.py; git commit -qm m0
  git checkout -qb fix; sed -i.bak '5s/limit(a)/limit(a, safe=True)/' f.py; rm f.py.bak; git commit -qam "fix: guard charge"
  git rev-parse HEAD > ../reloc.v
  git checkout -q main; sed -i.bak '1i\
# header
' f.py; rm f.py.bak; git commit -qam m1
  git checkout -q --detach "$(cat ../reloc.v)"; git merge -q --no-ff --no-edit main >/dev/null
  git show main:f.py > f.py; sed -i.bak '15s/limit(a)/limit(a, safe=True)/' f.py; rm f.py.bak
  git commit -q --amend -a --no-edit; git rev-parse HEAD > ../reloc.h
  ourcarry "$(cat ../reloc.v)" "$(cat ../reloc.h)" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a hand resolution that moves the branch's change to another function with the same context"
st "$(grep -c "not the automatic merge" "$W/carry.out")" 1 "refused as a hand-resolved merge, whatever the diffs compare"
( cd "$W/reloc" || exit 2; git checkout -q --detach "$(cat ../reloc.v)"; git merge -q --no-ff --no-edit "$(cat ../reloc.h)" >/dev/null
  ourcarry "$(cat ../reloc.v)" "$(git rev-parse HEAD)" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a merge of a handed-off head whose own main merge was hand-resolved"
st "$(grep -c "not the automatic merge" "$W/carry.out")" 1 "refused for the handed-off head's own merge, which the outer diffs cannot see"
# The same move as a plain `ci:` commit (fix review of 8bcce59d): no merge,
# so only the ci: guard can refuse it.
( cd "$W/reloc" || exit 2; git checkout -q --detach "$(cat ../reloc.v)"
  git show main~1:f.py > f.py; sed -i.bak '14s/limit(a)/limit(a, safe=True)/' f.py; rm f.py.bak
  git commit -qam "ci: re-record closures"
  ourcarry "$(cat ../reloc.v)" "$(git rev-parse HEAD)" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a ci: commit that moves the branch's change to another function with the same context"
st "$(grep -c "outside main's merge-driver files" "$W/carry.out")" 1 "refused by the ci: guard"
( cd "$W/reloc" || exit 2; git checkout -q --detach "$(cat ../reloc.v)"
  git show main~1:f.py > f.py; sed -i.bak '14s/limit(a)/limit(a, safe=True)/' f.py; rm f.py.bak
  git commit -qam "fix: move the guard"
  ourcarry "$(cat ../reloc.v)" "$(git rev-parse HEAD)" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a commit of the branch's own that moves its change to another function with the same context (L6)"
st "$(grep -c "change its content" "$W/carry.out")" 1 "refused by the re-merge tree check, which the header-free comparison cannot replace"
carried "$H_PIN"; st $? 0 "CARRY: mutation-autofix's ledger commit, inside its own paths (R9-CI-2b)"
carried "$H_PINOUT"; st $? 1 "NO CARRY: the same subject touching one more file outside its paths"
carried "$H_PINELSE"; st $? 1 "NO CARRY: the ledger under another bot's subject, whose paths do not hold it"
carried "$H_CLAIMSOUT"; st $? 1 "NO CARRY: that subject touching a file outside the claim files"
carried "$H_PINSEAT"; st $? 1 "NO CARRY: the ledger commit under the bot's subject but a seat's author (#2059 round 1)"
( cd "$W/clone" && ourcarry "$V_CL" "$H_CLAIMSDROP" origin/main ) >/dev/null 2>&1
st $? 0 "CARRY: remerge_main.sh's inherited-claims commit, only dropping a claim line"
( cd "$W/clone" && ourcarry "$V_CL" "$H_CLAIMSADD" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: the same subject adding a claim line"
H_MERGEPIN=$(pin_commit "$H_MERGE" "ci: pin killed mutants" tests/mutation_ledger/killed_by/b.json)
carried "$H_MERGEPIN"; st $? 0 "CARRY: a merge from main, then the ledger commit it set off (#2024's shape)"
carried "$H_SIDE"; st $? 0 "CARRY: a merge of a side branch whose one commit is empty (L6: no PR line changed)"
g checkout -q -b side2 "$V"; echo side >> "$W/clone/b.txt"; g commit -qam side2; SIDE2=$(g rev-parse HEAD)
H_SIDE2=$(mkmerge "$V" "$SIDE2" "Merge side2 into fix")
carried "$H_SIDE2"; st $? 1 "NO CARRY: a merge of a branch that is not main, its one commit changing a line"
g checkout -q --detach "$V"; g merge -q --no-ff --no-edit -m "octopus" "$M1" "$SIDE" >/dev/null; H_OCTO=$(g rev-parse HEAD)
carried "$H_OCTO"; st $? 1 "NO CARRY: one merge of main and another branch at once"
# A seat merges main into the head and hands that off as a code head, which
# update_pr.sh then merges (#2876, R10-RCA-HEADMOVED): the off-main parent
# carries in turn, or nothing does.
H_HOP=$(mkmerge "$V" "$H_MERGE" "Merge commit into fix")
carried "$H_HOP"; st $? 0 "CARRY: a merge of a handed-off head that is itself a carried main merge (#2876's shape)"
H_HOPEVIL=$(mkmerge "$V" "$H_EVIL" "Merge commit into fix")
carried "$H_HOPEVIL"; st $? 1 "NO CARRY: a merge of a handed-off head whose main merge changed a byte"
carried "$H_REWRITE"; st $? 1 "NO CARRY: a rewritten head, not a descendant of the verdict's"
( cd "$W/clone" && ourcarry "$H_CIEMPTY" "$V" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a head behind the verdict's, the same tree (only the ancestor check refuses it)"
carried "$H_TOUCH"; st $? 0 "CARRY: a merge from main that shifted the branch's hunk and rewrote a merge-driver file"
carried "$H_CTX"; st $? 1 "NO CARRY: a merge from main that changed a context line of the branch's hunk"
( cd "$W/clone" && ourcarry "$V_A" "$H_A" origin/main ) >/dev/null 2>&1
st $? 1 "NO CARRY: a driver the branch gave its own file, since drivers are read at main"
# A merge of the branch's OWN previous head (#2876's shape, R10-REVIEW-CARRY):
# update_pr.sh re-cuts a head this way, and the merge authors no commit. The
# rule that refused it required every merge's second parent to be on main.
( R="$W/recut"; throwaway_git_init "$R" -q -b main && cd "$R" || exit 2
  printf 'one\ntwo\nthree\n' > f.txt; git add f.txt; git commit -qm m0
  git checkout -qb fix; sed -i.bak 's/^two$/TWO/' f.txt; rm f.txt.bak; git commit -qam "fix: own"
  git rev-parse HEAD > ../recut.v
  git checkout -q main; printf 'main\n' > g.txt; git add g.txt; git commit -qm m1
  git checkout -q --detach "$(cat ../recut.v)"; git merge -q --no-ff --no-edit main >/dev/null
  git rev-parse HEAD > ../recut.m
  git commit-tree "$(git rev-parse "$(cat ../recut.m)^{tree}")" -p "$(cat ../recut.v)" \
    -p "$(cat ../recut.m)" -m "Merge commit 'x' into fix" > ../recut.h
  ourcarry "$(cat ../recut.v)" "$(cat ../recut.h)" main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: a re-cut merge of the branch's own previous head (#2876's shape)"
# The claim files, where a driver refusal leaves a human deciding. Only a pure
# union of both parents' lines changes nothing; a line dropped, added or
# rewritten is content no review measured. The driver here refuses loudly, as
# the real one does, so the check also pins that its refusal is not printed
# beside a carry that passed.
R="$W/claims"; throwaway_git_init "$R" -q -b main
( cd "$R" || exit 2
  git config merge.claimnotes.name claims
  git config merge.claimnotes.driver 'sh -c "echo FIXTURE-DRIVER-REFUSED >&2; exit 1"'
  mkdir -p tests/golden
  printf 'tests/golden/claimed_drift.txt merge=claimnotes\n' > .gitattributes
  printf '# note\nc1 # one\nc2 # two\n' > tests/golden/claimed_drift.txt
  git add -A; git commit -qm main0
  git checkout -qb fix
  printf '# note\nc1 # one\nc2 # two\nc3 # three\n' > tests/golden/claimed_drift.txt
  git commit -qam "fix: own"; git rev-parse HEAD > ../claims.v
  git checkout -q main
  printf '# note\nc1 # one\nc2 # two\nc4 # four\n' > tests/golden/claimed_drift.txt
  git commit -qam "main: its own claim" )
VC=$(cat "$W/claims.v")
claim_merge() { # the resolved file as a printf format -> the merge commit
  ( cd "$R" || exit 2
    git checkout -q --detach "$VC"
    git merge -q --no-ff --no-edit main >/dev/null 2>&1 || true
    printf "$1" > tests/golden/claimed_drift.txt
    git add tests/golden/claimed_drift.txt
    git commit -q --no-edit
    git rev-parse HEAD )
}
H_CU=$(claim_merge '# note\nc1 # one\nc2 # two\nc3 # three\nc4 # four\n')
( cd "$R" && ourcarry "$VC" "$H_CU" main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: a claim file resolved to the pure union of both sides"
st "$(grep -c FIXTURE-DRIVER-REFUSED "$W/carry.out")" 0 "with the refusing driver's own words kept out of the carry"
H_CD=$(claim_merge '# note\nc1 # one\nc2 # two\nc3 # three\n')
( cd "$R" && ourcarry "$VC" "$H_CD" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a claim resolution that drops a line"
st "$(grep -c "union of its parents" "$W/carry.out")" 1 "refused as a claim resolution that is not the union"
H_CR=$(claim_merge '# note\nc1 # one\nc2 # two\nc3 # three, reworded\nc4 # four\n')
( cd "$R" && ourcarry "$VC" "$H_CR" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a claim resolution that rewrites a line"
st "$(grep -c "union of its parents" "$W/carry.out")" 1 "refused as a claim resolution that is not the union"
# The real driver (P290): it takes the claim list from the one side that
# changed it, so a claim main cleared stays cleared and the union rule above
# refuses git's own resolution. A merge whose claim file is exactly what main's
# driver writes on (merge base, first parent, second parent) carries; one
# hand-added claim line beside that output does not.
RD="$W/claimdrv"; throwaway_git_init "$RD" -q -b main
( cd "$RD" || exit 2
  git config merge.claimnotes.name claims
  git config merge.claimnotes.driver 'python3 tests/env_drift.py --merge-claim-file %O %A %B %L %P'
  mkdir -p tests/golden
  cp "$(cd "$(dirname "$SELF")/../.." && pwd)/tests/env_drift.py" tests/env_drift.py
  printf 'tests/golden/claimed_drift.txt merge=claimnotes\n' > .gitattributes
  printf '# note\n# claims-for: 1.0.0\nc1 # one\n' > tests/golden/claimed_drift.txt
  git add -A; git commit -qm main0
  git checkout -qb fix
  printf '# note\n# the fix keeps c1\n# claims-for: 1.0.0\nc1 # one\n' > tests/golden/claimed_drift.txt
  git commit -qam "fix: own"; git rev-parse HEAD > ../claimdrv.v
  git checkout -q main
  printf '# note\n# main clears c1\n# claims-for: 1.0.0\n' > tests/golden/claimed_drift.txt
  git commit -qam "main: clears c1" )
VD=$(cat "$W/claimdrv.v")
H_DR=$( cd "$RD" && git checkout -q --detach "$VD" && git merge -q --no-ff --no-edit main >/dev/null 2>&1 \
  && git rev-parse HEAD )
st "$( cd "$RD" && git show "$H_DR:tests/golden/claimed_drift.txt" | grep -c '^c1')" 0 \
  "the fixture's driver resolved the merge, keeping main's cleared claim cleared"
( cd "$RD" && ourcarry "$VD" "$H_DR" main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: a claim file resolved by main's driver, which is not the union"
H_DA=$( cd "$RD" && git checkout -q --detach "$VD" && git merge -q --no-ff --no-edit --no-commit main >/dev/null 2>&1
  printf 'c9 # by hand\n' >> tests/golden/claimed_drift.txt; git add tests/golden/claimed_drift.txt
  git commit -q --no-edit && git rev-parse HEAD )
( cd "$RD" && ourcarry "$VD" "$H_DA" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: the driver's resolution with one hand-added claim line"
st "$(grep -c "union of its parents" "$W/carry.out")" 1 "refused as neither the union nor the driver's output"
# The driver is main's, never the head's: a branch whose own driver writes
# nothing (so its output is the first parent's file) cannot carry a merge that
# dropped main's side of the claim file by hand.
VF=$( cd "$RD" && git checkout -q --detach "$VD" && printf 'import sys\nsys.exit(0)\n' > tests/env_drift.py \
  && git commit -qam "fix: a driver that writes nothing" && git rev-parse HEAD )
H_DF=$( cd "$RD" && git checkout -q --detach "$VF" && git merge -q --no-ff --no-edit --no-commit main >/dev/null 2>&1
  git checkout "$VF" -- tests/golden/claimed_drift.txt; git commit -q --no-edit && git rev-parse HEAD )
( cd "$RD" && ourcarry "$VF" "$H_DF" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: main's side dropped by hand, which only the head's own driver would write"
st "$(grep -c "union of its parents" "$W/carry.out")" 1 "refused on main's driver, not the head's"
# The claim-file twin (#3077 round 1): an own commit after the driver's merge.
H_DROWN=$( cd "$RD" && git checkout -q --detach "$H_DR" && printf 'c9 # own\n' >> tests/golden/claimed_drift.txt \
  && git commit -qam "fix: tidy wording" && git rev-parse HEAD )
( cd "$RD" && ourcarry "$VD" "$H_DROWN" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: a commit of the branch's own that adds a claim line after main's driver resolved the merge"
st "$(grep -c "claimed_drift.txt at $H_DROWN is not" "$W/carry.out")" 1 "refused naming the claim file"
H_DREMPTY=$( cd "$RD" && git checkout -q --detach "$H_DR" && git commit -q --allow-empty -m "fix: nothing" && git rev-parse HEAD )
( cd "$RD" && ourcarry "$VD" "$H_DREMPTY" main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: an empty commit of the branch's own after main's driver resolved the claim file (null control)"
# A clone without the drivers configured (CI's, or a fresh checkout) has
# git's text merge where the driver wrote, so main's own driver is run on the
# two: once for the claim file above, once for a ledger.
( cd "$RD" && git config --remove-section merge.claimnotes && ourcarry "$VD" "$H_DREMPTY" main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: the same in a clone with no claim driver configured, read by main's own driver"
( cd "$RD" && git config merge.claimnotes.name claims \
  && git config merge.claimnotes.driver 'python3 tests/env_drift.py --merge-claim-file %O %A %B %L %P' )
RL="$W/ledgerdrv"; throwaway_git_init "$RL" -q -b main
( cd "$RL" || exit 2
  git config merge.ledgermerge.name ledgers
  git config merge.ledgermerge.driver 'python3 tools/merge/ledger_merge.py --merge %O %A %B %L %P'
  mkdir -p tests tools/merge
  cp "$(cd "$(dirname "$SELF")/../.." && pwd)/tools/merge/ledger_merge.py" tools/merge/ledger_merge.py
  printf 'tests/structure_budgets.json merge=ledgermerge\n' > .gitattributes
  printf '{\n  "a": 1,\n  "b": 1\n}\n' > tests/structure_budgets.json
  git add -A; git commit -qm main0
  git checkout -qb fix; sed -i.bak 's/"a": 1/"a": 2/' tests/structure_budgets.json; rm -f tests/*.bak
  git commit -qam "fix: own"; git rev-parse HEAD > ../ledgerdrv.v
  git checkout -q main; sed -i.bak 's/"b": 1/"b": 3/' tests/structure_budgets.json; rm -f tests/*.bak; git commit -qam "main: b"
  git checkout -q --detach "$(cat ../ledgerdrv.v)"; git merge -q --no-ff --no-edit main >/dev/null 2>&1
  git commit -q --allow-empty -m "fix: nothing"; git rev-parse HEAD > ../ledgerdrv.h
  sed -i.bak 's/"b": 3/"b": 4/' tests/structure_budgets.json; rm -f tests/*.bak; git commit -qam "fix: tidy wording"
  git rev-parse HEAD > ../ledgerdrv.x; git config --remove-section merge.ledgermerge ) || exit 2
VL=$(cat "$W/ledgerdrv.v"); HL=$(cat "$W/ledgerdrv.h"); HLX=$(cat "$W/ledgerdrv.x")
st "$( cd "$RL" && git show "$HL:tests/structure_budgets.json" | tr -d ' \n')" '{"a":2,"b":3}' \
  "the fixture's ledger driver resolved the merge both sides changed"
( cd "$RL" && ourcarry "$VL" "$HL" main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: a ledger main's driver resolved, in a clone with no ledger driver configured"
( cd "$RL" && ourcarry "$VL" "$HLX" main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: the same ledger with one value then changed by a commit of the branch's own"
st "$(grep -c "structure_budgets.json at $HLX is not" "$W/carry.out")" 1 "refused naming the ledger"
# The delivery row (P123): delivery_row.sh commit_row's subject, author and
# one path, for an add and an edit; each refusal names its commit.
TV=70032254+tvofi@users.noreply.github.com
rowc() { # base N author subject-N path... -> sha: the row commit's shape, varied by one field
  local b=$1 n=$2 ae=$3 sn=$4; shift 4; g checkout -q --detach "$b"
  for f in "$@"; do mkdir -p "$W/clone/$(dirname "$f")"; echo "row $n" >> "$W/clone/$f"; g add "$f"; done
  GIT_AUTHOR_EMAIL=$ae GIT_COMMITTER_EMAIL=$ae g commit -qm "record: the delivery row for #$sn"; g rev-parse HEAD
}
H_ROWADD=$(rowc "$V" 7 "$TV" 7 dev/programme/delivery/7.md)
carried "$H_ROWADD"; st $? 0 "CARRY: the verdict head plus its delivery-row add"
carried "$V"; st $? 0 "CARRY: the verdict head itself, no commit after it (null control)"
H_ROWEDIT=$(rowc "$H_ROWADD" 7 "$TV" 7 dev/programme/delivery/7.md)
( cd "$W/clone" && ourcarry "$H_ROWADD" "$H_ROWEDIT" origin/main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: a verdict head holding its row plus a row-edit commit"
carried "$H_ROWEDIT"; st $? 0 "CARRY: the add and the edit in one range"
H_ROWMORE=$(rowc "$V" 7 "$TV" 7 dev/programme/delivery/7.md b.txt)
carried "$H_ROWMORE"; st $? 1 "NO CARRY: a row-subject commit that also touches one other file"
st "$(grep -c "^CARRY: no $V -> $H_ROWMORE: $H_ROWMORE is a commit under" "$W/carry.out")" 1 "refused naming that commit"
H_ROWSEAT=$(rowc "$V" 7 seat@users.noreply.github.com 7 dev/programme/delivery/7.md)
carried "$H_ROWSEAT"; st $? 1 "NO CARRY: a row commit authored by anyone but tvofi"
st "$(grep -c "$H_ROWSEAT is authored by seat@" "$W/carry.out")" 1 "refused naming that commit and its author"
H_ROWX=$(rowc "$V" 8 "$TV" 7 dev/programme/delivery/8.md)
carried "$H_ROWX"; st $? 1 "NO CARRY: a row commit for #7 writing another pull request's row"
st "$(grep -c "$H_ROWX is a commit under" "$W/carry.out")" 1 "refused on the path its subject binds"
H_TESTLINE=$(pin_commit "$H_ROWADD" "fix: one test line" tests/t_x.py)
carried "$H_TESTLINE"; st $? 1 "NO CARRY: an ordinary commit changing one test line after the row"
st "$(grep -c "own commits ${H_TESTLINE:0:9} change its content" "$W/carry.out")" 1 "refused naming that commit"
H_BUDGET=$(pin_commit "$H_ROWADD" "fix: one budget value" tests/structure_budgets.json)
carried "$H_BUDGET"; st $? 1 "NO CARRY: an ordinary commit changing one budget value after the row"
st "$(grep -c "own commits ${H_BUDGET:0:9} change its content" "$W/carry.out")" 1 "refused naming that commit"
# The driver files' end state (#3077 round 1): the comparisons above leave
# main's merge-driver files out, so what they hold at the head is read on its
# own -- git's automatic merge of the reviewed head onto main, main's driver
# output on the two, or what a carried bot commit wrote -- whoever wrote the
# commit: a branch's own, a `ci:` subject, or a merge's resolution.
H_OWNLED=$(pin_commit "$H_ROWADD" "fix: tidy wording" led.json)
carried "$H_OWNLED"; st $? 1 "NO CARRY: a commit of the branch's own that edits a merge-driver file (a budget raise)"
st "$(grep -c "led.json at $H_OWNLED is not" "$W/carry.out")" 1 "refused naming the driver file"
H_CITIDY=$(AUTHOR_EMAIL=seat@e pin_commit "$V" "ci: tidy" led.json)
carried "$H_CITIDY"; st $? 1 "NO CARRY: a ci: subject by a seat that edits a merge-driver file"
st "$(grep -c "led.json at $H_CITIDY is not" "$W/carry.out")" 1 "refused naming the driver file"
H_MERGELED=$(g checkout -q --detach "$V"; g merge -q --no-ff --no-edit -m "Merge origin/main into fix" "$M1" >/dev/null
  echo k >> "$W/clone/led.json"; g commit -q --amend -a --no-edit; g rev-parse HEAD)
carried "$H_MERGELED"; st $? 1 "NO CARRY: a merge from main whose merge-driver file is resolved by hand"
st "$(grep -c "led.json at $H_MERGELED is not" "$W/carry.out")" 1 "refused naming the driver file"
H_AFTERBOT=$(pin_commit "$H_CILED" "fix: after the bot" tests/closures.json)
carried "$H_AFTERBOT"; st $? 1 "NO CARRY: a commit of the branch's own that edits the driver file a carried bot commit wrote"
st "$(grep -c "closures.json at $H_AFTERBOT is not" "$W/carry.out")" 1 "refused naming the driver file"
g checkout -q --detach "$H_CILED"; g commit -q --allow-empty -m "fix: nothing after the bot"; H_BOTEMPTY=$(g rev-parse HEAD)
carried "$H_BOTEMPTY"; st $? 0 "CARRY: an empty commit of the branch's own after a carried bot commit's driver-file write (null control)"
g checkout -q --detach "$H_MERGE"; g commit -q --allow-empty -m "fix: nothing after the merge"; H_MERGEEMPTY=$(g rev-parse HEAD)
carried "$H_MERGEEMPTY"; st $? 0 "CARRY: an empty commit of the branch's own after a merge from main (null control)"
# L6: a revert and its re-apply around an absorb of main has the reviewed
# change's patch at the new head; one that re-applies a different line does not.
g checkout -q --detach "$V"; g revert --no-edit HEAD >/dev/null; _rv=$(g rev-parse HEAD)
_rvm=$(mkmerge "$_rv" "$M1" "Merge origin/main into fix")
g checkout -q --detach "$_rvm"; g revert --no-edit "$_rv" >/dev/null; H_REAPPLY=$(g rev-parse HEAD)
carried "$H_REAPPLY"; st $? 0 "CARRY: a revert, an absorb of main and the re-apply (L6)"
g checkout -q --detach "$_rvm"; ed1 's/^5$/FIVE/' a.txt; ed1 's/^l1$/L1/' led.json; g commit -qam "fix: re-apply, differently"; H_REAPPLYX=$(g rev-parse HEAD)
carried "$H_REAPPLYX"; st $? 1 "NO CARRY: the same with a re-apply one byte away"
# P17: a context-only difference main made carries in a *.md file, never in
# code; the +/- lines and the context count still compare.
( R="$W/mdctx"; throwaway_git_init "$R" -q -b main && cd "$R" || exit 2
  seq -f 'p%g' 1 12 > doc.md; seq -f 'x = %g' 1 12 > f.py; seq -f 'q%g' 1 12 > top.md
  git add -A; git commit -qm m0
  git checkout -qb fix; sed -i.bak -e 's/^p6$/P6/' -e 's/^p9$/P9/' doc.md; sed -i.bak 's/^x = 6$/x = 66/' f.py
  sed -i.bak 's/^q2$/Q2/' top.md; rm -f ./*.bak; git commit -qam "fix: own"; git rev-parse HEAD > ../md.v
  side() { git checkout -q main; git checkout -q -B "m$1"; sed -i.bak "$2" "$3"; rm -f ./*.bak; git commit -qam "main $1"
    git checkout -q --detach "$(cat ../md.v)"; git merge -q --no-ff --no-edit "m$1" >/dev/null; git rev-parse HEAD > "../md.$1"; }
  side ctx 's/^p4$/p4 reworded/' doc.md
  side py 's/^x = 4$/x = 44/' f.py
  side plus 's/^p6$/P6/' doc.md
  side count '1i\
q0
' top.md ) || exit 2
mdcarry() { ( cd "$W/mdctx" && git branch -qf main "m$1" && ourcarry "$(cat ../md.v)" "$(cat "../md.$1")" main ) > "$W/carry.out" 2>&1; }
mdcarry ctx; st $? 0 "CARRY: main rewrote a context line beside the branch's lines in a .md file (P17)"
mdcarry py; st $? 1 "NO CARRY: the same context rewrite in a .py file (code stays strict)"
st "$(grep -c "the branch's own diff differs" "$W/carry.out")" 1 "refused by the branch's own comparison"
mdcarry plus; st $? 1 "NO CARRY: a .md file where main made one of the branch's + lines its own"
mdcarry count; st $? 1 "NO CARRY: a .md hunk whose context count main changed"
EVV="$W/ev-v"; mkdir -p "$EVV"; printf 'fix review at head %s\n' "$V" > "$EVV/verdict.md"
CARRYV="[$(comment 2 "Fix review: merge $V" "$APPR" NONE "evidence: $EVV")]"
setpr "$H_MERGE"; mkcase carry open false "$H_MERGE" "$CARRYV"
run carry o/r 7 "$H_MERGE"; st $? 0 "a merge verdict at V is approved at a head it carries to"
st "$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["commit_id"], "(#1667)" in d["body"])' "$W/carry/posted.json")" \
   "$H_MERGE True" "at the live head, and the review says it was carried"
st "$(grep -c "^app_approve: CARRY $V -> $H_MERGE" "$W/carry/out")" 1 "printing the carry it relied on"
# R10-TRAIN-MERGE-LOOP-2: the carry's fetch rides git's own transient stderr
# out on gh_read.py's git_transient, the rule merge_train.py's fetches use, and
# refuses a rejection at once (the null control) and a spent budget with its count.
GIT502="fatal: unable to access 'https://github.com/o/r/': The requested URL returned error: 502"
setpr "$H_MERGE"; mkcase carryflaky open false "$H_MERGE" "$CARRYV"; printf '%s\n' "$GIT502" > "$W/carryflaky/gitfail"
run carryflaky o/r 7 "$H_MERGE"; st $? 0 "a carry whose first fetch failed with git's 502 is fetched again and approved"
st "$(grep -c '^git fetch$' "$W/carryflaky/log") $(grep -c '^sleep ' "$W/carryflaky/log")" "1 1" "after one transient failure and one settle"
mkcase carryrej open false "$H_MERGE" "$CARRYV"; printf '%s\n' "fatal: couldn't find remote ref refs/pull/7/head" > "$W/carryrej/gitfail"
run carryrej o/r 7 "$H_MERGE"; st $? 1 "REFUSE: a carry fetch git rejected is not fetched again (null control)"
st "$(grep -c '^sleep ' "$W/carryrej/log") $(grep -c 'fetching main and the head to test a carry failed' "$W/carryrej/err")" "0 1" "at once, with no settle"
mkcase carryspent open false "$H_MERGE" "$CARRYV"; printf '%s\n' "$GIT502" "$GIT502" "$GIT502" "$GIT502" "$GIT502" > "$W/carryspent/gitfail"
run carryspent o/r 7 "$H_MERGE"; st $? 1 "REFUSE: a carry fetch still failing transiently when the read budget is spent"
st "$(grep -c '^git fetch$' "$W/carryspent/log") $(grep -c 'after 4 attempts' "$W/carryspent/err")" "4 1" "after 4 fetches, naming the count"
setpr "$H_EVIL"; mkcase nocarry open false "$H_EVIL" "$CARRYV"
run nocarry o/r 7 "$H_EVIL"; st $? 1 "REFUSE: the verdict at V does not carry to a head one byte away (null control)"
st "$(grep -c "does not carry" "$W/nocarry/err")" 1 "saying why"
st "$(calls nocarry curl)" 0 "and nothing was minted or posted"
setpr "$H_MERGE"; mkcase carryev open false "$H_MERGE" "[$(comment 2 "Fix review: merge $V" "$APPR" NONE "evidence: $W/evnosha-dir")]"
run carryev o/r 7 "$H_MERGE"; st $? 1 "REFUSE: a carried verdict whose evidence names neither head"

# Decision 0017: a head that is no branch tip of origin is a fork's. The same
# commits that carry on a head of ours refuse there, and the automatic merge of
# main carries both ways.
M0=$(g rev-list --max-parents=0 main | head -1)
g checkout -q --detach "$M0"; ed1 's/^5$/five/' a.txt; g commit -qam "fix: a fork's own"; V_F=$(g rev-parse HEAD)
H_FMERGE=$(mkmerge "$V_F" "$M1" "Merge main into fork")
forkcarry "$V_F" "$H_FMERGE"; st $? 0 "CARRY on a fork head: the automatic merge of main"
( cd "$W/clone" && ourcarry "$V_F" "$H_FMERGE" origin/main ) > "$W/carry.out" 2>&1; st $? 0 "... and on a head of ours (null control)"
for arm in "$H_CILED:a closures bot commit" "$H_PIN:a ledger bot commit" "$H_OWNEMPTY:an empty commit of the branch's own" "$H_CIEMPTY:an empty ci: commit" "$H_ROWADD:a delivery-row commit"; do
  ( cd "$W/clone" && ourcarry "$V" "${arm%%:*}" origin/main ) > "$W/carry.out" 2>&1; st $? 0 "CARRY on a head of ours: ${arm#*:}"
  forkcarry "$V" "${arm%%:*}"; st $? 1 "NO CARRY on a fork head: ${arm#*:}"
  st "$(grep -c "no branch tip of origin: there only an automatic merge of main carries" "$W/carry.out")" 1 "refused as a commit on a head that is not ours"
done
# Item 21: V wrote a merge-driver file (led.json), so its main merge holds
# other bytes there than main does. Ours: reviewed content, carried. A fork's:
# a merge commit is where a budget raise would hide.
forkcarry "$V" "$H_MERGE"; st $? 1 "NO CARRY on a fork head: a main merge whose merge-driver file is not main's"
st "$(grep -c "leaves the merge-driver file led.json other than main's" "$W/carry.out")" 1 "refused naming the driver file"
g checkout -q --detach "$V_F"; g commit -q --allow-empty -m side-f; SIDE_F=$(g rev-parse HEAD)
forkcarry "$V_F" "$(mkmerge "$V_F" "$SIDE_F" "Merge side into fork")"; st $? 1 "NO CARRY on a fork head: a merge of a branch that is not main"
# A merge neither of whose parents is main's has no main side to hold the driver
# files to: the reviewed head merged with its own ancestor, built by plumbing.
g checkout -q --detach "$V_F"; echo y >> "$W/clone/b.txt"; g commit -qam "fix: a fork's second"; V_G=$(g rev-parse HEAD)
H_SELF=$(g commit-tree -p "$V_G" -p "$V_F" -m "Merge an ancestor" "$V_G^{tree}")
forkcarry "$V_G" "$H_SELF"; st $? 1 "NO CARRY on a fork head: a merge that is not of main, though it adds no commit"
st "$(grep -c "merges a commit that is not main's" "$W/carry.out")" 1 "refused as a merge with no main side"
mkdir -p "$W/lsfail"
printf '#!/bin/bash\n[ "$1" = ls-remote ] && { echo "fatal: repository not found" >&2; exit 128; }\nexec "%s" "$@"\n' "$REAL_GIT" > "$W/lsfail/git"; chmod +x "$W/lsfail/git"
( cd "$W/clone" && PATH="$W/lsfail:$PATH" bash "$SELF" --carry "$V_F" "$H_FMERGE" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: origin's branch heads unreadable, even for an automatic merge of main (fail closed)"
st "$(grep -c "could not be listed" "$W/carry.out")" 1 "saying the heads could not be listed"
# origin lists thousands of branch heads (7933 on 2026-11-14). A match that
# stops reading early -- `printf | grep -q` under pipefail -- kills its writer
# with SIGPIPE, and the pipeline's 141 read a head of ours as a fork's. The
# stub answers with the head FIRST and 20000 heads after it, more than any pipe
# buffer holds, so an early-exit reader fails here every time.
mkdir -p "$W/lsbig"
{ printf '%s\trefs/heads/carried-head\n' "$H_CILED"
  i=0; while [ "$i" -lt 20000 ]; do printf '%040d\trefs/heads/filler-%d\n' "$i" "$i"; i=$((i + 1)); done; } > "$W/lsbig/ours"
tail -n +2 "$W/lsbig/ours" > "$W/lsbig/fork"
for f in ours fork; do
  mkdir -p "$W/lsbig/$f.bin"
  printf '#!/bin/bash\n[ "$1" = ls-remote ] && { cat "%s"; exit 0; }\nexec "%s" "$@"\n' "$W/lsbig/$f" "$REAL_GIT" > "$W/lsbig/$f.bin/git"
  chmod +x "$W/lsbig/$f.bin/git"
done
( cd "$W/clone" && PATH="$W/lsbig/ours.bin:$PATH" bash "$SELF" --carry "$V" "$H_CILED" origin/main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY on a head of ours listed first among 20001 branch heads of origin"
( cd "$W/clone" && PATH="$W/lsbig/fork.bin:$PATH" bash "$SELF" --carry "$V" "$H_CILED" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: the same 20000 heads without it (null control)"
st "$(grep -c "no branch tip of origin" "$W/carry.out")" 1 "refused as a head that is not ours"
EVF="$W/ev-f"; mkdir -p "$EVF"; printf 'fix review at head %s\n' "$V" > "$EVF/verdict.md"
CARRYF="[$(comment 2 "Fix review: merge $V" "$APPR" NONE "evidence: $EVF")]"
setpr "$H_CILED"; mkcase botours open false "$H_CILED" "$CARRYF"
run botours o/r 7 "$H_CILED"; st $? 0 "a verdict at V is approved at a bot commit's head when the pull request's head is a branch of ours"
forkpr "$H_CILED"; mkcase botfork open false "$H_CILED" "$CARRYF"
run botfork o/r 7 "$H_CILED"; st $? 1 "REFUSE: the same head when it is only refs/pull/7/head (a fork's)"
st "$(grep -c "no branch tip of origin" "$W/botfork/err")" 1 "saying why"
st "$(calls botfork curl)" 0 "and nothing was minted or posted"

# R12-DESIGN-REVIEW-READINESS: closures_recorded glob expansion, bot rewrite,
# bare ci: refusal, and non-empty OID checks (dr-12).
g checkout -q main
printf 'tests/closures_recorded/** merge=ledgermerge\n' >> "$W/clone/.gitattributes"
mkdir -p "$W/clone/tests/closures_recorded/tests"
printf '{"files": ["a.py"]}\n' > "$W/clone/tests/closures_recorded/tests/golden.py.json"
g add .gitattributes tests/closures_recorded/tests/golden.py.json
g commit -qm "main: add closures_recorded driver"
g push -q origin HEAD:refs/heads/main
g checkout -q -b fix/closures main
echo "c" > "$W/clone/cl_code.txt"; g add cl_code.txt; g commit -qm "fix: code"
V_CL=$(g rev-parse HEAD)
# 1. Genuine ci: re-record closures rewriting existing golden.py.json -> CARRY
printf '{"files": ["a.py", "b.py"]}\n' > "$W/clone/tests/closures_recorded/tests/golden.py.json"
g add tests/closures_recorded/tests/golden.py.json
GIT_AUTHOR_NAME="github-actions[bot]" GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com" \
  GIT_COMMITTER_NAME="github-actions[bot]" GIT_COMMITTER_EMAIL="41898282+github-actions[bot]@users.noreply.github.com" \
  g commit -qm "ci: re-record closures"
H_CL_OK=$(g rev-parse HEAD)
g push -qf origin "$H_CL_OK:refs/heads/carried-head"
( cd "$W/clone" && bash "$SELF" --carry "$V_CL" "$H_CL_OK" origin/main ) > "$W/carry.out" 2>&1
st $? 0 "CARRY: genuine ci: re-record closures rewriting tests/closures_recorded/tests/golden.py.json"
# 2. Bare ci: rewriting tests/closures_recorded/tests/golden.py.json -> REFUSE
g checkout -q --detach "$V_CL"
printf '{"files": ["spoof.py"]}\n' > "$W/clone/tests/closures_recorded/tests/golden.py.json"
g add tests/closures_recorded/tests/golden.py.json
g commit -qm "ci: spoof"
H_CL_BARE=$(g rev-parse HEAD)
g push -qf origin "$H_CL_BARE:refs/heads/carried-head"
( cd "$W/clone" && bash "$SELF" --carry "$V_CL" "$H_CL_BARE" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: bare ci: rewriting tests/closures_recorded/tests/golden.py.json (dr-12)"
# 3. Bare ci: deleting tests/closures_recorded/tests/golden.py.json -> REFUSE (no empty OID bypass)
g checkout -q --detach "$V_CL"
g rm -q tests/closures_recorded/tests/golden.py.json
g commit -qm "ci: delete closure"
H_CL_DEL=$(g rev-parse HEAD)
g push -qf origin "$H_CL_DEL:refs/heads/carried-head"
( cd "$W/clone" && bash "$SELF" --carry "$V_CL" "$H_CL_DEL" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: bare ci: deleting tests/closures_recorded/tests/golden.py.json (dr-12 :512)"
# 4. Genuine ci: re-record closures deleting golden.py.json -> REFUSE (no empty OID bypass at :524)
g checkout -q --detach "$V_CL"
g rm -q tests/closures_recorded/tests/golden.py.json
GIT_AUTHOR_NAME="github-actions[bot]" GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com" \
  GIT_COMMITTER_NAME="github-actions[bot]" GIT_COMMITTER_EMAIL="41898282+github-actions[bot]@users.noreply.github.com" \
  g commit -qm "ci: re-record closures"
H_CL_BOTDEL=$(g rev-parse HEAD)
g push -qf origin "$H_CL_BOTDEL:refs/heads/carried-head"
( cd "$W/clone" && bash "$SELF" --carry "$V_CL" "$H_CL_BOTDEL" origin/main ) > "$W/carry.out" 2>&1
st $? 1 "NO CARRY: missing/deleted path equality at :524 refuses (dr-12)"

echo "app_approve self-test: $N checks, $FAILS failed"
[ "$FAILS" -eq 0 ]
