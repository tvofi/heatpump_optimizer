#!/bin/bash
# bus.sh -- git refs as the programme's message bus (round-9 process review
# item 9, adopted by tvofi 2026-10-01). Seats publish on refs; the orchestrator
# watches them; the coordinator is left to start seats and handle blocks.
#
#   bus.sh push-verdict <pr> <VERDICT.md> <evidence dir>       (reviewer)
#   bus.sh watch [--once] [--post] [--every <seconds>]          (orchestrator)
#   bus.sh dispatch <pr> <head> <reviewer> [--reviewed-head <sha>] [--nonce N] [--model M] [--past-three <reason>]
#                   [--harness <path> | --harness-file <file>]
#   bus.sh dispatch-handoff <topic> <handoff-sha> <reviewer> [--model M]   (a reviewer at the handoff, before the PR opens)
#   bus.sh rekey <topic> <pr>                                   (open_pr.sh: the topic's dispatch becomes the PR's)
#   bus.sh push-design <topic> <design.md>                      (designer)
#   bus.sh push-design-verdict <topic> <verdict.md>             (design reviewer)
#   bus.sh confirm <pr> <review commit>                         (orchestrator)
#   bus.sh post <pr>                                            (orchestrator)
#   bus.sh adopt <pr> <comment id>                              (dispatch seat: an outside contributor's verdict, decision 0017)
#   bus.sh orphans [--min-age-h N] [--no-body] [--no-ancestry] [--no-content]
#   bus.sh --self-test
#
# THE REFS. `handoff/<topic>` is a fixer's code head; `handoff-body/<topic>` its
# body (`body_push.sh`); `review/<pr>` a reviewer's proposed verdicts;
# `verdict/<pr>` the verdicts the orchestrator confirmed and signed. Both
# verdict families are append-only like a body ref: each push adds one commit
# whose tree is VERDICT.md plus the evidence directory under `evidence/`, its
# parent the previous tip. That tip is the sha `git ls-remote` answered for the
# ref, never FETCH_HEAD, which is per-worktree state any other fetch in the
# checkout may overwrite (see append_commit). So a later round never needs a
# force-push. The two design steps (decision 0014)
# write the same way: `design/<topic>` is the designer's note (design.md) and
# `design-verdict/<topic>` the design reviewer's verdict (verdict.md), topic the
# roster group's id; the verdict names the design tip it judged. A
# crossed-out verdict stays in the ref's history; only the tip is posted.
#
# THE ORDERING. `dispatch` REFUSES TO MINT a nonce for a head whose
# `review_carry.py <reviewed-head> <head>` answers CARRY. That means no
# branch-authored commit since the head the caller names with --reviewed-head.
# For that refusal the latest verdict at that head on verdict/<pr> must also be merge (tvofi,
# 2026-10-27: "if there are no code changes, the previous review can be
# carried"; a blocked one carries nothing, P348). The refusal is what makes the ruling
# mechanical rather than a judgement a seat can talk itself out of; a
# `--nonce` re-record mints nothing and is left alone.
# `orphans` is the handoff family's level-triggered obligation, which `watch`
# only ever reports once. A `handoff/<t>` whose `handoff-body/<t>` ref exists
# owed a pull request (`open_pr.sh` fetches both and fails without the body).
# The exception is a topic that topic_grammar.py's `owes_pr` names a seat's or a
# state ref's return (counted `no-pr-owed`). A ref that owes a pull request is
# reported in one of four states. IN
# FLIGHT: its tip is younger than --min-age-h hours (default 2), a lane's own
# push, silently counted, never a line. STRANDED: no `fix/<t>` or `fix/<t>-pr`
# head carries the tip, and `ledger.py landed` (the one classifier, which the
# relay's level shares) finds neither its commits inside `main` and the live `fix/*` heads (merges
# with no resolution of their own aside) nor its change on main. SUPERSEDED:
# flagged by that ancestry test, but main carries the change: the patch applies
# to main reversed and not forward, or every file it touches is on main
# (`covered`). A recovery rewrote the commit, or another pull request landed
# the patch, so the ref needs pruning, not an opener. ATTEMPT: a further attempt
# (`<base>-r<N>`) whose base's pull request merged at or after its tip, printed
# `ATTEMPT <topic> <tip> base=<base>`: delivery is not proven either way, so it
# is neither stranded nor silent, and the ledger keeps it owed. Each STRANDED
# line names the repair it needs, never works it. `opener`: no pull request
# (`open_pr.sh`). `update`: its pull request's head is behind the ref
# (`update_pr.sh`). `review`: a pull request that diverged from the ref, a
# commit only one side has, which no pattern may choose between. --no-content
# drops the superseded arm, so a ref it would spare reads as stranded. The run
# fetches main and the handoff, handoff-body and fix refs over the git protocol.
# It writes no ref, opens no pull request and edits no roster; the merged arm
# alone calls `gh pr list` (unless $HPO_BUS_MERGED stubs it). The run is red
# (rc 1) only for a STRANDED ref, never a superseded one or an attempt.
#
# push-verdict REFUSES, AND PUSHES NOTHING, unless all of these hold. The first
# line is in `fix-review.md`'s grammar (the regex is `app_comment.sh`'s). The
# verdict carries its dispatch's `bus-nonce:` line. That nonce's record in
# `$S/dispatched` names THIS pull request at THIS head. A file under the
# evidence directory names the verdict's 40-hex head. The record check is at
# publish time so a reviewer whose head moved is refused before its seat goes
# idle; `confirm` keeps the same check as the signed gate. VERDICT.md alone
# does not count: it names the sha by construction, and `app_approve.sh`'s
# evidence gate exists to make a forged verdict forge artifacts too.
# It also refuses, before review/<pr> moves, a verdict with a line its post
# would refuse (ref_privacy.py body-lines, naming the line: P76). It refuses one whose
# finding items name no valid `Carry:` (carry_audit.py, the train pre-flight's
# parser, over the verdict as its one comment, at origin/main and the round's
# roster branch as last fetched: P40, P207). It refuses a `mutation-vacuous` verdict omitting a survivor
# the evidence's driver output reports (survivor_list.py). And it refuses a `blocked` verdict whose class
# word the wave script does not teach, naming the taught word of an alias (policy_lint.mjs
# --verdict-class; HPO_VERDICT_RELAYED=1, cloud_relay.sh's, lifts this one check). It refuses a verdict
# with no well-formed `Docs:` line where the change alters the meaning of product or tool code
# (docs_gate; fix-review.md step 19), a relayed one too. The push runs
# with a 500 MB http.postBuffer: a ~30 MB evidence/ once failed HTTP 400 at git's 1 MB (#2563).
#
# NONCE VISIBILITY. The record lives in `$S` — `$HPO_BUS_STATE` else
# `$HOME/.zcode/bus`, a per-machine path. `dispatch`, `push-verdict` and
# `confirm` must all resolve the SAME `$S`, or the reviewer cannot see the
# dispatch its own brief named. A seat is a subagent of the orchestrator's one
# session on one machine (round-9 plan, Model routing), so this holds. A
# reviewer on a different machine is refused its own nonce -- mint the dispatch
# where the reviewer runs.
#
# watch lists the four ref families on the remote and prints one line per
# ref that appeared, moved or went since the last pass.
#   BUS handoff|body|review|verdict <name> <sha>|gone
# It records the pass in $HPO_BUS_STATE/refs (default ~/.zcode/bus), so each
# change is reported once. A first pass with no state records a baseline and
# reports nothing. Without --once it polls every --every seconds (default 60)
# and EXITS on the first pass that reports anything: run it as a background
# task and its exit wakes you (process review item 4), never a timer.
#
# THE REF IS NOT THE REVIEWER. Every cloud seat pushes with one credential, so
# a hand-made ref with a well-formed line and evidence is as easy for a fixer
# as for its reviewer (PROC-4's round-1 review drove exactly that to a post).
# So a reviewer's push proposes and only the orchestrator's signature posts:
#   - `dispatch` when the reviewer starts records PR, head and reviewer (its
#     thread or session id) and prints a fresh nonce for the reviewer's brief;
#     a nonce binds only the PR and head it was minted for.
#   - `watch --post` reports a new `review/<pr>` tip as `BUS undispatched` (no
#     record for its PR, head and nonce) or `BUS unconfirmed`, naming the reviewer.
#   - `confirm`, after the orchestrator has read that reviewer's OWN thread or
#     session output and found this commit there, re-publishes the commit's
#     tree on `verdict/<pr>`, signed with the `hpo-approver` App's private key.
#     The key is `identity-approver.pem` under $HPO_IDENTITY_DIR (default ~/.zcode),
#     the file `app_comment.sh` signs with. `confirm` signs "hpo-bus verdict <pr> <tree>" in a
#     `bus-signature:` line, binding the PR and the whole tree. The key stays on
#     the orchestrator's machine (tvofi, 2026-10-01: no App key in the cloud).
#   - --post, and `post <pr>`, post a `verdict/<pr>` tip only when that
#     signature verifies against the same key; anything else is `BUS unsigned`.
# WHAT THIS PROVES: a posted verdict was confirmed on the machine holding the
# key. The nonce ties a proposal to a dispatch, not to a seat (a brief is
# readable project-wide); authorship rests on the confirmation, as it did on
# the relay before the bus. It works with or without a coordinator.
#
# Posting goes through `app_comment.sh` (decision 0013), which keeps every
# refusal it has: the grammar, an open pull request, a `merge` verdict at the
# live head or one it carries to, and the byte-identical read-back. The tip's tree is
# unpacked to $HPO_BUS_STATE/verdicts/<pr>/<commit>/. The posted body is
# VERDICT.md and one line naming the ref, the commit, the reviewer and that
# directory's `evidence/`. That is a directory on THIS machine holding a file that
# names the head, which is what `app_approve.sh`'s evidence gate reads. A
# commit is posted at most once ($HPO_BUS_STATE/posted); a refused one is
# reported `BUS refused` and not retried by watch -- `post <pr>` retries it.
#
# A VERDICT IS A COMMENT, NEVER A REVIEW. The bus posts only through
# `app_comment.sh` and approves nothing: a pull request touching code-owned
# paths still needs tvofi's own approving review (`main-protect-checks`'s
# code-owner rule), given by the orchestrator under the mandate, separately.
#
# Environment: HPO_BUS_REMOTE (origin), HPO_BUS_REPO (tvofi/heatpump_optimizer),
# HPO_BUS_POSTER (this checkout's app_comment.sh: tools/audit/ if a copy is
# restored there, else tools/pr/, where R9-RO-6 moved it), HPO_IDENTITY_DIR.
# RUN IT FROM A CHECKOUT: it derives that poster from three levels above this
# file. A copy parked anywhere else derives a path that does not exist, so
# it refuses at load, before touching the remote (see the poster guard below;
# #2074's confirm on 2026-10-09 was a bus operation half applied).
# Arrays are expanded only as ${a[@]+...}: macOS /bin/bash 3.2 rejects an empty array under -u.
set -uo pipefail

ROOT=$(cd "$(dirname -- "$0")/../../.." && pwd)
REMOTE=${HPO_BUS_REMOTE:-origin}
REPO=${HPO_BUS_REPO:-tvofi/heatpump_optimizer}
#: A pull request's own delivery row (`dev/programme/delivery/<N>.md`,
#: delivery-status-tracking.md). `dispatch` no longer reads it (card C5); this self-test pins it to
#: delivery_row.sh's.
ROW_DIR=dev/programme/delivery
POSTER=${HPO_BUS_POSTER:-}
if [ -z "$POSTER" ]; then
  if [ -f "$ROOT/tools/audit/app_comment.sh" ]; then POSTER=$ROOT/tools/audit/app_comment.sh; else POSTER=$ROOT/tools/pr/app_comment.sh; fi
fi
S=${HPO_BUS_STATE:-$HOME/.zcode/bus}
die() { printf 'bus: REFUSE: %s\n' "$*" >&2; exit 1; }
# A local path as a posted comment names it: under the home directory it is
# `~/<rest>`, so a verdict comment never publishes the home path (#2310's
# class); app_approve.sh resolves `~/` against its own $HOME at read time.
home_rel() { # path -> the path, `~/`-relative when it is under $HOME (ref_privacy.py owns the rule)
  python3 -I "$ROOT/tools/audit/seat/ref_privacy.py" path "$1"
}
# THE POSTER GUARD -- the checkout requirement, enforced before any remote write.
# `confirm` moves a ref and then posts through $POSTER, and $POSTER
# is derived from $ROOT, three levels above this file. A copy of bus.sh outside a
# checkout therefore derives a poster that cannot exist. `confirm` found that
# out only AFTER signing and pushing verdict/<pr>: #2074 on 2026-10-09 left the
# verdict ref at 7c64dd213 with no comment posted. That was a bus operation half
# applied, the record left saying "already posted" for the older tip. So the predicate
# is the one dependency that actually broke, checked at load, and it fires before
# the first `git push` rather than after one. Keyed on the poster and not on
# "is $ROOT a git repository" because the tree is also read as an export with no
# .git (fixer.md step 3 sends a seat to run a harness from the baseline export).
# Such an export carries a real app_comment.sh: refusing there would break a
# documented use to catch no defect.
[ -x "$POSTER" ] || die "no executable poster at $POSTER (derived from this script's project root '$ROOT', three levels above $0): refusing before pushing anything. Run the checkout's own tools/audit/seat/bus.sh, or set HPO_BUS_POSTER."


# The verdict's head sha, or a non-zero exit when the line is outside the
# grammar. The two patterns are `app_comment.sh`'s, character for character.
verdict_sha() { # first line
  if [[ $1 =~ ^Fix\ review:\ merge\ ([0-9a-f]{40})$ ]]; then printf '%s\n' "${BASH_REMATCH[1]}"; return 0; fi
  if [[ $1 =~ ^Fix\ review:\ blocked\ ([0-9a-f]{40})\ [a-z-]+:\ .+$ ]]; then printf '%s\n' "${BASH_REMATCH[1]}"; return 0; fi
  return 1
}
verdict_nonce() { # verdict file -> the first bus-nonce, or nothing
  sed -n 's/^bus-nonce: \([0-9a-f]\{32\}\)$/\1/p' "$1" | head -n 1
}
dispatch_binding() { # verdict-file pr head -> 0 when the nonce binds to (pr, head); else why
  local n rec rp rh
  n=$(verdict_nonce "$1")
  # a `topic:<t>` record (dispatch-handoff) binds to no pull request until `rekey` adds the PR's own line
  rec=$(awk -v n="$n" '$4 == n && $1 !~ /^topic:/ { print $1, $2; exit }' "$S/dispatched" 2>/dev/null)  # mut:bindtopic
  [ -n "$rec" ] || { printf 'unknown nonce %s: no dispatch in %s minted it; mint one at this head with bus.sh dispatch %s %s <reviewer>' "$n" "$S/dispatched" "$2" "$3"; return 1; }
  rp=${rec%% *} rh=${rec#* }
  [ "$rp" = "$2" ] || { printf 'nonce %s belongs to pull request #%s, not #%s; mint a dispatch for this one with bus.sh dispatch %s %s <reviewer>' "$n" "$rp" "$2" "$2" "$3"; return 1; }
  [ "$rh" = "$3" ] || { printf 'nonce %s was dispatched at head %s, not the head %s this verdict names; mint a fresh dispatch at this head with bus.sh dispatch %s %s <reviewer>' "$n" "$rh" "$3" "$2" "$3"; return 1; }
  return 0
}
# THE REVIEW GATE (R11-INSTR-head-readiness part B): head_ready's review column, asked before every
# mint. Ready (0) and APPROVAL-OWED (4, its line printed) mint. Pending (3) prints `bus: PENDING`
# and returns 3, the autofix HOLD's retry code, but a red inherited from a main that is green now
# owes REPAIR-OWED rc 5. Not ready (1) owes REPAIR-OWED rc 5, never a `REFUSE:` a retry loop
# re-tries (CARRY 17 card 3), but a moved head refuses; unreadable refuses.
review_gate() { # pr head -> rc 0 to mint; else prints why on stderr and returns 3, 5 or 1
  local cls cls_err cerr rc parsed ok cause waits reds inh inh_rc why ao
  cls_err=$(mktemp) || cls_err=/dev/null
  cls=$(python3 -I "$ROOT/tools/audit/seat/merge_train.py" classify "$2" --repo "$REPO" --pr "$1" --stage review --json 2>"$cls_err"); rc=$?
  cerr=$(cat "$cls_err" 2>/dev/null || true)
  [ "$cls_err" = /dev/null ] || rm -f "$cls_err"
  parsed=$(printf '%s' "$cls" | python3 -I -c 'import json,sys
try:
 d=json.loads(sys.stdin.read())
 if not isinstance(d,dict) or d.get("schema")!=1: raise ValueError
 cause=str(d.get("cause") or "none")
 waits=" ".join(str(x) for x in (d.get("waits") or []))
 rs=d.get("reds") or {}
 rtxt=" ".join(k+"="+str(v.get("class","?")) if isinstance(v,dict) else k+"="+str(v) for k,v in sorted(rs.items())) or "none"
 print("1\n"+cause+"\n"+waits+"\n"+rtxt)
except Exception:
 print("0\n\n\n")' 2>/dev/null)
  { IFS= read -r ok; IFS= read -r cause; IFS= read -r waits; IFS= read -r reds; } <<<"$parsed"
  if [ "$ok" != 1 ]; then
    # Fallback for non-JSON human output or classifier crash.
    [ -z "$cerr" ] || cls="${cls:+$cls$'\n'}$cerr"
    cause=$(printf '%s\n' "$cls" | sed -n 's/.* stage: review [a-z-]* cause: \([a-z-]*\) reds: .*/\1/p' | tail -n 1)
    reds=$(printf '%s\n' "$cls" | sed -n 's/.* stage: review [a-z-]* cause: [a-z-]* reds: //p' | tail -n 1)
    waits=$(printf '%s\n' "$cls" | sed -n 's/^WAIT [0-9a-f]* pending: \(.*\) red: .*/\1/p' | tail -n 1)
  fi
  # R11-CIRED-INHERITED: a pending head and a not-ready one are also asked whether the unit is
  # main's own red that the head's run MERGED (dev/audit/rca/inherited_red.py, against the merged
  # base, which classify's red-at-main's-tip class does not read). Its rc 0 is CLEAR, 1 INHERITED,
  # else UNREAD, never CLEAR. HPO_BUS_INHERITED replaces the command (the self-tests' stub).
  # Carry dr-10: skipped for claimnotes-conflict.
  inherited_read() { inh=$(${HPO_BUS_INHERITED:-python3 -I "$ROOT/dev/audit/rca/inherited_red.py" "$ROOT"} "$2" 2>&1); inh_rc=$?
                     inh=$(printf '%s\n' "$inh" | grep -v '^[[:space:]]*$' | tail -n 1); }
  case $rc in
    0) return 0 ;;
    4) ao=$(printf '%s\n' "$cls" | grep '^APPROVAL-OWED ' | tail -n 1)
       [ -z "$ao" ] || printf 'bus: %s\n' "$ao" >&2
       [ "$ok" = 1 ] && printf 'bus: APPROVAL-OWED %s (cause: %s)\n' "$2" "$cause" >&2 || :
       return 0 ;;
    3) if [ "$cause" = claimnotes-conflict ]; then
         printf 'bus: PENDING %s waits on: claimnotes-conflict -- no reviewer is minted; dispatch again once resolved\n' "$2" >&2; return 3
       fi
       inherited_read "$1" "$2"
       if [ "$inh_rc" = 1 ] && case $inh in *"tip=green"*) true ;; *) false ;; esac; then
         # a re-run re-tests the merged base: the head waits for nothing, it owes a merge of origin/main
         printf 'bus: REPAIR-OWED: dispatch: #%s'"'"'s head %s is not reviewable: its in-flight run merged a main that is red on %s (%s) and main'"'"'s tip is green -- do not re-run; merge origin/main into the head (tools/audit/seat/remerge_main.sh), then dispatch the new head; do not retry\n' \
           "$1" "$2" "$(sed -n 's/^INHERITED \(.*\) base=.*/\1/p' <<< "$inh")" "$inh" >&2; return 5
       fi
       case $inh_rc in 0) why= ;; 1) why="; inherited from main ($inh): it holds until the unit concludes" ;; *) why="; inherited read unread ($inh)" ;; esac
       printf 'bus: PENDING %s waits on: %s -- no reviewer is minted; dispatch again once they conclude%s\n' "$2" \
         "${waits:-none}" "$why" >&2; return 3 ;;  # mut:mintguard
    1) if [ "$cause" = moved ]; then
         printf 'bus: REFUSE: dispatch: #%s'"'"'s head moved past %s (cause: moved); dispatch at its live head\n' "$1" "$2" >&2; return 1
       fi
       inherited_read "$1" "$2"
       case $inh_rc in
         0) why= ;;
         1) case $inh in
              *"tip=green"*) why="; inherited from main ($inh): do not re-run, merge origin/main into the head (tools/audit/seat/remerge_main.sh) and dispatch the new head" ;;
              *) why="; inherited from main ($inh): the head waits for main's fix at the red-at commit" ;;
            esac ;;
         *) why="; inherited read unread ($inh)" ;;
       esac
       printf 'bus: REPAIR-OWED: dispatch: #%s'"'"'s head %s is not reviewable (cause: %s): %s%s -- back to its fixer for a repair; do not retry\n' \
         "$1" "$2" "${cause:-unread}" "${reds:-$(printf '%s\n' "$cls" | sed -n 's/^RED .* red: //p' | tail -n 1)}" "$why" >&2; return 5 ;;
    *) printf 'bus: REFUSE: dispatch: cannot classify #%s'"'"'s head %s, so no reviewer is dispatched (an unread head is never ready): %s\n' \
         "$1" "$2" "$(printf '%s\n' "$cls" | grep -v '^[[:space:]]*$' | tail -n 1)" >&2; return 1 ;;
  esac
}
numeric() { case $1 in ''|*[!0-9]*) return 1 ;; esac; return 0; }
approver_key() { # -> the hpo-approver App's private key on this machine, or a non-zero exit
  local k=${HPO_IDENTITY_DIR:-$HOME/.zcode}/identity-approver.pem
  [ -f "$k" ] && printf '%s\n' "$k"
}
signed_by_approver() { # pr commit -> rc 0 when the commit's bus-signature is the approver key's over pr and tree
  local pr=$1 c=$2 key t rc line
  key=$(approver_key) || return 1
  t=$(mktemp -d) || return 1
  # Canonical base64 only: the decoded signature must re-encode to the line.
  line=$(git log -1 --format=%B "$c" | sed -n 's/^bus-signature: //p' | head -n 1)
  printf '%s' "$line" | openssl base64 -d -A > "$t/sig" 2>/dev/null \
    && [ -s "$t/sig" ] && [ "$(openssl base64 -A < "$t/sig")" = "$line" ] && openssl rsa -in "$key" -pubout -out "$t/pub" 2>/dev/null \
    && printf 'hpo-bus verdict %s %s\n' "$pr" "$(git rev-parse "$c^{tree}")" \
       | openssl dgst -sha256 -verify "$t/pub" -signature "$t/sig" >/dev/null 2>&1
  rc=$?; rm -rf "$t"; return $rc
}

carry_landed() { # pr -> rc 1 when a body carry is not in its group (lines and roster ops on stderr); else 0
  # An unread body or roster is said and the dispatch goes on: the gate cannot judge it.
  local b out rc raw ref topic=()
  b=$(mktemp) || return 0
  # one call reads the head ref (its topic is the pull request's own group: the own-carry status
  # exemption needs it) and the body; a reader that returns the body alone yields no topic.
  # `&& echo x` keeps gh's own status (`; echo x` would replace it) and the body's trailing
  # newlines.
  if ! raw=$(${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$1" --jq '"HEADREF:" + .head.ref + "\n" + (.body // "")' 2>/dev/null && echo x); then
    echo "BUS carry-landing UNREAD #$1: the body could not be read; the dispatch goes on" >&2; rm -f "$b"; return 0
  fi
  raw=${raw%x}
  if [[ $raw == HEADREF:* ]]; then
    ref=${raw%%$'\n'*}; ref=${ref#HEADREF:}; raw=${raw#*$'\n'}
    [ -n "$ref" ] && topic=(--topic "$(python3 -I "$ROOT/tools/audit/seat/topic_grammar.py" pr-topic "$ref")")  # mut:landtopic
  fi
  printf '%s' "$raw" > "$b"
  out=$(python3 -I "$ROOT/tools/audit/carry_audit.py" --git-dir "$(git rev-parse --show-toplevel)" --roster-ref origin/main \
    landed --body "$b" --pr "#$1" ${topic[@]+"${topic[@]}"} 2>&1); rc=$?
  case $rc in
    0) ;;
    1) printf '%s\n' "$out" >&2
       python3 -I "$ROOT/tools/audit/carry_audit.py" --git-dir "$(git rev-parse --show-toplevel)" --roster-ref origin/main \
         land-ops --body "$b" --pr "#$1" ${topic[@]+"${topic[@]}"} 2>/dev/null | sed 's,^,  roster op: python3 tools/audit/seat/roster_edit.py ,' >&2 ;;
    *) printf 'BUS carry-landing UNREAD #%s: %s; the dispatch goes on\n' "$1" "$(tail -n 1 <<< "$out")" >&2 ;;
  esac
  rm -f "$b"; [ "$rc" != 1 ]  # mut:landed
}
carry_gate() { # verdict-file -> rc 0 when each finding item routes, else why, naming the count and the first
  # carry_audit.py judges, the parser the train's pre-flight runs (decision 0012). The verdict is
  # its one verdict comment. The roster is read at origin/main and the round's branch (P319) as this
  # checkout last fetched them (as the pre-flight reads them: no fetch here). A verdict with
  # no finding item reads no roster.
  local cj out rc
  cj=$(mktemp) || { echo "no temporary file for the carry check"; return 1; }
  python3 -I -c 'import json, sys; json.dump([{"id": "push-verdict", "body": open(sys.argv[1], encoding="utf-8").read()}], open(sys.argv[2], "w"))' \
    "$1" "$cj" || { rm -f "$cj"; echo "the verdict could not be read for the carry check"; return 1; }
  out=$(python3 -I "$ROOT/tools/audit/carry_audit.py" --git-dir "$(git rev-parse --show-toplevel)" --roster-ref origin/main \
    check --body /dev/null --comments "$cj" 2>&1); rc=$?
  rm -f "$cj"
  case $rc in
    0) return 0 ;;
    1) printf '%s finding item(s) with no valid Carry: (carry_audit.py); first: %s' \
         "$(grep -cE '^(UNROUTED|BAD-DEST) ' <<< "$out")" "$(grep -m 1 -E '^(UNROUTED|BAD-DEST) ' <<< "$out")" ;;
    *) printf 'the carry check could not read the roster: %s' "$(tail -n 1 <<< "$out")" ;;
  esac
  return 1
}

docs_mint() { # nonce [reviewed head of a delta review] -> notes that the nonce's reviewer was dispatched under the docs-line rule
  printf '%s %s\n' "$1" "${2:--}" >> "$S/docs-nonces"
}
docs_gate() { # verdict-file head -> rc 0 when its `Docs:` line is well formed or not owed, else why
  # review_packet.py decides, so the packet's heading and this refusal agree. A nonce with no
  # docs-nonces line was minted before the rule: its reviewer never read the step, so its verdict posts.
  local rh
  rh=$(awk -v n="$(verdict_nonce "$1")" '$1 == n { print $2; exit }' "$S/docs-nonces" 2>/dev/null)
  [ -n "$rh" ] || return 0  # mut:docsinflight
  git fetch -q --no-write-fetch-head "$REMOTE" main 2>/dev/null || :
  git cat-file -e "$2^{commit}" 2>/dev/null || git fetch -q --no-write-fetch-head "$REMOTE" "$2" 2>/dev/null || :
  [ "$rh" != - ] || rh=
  python3 -I "$ROOT/tools/audit/seat/review_packet.py" docs-line "$1" --head "$2" --main origin/main ${rh:+--reviewed-head "$rh"} 2>&1
}

# Names that differ only by case collide on a case-insensitive checkout (ancestors count: file
# `a` against dir `A/x`). Prints "<one> and <other>" for the first pair, rc 0; rc 1 if none.
case_collision_names() { # reads one path per line on stdin
  LC_ALL=C sort | awk '{ n=split($0,p,"/"); q=""; for(i=1;i<=n;i++){ q=(i==1?p[i]:q "/" p[i]); k=tolower(q); if((k in s)&&s[k]!=q){print s[k] " and " q; f=1; exit} s[k]=q } } END { exit !f }'
}
case_collision() { # dir
  (cd "$1" && find . -mindepth 1 | sed 's|^\./||' | case_collision_names)
}

push_verdict() { # pr verdict-file evidence-dir -> proposes the verdict on review/<pr>
  local pr=${1:-} v=${2:-} ev=${3:-} first hsha t gd tree why cls rc
  numeric "$pr" || die "push-verdict: the pull request '$pr' is not a number"
  [ -f "$v" ] || die "push-verdict: no verdict file at '$v'"
  first=$(head -n 1 "$v")
  hsha=$(verdict_sha "$first") \
    || die "push-verdict: the first line is outside fix-review.md's grammar: '$first'"
  # The class word (#4511). An alias is refused too: survivor_list.py below reads the literal
  # `mutation-vacuous:`. A relayed verdict's seat has gone and cannot repost, so its word stands.
  if [[ $first == "Fix review: blocked "* ]] && [ "${HPO_VERDICT_RELAYED:-}" != 1 ]; then
    read -r _ _ _ _ cls _ <<< "$first"
    why=$(node "$ROOT/tools/policy/policy_lint.mjs" --verdict-class "${cls%:}" 2>&1); rc=$?
    case $rc in
      0) ;;
      1) die "push-verdict: ${why##*$'\n'}" ;;
      *) die "push-verdict: policy_lint.mjs --verdict-class failed (rc $rc), so the class word '${cls%:}' is unchecked: ${why##*$'\n'}" ;;
    esac
  fi
  [ -n "$(verdict_nonce "$v")" ] \
    || die "push-verdict: no 'bus-nonce: <32 hex>' line; the dispatcher's brief gives it (bus.sh dispatch)"
  [ -n "$ev" ] && [ -d "$ev" ] || die "push-verdict: no evidence directory (a verdict cites one; fix-review.md)"
  grep -rqF -- "$hsha" "$ev" \
    || die "push-verdict: no file under $ev names the head $hsha"
  why=$(case_collision "$ev") && die "push-verdict: evidence names collide case-insensitively under $ev: $why; rename one"
  [ -z "$(find "$ev" -type f -size +50M 2>/dev/null)" ] \
    || die "push-verdict: a file under $ev is over 50 MB; cite it by path instead"
  # Verify the nonce against the dispatcher's record before proposing: a
  # proposal confirm would refuse must be refused here, while the reviewer is
  # still working, not after its seat has gone idle.
  why=$(dispatch_binding "$v" "$pr" "$hsha") || die "push-verdict: $why"
  # Refused here, while the reviewer is still in its seat, and before review/<pr> moves. A
  # line the post would refuse (P76: #2735, #2741, each a full re-review), and a finding item
  # with no valid `Carry:` (P40, P207: #2670, #2876, #2881 parked in the train).
  why=$(python3 -I "$ROOT/tools/audit/seat/ref_privacy.py" body-lines "$v") \
    || die "push-verdict: its post would refuse $v at $why; write the path as ~/... or drop it"
  why=$(carry_gate "$v") || die "push-verdict: $why"
  # A mutation-vacuous block names every survivor its evidence's driver output reports, so the
  # repair answers them in one round (fix-review.md step 1; tvofi 2026-11-07; #3262's four blocks).
  why=$(python3 -I "$ROOT/tools/audit/seat/survivor_list.py" check "$v" "$ev") \
    || die "push-verdict: $(tr '\n' ' ' <<< "$why")"
  why=$(docs_gate "$v" "$hsha") || die "push-verdict: $(tr '\n' ' ' <<< "$why")"  # mut:docsline
  t=$(mktemp -d) || die "push-verdict: no temporary directory"
  mkdir -p "$t/w/evidence" && cp "$v" "$t/w/VERDICT.md" && cp -R "$ev"/. "$t/w/evidence/" \
    || { rm -rf "$t"; die "push-verdict: could not stage the verdict and its evidence"; }
  # A private index over a scratch work tree: nothing touches the caller's
  # index or checkout, and -f keeps a global excludes file from dropping logs.
  gd=$(git rev-parse --absolute-git-dir) || { rm -rf "$t"; die "push-verdict: not inside a git checkout"; }
  tree=$(cd "$t/w" && export GIT_DIR="$gd" GIT_INDEX_FILE="$t/index" GIT_WORK_TREE="$t/w" \
         && git add -A -f . && git write-tree) \
    || { rm -rf "$t"; die "push-verdict: could not build the verdict's tree"; }
  rm -rf "$t"
  append_commit review "$pr" "$tree" "verdict: #$pr $first" || exit 1
}

# THE PARENT IS WHAT THE REMOTE ANSWERED, NEVER FETCH_HEAD. `git fetch` rewrites
# FETCH_HEAD, as PER-WORKTREE state of the checkout it runs in. So anything else
# fetching in this checkout between a fetch and a read of FETCH_HEAD (a sibling
# seat, the orchestrator, a watcher) substitutes an unrelated ref's sha
# for the one the commit is keyed on. Measured on 2026-10-09 in both shapes.
# #2071's round-4 reviewer built its verdict commit parented on main's tip (the
# push guard held; a verdict came within one accepted push of main's lineage).
# A fetch followed by `git -C <other worktree> reset --hard FETCH_HEAD`
# answered `fatal: ambiguous argument 'FETCH_HEAD'`: that state read from the
# worktree that did not write it. `git ls-remote`, which the ref-existence test
# already asked, answers this process the one sha it pushes against, and no other
# writer can supersede it. If the ref moves after the answer the push is refused
# non-fast-forward, which is a retry, not a commit on the wrong lineage. So
# resolve the ref in the worktree that will use it, in a local, before the fetch.
# ADOPTION (decision 0017): the authoritative gate for an allowlisted outside
# contributor's fork pull request. The contributor's reviewer publishes from the
# fork: one commit holding VERDICT.md and ev/, and a pull-request comment whose
# first line is the verdict's and which carries `review-commit: <sha40>`. A
# green pr-contract on a fork head proves nothing we rely on (the head supplies
# its own workflow files). So `adopt` runs the whole contract here, FROM MAIN'S
# COPY: it fetches main itself (a stale local ref is an old contract). It checks
# that commit out to a throwaway worktree, and runs that tree's bus.sh
# (`adopt-from-main`), which refuses unless its own tree is the commit just
# fetched. So outside.py, the allowlist, CODEOWNERS, policy_lint.mjs,
# carry_audit.py, app_approve.sh and every push-verdict gate are main's, never
# this seat's checkout's and never the head's. Nothing of the fork is checked
# out or executed: the review commit is read with ls-tree and cat-file.
adopt() { # pr comment-id
  local pr=${1:-} cid=${2:-} t m rc
  numeric "$pr" || die "adopt: the pull request '$pr' is not a number"
  numeric "$cid" || die "adopt: the comment id '$cid' is not a number"
  t=$(mktemp -d) || die "adopt: no temporary directory"
  git fetch -q --no-tags "$REMOTE" "+refs/heads/main:refs/hpo-bus/adopt-main" \
    || { rm -rf "$t"; die "adopt: could not fetch $REMOTE's main, and a stale main is an old contract"; }  # mut:adoptfetch
  m=$(git rev-parse -q --verify refs/hpo-bus/adopt-main) || { rm -rf "$t"; die "adopt: no main was fetched"; }
  git worktree add -q --detach "$t/main" "$m" >/dev/null 2>&1 \
    || { rm -rf "$t"; git worktree prune; die "adopt: could not check main ($m) out to a throwaway worktree"; }
  if [ -f "$t/main/tools/audit/seat/bus.sh" ] && [ -f "$t/main/tools/pr/outside.py" ]; then
    bash "$t/main/tools/audit/seat/bus.sh" adopt-from-main "$pr" "$cid" "$m"; rc=$?  # mut:adoptmain
  else
    printf 'bus: REFUSE: adopt: %s'"'"'s main (%s) holds no outside contract (tools/pr/outside.py)\n' "$REMOTE" "$m" >&2; rc=1
  fi
  git worktree remove --force "$t/main" >/dev/null 2>&1; rm -rf "$t"; git worktree prune
  return $rc
}

json_field() { # file dotted.key -> the value (empty for a missing one), a string or a number
  python3 -I -c 'import json, sys
v = json.load(open(sys.argv[1], encoding="utf-8"))
for k in sys.argv[2].split("."):
    v = v.get(k) if isinstance(v, dict) else None
sys.stdout.write("" if v is None else str(v))' "$1" "$2"
}

adopt_from_main() { # pr comment-id main-sha: adopt's body, run as main's copy
  local pr=${1:-} cid=${2:-} m=${3:-} gh=${HPO_BUS_GH:-gh} t out rc first hsha head login uid full title c n mb line meta path cnt=0
  numeric "$pr" && numeric "$cid" && [[ $m =~ ^[0-9a-f]{40}$ ]] || die "adopt: run bus.sh adopt <pr> <comment id>"
  [ "$(git -C "$ROOT" rev-parse HEAD 2>/dev/null)" = "$m" ] \
    || die "adopt: this bus.sh is not main's copy at $m; run bus.sh adopt, which checks main out and runs it from there"
  t=$(mktemp -d) || die "adopt: no temporary directory"
  # shellcheck disable=SC2064 # $t is expanded now, on purpose
  trap "rm -rf '$t'" EXIT
  out=$(python3 -I "$ROOT/tools/pr/outside.py" check --repo "$REPO" --pr "$pr" --ref "$m" --comment "$cid" 2>&1); rc=$?
  [ $rc = 0 ] || die "adopt: #$pr is not adopted by main's outside.py at ${m:0:12} (rc $rc): $(tr '\n' ' ' <<< "$out")"
  $gh api "repos/$REPO/pulls/$pr" > "$t/pull.json" 2>/dev/null || die "adopt: #$pr could not be read"
  $gh api "repos/$REPO/issues/comments/$cid" > "$t/comment.json" 2>/dev/null || die "adopt: comment $cid could not be read"
  head=$(json_field "$t/pull.json" head.sha) && login=$(json_field "$t/pull.json" user.login) \
    && uid=$(json_field "$t/pull.json" user.id) && full=$(json_field "$t/pull.json" head.repo.full_name) \
    && title=$(json_field "$t/pull.json" title) && json_field "$t/pull.json" body > "$t/body.md" \
    && json_field "$t/comment.json" body | tr -d '\r' > "$t/comment.md" \
    || die "adopt: the pull request or the comment did not parse"
  [[ $head =~ ^[0-9a-f]{40}$ ]] && [[ $login =~ ^[A-Za-z0-9-]+$ ]] && numeric "$uid" \
    || die "adopt: #$pr's head, author login or author id is not what the API's shape promises"
  first=$(head -n 1 "$t/comment.md")
  hsha=$(verdict_sha "$first") || die "adopt: comment $cid's first line is outside fix-review.md's grammar: '$first'"
  case $first in "Fix review: merge "*) ;; *) die "adopt: only a merge verdict is adopted; comment $cid's is '$first'" ;; esac
  [ "$hsha" = "$head" ] || die "adopt: comment $cid's verdict names $hsha and #$pr's live head is $head"  # mut:adopthead
  c=$(sed -n 's/^review-commit: \([0-9a-f]\{40\}\)$/\1/p' "$t/comment.md" | head -n 1)
  [ -n "$c" ] || die "adopt: comment $cid carries no 'review-commit: <sha40>' line naming the fork commit that holds VERDICT.md and ev/"
  # The fork, by the name the pulls API reports; the name is matched, never expanded.
  [[ $full =~ ^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$ ]] || die "adopt: the head repository name '$full' is not owner/name"
  git fetch -q --no-tags -- "${HPO_BUS_GITHUB:-https://github.com}/$full.git" "$c" 2>/dev/null \
    && git cat-file -e "$c^{commit}" 2>/dev/null \
    || die "adopt: the review commit $c could not be fetched from $full"
  # Plumbing only: regular files, VERDICT.md and ev/, under a size and a count cap.
  while IFS= read -r line; do
    meta=${line%%$'\t'*}; path=${line#*$'\t'}
    # shellcheck disable=SC2086 # mode, type, sha, size
    set -- $meta
    [ "${1:-}" = 100644 ] && [ "${2:-}" = blob ] || die "adopt: '$path' in the review commit is not a regular file (mode ${1:-?})"
    numeric "${4:-}" && [ "$4" -le 5242880 ] || die "adopt: '$path' in the review commit is over 5 MB"
    case $path in
      VERDICT.md) ;;
      ev/*) [[ $path =~ ^ev/[A-Za-z0-9._/-]+$ ]] && [[ $path != *..* ]] || die "adopt: the evidence path '$path' holds a character outside letters, digits, dot, underscore, dash and slash" ;;
      *) die "adopt: the review commit holds '$path'; it is VERDICT.md and ev/ and nothing else" ;;
    esac
    cnt=$((cnt + 1)); [ "$cnt" -le 400 ] || die "adopt: the review commit holds more than 400 files"
    mkdir -p "$t/v/$(dirname "$path")" && git cat-file blob "$3" > "$t/v/$path" || die "adopt: could not read '$path' from the review commit"
  done < <(git -c core.quotepath=on ls-tree -r -l "$c")
  [ -f "$t/v/VERDICT.md" ] && [ -d "$t/v/ev" ] || die "adopt: the review commit $c holds no VERDICT.md beside an ev/ directory"
  [ "$(head -n 1 "$t/v/VERDICT.md")" = "$first" ] \
    || die "adopt: VERDICT.md's first line in $c is not comment $cid's, byte for byte"  # mut:adoptfirst
  [ -z "$(verdict_nonce "$t/v/VERDICT.md")" ] && ! grep -q '^bus-adopted: ' "$t/v/VERDICT.md" \
    || die "adopt: the contributor's VERDICT.md carries a bus-nonce or bus-adopted line; the adoption writes both"
  # The body is not bound to the head: main's policy_lint and carry_audit over the LIVE body.
  mb=$(git merge-base "$m" "$head") && git diff --no-renames --name-only "$mb...$head" > "$t/paths" \
    || die "adopt: the diff of #$pr against main could not be read"
  out=$(${HPO_BUS_BODYLINT:-node "$ROOT/tools/policy/policy_lint.mjs"} --pr-body "$t/body.md" --head "$head" --base "$mb" \
          --title "$title" --author "$login" --outside-author "$login" --paths-file "$t/paths" 2>&1) \
    || die "adopt: #$pr's body fails main's policy_lint --pr-body: $(grep -v '^[[:space:]]*$' <<< "$out" | tail -n 3 | tr '\n' ' ')"
  out=$(${HPO_BUS_CARRYAUDIT:-python3 -I "$ROOT/tools/audit/carry_audit.py"} --git-dir "$(git rev-parse --show-toplevel)" \
          --roster-ref "$m" check --body "$t/body.md" 2>&1) \
    || die "adopt: #$pr's body fails main's carry_audit.py check: $(tail -n 2 <<< "$out" | tr '\n' ' ')"
  # The dispatch record is the adoption's own: no reviewer of ours was dispatched.
  n=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
  [[ $n =~ ^[0-9a-f]{32}$ ]] || die "adopt: could not mint a nonce"
  printf '\nbus-adopted: #%s comment %s by %s (id %s), review-commit %s, main %s (decision 0017)\nbus-nonce: %s\n' \
    "$pr" "$cid" "$login" "$uid" "$c" "$m" "$n" >> "$t/v/VERDICT.md"
  mkdir -p "$S" && docs_mint "$n" && printf '%s %s %s %s %s %s\n' "$pr" "$head" "outside:$login" "$n" "$(date -u +%FT%TZ)" - >> "$S/dispatched" \
    || die "adopt: cannot record in $S"
  push_verdict "$pr" "$t/v/VERDICT.md" "$t/v/ev"
}

append_commit() { # family pr tree message -> pushes one commit on <family>/<pr> after its tip, prints it
  local fam=$1 pr=$2 tree=$3 msg=$4 parent="" tip="" c rc
  tip=$(git ls-remote "$REMOTE" "refs/heads/$fam/$pr" 2>/dev/null | awk 'NF { print $1; exit }')
  rc=$?
  [ $rc = 0 ] \
    || { printf 'bus: REFUSE: %s would not answer the tip of %s/%s\n' "$REMOTE" "$fam" "$pr" >&2; return 1; }
  if [ -n "$tip" ]; then
    [[ $tip =~ ^[0-9a-f]{40}$ ]] \
      || { printf 'bus: REFUSE: %s answered no 40-hex tip for %s/%s: %s\n' "$REMOTE" "$fam" "$pr" "$tip" >&2; return 1; }
    # The fetch STAYS, for the objects and only for the objects: commit-tree
    # cannot write a commit whose parent it cannot read (measured: rc 128, "is
    # not a valid object"). What it may no longer be trusted for is the sha --
    # from here on FETCH_HEAD belongs to whatever else is fetching.
    git fetch -q "$REMOTE" "refs/heads/$fam/$pr" \
      || { printf 'bus: REFUSE: could not fetch %s/%s\n' "$fam" "$pr" >&2; return 1; }
    # A same-tree append can only repeat a verdict (the signature covers "<pr> <tree>"; each round's
    # nonce makes its tree distinct). It would leave the posted commit one behind the tip
    # (P374, #3173): answer the existing tip, write and push nothing.
    if [ "$(git rev-parse "$tip^{tree}" 2>/dev/null)" = "$tree" ]; then  # mut:sametree
      printf '%s/%s %s\n' "$fam" "$pr" "$tip"
      return 0
    fi
    parent="-p $tip"
  fi
  # shellcheck disable=SC2086 # $parent is empty or exactly "-p <sha>"
  c=$(git commit-tree "$tree" $parent -m "$msg") || { printf 'bus: REFUSE: commit-tree failed\n' >&2; return 1; }
  # Over the ref's own tip: an earlier round is published already, and nothing in this one could take it back (origin_scan.py reports it).
  python3 -I "$ROOT/tools/audit/seat/ref_privacy.py" guard --ref "$fam/$pr" --message "$msg" --commits "$c" --strict ${tip:+--over "$tip"} \
    || { printf 'bus: REFUSE: %s/%s would publish this host (#2310)\n' "$fam" "$pr" >&2; return 1; }
  # The lease: only onto the tip just judged. A plain push would make a ref deleted since again, with all it held.
  # A large evidence/ (73 files, ~30 MB: #2563) overran git's default 1 MB http.postBuffer and
  # the chunked POST failed HTTP 400; the buffer holds a pack that size in one request.
  git -c http.postBuffer=524288000 push -q "--force-with-lease=refs/heads/$fam/$pr:$tip" "$REMOTE" "$c:refs/heads/$fam/$pr" || { printf 'bus: REFUSE: the push of %s/%s was refused\n' "$fam" "$pr" >&2; return 1; }
  printf '%s/%s %s\n' "$fam" "$pr" "$c"
}

snapshot() { # -> "<name> <sha>" for every handoff, handoff-body, review and verdict ref, sorted
  git ls-remote --heads "$REMOTE" | awk '
    { r = $2; sub(/^refs\/heads\//, "", r) }
    r ~ /^(handoff|handoff-body|review|verdict)\// { print r, $1 }' | LC_ALL=C sort
}

kind_of() { # ref name -> "<kind> <name>"
  case $1 in
    handoff-body/*) printf 'body %s\n' "${1#handoff-body/}" ;;
    handoff/*) printf 'handoff %s\n' "${1#handoff/}" ;;
    review/*) printf 'review %s\n' "${1#review/}" ;;
    verdict/*) printf 'verdict %s\n' "${1#verdict/}" ;;
  esac
}

unpack() { # family pr [want] -> sets c d first hsha in the caller; prints BUS refused, rc 1
  local fam=$1 want=${3:-} why="" cc
  pr=$2
  numeric "$pr" || { printf 'BUS refused %s: %s/%s is not a pull-request number\n' "$pr" "$fam" "$pr"; return 1; }
  if ! git fetch -q "$REMOTE" "+refs/heads/$fam/$pr:refs/hpo-bus/$fam/$pr" 2>/dev/null; then
    printf 'BUS refused %s: could not fetch %s/%s\n' "$pr" "$fam" "$pr"; return 1
  fi
  c=$(git rev-parse "refs/hpo-bus/$fam/$pr")
  if [ -n "$want" ] && [ "$c" != "$want" ]; then
    printf 'BUS refused %s %s: the tip of %s/%s is %s; only a tip counts\n' "$pr" "$want" "$fam" "$pr" "$c"; return 1
  fi
  d=$S/${fam}s/$pr/$c
  rm -rf "$d" && mkdir -p "$d" && git archive "$c" | tar -x -C "$d" \
    || { printf 'BUS refused %s %s: could not unpack the verdict tree\n' "$pr" "$c"; return 1; }
  # Names come from the commit, not from the extracted directory: tar on a case-insensitive
  # filesystem (APFS) has already folded HEAD.txt and head.txt into one file by then.
  if cc=$(git ls-tree -r --name-only "$c" -- evidence 2>/dev/null | case_collision_names); then
    why="evidence/ names collide case-insensitively: $cc"
  elif [ ! -f "$d/VERDICT.md" ]; then why="the tree has no VERDICT.md"
  else
    first=$(head -n 1 "$d/VERDICT.md")
    if ! hsha=$(verdict_sha "$first"); then why="the first line is outside fix-review.md's grammar: '$first'"
    elif ! grep -rqF -- "$hsha" "$d/evidence" 2>/dev/null; then why="no file under evidence/ names the head $hsha"
    fi
  fi
  [ -z "$why" ] || { printf 'BUS refused %s %s: %s\n' "$pr" "$c" "$why"; return 1; }
}

dispatched_to() { # uses pr c d hsha -> sets thread; prints BUS undispatched, rc 1
  local nonce
  nonce=$(verdict_nonce "$d/VERDICT.md")
  thread=$(awk -v k="$pr $hsha " -v n="$nonce" 'index($0, k) == 1 && n != "" && $4 == n { print $3; exit }' "$S/dispatched" 2>/dev/null)
  [ -n "$thread" ] && return 0
  printf 'BUS undispatched %s %s: no dispatch record for #%s at %s with this verdict'"'"'s nonce\n' "$pr" "$c" "$pr" "$hsha"; return 1
}

review_status() { # pr [want] -> prints BUS undispatched|unconfirmed|refused; always rc 1 (nothing posts)
  local pr c d first hsha thread
  unpack review "$1" "${2:-}" || return 1
  dispatched_to || return 1
  printf 'BUS unconfirmed %s %s: read %s'"'"'s own output for this commit, then: bus.sh confirm %s %s\n' \
    "$pr" "$c" "$thread" "$pr" "$c"; return 1
}

# THE AUTOMATIC CARRY (R11-OWNER-AUTO-CARRY; fix-review.md: a verdict carries while the PR's own
# diff is unchanged). A merge verdict at <hsha> whose pull request's live head has since moved by
# a range `review_carry.py` answers CARRY (a main merge, a bot commit inside its own paths) is
# graded at that live head. So a red the carried commit cured no longer refuses it, and a head
# still red still does. FRESH-REVIEW, an undecidable range or an unreadable head grade <hsha>, as
# before. Prints the head card C8 grades; rc 0 when it is a carried head, rc 1 when it is <hsha>.
carry_head() { # pr hsha -> the head card C8 grades
  local live rc
  live=$(${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$1" --jq .head.sha 2>/dev/null) || live=
  if [[ $live =~ ^[0-9a-f]{40}$ ]] && [ "$live" != "$2" ] \
      && git fetch -q "$REMOTE" main "$live" 2>/dev/null; then
    python3 -I "$ROOT/tools/audit/seat/review_carry.py" "$2" "$live" --verdict-only >/dev/null 2>&1; rc=$?
    if [ "$rc" = 0 ]; then printf '%s\n' "$live"; return 0; fi  # mut:autocarry
  fi
  printf '%s\n' "$2"; return 1
}

post_verdict() { # pr [expected sha] -> prints one BUS posted|refused|unsigned line; rc 0 posted
  local pr c d first hsha body who sig cls rc g at=
  unpack verdict "$1" "${2:-}" || return 1
  if grep -qx "$pr $c" "$S/posted" 2>/dev/null; then
    printf 'BUS refused %s %s: already posted\n' "$pr" "$c"; return 1
  fi
  if ! signed_by_approver "$pr" "$c"; then
    printf 'BUS unsigned %s %s: not signed with hpo-approver'"'"'s key; a reviewer proposes on review/%s and the orchestrator confirms it\n' "$pr" "$c" "$pr"; return 1
  fi
  # A commit is not what was signed: a keyless seat can re-commit an earlier
  # confirmed tree and message after a later round and supersede it (round-2
  # review of PROC-4), or re-encode its signature line (round 3). What is
  # signed is "<pr> <tree>", so each tree posts once per pull request whatever
  # commit or encoding carries it; each round's nonce makes its tree distinct.
  # THE MERGE VERDICT'S HEAD (card C8): head_ready's verdict column (`classify --stage verdict`,
  # R11-INSTR-head-readiness part B) at carry_head's head: the live head when the verdict carries to
  # it, else the verdict's, which a moved head refuses. Not ready (RED rc 1) refuses, naming its
  # cause; an unreadable answer refuses too.
  case $first in
    "Fix review: merge "*)
      hsha=$(verdict_sha "$first") || hsha=
      if g=$(carry_head "$pr" "$hsha"); then at=$g; else g=$hsha; fi
      local cls_err cerr
      cls_err=$(mktemp) || cls_err=/dev/null
      cls=$(python3 -I "$ROOT/tools/audit/seat/merge_train.py" classify "$g" --repo "$REPO" --pr "$pr" --stage verdict --json 2>"$cls_err"); rc=$?
      cerr=$(cat "$cls_err" 2>/dev/null || true)
      [ "$cls_err" = /dev/null ] || rm -f "$cls_err"
      case $rc in
        0|3|4) ;;
        1) local vwhy
           vwhy=$(printf '%s' "$cls" | python3 -I -c 'import json,sys
try:
 d=json.loads(sys.stdin.read())
 if isinstance(d,dict) and d.get("schema")==1:
  rs=d.get("reds") or {}
  names=", ".join(k for k in sorted(rs)) or "none"
  print("OK:"+str(d.get("cause") or "red")+", red: "+names)
except Exception: pass' 2>/dev/null || true)
           if [[ $vwhy == OK:* ]]; then vwhy=${vwhy#OK:}
           else [ -z "$cerr" ] || cls="${cls:+$cls$'\n'}$cerr"; vwhy=$(printf '%s\n' "$cls" | sed -n 's/^RED [0-9a-f]* pending: .* red: \(.*\) stage: verdict [a-z-]* cause: \([a-z-]*\) reds: .*/\2, red: \1/p' | tail -n 1); fi
           printf 'BUS refused %s %s: a merge verdict at %s whose head%s is not ready: %s (card C8)\n' "$pr" "$c" "$hsha" \
             "${at:+ $at, carried to,}" "$vwhy"; return 1 ;;
        *) [ -z "$cerr" ] || cls="${cls:+$cls$'\n'}$cerr"
           printf 'BUS refused %s %s: cannot classify %s, so a merge verdict there is not posted (card C8): %s\n' "$pr" "$c" "$g" \
             "$(printf '%s\n' "$cls" | grep -v '^[[:space:]]*$' | tail -n 1)"; return 1 ;;
      esac ;;
  esac
  sig=$(git rev-parse "$c^{tree}")
  if grep -qxF -- "$pr $sig" "$S/posted-signed" 2>/dev/null; then
    printf 'BUS refused %s %s: this signed verdict was already posted on #%s (a replay)\n' "$pr" "$c" "$pr"; return 1
  fi
  who=$(git log -1 --format=%B "$c" | sed -n 's/^bus-confirmed: //p' | head -n 1)
  body=$S/verdicts/$pr/$c.md
  { cat "$d/VERDICT.md"
    printf '\nbus: verdict/%s at %s, confirmed from %s; evidence: %s/evidence\n' "$pr" "$c" "$who" "$(home_rel "$d")"
  } > "$body"
  # Recorded BEFORE the post and withdrawn on a refusal: a kill between a
  # landed post and the record would otherwise post twice. A kill now leaves
  # "already posted" on a verdict that may not have landed; read the PR.
  printf '%s %s\n' "$pr" "$c" >> "$S/posted"
  printf '%s %s\n' "$pr" "$sig" >> "$S/posted-signed"
  if ! HPO_VERDICT_RELAYED=1 "$POSTER" "$REPO" "$pr" "$body" >"$body.log" 2>&1; then  # posted after its seat: the word was push-verdict's to refuse
    grep -vx "$pr $c" "$S/posted" > "$S/posted.new"; mv "$S/posted.new" "$S/posted"
    grep -vxF -- "$pr $sig" "$S/posted-signed" > "$S/posted-signed.new"; mv "$S/posted-signed.new" "$S/posted-signed"
    printf 'BUS refused %s %s: the poster refused (%s): %s\n' "$pr" "$c" "$POSTER" "$(tail -n 1 "$body.log")"; return 1
  fi
  printf 'BUS posted %s %s %s\n' "$pr" "$c" "$first"
  # The carry's record, after the post landed: `<pr> <verdict head> <carried head> <utc>` in
  # $S/carried, which orchestrator_tick.py prints as `CARRIED:` while the head is the PR's.
  if [ -n "$at" ]; then
    printf '%s %s %s %s\n' "$pr" "$hsha" "$at" "$(date -u +%FT%TZ)" >> "$S/carried"
    printf 'BUS carried %s %s -> %s (review_carry: CARRY; card C8 graded at %s)\n' "$pr" "$hsha" "$at" "$at"
  fi
  train_add "$pr" "$first"
}

# THE EVENT ADD (R10-FLOW-AUTOTRAIN; tvofi, 2026-10-24: "the dispatch seat's
# verdict confirmation calls train.sh add"). A merge verdict this machine has
# just posted goes to the merge train -- the live train's next batch, or a train
# started over it -- through merge_train.py's `add --auto`, whose admission
# re-reads the verdict this post wrote. Off unless HPO_BUS_TRAIN_STATE names
# the train's state dir; HPO_BUS_TRAIN_MANDATE is a started train's --mandate;
# HPO_BUS_TRAIN_CMD replaces the command (the self-test's stub). Its whole
# output is appended to $S/train-add.log. A PR listed in the relay's cloud-handoff-hold file is skipped.
# A refused add never fails the post:
# `merge_train.py sweep` is the backstop for a head this missed.
train_add() { # pr first-line -> one `BUS train-add <pr> rc=<rc> <add's last line>` for a merge verdict
  local sha rc log=$S/train-add.log
  [ -n "${HPO_BUS_TRAIN_STATE:-}" ] || return 0
  case $2 in "Fix review: merge "*) sha=$(verdict_sha "$2") || return 0 ;; *) return 0 ;; esac
  # THE HOLD (R10-FLY-RELAY-HOLD): a PR in the orchestrator's cloud-handoff-hold file is not added. The
  # file's one reader is cloud_relay.sh's `held` (rc 0 listed, 2 malformed: neither adds, never hold-none).
  bash "$ROOT/tools/audit/seat/cloud_relay.sh" held "$1" 2>/dev/null; rc=$?  # mut:trainhold
  [ $rc = 1 ] || { printf 'BUS train-add %s held (cloud-handoff-hold, rc=%s)\n' "$1" "$rc"; return 0; }
  printf '== %s add %s %s\n' "$(date -u +%FT%TZ)" "$1" "$sha" >> "$log"
  ${HPO_BUS_TRAIN_CMD:-python3 "$ROOT/tools/audit/seat/merge_train.py"} add "$1" "$sha" --repo "$REPO" \
    --state-dir "$HPO_BUS_TRAIN_STATE" ${HPO_BUS_TRAIN_MANDATE:+--mandate "$HPO_BUS_TRAIN_MANDATE"} --auto \
    </dev/null >> "$log" 2>&1; rc=$?
  printf 'BUS train-add %s rc=%s %s\n' "$1" "$rc" "$(tail -n 1 "$log")"
}

verdict_log() { # pr -> verdict/<pr>'s commit subjects, newest first (nothing when no ref); rc 1 unreadable
  local tip
  tip=$(git ls-remote "$REMOTE" "refs/heads/verdict/$1") || return 1
  tip=${tip%%[[:space:]]*}
  [ -n "$tip" ] || return 0
  git fetch -q "$REMOTE" "refs/heads/verdict/$1" 2>/dev/null && git cat-file -e "$tip^{commit}" 2>/dev/null || return 1
  git log --format=%s "$tip"
}

blocked_rounds() { # pr -> the count of distinct heads with a blocked verdict in verdict/<pr>'s history (a re-post at one head is no round); rc 1 unreadable
  local subj
  subj=$(verdict_log "$1") || return 1
  printf '%s\n' "$subj" | sed -n "s/^verdict: #$1 Fix review: blocked \([0-9a-f]\{7,40\}\)\([ ].*\)\{0,1\}\$/\1/p" | sort -u | grep -c . || :
}

verdict_at() { # pr sha -> the latest verdict word naming <sha> on verdict/<pr> (merge, blocked), or nothing; rc 1 unreadable
  local subj
  subj=$(verdict_log "$1") || return 1
  printf '%s\n' "$subj" | sed -n "s/^verdict: #$1 Fix review: \([a-z]*\) $2\( .*\)\{0,1\}\$/\1/p" | head -n 1
}

last_merge_verdict() { # pr -> the sha of verdict/<pr>'s latest `Fix review: merge <sha>`, or nothing; rc 1 unreadable
  local subj
  subj=$(verdict_log "$1") || return 1
  printf '%s\n' "$subj" | sed -n "s/^verdict: #$1 Fix review: merge \([0-9a-f]\{40\}\)\( .*\)\{0,1\}\$/\1/p" | head -n 1
}

# THE THREE-ROUND RULE (fixer.md, "Past three rounds"). Each round's verdict stays in
# verdict/<pr>'s history, so its distinct blocked heads are the rounds already reviewed
# (#3247: five re-posts at one head were one round). After three,
# a dispatch needs the body's `## Re-cut` note (read only then, through $HPO_BUS_GH) or
# `--past-three <reason>`, logged in $S/past-three. After a fourth (a re-cut blocked again),
# only `--past-three`: the split-or-close is the orchestrator's, never a silent re-dispatch.
# The classes whose block names a gap a script or a rebase closes: exactly the set carry 11 and its
# CI-only ruling name. fixer.md's "Never for a mechanical-only gap" paragraph lists them (the
# self-test reads both). They are: a red, waiting, pending or cancelled CI, an unanswered red, the
# body or contract, a conflict or moved head, a carry, an ungated step, an introduced red or a
# class-ratchet red. The classes root-cause-unanswered (it dispatches the root-cause seat),
# preflight-mismatch and every judgement class are absent.
MECHANICAL_CLASSES=" ci-red ci-wait ci-pending ci-cancelled red-unanswered body contract conflict head-moved carry-missing carry ungated introduced-red class-ratchet-red "
mechanical_block() { # pr -> rc 0 when the latest blocked verdict on verdict/<pr> names a mechanical class (incl. VERDICT_ALIASES); rc 1 otherwise or unreadable
  local subj cls aliases_json mapped
  subj=$(verdict_log "$1") || return 1
  cls=$(printf '%s\n' "$subj" | sed -n "s/^verdict: #$1 Fix review: blocked [0-9a-f]\{7,40\} \([^ :]*\):.*\$/\1/p" | head -n 1)
  [ -n "$cls" ] || return 1
  aliases_json=$(${HPO_BUS_ALIASES_CMD:-node "$ROOT/tools/policy/policy_lint.mjs" --verdict-aliases} 2>/dev/null) || return 1
  mapped=$(printf '%s' "$aliases_json" | python3 -I -c 'import json,sys
cls=sys.argv[1]
try:
 d=json.loads(sys.stdin.read())
 if not isinstance(d,dict): raise ValueError
 print(d.get(cls,cls))
except Exception:
 sys.exit(1)' "$cls" 2>/dev/null) || return 1
  case $MECHANICAL_CLASSES in *" $mapped "*) return 0;; esac
  return 1
}
# A second block on one unenumerated axis (fix-review.md step 6's `class-open: axis <set> unenumerated`) is the
# same signal at any round: the claim, not its next member, is what the next round would fix (R11-RCA-3729-OPEN-AXIS).
axis_repeat() { # pr -> rc 0 when verdict/<pr>'s latest block names an axis an earlier head was blocked on; rc 1 otherwise or unreadable
  local subj last re
  subj=$(verdict_log "$1") || return 1
  re="^verdict: #$1 Fix review: blocked \([0-9a-f]\{7,40\}\) class-open: axis \(.*\) unenumerated.*\$"
  last=$(grep -m 1 "^verdict: #$1 Fix review: blocked " <<<"$subj") || return 1
  last=$(sed -n "s/$re/\1 \2/p" <<<"$last"); [ -n "$last" ] || return 1  # the latest block is no axis block
  sed -n "s/$re/\1 \2/p" <<<"$subj" | AX_HEAD=${last%% *} AX_SET=${last#* } \
    awk '{ h = $1; sub(/^[^ ]+ /, "") } h != ENVIRON["AX_HEAD"] && $0 == ENVIRON["AX_SET"] { f = 1 } END { exit !f }'
}
three_rounds() { # pr past-three-reason -> 0 to dispatch; else why
  local k body
  if [ -z "$2" ] && axis_repeat "$1"; then  # mut:axisrepeat
    printf '#%s is blocked a second time on one unenumerated axis: the orchestrator narrows the claim, splits or closes it (fixer.md), or passes --past-three <reason>' "$1"; return 1
  fi
  k=$(blocked_rounds "$1") || { printf 'cannot read verdict/%s to count its review rounds' "$1"; return 1; }
  [ "$k" -ge 3 ] && [ -z "$2" ] || return 0
  # A latest block of a mechanical class (tvofi, 2026-11-09: "the split should never apply when the gap is
  # mechanical only") is no round to re-cut over; a judgement class, an unknown one or an unreadable log refuses as before.
  mechanical_block "$1" && return 0  # mut:mechclass
  [ "$k" -lt 4 ] || { printf '#%s has %s blocked rounds: its re-cut was blocked again, so split or close it (the orchestrator), or pass --past-three <reason>' "$1" "$k"; return 1; }
  body=$(${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$1" --jq .body) \
    || { printf 'cannot read #%s'"'"'s body to find its ## Re-cut note' "$1"; return 1; }
  grep -q '^## Re-cut[[:space:]]*$' <<<"$body" && return 0  # a here-string: a pipe into grep -q SIGPIPEs a long body's writer
  printf '#%s has %s blocked round(s): a fourth needs the body replaced under a ## Re-cut note (fixer.md), or --past-three <reason>' "$1" "$k"
  return 1
}

autofix_inflight() { # head -> prints the autofix bot jobs of the head that are not completed; rc 1 when the read failed
  local raw err t=1 tries=${HPO_BUS_READ_TRIES:-4} out
  err=$(mktemp "${TMPDIR:-/tmp}/bus-checks.XXXXXX") || return 1
  while :; do
    # --paginate: a head can carry more than one page of 100 check-runs. Every page is JSON the
    # filter reads; the same classifier the Python instruments use (gh_read.py) decides whether a
    # failure is worth another read, and a failure no later read can ride out refuses at once.
    if raw=$(${HPO_BUS_CHECKS:-${HPO_BUS_GH:-gh} api --paginate "repos/$REPO/commits/$1/check-runs?per_page=100"} 2>"$err") \
       && out=$(printf '%s' "$raw" | jq -r '.check_runs[] | select(.status != "completed") | .name' 2>>"$err"); then  # mut:completedfilter
      rm -f "$err"
      printf '%s\n' "$out" | grep -E '^(mutation|closures|claims)-autofix$' | sort -u | paste -sd, -
      return 0
    fi
    if [ "$t" -ge "$tries" ] || ! python3 -I "$ROOT/tools/audit/seat/gh_read.py" --classify < "$err"; then
      sed 's/^/bus: check-runs read: /' "$err" >&2; rm -f "$err"; return 1
    fi
    t=$((t + 1)); sleep "${HPO_BUS_READ_SLEEP:-5}"
  done
}

# THE WORKER REGISTRY is $S/dispatched, one line per dispatch, `<pr> <head> <reviewer> <nonce>
# <utc> <model|->` (lines before R10-ORCH-DISPATCH-REG stop at the nonce). Every reader keys on
# the first four fields. `--nonce` re-records a nonce minted earlier at the same pr and head --
# the relay mints at a cloud head and the seat is fired later -- with the seat's own name and
# model. Each dispatch closes `reviewer-fire <pr> <head>` in the obligations ledger
# (ledger.py, beside $HPO_BUS_LEDGER else its default log): a seat started at that head.
# THE REVIEW PACKET (R10-ORCH-REVIEW-PACKET; tvofi card 8): before recording, `review_packet.py
# render` writes $S/packets/<pr>-<head>.md, refusing on its mechanical signals. Dispatch
# names it only once `check` reads that head in it. --harness/--harness-file is the finder's;
# --reviewed-head makes a later round's packet its delta and the verdict there (fix-review.md 12).
# HPO_BUS_PACKER replaces the renderer (the self-test's stub).
# P850 (R12-PROP-RETIRE-ABSORB-REVIEW): .github/workflows/selftest-absorb.yml runs
# selftest_absorb.py's automerge_refusals and verify on a runner with artifact access and approves
# the head. Reusing selftest_absorb.py's constants and automerge_refusals keeps one rule for both
# seats; any API error, invalid JSON, head mismatch, non-matching author/ref/repo/state, conflict,
# changed_files != 1, or extra/non-modified file fails closed (rc 1) to full review.
selftest_absorb_exempt() { # pr head -> rc 0 when PR is an exempt table-only handoff/selftest-absorb PR; else 1
  local pr=$1 head=$2 pf ff rc=1
  pf=$(mktemp "${TMPDIR:-/tmp}/bus-absorb-pr.XXXXXX") || return 1
  ff=$(mktemp "${TMPDIR:-/tmp}/bus-absorb-files.XXXXXX") || { rm -f "$pf"; return 1; }
  if ${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$pr" >"$pf" 2>/dev/null \
     && python3 -I -c 'import json, sys
sys.path.insert(0, sys.argv[1]); import selftest_absorb as sa
try:
    with open(sys.argv[2], encoding="utf-8") as fh:
        pr = json.load(fh)
    if not isinstance(pr, dict):
        raise ValueError
    cf = pr.get("changed_files")
    ok = ((pr.get("head") or {}).get("sha") == sys.argv[4]
          and (cf is None or (type(cf) is int and cf == 1))
          and not sa.automerge_refusals(pr, [{"filename": sa.TABLE, "status": "modified"}], sys.argv[3]))
    sys.exit(0 if ok else 1)
except Exception:
    sys.exit(1)' "$ROOT/tools/audit/seat" "$pf" "$REPO" "$head" 2>/dev/null \
     && ${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$pr/files?per_page=100" >"$ff" 2>/dev/null; then
    python3 -I -c 'import json, sys
sys.path.insert(0, sys.argv[1]); import selftest_absorb as sa
try:
    with open(sys.argv[2], encoding="utf-8") as fh:
        pr = json.load(fh)
    with open(sys.argv[3], encoding="utf-8") as fh:
        files = json.load(fh)
    ok = (isinstance(pr, dict) and isinstance(files, list) and all(isinstance(f, dict) for f in files)
          and not sa.automerge_refusals(pr, files, sys.argv[4]))
    sys.exit(0 if ok else 1)
except Exception:
    sys.exit(1)' "$ROOT/tools/audit/seat" "$pf" "$ff" "$REPO" 2>/dev/null && rc=0
  fi
  rm -f "$pf" "$ff"
  return "$rc"
}
# Decision 0011 (post-v12): a ready chore/ha-typing-bump PR is exempt from a second
# reviewer only while hpo-approver[bot]'s approval, given by ha-typing-bump.yml after it
# read every condition, stands at this head. That is for the seconds before its merge: a
# pull request still waiting for `gate` may be sent a reviewer, as may one refused, a
# Draft, one with the switch off or one the API did not answer for.
ha_typing_bump_exempt() { # pr head -> rc 0 when PR is an exempt ready chore/ha-typing-bump PR; else 1
  local pr=$1 head=$2 pf ff rf rc=1
  pf=$(mktemp "${TMPDIR:-/tmp}/bus-hatb-pr.XXXXXX") || return 1
  ff=$(mktemp "${TMPDIR:-/tmp}/bus-hatb-files.XXXXXX") || { rm -f "$pf"; return 1; }
  rf=$(mktemp "${TMPDIR:-/tmp}/bus-hatb-reviews.XXXXXX") || { rm -f "$pf" "$ff"; return 1; }
  if ${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$pr" >"$pf" 2>/dev/null \
     && python3 -I -c 'import json, sys
try:
    pr = json.load(open(sys.argv[1], encoding="utf-8"))
    cf = pr.get("changed_files")
    ok = (isinstance(pr, dict)
          and (pr.get("head") or {}).get("sha") == sys.argv[2]
          and pr.get("draft") is False
          and (cf is None or (type(cf) is int and cf == 1)))
    sys.exit(0 if ok else 1)
except Exception:
    sys.exit(1)' "$pf" "$head" 2>/dev/null \
     && ${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$pr/files?per_page=100" >"$ff" 2>/dev/null \
     && ${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$pr/reviews?per_page=100" >"$rf" 2>/dev/null; then
    python3 -I "$ROOT/tools/ci/ha_typing_bump.py" automerge-refusals \
      --pr-json "$pf" --files-json "$ff" --reviews-json "$rf" --head "$head" --repo "$REPO" >/dev/null 2>&1 && rc=0
  fi
  rm -f "$pf" "$ff" "$rf"
  return "$rc"
}
dispatch() { # pr head reviewer [--reviewed-head <sha>] [--nonce N] [--model M] [--past-three <reason>] [--harness P|--harness-file F] -> records, closes, prints the packet and nonce lines
  if [ -n "${HPO_SEAT_GEN:-}" ]; then  # a superseded seat's lingering job dispatches nothing
    local gmsg; gmsg=$(python3 -I "$ROOT/tools/audit/seat/seat_gen.py" check-env) || { printf '%s\n' "$gmsg" >&2; return 1; }
  fi
  local force="" fixing=""
  local pr=${1:-} h=${2:-} r=${3:-} n="" m=- p3="" why rh="" carry v rc hk="" hv="" pk prc=0 pmsg="" pkline=""
  shift 3 2>/dev/null || shift $#
  while [ $# -gt 0 ]; do
    case $1 in
      --reviewed-head) [[ ${2:-} =~ ^[0-9a-f]{40}$ ]] || die "dispatch: --reviewed-head takes a 40-hex commit"; rh=$2; shift 2 ;;
      --nonce) [[ ${2:-} =~ ^[0-9a-f]{32}$ ]] || die "dispatch: --nonce takes a 32-hex nonce"; n=$2; shift 2 ;;
      --model) [[ ${2:-} =~ ^[A-Za-z0-9._-]+$ ]] || die "dispatch: --model takes one token"; m=$2; shift 2 ;;
      --force) force=1; shift ;;
      --past-three) [ -n "${2:-}" ] && [ "${2#--}" = "$2" ] || die "dispatch: --past-three needs a reason"; p3=$2; shift 2 ;;
      --harness|--harness-file) [ -n "${2:-}" ] && [ -z "$hk" ] || die "dispatch: $1 takes one path, once"; hk=$1; hv=$2; shift 2 ;;
      *) die "dispatch: unknown argument '$1'" ;;
    esac
  done
  numeric "$pr" || die "dispatch: the pull request '$pr' is not a number"
  [[ $h =~ ^[0-9a-f]{40}$ ]] || die "dispatch: '$h' is not a 40-hex head"
  [[ $r =~ ^[A-Za-z0-9_-]+$ ]] || die "dispatch: name the reviewer's thread or session as one token"
  # The head must be readable here; fetch it first when it is not local. (The per-PR delivery row
  # it once had to carry is retired, card C5.)
  git cat-file -e "$h^{commit}" 2>/dev/null || git fetch -q "$REMOTE" "$h" 2>/dev/null
  git cat-file -e "$h^{commit}" 2>/dev/null \
    || die "dispatch: the head $h is not readable in this checkout; fetch it, then dispatch"
  # P850: table-only handoff/selftest-absorb PRs authored by hpo-author[bot] are checked by
  # selftest-absorb.yml; refuse to mint a duplicate reviewer (fail-closed to full review).
  if [ -z "$n" ] && selftest_absorb_exempt "$pr" "$h"; then  # mut:absorbexempt
    die "dispatch: #$pr at $h is a table-only handoff/selftest-absorb PR by hpo-author[bot]; selftest-absorb.yml runs verify -- no second reviewer is dispatched (P850)"
  fi
  if [ -z "$n" ] && ha_typing_bump_exempt "$pr" "$h"; then  # mut:hatbexempt
    die "dispatch: #$pr at $h is a ready lockfile-only chore/ha-typing-bump PR by hpo-author[bot]; ha-typing-bump.yml approved it at this head -- no second reviewer is dispatched (P850)"
  fi
  # THE CARRY LANDING (CARRY 0, P310). A body item routed `Carry: <GROUP>` whose group's brief
  # and carries hold neither its id nor this pull request is refused here. That happens before a
  # reviewer blocks on it (14 of 21 carry-missing blocks after #2838), with the roster ops that
  # land it. A --nonce re-record of a relay-minted nonce is no new dispatch: its mint was judged.
  [ -n "$n" ] || carry_landed "$pr" || die "dispatch: #$pr's body routes a carry its group does not hold (CARRY-MISSING above); land the roster ops above, then dispatch"
  # THE REVIEWABLE HEAD (K15 (d); R11-INSTR-head-readiness part B): head_ready's review column,
  # asked through `classify --stage review` (merge_train.py, the one owner; HPO_CLASSIFY,
  # read in merge_train.py, replaces it for every caller in self-tests). review_gate owns the answer and the dispatch obeys it.
  review_gate "$pr" "$h" || exit $?
  # THE REVIEW CARRY (tvofi, 2026-10-27: "if there are no code changes, the
  # previous review can be carried"). A fresh nonce over a head whose range
  # against the reviewed head the caller names is clean starts a second
  # reviewer for a proof that did not move. `review_carry.py` answers from the
  # commit range and app_approve.sh --carry's predicate, so the seat cannot
  # judge; this refusal is a refusal, not a warning, because a warning is what
  # let the second reviewer start.
  # Only a MERGE verdict carries (P348): a clean range refuses only when the
  # latest verdict naming <rh> on verdict/<pr> (verdict_at) is merge. A blocked
  # review, or none, leaves nothing to carry, so it mints and says so. An
  # unreadable verdict ref refuses, never read as either.
  # --nonce mints nothing (a relay-minted nonce re-recorded for the seat
  # fired with it), so it is left alone.
  # Card C4: with no --reviewed-head the latest merge verdict on verdict/<pr> is the reviewed head.
  if [ -z "$rh" ] && [ -z "$n" ]; then
    rh=$(last_merge_verdict "$pr") || die "dispatch: cannot read verdict/$pr to learn whether #$pr already holds a merge verdict, so no reviewer is dispatched"
    [ "$rh" != "$h" ] || die "dispatch: #$pr's head $h already holds a merge verdict -- no second reviewer (card C4)"
  fi
  if [ -n "$rh" ] && [ -z "$n" ]; then
    git cat-file -e "$rh^{commit}" 2>/dev/null || git fetch -q "$REMOTE" "$rh" 2>/dev/null
    carry=$(python3 -I "$ROOT/tools/audit/seat/review_carry.py" "$rh" "$h" \
              --verdict-only 2>&1); rc=$?
    # P837 carry-shadow: append shadow row when last_merge_verdict != h (no routing change).
    mkdir -p "$S" 2>/dev/null || :
    python3 -I -c 'import json,sys
ts,pr,rh,h,ans,why=sys.argv[1:7]
with open(sys.argv[7],"a",encoding="utf-8") as fh:
 fh.write(json.dumps({"ts":ts,"pr":int(pr) if pr.isdigit() else pr,"reviewed_head":rh,"head":h,"answer":ans,"reason":why})+"\n")' \
      "$(date -u +%FT%TZ)" "$pr" "$rh" "$h" "$( [ "$rc" = 0 ] && echo CARRY || { [ "$rc" = 1 ] && echo FRESH-REVIEW || echo UNDECIDABLE; } )" \
      "$(printf '%s' "$carry" | tail -n 1)" "$S/carry-shadow.jsonl" 2>/dev/null || :
    if [ "$rc" = 2 ]; then
      die "dispatch: cannot read the range $rh..$h: ${carry#review_carry: CANNOT DECIDE: }"
    elif [ "$rc" = 0 ]; then
      v=$(verdict_at "$pr" "$rh") || die "dispatch: cannot read verdict/$pr to learn what the review at $rh decided, so the clean range $rh..$h is not carried blind"
      case $v in
        merge) die "dispatch: #$pr's head $h carries no branch-authored commit since the reviewed head $rh (review_carry: CARRY) -- the prior review carries, so no second reviewer is dispatched (tvofi, 2026-10-27)" ;;
        "") printf 'bus: review-carry: %s has no verdict, so a fresh review is owed\n' "$rh" >&2 ;;
        *) printf 'bus: review-carry: %s was %s, so a fresh review is owed\n' "$rh" "$v" >&2 ;;
      esac
    fi
  fi
  # A SECOND REVIEWER AT A MERGE-VERDICT HEAD (card 3, 2026-11-01): a head that already holds a
  # merge verdict has its review; --nonce re-records a mint and is no new dispatch.
  if [ -z "$n" ]; then
    v=$(verdict_at "$pr" "$h") || die "dispatch: cannot read verdict/$pr to learn whether $h already holds a verdict"
    [ "$v" != merge ] || die "dispatch: #$pr's head $h already holds a merge verdict, so no second reviewer is dispatched"  # mut:mergehead
  fi
  # THE AUTOFIX HOLD (P344): a bot job that can still push a commit (mutation-autofix,
  # closures-autofix, claims-autofix queued or in progress) moves the head under the reviewer, so
  # the dispatch waits (rc 3). A completed job, red or green, is no commit coming. --force
  # overrides with one ledger line. The check-runs are read once (autofix_inflight); HPO_BUS_CHECKS
  # replaces the `gh api` call and prints the raw check-run JSON, so the status filter below runs.
  if [ -z "$n" ]; then
    fixing=$(autofix_inflight "$h") || printf 'bus: the check-runs of %s could not be read, so the autofix hold was NOT checked and this dispatch proceeds without it\n' "$h" >&2
    if [ -n "$fixing" ]; then  # mut:autofixhold
      if [ -n "$force" ]; then
        printf '%s dispatch --force #%s %s over %s\n' "$(date -u +%FT%TZ)" "$pr" "$h" "$fixing" >> "$S/dispatch-force" 2>/dev/null || :
        printf 'bus: --force: dispatching over the autofix job(s) %s\n' "$fixing" >&2
      else
        printf 'bus: HOLD: #%s head %s: autofix job(s) %s still queued or running and may move the head; dispatch again once they conclude (--force overrides)\n' "$pr" "$h" "$fixing" >&2
        exit 3
      fi
    fi
  fi
  why=$(three_rounds "$pr" "$p3") || die "dispatch: $why"
  pk=$S/packets/$pr-$h.md
  # THE PACKET IS AN AID, NEVER A GATE ON THE DISPATCH. Two failures are different.
  # A REFUSAL of the head (rc 1, `review_packet: REFUSE <signal>: ...`) refuses the
  # dispatch and records nothing, because the head is not fit to review. A seat that
  # cannot RENDER one (rc 3, `review_packet: UNAVAILABLE: ...` -- no checkout, no gh,
  # no token, an unwritable path) dispatches anyway and says here why. A reviewer
  # told nothing about a packet and one told "no packet, because X" are in different
  # worlds, and only the second is honest (R10-ORCH-REVIEW-PACKET, #2870).
  pmsg=$(${HPO_BUS_PACKER:-python3 -I "$ROOT/tools/audit/seat/review_packet.py"} render \
           --pr "$pr" --head "$h" --out "$pk" ${rh:+--reviewed-head "$rh"} ${hk:+"$hk" "$hv"} 2>&1 >/dev/null) || prc=$?
  if [ "$prc" = 0 ] && ! python3 -I "$ROOT/tools/audit/seat/review_packet.py" check "$pk" --head "$h" >/dev/null 2>&1; then
    prc=3
    pmsg="review_packet: UNAVAILABLE: the packet written does not name the head $h"
  fi
  if [ "$prc" = 0 ]; then
    pkline="review-packet: $(home_rel "$pk")"
  elif [ "$prc" = 1 ] && grep -q '^review_packet: REFUSE ' <<< "$pmsg"; then  # a here-string: a pipe's printf dies on grep's early exit and pipefail misreads the match
    # P833: record MINT-REFUSED in $S/mint-events.jsonl and emit board line.
    mkdir -p "$S" 2>/dev/null || :
    local refuse_line
    refuse_line=$(grep -m 1 '^review_packet: REFUSE ' <<< "$pmsg" || true)
    python3 -I -c 'import json,sys
ts,pr,h,why,p=sys.argv[1:6]
with open(p,"a",encoding="utf-8") as fh:
 fh.write(json.dumps({"ts":ts,"event":"MINT-REFUSED","pr":int(pr) if pr.isdigit() else pr,"head":h,"reason":why})+"\n")' \
      "$(date -u +%FT%TZ)" "$pr" "$h" "$refuse_line" "$S/mint-events.jsonl" 2>/dev/null || :
    printf 'bus: MINT-REFUSED #%s %s: %s\n' "$pr" "${h:0:8}" "$refuse_line" >&2
    printf '%s\n' "$pmsg" >&2
    die "dispatch: the review packet refused #$pr at $h (its lines above name each signal)"
  else
    pmsg=$(printf '%s\n' "$pmsg" | grep -v '^[[:space:]]*$' | tail -n 1)
    pkline="review-packet: unavailable -- ${pmsg:-the packet renderer exited $prc}"
    printf 'bus: %s\n' "$pkline" >&2
  fi
  local mint_ev=MINTED
  if [ -n "$n" ]; then
    why=$(dispatch_binding <(printf 'bus-nonce: %s\n' "$n") "$pr" "$h") || die "dispatch: $why"
    mint_ev=MINT-CONFIRMED
  else
    n=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
    [[ $n =~ ^[0-9a-f]{32}$ ]] || die "dispatch: could not mint a nonce"
    # The packet says whether this round's scope is the delta (review_scope); without one it is the whole change.
    [ "$prc" = 0 ] && grep -q '^## Review scope: delta' "$pk" && v=$rh || v=
    mkdir -p "$S" && docs_mint "$n" "$v" || die "dispatch: cannot record in $S"
  fi
  mkdir -p "$S" && printf '%s %s %s %s %s %s\n' "$pr" "$h" "$r" "$n" "$(date -u +%FT%TZ)" "$m" >> "$S/dispatched" \
    || die "dispatch: cannot record in $S"
  # P847: record MINTED / MINT-CONFIRMED for 5-min MINT-UNFIRED tracking.
  python3 -I -c 'import json,sys
ts,ev,pr,h,n,r,p=sys.argv[1:8]
with open(p,"a",encoding="utf-8") as fh:
 fh.write(json.dumps({"ts":ts,"event":ev,"pr":int(pr) if pr.isdigit() else pr,"head":h,"nonce":n,"reviewer":r})+"\n")' \
    "$(date -u +%FT%TZ)" "$mint_ev" "$pr" "$h" "$n" "$r" "$S/mint-events.jsonl" 2>/dev/null || :
  [ -z "$p3" ] || printf '%s %s %s %s %s\n' "$(date -u +%FT%TZ)" "$pr" "$h" "$r" "$p3" >> "$S/past-three" \
    || die "dispatch: cannot log --past-three in $S"
  python3 -I "$ROOT/tools/audit/seat/ledger.py" ${HPO_BUS_LEDGER:+--log "$HPO_BUS_LEDGER"} \
    close reviewer-fire "$pr" "$h" "dispatched $r nonce=${n:0:8}" >&2 \
    || printf 'bus: the ledger refused the reviewer-fire close for #%s at %s; close it by hand\n' "$pr" "$h" >&2
  printf '%s\n' "$pkline"
  printf 'bus-nonce: %s\n' "$n"
}

# DISPATCH AT THE HANDOFF (R10-DISPATCH-AT-HANDOFF Carry 0; tvofi 2026-10-27, "if there are no code
# changes, the previous review can be carried"). The reviewer starts when handoff/<topic> and
# handoff-body/<topic> land, not when the PR opens. The record is keyed `topic:<topic>` in the
# worker registry, which readers keyed on a pull-request number skip (cloud_relay.sh reads it).
# `rekey`, run by open_pr.sh once #N exists, appends the same record under N. The verdict then
# binds to #N at the handoff head; cloud_relay.sh posts it only when review_carry.py answers CARRY
# for handoff-head..PR-head (the merge of main and the row commit), else it reports
# HELD-STALE and the PR is re-dispatched at its head. Without a PR nothing here reads CI, a row
# or a packet; with one (--pr or rekeyed), the review gate reads its live head and CI.
dispatch_handoff() { # topic sha reviewer [--model M] [--pr N] -> records `topic:<topic> <sha> ...`, prints the nonce
  local t=${1:-} h=${2:-} r=${3:-} m=- n tip pr= live
  shift 3 2>/dev/null || shift $#
  while [ $# -gt 0 ]; do
    case $1 in
      --pr) numeric "${2:-}" || die "dispatch-handoff: --pr takes a pull-request number"; pr=$2; shift 2 ;;
      --model) [[ ${2:-} =~ ^[A-Za-z0-9._-]+$ ]] || die "dispatch-handoff: --model takes one token"; m=$2; shift 2 ;;
      *) die "dispatch-handoff: unknown argument '$1'" ;;
    esac
  done
  [[ $t =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || die "dispatch-handoff: '$t' is not a topic (letters, digits, . _ -)"
  [[ $h =~ ^[0-9a-f]{40}$ ]] || die "dispatch-handoff: '$h' is not a 40-hex head"
  [[ $r =~ ^[A-Za-z0-9_-]+$ ]] || die "dispatch-handoff: name the reviewer's thread or session as one token"
  tip=$(git ls-remote "$REMOTE" "refs/heads/handoff/$t") || die "dispatch-handoff: could not read handoff/$t on $REMOTE"
  tip=${tip%%[[:space:]]*}
  [ "$tip" = "$h" ] || die "dispatch-handoff: handoff/$t is at ${tip:-nothing}, not $h; a reviewer is dispatched at the handoff tip"  # mut:handofftip
  [ -n "$(git ls-remote "$REMOTE" "refs/heads/handoff-body/$t")" ] || die "dispatch-handoff: handoff-body/$t does not exist, so the handoff is not complete"
  if awk -v k="topic:$t $h " 'index($0, k) == 1 { f = 1 } END { exit !f }' "$S/dispatched" 2>/dev/null; then  # mut:handoffdup
    die "dispatch-handoff: $t already has a reviewer dispatched at $h, so no second one is started"
  fi
  # The PR is known from --pr or a `<topic> <sha> <pr>` line in rekeyed (a local read, no API call).
  [ -n "$pr" ] || pr=$(awk -v t="$t" '$1 == t && $3 ~ /^[0-9]+$/ { p = $3 } END { print p }' "$S/rekeyed" 2>/dev/null)  # mut:rekeyknown
  # THE REVIEW GATE once a pull request exists (part B), at its live head: open_pr.sh merges main and
  # a row over the handoff tip, and the relay carries this verdict there.
  if [ -n "$pr" ]; then
    live=$(${HPO_BUS_GH:-gh} api "repos/$REPO/pulls/$pr" --jq .head.sha 2>/dev/null) || live=
    [[ $live =~ ^[0-9a-f]{40}$ ]] || die "dispatch-handoff: cannot read #$pr's live head, so no reviewer is dispatched (an unread head is never ready)"
    review_gate "$pr" "$live" || exit $?  # mut:handoffgate
  fi
  n=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
  [[ $n =~ ^[0-9a-f]{32}$ ]] || die "dispatch-handoff: could not mint a nonce"
  mkdir -p "$S" && docs_mint "$n" && printf 'topic:%s %s %s %s %s %s\n' "$t" "$h" "$r" "$n" "$(date -u +%FT%TZ)" "$m" >> "$S/dispatched" \
    || die "dispatch-handoff: cannot record in $S"
  # A known PR keys the new record at once. Else a reviewer dispatched after the PR opened stays
  # HELD-NOPR (open_pr.sh ran rekey before it existed).
  # rekey dies on each failure it can meet; its rc 3 (no topic: record) cannot follow the append above.
  [ -z "$pr" ] || rekey "$t" "$pr" >&2
  printf 'bus-nonce: %s\n' "$n"
}

rekey() { # topic pr -> appends each `topic:<topic>` record under the pull request; rc 3 when the topic has none
  local t=${1:-} pr=${2:-} line rest n=0
  [[ $t =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || die "rekey: '$t' is not a topic"
  numeric "$pr" || die "rekey: the pull request '$pr' is not a number"
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    rest=${line#* }
    grep -qxF -- "$pr $rest" "$S/dispatched" 2>/dev/null && continue  # idempotent: a second open_pr run adds nothing
    printf '%s %s\n' "$pr" "$rest" >> "$S/dispatched" || die "rekey: cannot record in $S"
    printf '%s %s %s\n' "$t" "${rest%% *}" "$pr" >> "$S/rekeyed" || die "rekey: cannot record in $S"
    n=$((n + 1))
  done < <(awk -v k="topic:$t " 'index($0, k) == 1' "$S/dispatched" 2>/dev/null)  # mut:rekeyfilter
  if [ "$n" = 0 ] && ! grep -q "^$t " "$S/rekeyed" 2>/dev/null; then echo "bus: rekey: $t has no handoff dispatch, nothing to re-key"; return 3; fi
  printf 'BUS rekeyed %s -> #%s (%s record(s) added)\n' "$t" "$pr" "$n"
}

confirm() { # pr review-commit -> signs the reviewer's proposal onto verdict/<pr>, then posts it
  local lk holder rc blank=0
  numeric "${1:-}" || die "confirm: the pull request '${1:-}' is not a number"
  # One confirm per pull request at a time, across the replay pre-check, append_commit and
  # post_verdict (P354): the lock holds the pid and a dead holder's is taken over (watch.lock).
  mkdir -p "$S" || die "confirm: cannot create $S"
  lk=$S/confirm.$1.lock
  # A lock taken by mkdir has no pid for a moment. An EMPTY pid file is a holder still writing it,
  # live for a bounded settle (HPO_BUS_PID_SETTLE polls of 0.2 s, 2 s by default), and only then
  # a holder that died between its mkdir and its write.
  until mkdir "$lk" 2>/dev/null; do
    holder=$(cat "$lk/pid" 2>/dev/null)
    if [ -z "$holder" ] && [ "$blank" -lt "${HPO_BUS_PID_SETTLE:-10}" ]; then  # mut:pidsettle
      blank=$((blank + 1)); sleep 0.2
    elif [ -n "$holder" ] && kill -0 "$holder" 2>/dev/null; then  # mut:confirmlock
      [ -z "${HPO_BUS_WAIT_MARK:-}" ] || : > "$HPO_BUS_WAIT_MARK"  # the self-test's barrier: waiting on a live holder
      blank=0; sleep 1
    else
      rm -rf "$lk"; blank=0
    fi
  done
  printf '%s\n' "$$" > "$lk/pid"
  confirm_locked "$@"; rc=$?
  rm -rf "$lk"
  return $rc
}

confirm_locked() { # pr review-commit -> confirm's body, run under its per-pull-request lock
  local pr c d first hsha thread key tree sig msg line v model
  numeric "${1:-}" || die "confirm: the pull request '${1:-}' is not a number"
  [[ ${2:-} =~ ^[0-9a-f]{40}$ ]] || die "confirm: '${2:-}' is not a 40-hex review commit"
  key=$(approver_key) || die "confirm: no hpo-approver key on this machine; confirm where it is kept"
  mkdir -p "$S" || die "confirm: cannot create $S"
  unpack review "$1" "$2" || return 1
  dispatched_to || return 1
  tree=$(git rev-parse "$c^{tree}")
  # post_verdict refuses this too, but by then append_commit may have moved verdict/<pr> off the
  # posted commit (#2753, 2026-10-25: an older tree), so a replay is refused here, before any push.
  if grep -qxF -- "$pr $tree" "$S/posted-signed" 2>/dev/null; then
    printf 'BUS refused %s %s: this signed verdict was already posted on #%s (a replay)\n' "$pr" "$c" "$pr"; return 1
  fi
  sig=$(printf 'hpo-bus verdict %s %s\n' "$pr" "$tree" | openssl dgst -sha256 -sign "$key" | openssl base64 -A) \
    && [ -n "$sig" ] || die "confirm: signing with $key failed"
  # The reviewer's model, only as its dispatch recorded it: never inferred (review_strength.py reads it).
  model=$(awk -v k="$pr $hsha " -v n="$(verdict_nonce "$d/VERDICT.md")" \
    'index($0, k) == 1 && $4 == n && NF >= 6 && $6 != "-" { m = $6 } END { print m }' "$S/dispatched" 2>/dev/null)
  msg=$(printf 'verdict: #%s %s\n\nbus-confirmed: %s (review/%s at %s)\n%sbus-signature: %s' "$pr" "$first" "$thread" "$pr" "$c" \
        "${model:+bus-model: $model
}" "$sig")
  line=$(append_commit verdict "$pr" "$tree" "$msg") || return 1
  v=${line#* }
  confirm_post "$pr" "$v"
}

# THE READ-BACK (part B, carry 2): a signed verdict whose post was refused, or a merge verdict
# `merge_train.py posted-verdict` (HPO_BUS_POSTED in self-tests) does not find, prints `BUS
# signed-not-posted <pr> <commit> <cause>`, never `BUS posted`. "already posted" and a replay name
# a tree that did post; a read-back that cannot read keeps the post and says so on stderr.
confirm_post() { # pr commit -> post_verdict's lines, then the read-back; rc 0 posted
  local out rc why
  out=$(post_verdict "$1" "$2"); rc=$?
  if [ "$rc" = 0 ] && grep -q "^BUS posted $1 $2 Fix review: merge " <<< "$out"; then
    if why=$(${HPO_BUS_POSTED:-python3 "$ROOT/tools/audit/seat/merge_train.py"} posted-verdict "$1" --repo "$REPO" 2>&1); then
      printf '%s\n' "$out"; return 0
    fi
    why=$(printf '%s\n' "$why" | grep -v '^[[:space:]]*$' | tail -n 1)
    case $why in
      *" is confirmed and not posted"|*"is not verdict/$1's tip"*) ;;  # mut:readback
      *) printf '%s\n' "$out"; printf 'bus: the read-back of #%s could not confirm the post: %s\n' "$1" "$why" >&2; return 0 ;;
    esac
    printf '%s\n' "$out" | grep -v '^BUS posted '
    printf 'BUS signed-not-posted %s %s read-back: %s\n' "$1" "$2" "$why"; return 1
  fi
  printf '%s\n' "$out"
  [ "$rc" != 0 ] || return 0
  why=$(printf '%s\n' "$out" | grep -E "^BUS (refused|unsigned) $1 " | tail -n 1)
  case $why in *": already posted"|*"(a replay)") return 1 ;; esac
  [ -n "$why" ] && why=${why#BUS * $1 * } || why="post_verdict exited $rc"
  printf 'BUS signed-not-posted %s %s %s\n' "$1" "$2" "$why"; return 1
}

watch_once() { # post? -> prints events; rc 0 when any, 3 when quiet, 1 on error
  local post=$1 cur events line kind name sha
  mkdir -p "$S" || die "watch: cannot create $S"
  cur=$(snapshot) || die "watch: could not list the refs of $REMOTE"
  if [ ! -f "$S/refs" ]; then
    printf '%s\n' "$cur" | grep -v '^$' > "$S/refs"
    printf 'bus: baseline of %s ref(s) recorded in %s/refs; changes from here on are reported\n' \
      "$(grep -c . "$S/refs")" "$S"
    return 3
  fi
  events=$(printf '%s\n' "$cur" | grep -v '^$' | awk '
    FILENAME == ARGV[1] { old[$1] = $2; next }
    { seen[$1] = 1; if (old[$1] != $2) print $1, $2 }
    END { for (r in old) if (!(r in seen)) print r, "gone" }' "$S/refs" - | LC_ALL=C sort)
  [ -n "$events" ] || return 3
  while read -r name sha; do
    line=$(kind_of "$name"); kind=${line%% *}
    printf 'BUS %s %s %s\n' "$kind" "${line#* }" "$sha"
    if [ "$post" = 1 ] && [ "$sha" != gone ]; then
      case $kind in
        review) review_status "${line#* }" "$sha" </dev/null ;;
        verdict) grep -qx "${line#* } $sha" "$S/posted" 2>/dev/null || post_verdict "${line#* }" "$sha" </dev/null ;;
      esac
    fi
  done <<EOF
$events
EOF
  printf '%s\n' "$cur" | grep -v '^$' > "$S/refs.new" && mv "$S/refs.new" "$S/refs"
  return 0
}

watch() {
  local once=0 post=0 every=60 rc
  while [ $# -gt 0 ]; do
    case $1 in
      --once) once=1 ;;
      --post) post=1 ;;
      --every) shift; numeric "${1:-}" || die "watch: --every takes seconds"; every=$1 ;;
      *) die "watch: unknown argument '$1'" ;;
    esac
    shift
  done
  # One watcher per state directory (P102): two re-baseline over each other and one misses a
  # tip (#2780 r4, 0.6 h). The lock is a directory holding the holder's pid; a dead pid's is
  # taken over; the exit trap releases it.
  local lk=$S/watch.lock holder
  mkdir -p "$S" || die "watch: no state directory $S"
  if ! mkdir "$lk" 2>/dev/null; then
    holder=$(cat "$lk/pid" 2>/dev/null)
    if [ -n "$holder" ] && kill -0 "$holder" 2>/dev/null; then  # mut:watchlock
      die "watch: another watcher (pid $holder) holds $lk; stop it or let it run"
    fi
  fi
  echo "$$" > "$lk/pid"
  trap 'rm -rf "$S/watch.lock"' EXIT
  while :; do
    watch_once "$post"; rc=$?
    [ $rc = 3 ] || return $rc
    [ $once = 1 ] && return 0
    sleep "$every"
  done
}

orphans() { # [--min-age-h N] [--no-body] [--no-ancestry] [--no-content] [--exclude-topic T]... -> one ORPHAN line each, rc 1 when any stranded
  local ns=refs/hpo-orphans LF=$'\n' min_age=2 no_body=0 no_ancestry=0 no_content=0 excl=$'\n'
  local t ref tip main fix_nl fix_heads bodies_nl landed_nl why hit arms
  local reported=0 superseded=0 nb=0 nopr=0 named=0 anc=0 young=0 mrg=0 att=0 mt merged_nl topics_nl own
  local ct now age_s age_t word dn H bt
  while [ $# -gt 0 ]; do
    case $1 in
      --min-age-h) shift; numeric "${1:-}" || die "orphans: --min-age-h takes whole hours"; min_age=$1 ;;
      --no-body) no_body=1 ;;
      --no-ancestry) no_ancestry=1 ;;
      --no-content) no_content=1 ;;
      --exclude-topic) shift; [ -n "${1:-}" ] || die "orphans: --exclude-topic needs a topic"; excl="$excl$1$LF" ;;
      *) die "orphans: unknown argument '$1'" ;;
    esac
    shift
  done
  # One fetch of the three families into a private namespace. The ancestry and
  # age tests need the objects, and a fetch that fails must not read as a clean
  # zero. --prune drops a ref the remote deleted, so the topic list is current.
  # FORCED ('+'): the namespace is a mirror of the remote, never work, so a ref
  # the remote rewrote non-fast-forward is taken at its new tip. Unforced, one
  # such rewrite made git reject the update and every later run refuse
  # (2026-10-18: handoff/r10-ci-autofix-inert-route). A fetch that fails for any
  # other reason -- network, auth, no such remote -- still dies below.
  git fetch -q --prune "$REMOTE" \
    "+refs/heads/main:$ns/main" \
    "+refs/heads/handoff/*:$ns/handoff/*" \
    "+refs/heads/handoff-body/*:$ns/handoff-body/*" \
    "+refs/heads/fix/*:$ns/fix/*" \
    || die "orphans: could not fetch the refs of $REMOTE (a shut fetch is not a clean zero)"
  main=$(git rev-parse --verify "$ns/main") || die "orphans: $REMOTE has no main to compare against"
  fix_nl=$LF"$(git for-each-ref --format='%(refname)' "$ns/fix/")"$LF
  fix_heads=$(git for-each-ref --format='%(objectname)' "$ns/fix/")
  bodies_nl=$LF"$(git for-each-ref --format='%(refname)' "$ns/handoff-body/")"$LF
  # LANDED: ledger.py's classifier, the one owner of "main already carries this
  # tip" (the relay's handoff-no-pr level folds through the same function), asked
  # once for every handoff tip: `<tip> <why>`, `-` when nothing carries it.
  arms=()
  [ "$no_ancestry" = 1 ] && arms+=(--no-ancestry)
  [ "$no_content" = 1 ] && arms+=(--no-content)
  landed_nl=$LF"$(git for-each-ref --format='%(objectname)' "$ns/handoff/" \
    | python3 -I "$ROOT/tools/audit/seat/ledger.py" landed ${arms[@]+"${arms[@]}"} "$main" $fix_heads)"$LF \
    || die "orphans: ledger.py landed could not classify the handoff tips"
  # `<topic> <owes|returns> <attempt base or ->` per handoff topic, the topic grammar's answer.
  topics_nl=$LF"$(git for-each-ref --format='%(refname:lstrip=3)' "$ns/handoff/" \
    | python3 -I "$ROOT/tools/audit/seat/topic_grammar.py" topics)"$LF \
    || die "orphans: topic_grammar.py could not read the topics"
  # MERGED, the level's last arm (R10-LEDGER-RESIDUE, #2721): a pull request of the topic merged at or
  # after the tip's commit time delivered it, and main has since moved the files on, which no ref test
  # sees. The listing is the relay's (`gh pr list --state merged`; $HPO_BUS_MERGED stubs it, printing
  # `<head>\t<epoch>`). An unread listing says so on stderr and the run goes on without the arm: that
  # can only add ORPHAN lines, never hide one.
  merged_nl=$LF"$( { if [ -n "${HPO_BUS_MERGED:-}" ]; then $HPO_BUS_MERGED
      else ${HPO_BUS_GH:-gh} pr list -R "$REPO" --state merged --limit 200 --json headRefName,mergedAt \
        -q '.[] | [.headRefName, (.mergedAt | fromdateiso8601)] | @tsv'; fi; } 2>/dev/null \
    | awk -F'\t' 'NF == 2 && $2 ~ /^[0-9]+$/ { t = $1; sub(/^fix\//, "", t); sub(/-pr$/, "", t)
                  if ($2 > m[t]) m[t] = $2 } END { for (t in m) print t " " m[t] }')"$LF
  case $merged_nl in *" "[0-9]*) ;; *) echo "orphans: merged pull requests unread; a merged handoff reads ORPHAN here" >&2 ;; esac
  now=$(date +%s)
  # A while-read over a heredoc, not a pipe: the counters survive the loop.
  while read -r ref tip; do
    [ -n "$ref" ] || continue
    t=${ref#"$ns/handoff/"}
    case $excl in *"$LF$t$LF"*) continue ;; esac
    # OWED: the protocol's own statement that this ref owed a pull request,
    # `open_pr.sh`'s precondition.
    if [ "$no_body" != 1 ]; then
      case $bodies_nl in *"$LF$ns/handoff-body/$t$LF"*) ;; *) nb=$((nb + 1)); continue ;; esac
    fi
    # NO PULL REQUEST: a topic whose return is a seat or state ref owes none (topic_grammar.py's owes_pr).
    own=${topics_nl#*"$LF$t "}; own=${own%%"$LF"*}
    case $own in returns*) nopr=$((nopr + 1)); continue ;; esac  # mut:nopr
    # DISCHARGED, name half: the exact branch names (`fix/<t>` or `fix/<t>-pr`),
    # at a head that carries the tip. A name alone is no discharge: a pull
    # request behind its own newer handoff read as delivered for hours (#2411,
    # 2026-10-18), and the repair word below names it `update`. A de-prefixed
    # name is NOT a discharge either -- see the repair word.
    hit=0
    for dn in "$t" "$t-pr"; do
      case $fix_nl in
        *"$LF$ns/fix/$dn$LF"*) git merge-base --is-ancestor "$tip" "$ns/fix/$dn" && { hit=1; break; } ;;
      esac
    done
    if [ "$hit" = 1 ]; then named=$((named + 1)); continue; fi
    # DISCHARGED, ancestry half: the tip is inside `main` or the live `fix/*`
    # heads already, or outside them only by clean merges. Both halves are
    # required; each alone over-reports.
    why=${landed_nl#*"$LF$tip "}; why=${why%%"$LF"*}
    case $why in ancestor|merges-only) anc=$((anc + 1)); continue ;; esac
    # AGED: a ref pushed moments ago is a lane's own in-flight handoff, not an
    # orphan. A stamp ahead of the clock reads as young, never as aged.
    ct=$(git log -1 --format=%ct "$tip" 2>/dev/null) || ct=""
    if [ -z "$ct" ]; then
      printf 'ORPHAN %s %s unknown-age uncovered=? repair=review\n' "$t" "$tip"
      reported=$((reported + 1)); continue
    fi
    mt=${merged_nl#*"$LF$t "}
    if [ "$mt" != "$merged_nl" ]; then
      mt=${mt%%"$LF"*}
      if [ "$mt" -ge "$ct" ]; then mrg=$((mrg + 1)); continue; fi
    fi
    age_s=$((now - ct)); [ "$age_s" -lt 0 ] && age_s=0
    if [ "$((age_s / 3600))" -lt "$min_age" ]; then young=$((young + 1)); continue; fi
    age_t=$((age_s / 360))
    # SUPERSEDED: not ancestral to main, but main already carries the change
    # (the recovery rewrote the commit, or another pull request landed the
    # patch). Report it so the ref can be pruned deliberately; it is not
    # stranded and does not fail the run.
    if [ "$why" = reverse-apply ] || [ "$why" = content ]; then
      printf 'SUPERSEDED %s %s %s.%sh\n' "$t" "$tip" "$((age_t / 10))" "$((age_t % 10))"
      superseded=$((superseded + 1)); continue
    fi
    # ATTEMPT: the pull request of the topic this is a further attempt at merged at or after the tip.
    # That may have spent the attempt, or the attempt may still be owed (#4083 was), so it is named
    # on every run and counted apart from the stranded.
    mt=${merged_nl#*"$LF${own#* } "}
    if [ "$mt" != "$merged_nl" ] && [ "${mt%%"$LF"*}" -ge "$ct" ]; then
      printf 'ATTEMPT %s %s base=%s\n' "$t" "$tip" "${own#* }"
      att=$((att + 1)); continue
    fi
    # The repair word, from the topic's branch names (`open_pr.sh`'s two
    # spellings, then both de-prefixed): a head strictly behind the ref needs
    # `update_pr.sh`; a head neither containing nor contained needs a human.
    word=opener
    bt=${t#r[0-9]*-}
    for dn in "$t" "$t-pr" "$bt" "$bt-pr"; do
      case $fix_nl in
        *"$LF$ns/fix/$dn$LF"*)
          H=$(git rev-parse "$ns/fix/$dn")
          if [ "$H" != "$tip" ]; then
            if git merge-base --is-ancestor "$H" "$tip"; then word=update; else word=review; fi
          fi
          break ;;
      esac
    done
    printf 'ORPHAN %s %s %s.%sh uncovered=%s repair=%s\n' \
      "$t" "$tip" "$((age_t / 10))" "$((age_t % 10))" \
      "$(git rev-list --count "$tip" --not "$main" $fix_heads)" "$word"
    reported=$((reported + 1))
  done <<EOF
$(git for-each-ref --format='%(refname) %(objectname)' "$ns/handoff/")
EOF
  printf 'orphans: %s stranded, %s superseded; skipped no-body=%s named=%s ancestor=%s young=%s merged-pr=%s no-pr-owed=%s attempt=%s; %s main %s\n' \
    "$reported" "$superseded" "$nb" "$named" "$anc" "$young" "$mrg" "$nopr" "$att" "$REMOTE" "${main:0:7}"
  [ "$reported" = 0 ]
}

self_test() {
  local W pass=0 fail=0 out rc h1 h2 norow r1 r2 r9 v1 v2 ra rf t tt ev n N0 N1 N1b N1c N2 N9
  local N3 N3b N3c N3d N4 DT fa g1 ro n0 realgit want wanttree
  local o1 o2 u1 u2 x1 x2 c1 c2 s1 m1 mb f1 f2 hm mainadv cbase acpin acown acmain acconf nac rac
  W=$(mktemp -d) || { echo "self-test: no temporary directory"; return 1; }
  ok() { pass=$((pass + 1)); printf '  ok   %s\n' "$1"; }
  bad() { fail=$((fail + 1)); printf '  FAIL %s\n' "$1"; }
  expect() { # name condition-rc
    if [ "$2" = 0 ]; then ok "$1"; else bad "$1"; fi
  }
  # A probe reads $out from a here-string, never `echo "$out" | grep -q`. grep -q exits at its
  # match; the echo then writes into a closed pipe. Under `pipefail` that matched probe fails
  # (CI job 132617815989: `echo: write error: Broken pipe`, CARRY-LANDED-UNREAD FAIL).
  outhas() { grep "$@" <<< "$out"; }
  # Hermetic: no global or system git config (identity, hooks, push
  # negotiation) and no auto-maintenance, through the shared helper.
  . "$ROOT/tests/throwaway_git.sh" && throwaway_git_env
  throwaway_git_init "$W/origin.git" -q --bare
  throwaway_git_init "$W/seat" -q && git -C "$W/seat" remote add origin "$W/origin.git"
  git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q --allow-empty -m base
  git -C "$W/seat" push -q origin HEAD:refs/heads/main
  # Real heads carrying a delivery row per pull request (#1990 class E), fixture
  # residue: `dispatch` reads no row (card C5). The dispatch cases name these heads,
  # so they must exist. h1 carries rows for 7, 9, 12, 21, 22, 24 and 30-54 (21-24
  # are the FETCHHEAD/poster arms' pull requests); h2 (a child) inherits them;
  # norow is the base, with none.
  mkdir -p "$W/seat/$ROW_DIR"
  for n in 7 9 12 21 22 24 30 31 32 33 34 35 36 37 38 39 40 $(seq 41 54); do
    printf -- '- [#%s](https://github.com/o/r/pull/%s) — **open**\n' "$n" "$n" > "$W/seat/$ROW_DIR/$n.md"
  done
  git -C "$W/seat" -c user.name=t -c user.email=t@t add -A
  git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q -m "rows for 7, 9, 12, 21, 22, 24"
  h1=$(git -C "$W/seat" rev-parse HEAD)
  git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q --allow-empty -m "a second head, rows inherited"
  h2=$(git -C "$W/seat" rev-parse HEAD)
  norow=$(git -C "$W/seat" rev-parse HEAD~2)
  mkdir -p "$W/ev1" "$W/ev2" "$W/evnone"
  printf 'measured at %s\n' "$h1" > "$W/ev1/run.log"
  printf 'measured at %s\n' "$h2" > "$W/ev2/run.log"
  printf 'nothing here\n' > "$W/evnone/run.log"
  N0=00000000000000000000000000000000
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N0" > "$W/merge0.md"
  printf 'Fix review: approve %s\n\nbus-nonce: %s\n' "$h1" "$N0" > "$W/badgrammar.md"
  printf 'Fix review: merge %s\n\nRESULT ok\n' "$h1" > "$W/nononce.md"
  # The poster stub records its arguments and the body it was handed.
  cat > "$W/poster" <<'P'
#!/bin/bash
printf '%s %s %s\n' "$1" "$2" "$3" >> "$BUS_TEST_CALLS"
cp "$3" "$BUS_TEST_LAST"; printf '%s\n' "${HPO_VERDICT_RELAYED:-}" > "$BUS_TEST_LAST.relayed"
# BUS_TEST_POSTER_GATE: hold inside the poster, lock held, until the gate file exists (a barrier).
if [ -n "${BUS_TEST_POSTER_GATE:-}" ]; then
  : > "$BUS_TEST_POSTER_GATE.in"
  for _ in $(seq 600); do [ -e "$BUS_TEST_POSTER_GATE" ] && break; sleep 0.1; done
fi
[ -z "${BUS_TEST_POSTER_FAIL:-}" ] || { echo "stub refusal"; exit 1; }
P
  chmod +x "$W/poster"
  # The packet renderer stub: writes a packet naming --head (or $BUS_PACK_HEAD), or refuses.
  cat > "$W/packer" <<'P'
printf '%s|' "$@" >> "$BUS_TEST_PACKS"; echo >> "$BUS_TEST_PACKS"
[ -z "${BUS_PACK_REFUSE:-}" ] || { echo "review_packet: REFUSE head-note: planted" >&2; exit 1; }
[ -z "${BUS_PACK_UNAVAILABLE:-}" ] || { echo "review_packet: UNAVAILABLE: planted: no gh" >&2; exit 3; }
while [ $# -gt 0 ]; do case $1 in --head) h=$2; shift 2 ;; --out) o=$2; shift 2 ;; --reviewed-head) d=delta; shift 2 ;; *) shift ;; esac; done
mkdir -p "$(dirname "$o")" && printf '# Review packet\nhead: %s\n## Review scope: %s (planted)\n' "${BUS_PACK_HEAD:-$h}" "${d:-full}" > "$o"
P
  export BUS_TEST_PACKS=$W/packs
  # The head classifier stub (merge_train.py classify --stage <s>, the line classify_cmd prints): GREEN
  # unless BUS_CLASSIFY_RC says otherwise; BUS_CLASSIFY_CAUSE names a not-ready cause (red-introduced).
  cat > "$W/classifier" <<'P'
printf '%s|' "$@" >> "$BUS_TEST_CLASSIFIES"; echo >> "$BUS_TEST_CLASSIFIES"
st=; [ "${7:-}" != --stage ] || st=$8
want_json=; for a in "$@"; do [ "$a" = --json ] && want_json=1; done
# BUS_CLASSIFY_RED_AT: RED at that one head, GREEN at every other (the automatic carry's arms).
if [ -n "${BUS_CLASSIFY_RED_AT:-}" ]; then [ "$2" = "$BUS_CLASSIFY_RED_AT" ] && BUS_CLASSIFY_RC=1 || BUS_CLASSIFY_RC=0; fi
rc=${BUS_CLASSIFY_RC:-0}
if [ -n "$want_json" ]; then
  case $rc in
    0) printf '{"schema":1,"word":"GREEN","answer":"ready","cause":"none","exit_code":0,"waits":[],"reds":{}}\n' ;;
    1) if [ -n "${BUS_CLASSIFY_INTRO:-}" ]; then
         printf '{"schema":1,"word":"RED","answer":"not-ready","cause":"red-introduced","exit_code":1,"waits":[],"reds":{"governance / instrument-self-tests":{"class":"introduced"}}}\n'
       else
         printf '{"schema":1,"word":"RED","answer":"not-ready","cause":"%s","exit_code":1,"waits":[],"reds":{"tests / fast gate":{"class":"%s"}}}\n' "${BUS_CLASSIFY_CAUSE:-red-introduced}" "${BUS_CLASSIFY_CLASS:-introduced}"
       fi ;;
    3) if [ "${BUS_CLASSIFY_CAUSE:-checks}" = claimnotes-conflict ]; then
         printf '{"schema":1,"word":"WAIT","answer":"pending","cause":"claimnotes-conflict","exit_code":3,"waits":[],"reds":{}}\n'
       else
         printf '{"schema":1,"word":"WAIT","answer":"pending","cause":"checks","exit_code":3,"waits":["tests / fast gate"],"reds":{}}\n'
       fi ;;
    4) printf '{"schema":1,"word":"APPROVAL-OWED","answer":"ready","cause":"approval","exit_code":4,"waits":[],"reds":{"budget-raise-gate":{"class":"introduced"}}}\n' ;;
    *) echo "REFUSE proof: could not read main-protect-checks's required contexts; no proof is judged against a guessed list" ;;
  esac
else
  case $rc in
    0) echo "GREEN $2 pending: none red: none stage: $st ready cause: none reds: none" ;;
    1) if [ -n "${BUS_CLASSIFY_INTRO:-}" ]; then
         echo "RED $2 pending: none red: none stage: $st not-ready cause: red-introduced reds: governance / instrument-self-tests=introduced"
       else echo "RED $2 pending: none red: tests / fast gate stage: $st not-ready cause: ${BUS_CLASSIFY_CAUSE:-red-introduced} reds: tests / fast gate=${BUS_CLASSIFY_CLASS:-introduced}"; fi ;;
    3) echo "WAIT $2 pending: tests / fast gate red: none stage: $st pending cause: checks reds: none" ;;
    4) echo "APPROVAL-OWED $2 pending: none red: budget-raise-gate stage: $st ready cause: approval reds: budget-raise-gate=introduced" ;;
    *) echo "REFUSE proof: could not read main-protect-checks's required contexts; no proof is judged against a guessed list" ;;
  esac
fi
exit "$rc"
P
  export BUS_TEST_CLASSIFIES=$W/classifies
  # The inherited-red reader stub (HPO_BUS_INHERITED; R11-CIRED-INHERITED): CLEAR unless BUS_INHERITED_RC says otherwise.
  cat > "$W/inherited" <<'P'
case ${BUS_INHERITED_RC:-0} in
  0) echo CLEAR ;;
  1) echo "INHERITED tests / fast base=bbbbbbbb red-at=cccccccc tip=${BUS_INHERITED_TIP:-red}" ;;
  *) echo "UNREAD planted" ;;
esac
exit "${BUS_INHERITED_RC:-0}"
P
  # The read-back stub (merge_train.py posted-verdict <pr>): found when the poster stub was called for
  # <pr> and BUS_POSTED_MISS is unset; else the read's not-posted line, rc 1.
  cat > "$W/posted" <<'P'
if [ -z "${BUS_POSTED_MISS:-}" ] && grep -q "^o/r $2 " "$BUS_TEST_CALLS"; then echo "VERDICT planted 1"; exit 0; fi
echo "verdict/$2 at planted is confirmed and not posted"; exit 1
P
  export BUS_TEST_CALLS=$W/calls BUS_TEST_LAST=$W/last
  : > "$W/calls"
  # BUS_ID picks the identity directory: $W/ap holds the approver's key (the
  # orchestrator's machine), $W/fx a key a fixer made itself under the same
  # name, $W/noid none (every seat).
  mkdir -p "$W/ap" "$W/fx" "$W/noid"
  openssl genrsa -out "$W/ap/identity-approver.pem" 2048 2>/dev/null
  openssl genrsa -out "$W/fx/identity-approver.pem" 2048 2>/dev/null
  # HOME is the scratch directory, so the state dir is under it and a posted
  # evidence path renders `~/`-relative (#2310); the seat interpreter keeps
  # the state dir it had, which its shim resolves under the real home.
  RH=$HOME
  run() { (cd "$W/seat" && HPO_BUS_STATE=$W/state HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r \
           HPO_BUS_LEDGER=$W/ledger/cloud-relay.log HPO_BUS_GH="${BUS_GH:-bash $W/ghstub}" HPO_BUS_PACKER="bash $W/packer" \
           HPO_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HPO_BUS_POSTED="bash $W/posted" HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} HOME=$W \
           HPO_IDENTITY_DIR=${BUS_ID:-$W/ap} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }  # home-ok: HPO_STATE_DIR keeps the seat shim's venv root
  seat() { BUS_ID=$W/noid run "$@"; }
  calls() { grep -c . "$W/calls"; }
  tip() { git -C "$W/origin.git" rev-parse "$1"; }
  # A raw commit in the seat clone, printed and not pushed: VERDICT.md from stdin, evidence/run.log
  # naming $1 when $1 is given, the message from $2.
  raw() {
    local b e tr
    b=$(git -C "$W/seat" hash-object -w --stdin)
    if [ -n "$1" ]; then
      e=$(printf 'measured at %s\n' "$1" | git -C "$W/seat" hash-object -w --stdin)
      e=$(printf '100644 blob %s\trun.log\n' "$e" | git -C "$W/seat" mktree)
      tr=$(printf '100644 blob %s\tVERDICT.md\n040000 tree %s\tevidence\n' "$b" "$e" | git -C "$W/seat" mktree)
    else tr=$(printf '100644 blob %s\tVERDICT.md\n' "$b" | git -C "$W/seat" mktree)
    fi
    printf '%s' "$2" | git -C "$W/seat" commit-tree "$tr"
  }

  # -x: the whole default line, so this pin cannot match itself.
  grep -qxF '  if [ -f "$ROOT/tools/audit/app_comment.sh" ]; then POSTER=$ROOT/tools/audit/app_comment.sh; else POSTER=$ROOT/tools/pr/app_comment.sh; fi' \
    "$ROOT/tools/audit/seat/bus.sh" && test -f "$ROOT/tools/pr/app_comment.sh"
  expect "a verdict posts as a comment through app_comment.sh, never as an approving review" $?

  out=$(seat push-verdict 7 "$W/badgrammar.md" "$W/ev1"); rc=$?
  [ $rc != 0 ] && outhas -q "outside fix-review.md's grammar"; expect "push-verdict refuses a first line outside the grammar" $?
  out=$(seat push-verdict 7 "$W/nononce.md" "$W/ev1"); rc=$?
  [ $rc != 0 ] && outhas -q "no 'bus-nonce"; expect "push-verdict refuses a verdict with no nonce line" $?
  out=$(seat push-verdict 7 "$W/merge0.md" "$W/evnone"); rc=$?
  [ $rc != 0 ] && outhas -q "names the head $h1"; expect "push-verdict refuses evidence that names no head" $?
  out=$(seat push-verdict 7 "$W/merge0.md"); rc=$?
  [ $rc != 0 ] && outhas -q "no evidence directory"; expect "push-verdict refuses a verdict with no evidence directory" $?
  mkdir -p "$W/evcc" "$W/evok" && echo "$h1" > "$W/evcc/HEAD.txt" && echo "$h1" > "$W/evcc/head.txt" \
    && echo "$h1" > "$W/evok/HEAD.txt" && echo "$h1" > "$W/evok/other.txt"
  out=$(seat push-verdict 7 "$W/merge0.md" "$W/evcc"); rc=$?
  [ $rc != 0 ] && outhas -q "collide case-insensitively.*HEAD.txt and head.txt"; expect "push-verdict refuses evidence names that differ only by case, naming both" $?
  out=$(seat push-verdict 7 "$W/merge0.md" "$W/evok"); rc=$?
  ! outhas -q "collide case-insensitively"; expect "push-verdict lets distinct evidence names past the case check (null control)" $?
  out=$(seat push-verdict 7x "$W/merge0.md" "$W/ev1"); rc=$?
  [ $rc != 0 ] && outhas -q "not a number"; expect "push-verdict refuses a non-numeric pull request" $?
  git -C "$W/seat" ls-remote --exit-code origin 'refs/heads/review/*' >/dev/null 2>&1
  [ $? = 2 ]; expect "no refused push left a review ref" $?

  out=$(run watch --once --post); rc=$?
  [ $rc = 0 ] && outhas -q "baseline of 0 ref" && [ "$(calls)" = 0 ]
  expect "a first pass records a baseline and posts nothing" $?

  # The forgeries PROC-4's round-1 review drove: any seat can push a
  # well-formed verdict with evidence, on either family, so no ref posts alone.
  # push-verdict refuses an undispatched verdict, so a forger pushes the ref by hand.
  t=$(printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N0" | raw "$h1" "verdict: #11 forged")
  git -C "$W/seat" push -q origin "$t:refs/heads/review/11"
  rf=$(tip review/11)
  t=$(printf 'Fix review: merge %s\n' "$h1" | raw "$h1" "verdict: #12 forged")
  git -C "$W/seat" push -q origin "$t:refs/heads/verdict/12"
  out=$(run watch --once --post)
  outhas -q "^BUS undispatched 11 $rf" && outhas -q "^BUS unsigned 12 $t" && [ "$(calls)" = 0 ]
  expect "watch --post posts neither a forged proposal nor a forged verdict ref" $?
  out=$(run confirm 11 "$rf")
  outhas -q "^BUS undispatched 11 $rf" && [ "$(calls)" = 0 ] \
    && ! git -C "$W/seat" ls-remote --exit-code origin refs/heads/verdict/11 >/dev/null 2>&1
  expect "confirm promotes no proposal that was never dispatched" $?

  # A fixer's own key under the approver's file name signs nothing that posts.
  t=$(printf 'Fix review: merge %s\n' "$h1" | raw "$h1" x)
  t=$(printf 'verdict: #13 forged\n\nbus-signature: %s' \
      "$(printf 'hpo-bus verdict 13 %s\n' "$(git -C "$W/seat" rev-parse "$t^{tree}")" \
         | openssl dgst -sha256 -sign "$W/fx/identity-approver.pem" | openssl base64 -A)" \
      | git -C "$W/seat" commit-tree "$(git -C "$W/seat" rev-parse "$t^{tree}")")
  git -C "$W/seat" push -q origin "$t:refs/heads/verdict/13"
  out=$(run watch --once --post)
  outhas -q "^BUS unsigned 13 $t" && [ "$(calls)" = 0 ]
  expect "a verdict signed with a key that is not the approver's does not post" $?

  # THE REGISTRY'S CLOSE (R10-ORCH-DISPATCH-REG): a reviewer-fire the relay opened at a head is
  # closed by the dispatch at that head, and one at another head stays open (its null control).
  lg() { python3 -I "$ROOT/tools/audit/seat/ledger.py" --log "$W/ledger/cloud-relay.log" "$@"; }
  lg open reviewer-fire 7 "$h1" nonce=relay && lg open reviewer-fire 12 "$h2" nonce=relay
  N1=$(run dispatch 7 "$h1" cmsg_R | sed -n 's/^bus-nonce: //p')
  [[ $N1 =~ ^[0-9a-f]{32}$ ]] && grep -qE "^7 $h1 cmsg_R $N1 [0-9]{4}-[0-9-]{5}T[0-9:]{8}Z -\$" "$W/state/dispatched"
  expect "dispatch records pr, head, reviewer, nonce, time and no model, and prints a fresh nonce" $?
  out=$(lg board)
  awk -F'\t' -v h="$h1" -v w="dispatched cmsg_R nonce=${N1:0:8}" \
      '$1 == "close" && $3 == "reviewer-fire" && $4 == "7" && $5 == h && $6 == w { f = 1 } END { exit !f }' "$W/ledger/events.tsv" \
    && ! outhas -q "reviewer-fire 7 " && outhas -q "reviewer-fire 12 $h2"
  expect "dispatch closes reviewer-fire at its pr and head in the ledger; another head's stays open" $?
  N1b=$(run dispatch 12 "$h1" cmsg_Q | sed -n 's/^bus-nonce: //p')
  [ "$N1" != "$N1b" ]; expect "two dispatches mint two nonces" $?
  out=$(run dispatch 12 "$h1" cmsg_Q2 --nonce "$N1b" --model opus); rc=$?
  [ $rc = 0 ] && [ "$out" = "review-packet: ~/state/packets/12-$h1.md
bus-nonce: $N1b" ] && [ "$(grep -c " $N1b " "$W/state/dispatched")" = 2 ] \
    && tail -n 1 "$W/state/dispatched" | grep -qE "^12 $h1 cmsg_Q2 $N1b [^ ]+Z opus\$"
  expect "dispatch --nonce re-records a minted nonce at its own head with the seat's model, minting none" $?
  out=$(run dispatch 7 "$h1" cmsg_Q3 --nonce "$N1b"); rc=$?
  [ $rc != 0 ] && outhas -q "belongs to pull request #12" && [ "$(grep -c " $N1b " "$W/state/dispatched")" = 2 ]
  expect "dispatch --nonce refuses a nonce minted for another pull request, and records nothing" $?
  # seat_gen: a superseded generation dispatches nothing; the current one (null control) records as before.
  mkdir -p "$W/gen" && printf '2 1\n' > "$W/gen/roster.gen"
  nb=$(wc -l < "$W/state/dispatched" | tr -d ' ')
  out=$(HPO_STATE_DIR=$W/gen HPO_SEAT_GEN=roster=1 run dispatch 7 "$h1" cmsg_G1); rc=$?
  [ $rc != 0 ] && outhas -q "SUPERSEDED roster gen=1 held=2" && [ "$(wc -l < "$W/state/dispatched" | tr -d ' ')" = "$nb" ]
  expect "dispatch under a superseded HPO_SEAT_GEN refuses and records nothing" $?
  out=$(HPO_STATE_DIR=$W/gen HPO_SEAT_GEN=roster=2 run dispatch 7 "$h1" cmsg_G2); rc=$?
  [ $rc = 0 ] && [ "$(wc -l < "$W/state/dispatched" | tr -d ' ')" = "$((nb + 1))" ]
  expect "dispatch under the current HPO_SEAT_GEN records as before (null control)" $?
  # Card C4: once verdict/<pr> holds a merge verdict at the head, a dispatch there is refused. The
  # arms below that need a fresh dispatch for such a pull request set the verdict ref aside for it.
  dhid() { local t; t=$(tip "verdict/$1" 2>/dev/null) && git -C "$W/seat" push -q origin ":refs/heads/verdict/$1"
           run dispatch "$@"; local rc=$?
           [ -z "$t" ] || git -C "$W/seat" push -q origin "$t:refs/heads/verdict/$1"; return $rc; }
  # Card C5: the per-PR delivery row is retired, so a head without one dispatches. `norow` is the base.
  out=$(run dispatch 7 "$norow" cmsg_Z); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '
  expect "dispatch no longer requires the head to carry a delivery row (card C5)" $?
  mb0=$(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1); git -C "$W/seat" fetch -q origin main
  # THE REVIEW CARRY (R10-REVIEW-CARRY; tvofi, 2026-10-27). A fresh nonce over a
  # head whose range against the named reviewed head is clean starts a second
  # reviewer for a proof that did not move. `hm` is a merge-only move (main
  # advances, the branch merges it); `h2c` carries a code line. One
  # command, opposite answers: `review_carry.py` decides, dispatch refuses or
  # mints. origin/main is restored below so the orphans arms keep their base.
  cbase=$(git -C "$W/seat" rev-parse "origin/main")
  git -C "$W/seat" checkout -q -b carry-main "$h1"
  printf 'main moves\n' > "$W/seat/main-move.txt"
  git -C "$W/seat" add main-move.txt
  git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q -m "main moves on"
  mainadv=$(git -C "$W/seat" rev-parse HEAD)
  git -C "$W/seat" push -q origin HEAD:refs/heads/main
  git -C "$W/seat" checkout -q -b carry "$h1"
  git -C "$W/seat" -c user.name=t -c user.email=t@t merge -q --no-ff \
    -m "Merge remote-tracking branch 'origin/main' into carry" "$mainadv"
  hm=$(git -C "$W/seat" rev-parse HEAD)
  # P348: only a MERGE verdict carries. verdict/31's latest verdict naming the
  # reviewed head decides; vc pushes one more verdict commit on top.
  vc() { local t p; p=$(git -C "$W/seat" ls-remote origin refs/heads/verdict/31 | cut -f1)
         t=$(git -C "$W/seat" commit-tree "$(git -C "$W/seat" rev-parse "$h1^{tree}")" ${p:+-p "$p"} \
               -m "verdict: #31 Fix review: $1 $2${3:+ $3}") && git -C "$W/seat" push -q origin "$t:refs/heads/verdict/31"; }
  vc merge "$h1"
  out=$(seat dispatch 31 "$hm" cmsg_C1 --reviewed-head "$h1"); rc=$?
  [ $rc != 0 ] && outhas -q "review_carry: CARRY" \
    && outhas -q "reviewed head $h1" \
    && ! outhas -q '^bus-nonce: ' \
    && [ "$(grep -c "^31 " "$W/state/dispatched")" = 0 ] \
    && ! python3 -I "$ROOT/tools/audit/seat/ledger.py" --log "$W/ledger/cloud-relay.log" board 2>/dev/null \
         | grep -q "reviewer-fire 31 "
  expect "null control (P348): a merge verdict at the reviewed head over a clean range refuses to mint, naming the reviewed head, and records nothing" $?
  vc blocked "$h1" "metric-gamed: planted"
  out=$(seat dispatch 31 "$hm" cmsg_C3 --reviewed-head "$h1"); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' \
    && outhas -qF "review-carry: $h1 was blocked, so a fresh review is owed" \
    && [ "$(grep -c "^31 $hm cmsg_C3 " "$W/state/dispatched")" = 1 ]
  expect "P348: a blocked verdict at the reviewed head over a clean range mints, says why, and records (#3045 r3)" $?
  tail -n 1 "$W/packs" | grep -q "^render|--pr|31|--head|$hm|--out|[^|]*|--reviewed-head|$h1|\$"
  expect "a later round's dispatch hands the renderer its --reviewed-head, so the packet is the delta (fix-review.md 12; null: the harness dispatch below passes none)" $?
  vc merge "$h1"; vc blocked "$h2" "harness: another head"; n=$(grep -c . "$W/state/dispatched")
  out=$(seat dispatch 31 "$hm" cmsg_C4 --reviewed-head "$h1"); rc=$?
  [ $rc != 0 ] && outhas -q "review_carry: CARRY" && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "P348: the latest verdict naming the reviewed head decides -- blocked then merge refuses, a blocked verdict at another head aside (#2962)" $?
  # Card C4: no --reviewed-head derives it from verdict/<pr>'s latest merge verdict.
  n=$(grep -c . "$W/state/dispatched")
  out=$(seat dispatch 31 "$hm" cmsg_D1); rc=$?
  [ $rc != 0 ] && outhas -q "review_carry: CARRY" && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "card C4: a dispatch without --reviewed-head derives it from the latest merge verdict and refuses a clean carry" $?
  out=$(seat dispatch 31 "$h1" cmsg_D2); rc=$?
  [ $rc != 0 ] && outhas -q "already holds a merge verdict -- no second reviewer (card C4)" && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "card C4: a second reviewer at the head that already holds a merge verdict is refused" $?
  git -C "$W/seat" push -q origin :refs/heads/verdict/31; vc blocked "$h1" "metric-gamed: planted"
  out=$(seat dispatch 31 "$hm" cmsg_D3); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ]
  expect "null control (card C4): a pull request whose only verdict is blocked dispatches without --reviewed-head" $?
  vc merge "$h1"
  git -C "$W/seat" push -q origin :refs/heads/verdict/31
  out=$(seat dispatch 31 "$hm" cmsg_C5 --reviewed-head "$h1"); rc=$?
  [ $rc = 0 ] && outhas -qF "review-carry: $h1 has no verdict, so a fresh review is owed" \
    && [ "$(grep -c "^31 $hm cmsg_C5 " "$W/state/dispatched")" = 1 ]
  expect "P348: a reviewed head with no verdict at all carries nothing, so it mints" $?
  n=$(grep -c . "$W/state/dispatched")
  out=$(HPO_BUS_REMOTE=$W/missing.git seat dispatch 31 "$hm" cmsg_C6 --reviewed-head "$h1"); rc=$?
  [ $rc != 0 ] && outhas -qF "cannot read verdict/31 to learn what the review at $h1 decided" \
    && ! outhas -q '^bus-nonce: ' \
    && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "P348: an unreadable verdict/<pr> over a clean range refuses, and records nothing" $?
  # `h2` alone is an empty commit, which carries (Lever L6): one code line on it.
  git -C "$W/seat" checkout -q --detach "$h2"; printf 'code\n' > "$W/seat/carry-code.txt"
  git -C "$W/seat" add carry-code.txt; git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q -m "fix: one code line"
  h2c=$(git -C "$W/seat" rev-parse HEAD)
  out=$(seat dispatch 31 "$h2c" cmsg_C2 --reviewed-head "$h1"); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' \
    && [ "$(grep -c "^31 $h2c " "$W/state/dispatched")" = 1 ]
  expect "null control: dispatch mints at a head that does carry code" $?
  git -C "$W/seat" checkout -q main
  git -C "$W/seat" push -q -f origin "$cbase:refs/heads/main"
  # DISPATCH AT THE HANDOFF (Carry 0): a topic-keyed record before the PR exists, re-keyed to #N by open_pr.sh.
  git -C "$W/seat" push -q origin "$h1:refs/heads/handoff/ht1" "$h1:refs/heads/handoff-body/ht1"
  n=$(grep -c . "$W/state/dispatched")
  out=$(seat dispatch-handoff ht1 "$h1" cmsg_H --model sonnet); rc=$?
  hn=$(echo "$out" | sed -n 's/^bus-nonce: //p')
  [ $rc = 0 ] && [[ $hn =~ ^[0-9a-f]{32}$ ]] && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ] \
    && grep -q "^topic:ht1 $h1 cmsg_H $hn .* sonnet\$" "$W/state/dispatched" && ! grep -q "^ht1 " "$W/state/dispatched"
  expect "dispatch-handoff at the handoff tip mints a nonce and records it under topic:<topic>, never under a pull-request number" $?
  grep -qx -- "$hn -" "$W/state/docs-nonces"; expect "docs line: a handoff dispatch notes its nonce, so its review owes the line" $?
  out=$(seat dispatch-handoff ht1 "$h1" cmsg_H2); rc=$?
  [ $rc != 0 ] && outhas -q "already has a reviewer dispatched at $h1" && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ]
  expect "a second reviewer at the same handoff head is refused and records nothing" $?
  out=$(seat dispatch-handoff ht1 "$h2" cmsg_H3); rc=$?
  [ $rc != 0 ] && outhas -q "handoff/ht1 is at $h1, not $h2" && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ]
  expect "null control: a head that is not the handoff tip is refused (a moved handoff is re-dispatched, never reviewed stale)" $?
  out=$(seat dispatch-handoff nosuch "$h1" cmsg_H4); rc=$?
  [ $rc != 0 ] && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ]; expect "a topic with no handoff ref is refused" $?
  # THE REVIEW GATE AT THE HANDOFF (part B): with a pull request, the review column is asked at its live head.
  printf '#!/bin/bash\nprintf "%%s\\n" "$BUS_LIVE"\n' > "$W/ghlive2"
  git -C "$W/seat" push -q origin "$h2:refs/heads/handoff/ht9" "$h2:refs/heads/handoff-body/ht9"
  out=$(BUS_GH="bash $W/ghlive2" BUS_LIVE=$h1 BUS_CLASSIFY_RC=3 seat dispatch-handoff ht9 "$h2" cmsg_H9 --pr 58); rc=$?
  [ $rc = 3 ] && outhas -qF "bus: PENDING $h1 waits on: tests / fast gate" && ! outhas -q '^bus-nonce: ' \
    && ! grep -q "^topic:ht9 " "$W/state/dispatched" && grep -qx "classify|$h1|--repo|o/r|--pr|58|--stage|review|--json|" <<< "$(tail -n 1 "$W/classifies")"
  expect "part B: dispatch-handoff with a pull request asks the review stage at its live head and mints nothing while it is pending" $?
  out=$(BUS_GH="bash $W/ghlive2" BUS_LIVE=nohead seat dispatch-handoff ht9 "$h2" cmsg_H9 --pr 58); rc=$?
  [ $rc != 0 ] && outhas -q "cannot read #58's live head" && ! grep -q "^topic:ht9 " "$W/state/dispatched"
  expect "dispatch-handoff with an unreadable pull-request head mints nothing" $?
  out=$(BUS_GH="bash $W/ghlive2" BUS_LIVE=$h1 seat dispatch-handoff ht9 "$h2" cmsg_H9 --pr 58); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' && grep -q "^topic:ht9 $h2 cmsg_H9 " "$W/state/dispatched"
  expect "null control (part B): the same handoff dispatch at a ready pull-request head mints and records" $?
  git -C "$W/seat" push -q origin :refs/heads/handoff/ht9 :refs/heads/handoff-body/ht9
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$hn" > "$W/hmerge.md"
  out=$(seat push-verdict 55 "$W/hmerge.md" "$W/ev1"); rc=$?
  [ $rc != 0 ] && outhas -q "unknown nonce"; expect "before the re-key, the topic's nonce binds to no pull request (push-verdict refuses it)" $?
  out=$(seat rekey ht1 55); rc=$?
  [ $rc = 0 ] && outhas -qx "BUS rekeyed ht1 -> #55 (1 record(s) added)" \
    && grep -q "^55 $h1 cmsg_H $hn .* sonnet\$" "$W/state/dispatched" && grep -qx "ht1 $h1 55" "$W/state/rekeyed"
  expect "rekey appends the topic's record under the pull request and notes it in rekeyed" $?
  out=$(seat rekey ht1 55); rc=$?
  [ $rc = 0 ] && outhas -qx "BUS rekeyed ht1 -> #55 (0 record(s) added)" && [ "$(grep -c "^55 $h1 cmsg_H " "$W/state/dispatched")" = 1 ]
  expect "a second rekey is idempotent (open_pr.sh re-run adds nothing)" $?
  out=$(seat push-verdict 55 "$W/hmerge.md" "$W/ev1"); rc=$?
  [ $rc = 0 ]; expect "after the re-key the handoff-dispatched verdict proposes on #55 at the handoff head" $?
  git -C "$W/seat" push -q origin :refs/heads/review/55
  # Carry 28: dispatch-handoff re-keys the new record itself whenever the PR is known (a rekeyed line, or --pr N).
  git -C "$W/seat" push -q origin "$h2:refs/heads/handoff/ht1"
  out=$(BUS_GH="bash $W/ghlive2" BUS_LIVE=$h2 seat dispatch-handoff ht1 "$h2" cmsg_H5); rc=$?
  hn2=$(echo "$out" | sed -n 's/^bus-nonce: //p')
  [ $rc = 0 ] && grep -q "^55 $h2 cmsg_H5 $hn2 " "$W/state/dispatched" && grep -qx "ht1 $h2 55" "$W/state/rekeyed"
  expect "a second dispatch-handoff for a topic already re-keyed to #55 adds a 55 record and a rekeyed line (carry 28)" $?
  git -C "$W/seat" push -q origin "$h1:refs/heads/handoff/ht3" "$h1:refs/heads/handoff-body/ht3"
  out=$(BUS_GH="bash $W/ghlive2" BUS_LIVE=$h1 seat dispatch-handoff ht3 "$h1" cmsg_H6 --pr 57); rc=$?
  hn3=$(echo "$out" | sed -n 's/^bus-nonce: //p')
  [ $rc = 0 ] && grep -q "^57 $h1 cmsg_H6 $hn3 " "$W/state/dispatched" && grep -qx "ht3 $h1 57" "$W/state/rekeyed"
  expect "--pr 57 keys a fresh topic at dispatch (carry 28)" $?
  git -C "$W/seat" push -q origin "$h1:refs/heads/handoff/ht4" "$h1:refs/heads/handoff-body/ht4"
  out=$(seat dispatch-handoff ht4 "$h1" cmsg_H7); rc=$?
  [ $rc = 0 ] && grep -q "^topic:ht4 $h1 " "$W/state/dispatched" && ! grep -q "^[0-9]* $h1 cmsg_H7 " "$W/state/dispatched" && ! grep -q "^ht4 " "$W/state/rekeyed"
  expect "null control: a topic with no PR and no --pr stays topic:-only, so HELD-NOPR is unchanged (carry 28)" $?
  out=$(seat dispatch-handoff ht4 "$h2" cmsg_H8 --pr x); rc=$?
  [ $rc != 0 ] && outhas -q "dispatch-handoff: --pr takes a pull-request number" && ! grep -q " cmsg_H8 " "$W/state/dispatched"
  expect "--pr takes a number, refused before anything is recorded (carry 28)" $?
  # The rekeyed lookup takes the LAST numeric line for the topic: a later re-key wins, a non-numeric third field is skipped.
  git -C "$W/seat" push -q origin "$h1:refs/heads/handoff/ht5" "$h1:refs/heads/handoff-body/ht5"
  printf 'ht5 %s 58\nht5 %s 59\nht5 %s -\n' "$h1" "$h1" "$h1" >> "$W/state/rekeyed"
  out=$(BUS_GH="bash $W/ghlive2" BUS_LIVE=$h1 seat dispatch-handoff ht5 "$h1" cmsg_H9); rc=$?
  hn5=$(echo "$out" | sed -n 's/^bus-nonce: //p')
  [ $rc = 0 ] && grep -q "^59 $h1 cmsg_H9 $hn5 " "$W/state/dispatched" && ! grep -q "^58 $h1 cmsg_H9 " "$W/state/dispatched"
  expect "a topic re-keyed to #58 then #59 (then a non-numeric line) keys the new record to #59 alone (carry 28)" $?
  git -C "$W/seat" push -q origin :refs/heads/handoff/ht3 :refs/heads/handoff-body/ht3 :refs/heads/handoff/ht4 :refs/heads/handoff-body/ht4 \
    :refs/heads/handoff/ht5 :refs/heads/handoff-body/ht5
  out=$(seat rekey never 56); rc=$?
  [ $rc = 3 ] && outhas -q "never has no handoff dispatch" && ! grep -q "^56 " "$W/state/dispatched"
  expect "null control: a topic with no handoff dispatch re-keys nothing (rc 3), so open_pr.sh stays quiet" $?
  git -C "$W/seat" push -q origin :refs/heads/handoff/ht1 :refs/heads/handoff-body/ht1  # the orphans arms below keep their base
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N1" > "$W/merge.md"
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N1b" > "$W/othernonce.md"
  # push-verdict binds the nonce to its dispatch before it proposes. A nonce no
  # dispatch minted, or one a dispatch minted for another pull request, is
  # refused here rather than surfacing at confirm once the seat has gone idle.
  out=$(seat push-verdict 7 "$W/merge0.md" "$W/ev1"); rc=$?
  [ $rc != 0 ] && outhas -q "unknown nonce"; expect "push-verdict refuses a nonce no dispatch minted" $?
  out=$(seat push-verdict 7 "$W/othernonce.md" "$W/ev1"); rc=$?
  [ $rc != 0 ] && outhas -q "belongs to pull request #12"; expect "push-verdict refuses another pull request's nonce" $?
  git -C "$W/seat" ls-remote --exit-code origin 'refs/heads/review/7' >/dev/null 2>&1
  [ $? = 2 ]; expect "no refused proposal left a review/7 ref" $?

  git -C "$W/seat" push -q origin HEAD:refs/heads/handoff/t1
  out=$(seat push-verdict 7 "$W/merge.md" "$W/ev1"); rc=$?
  ra=$(tip review/7)
  [ $rc = 0 ]; expect "push-verdict proposes a verdict its own dispatch minted the nonce for" $?
  N1c=$(run dispatch 7 "$h1" cmsg_R --model opus | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N1c" > "$W/merge-ff.md"
  out=$(seat push-verdict 7 "$W/merge-ff.md" "$W/ev1"); rc=$?
  r1=$(tip review/7)
  [ $rc = 0 ] && [ "$(tip review/7^)" = "$ra" ]; expect "push-verdict proposes on review/<pr>, fast-forwarding it" $?
  out=$(run watch --once --post)
  outhas -qx "BUS handoff t1 $(git -C "$W/seat" rev-parse HEAD)"; expect "watch reports a new handoff ref" $?
  outhas -qx "BUS review 7 $r1"; expect "watch reports a new review ref" $?
  outhas -q "^BUS unconfirmed 7 $r1: read cmsg_R's own output .*bus.sh confirm 7 $r1" && [ "$(calls)" = 0 ]
  expect "a dispatched proposal waits for the orchestrator's confirmation, naming the reviewer" $?
  out=$(run confirm 7 "$ra")
  outhas -q "^BUS refused 7 $ra: the tip of review/7 is $r1" && [ "$(calls)" = 0 ]
  expect "a confirmation for a commit that is not the tip posts nothing" $?
  out=$(seat confirm 7 "$r1"); rc=$?
  [ $rc != 0 ] && outhas -q "no hpo-approver key" && [ "$(calls)" = 0 ]
  expect "confirm refuses on a machine without the approver key" $?
  # The event add (R10-FLOW-AUTOTRAIN): a stub `add` that records its argv and
  # prints a train's line; HPO_BUS_TRAIN_STATE turns the add on.
  printf '#!/bin/bash\nprintf "%%s|" "$@" >> "%s/train-argv"; echo; echo "ADDED #$2 to the live train (pid 1)"\n' "$W" > "$W/addstub"
  out=$(HPO_BUS_TRAIN_STATE=$W/train HPO_BUS_TRAIN_MANDATE=M1 HPO_BUS_TRAIN_CMD="bash $W/addstub" run confirm 7 "$r1")
  v1=$(tip verdict/7)
  outhas -q "^BUS posted 7 $v1 Fix review: merge $h1" && [ "$(calls)" = 1 ]; expect "confirm signs the proposal onto verdict/<pr> and posts it once" $?
  [ "$(echo "$out" | tail -n 1)" = "BUS train-add 7 rc=0 ADDED #7 to the live train (pid 1)" ] \
    && [ "$(cat "$W/train-argv")" = "add|7|$h1|--repo|o/r|--state-dir|$W/train|--mandate|M1|--auto|" ]
  expect "a posted merge verdict is added to the train at its head, after the post (the event add)" $?
  # The hold (R10-FLY-RELAY-HOLD): train_add reads the relay's cloud-handoff-hold file through its `held`.
  mkdir -p "$W/hold"; : > "$W/train-argv"
  hm="Fix review: merge $h1"
  mkdir -p "$W/tstate"; tadd() { S=$W/tstate REPO=o/r HPO_STATE_DIR=$W/hold HPO_BUS_TRAIN_STATE=$W/train HPO_BUS_TRAIN_CMD="bash $W/addstub" train_add "$@"; }
  printf '# hold\n7\n' > "$W/hold/cloud-handoff-hold"
  out=$(tadd 7 "$hm"); [ "$out" = "BUS train-add 7 held (cloud-handoff-hold, rc=0)" ] && [ ! -s "$W/train-argv" ]
  expect "a PR listed in the hold file is not added to the train" $?
  out=$(tadd 8 "$hm"); outhas -q "^BUS train-add 8 rc=0 " && [ -s "$W/train-argv" ]
  expect "a PR the hold file does not list is added (null control for the skip)" $?
  : > "$W/train-argv"; : > "$W/hold/cloud-handoff-hold"
  out=$(tadd 7 "$hm"); outhas -q "^BUS train-add 7 rc=0 " && [ -s "$W/train-argv" ]
  expect "an empty hold file adds as before (null control)" $?
  : > "$W/train-argv"; printf 'seven\n' > "$W/hold/cloud-handoff-hold"
  out=$(tadd 7 "$hm"); [ "$out" = "BUS train-add 7 held (cloud-handoff-hold, rc=2)" ] && [ ! -s "$W/train-argv" ]
  expect "a malformed hold file adds nothing (never hold-none)" $?
  rm -f "$W/hold/cloud-handoff-hold"; : > "$W/train-argv"
  [ "$(tip "verdict/7^{tree}")" = "$(tip "review/7^{tree}")" ]; expect "the signed verdict carries the reviewer's tree unchanged" $?
  git -C "$W/origin.git" log -1 --format=%B "$v1" | grep -qx "bus-model: opus"
  expect "the signed verdict names the model its dispatch recorded (bus-model:)" $?
  grep -q "^bus: verdict/7 at $v1, confirmed from cmsg_R (review/7 at $r1);" "$W/last"; expect "the posted body names the reviewer and the proposal" $?
  [ "$(head -n 1 "$W/last")" = "Fix review: merge $h1" ]; expect "the posted body keeps the reviewer's first line" $?
  ev=$(sed -n 's/^bus: .*; evidence: //p' "$W/last")
  case $ev in "~/"*) [ -d "$W/${ev#\~/}" ] && grep -rqF "$h1" "$W/${ev#\~/}" ;; *) false ;; esac
  expect "the posted body cites its evidence directory home-relative (~/), and it names the head (#2310)" $?
  ! grep -qF "$W" "$W/last"; expect "and the posted body carries no home path at all" $?
  grep -q "^o/r 7 " "$W/calls"; expect "the poster is called with the repository and pull request" $?
  out=$(run watch --once --post); rc=$?
  [ $rc = 0 ] && ! outhas -q "^BUS refused" && [ "$(calls)" = 1 ]; expect "watch passes over a verdict it already posted" $?
  out=$(run watch --once --post); rc=$?
  [ $rc = 0 ] && [ -z "$out" ]; expect "an unchanged pass reports and posts nothing" $?
  out=$(run post 7); rc=$?
  [ $rc != 0 ] && outhas -q "already posted" && [ "$(calls)" = 1 ]; expect "post refuses a commit already posted" $?
  # A double confirm (#2753 at r2, 2026-10-25) pushed a second signed commit over a posted tree,
  # so the ref's tip no longer matched the comment: the replay is refused before the push.
  out=$(run confirm 7 "$r1"); rc=$?
  [ $rc != 0 ] && outhas -q "^BUS refused 7 $r1: this signed verdict was already posted on #7 (a replay)" \
    && [ "$(tip verdict/7)" = "$v1" ] && [ "$(calls)" = 1 ]
  expect "a second confirm of a posted tree is refused and verdict/<pr> stays at the first commit" $?
  # P354: a confirm waits on a live holder of the pull request's lock; a dead holder's is taken over.
  sleep 30 & cl=$!; mkdir -p "$W/state/confirm.7.lock"; echo "$cl" > "$W/state/confirm.7.lock/pid"
  run confirm 7 "$r1" >/dev/null 2>&1 & cw=$!; sleep 3
  kill -0 "$cw" 2>/dev/null && [ "$(tip verdict/7)" = "$v1" ]; expect "a confirm under a live holder's lock waits and moves nothing (P354)" $?
  kill "$cw" "$cl" 2>/dev/null; wait "$cw" "$cl" 2>/dev/null
  rm -rf "$W/state/confirm.7.lock"; mkdir -p "$W/state/confirm.7.lock"; echo 999999 > "$W/state/confirm.7.lock/pid"
  out=$(run confirm 7 "$r1"); rc=$?
  [ "$rc" = 1 ] && outhas -q "(a replay)" && [ ! -d "$W/state/confirm.7.lock" ]; expect "null control: a dead holder's lock is taken over and released (P354)" $?

  # A signed verdict copied to another pull request, or re-used over another tree.
  git -C "$W/seat" fetch -q origin verdict/7
  git -C "$W/seat" push -q origin "$v1:refs/heads/verdict/15"
  t=$(printf 'Fix review: merge %s\n' "$h1" | raw "$h1" "$(git -C "$W/seat" log -1 --format=%B "$v1")")
  t=$(git -C "$W/seat" log -1 --format=%B "$v1" | git -C "$W/seat" commit-tree "$(git -C "$W/seat" rev-parse "$t^{tree}")" -p "$v1")
  git -C "$W/seat" push -q origin "$t:refs/heads/verdict/7"
  out=$(run watch --once --post)
  outhas -q "^BUS unsigned 15 $v1" && [ "$(calls)" = 1 ]
  expect "a signed verdict moved to another pull request does not post" $?
  outhas -q "^BUS unsigned 7 $t"; expect "a signature over another tree does not post" $?
  tt=$t

  # Round 2 at a new head: round 1's nonce no longer binds, refused at publish.
  printf 'Fix review: blocked %s harness: class-open x\n\nbus-nonce: %s\n' "$h2" "$N1" > "$W/stale.md"
  out=$(seat push-verdict 7 "$W/stale.md" "$W/ev2"); rc=$?
  [ $rc != 0 ] && outhas -q "was dispatched at head $h1" && [ "$(tip review/7)" = "$r1" ]
  expect "round 1's nonce does not count at another head" $?
  N2=$(dhid 7 "$h2" cmsg_R | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: blocked %s harness: class-open x\n\nbus-nonce: %s\n' "$h2" "$N2" > "$W/blocked.md"
  out=$(seat push-verdict 7 "$W/blocked.md" "$W/ev2")
  r2=$(tip review/7)
  : > "$W/train-argv"
  out=$(HPO_BUS_TRAIN_STATE=$W/train HPO_BUS_TRAIN_CMD="bash $W/addstub" run confirm 7 "$r2")
  v2=$(tip verdict/7)
  outhas -q "^BUS posted 7 $v2 Fix review: blocked $h2" && [ "$(calls)" = 2 ] \
    && [ "$(tip verdict/7^)" = "$tt" ]
  expect "a later round fast-forwards the verdict ref and is posted" $?
  [ "$(cat "$W/last.relayed")" = 1 ]; expect "confirm hands the poster HPO_VERDICT_RELAYED=1: its seat has gone (#4511)" $?
  ! git -C "$W/origin.git" log -1 --format=%B "$v2" | grep -q "^bus-model:"
  expect "null control: a verdict whose dispatch recorded no model names none (never a guess)" $?
  ! outhas -q "^BUS train-add" && [ ! -s "$W/train-argv" ]
  expect "a posted blocked verdict adds nothing to the train" $?
  # The replay the round-2 review drove: round 1's signed merge re-committed
  # by a keyless seat after round 2's block, to supersede it.
  t=$(git -C "$W/seat" log -1 --format=%B "$v1" | git -C "$W/seat" commit-tree "$(tip "$v1^{tree}")" -p "$v2")
  git -C "$W/seat" fetch -q origin verdict/7
  git -C "$W/seat" push -q origin "$t:refs/heads/verdict/7"
  out=$(run watch --once --post)
  outhas -q "^BUS refused 7 $t: this signed verdict was already posted on #7 (a replay)" && [ "$(calls)" = 2 ]
  expect "a confirmed verdict replayed after a later round does not post again" $?
  # Round 3's review: the same signature re-encoded (padding, a trailing space).
  for t in "$(git -C "$W/seat" log -1 --format=%B "$v1" | sed 's/^\(bus-signature: .*\)$/\1=/')" \
           "$(git -C "$W/seat" log -1 --format=%B "$v1" | sed 's/^\(bus-signature: .*\)$/\1 /')"; do
    t=$(printf '%s' "$t" | git -C "$W/seat" commit-tree "$(tip "$v1^{tree}")" -p "$(tip verdict/7)")
    git -C "$W/seat" push -q origin "$t:refs/heads/verdict/7"
    out=$(run watch --once --post)
    outhas -q "^BUS \(refused\|unsigned\) 7 $t" && [ "$(calls)" = 2 ]
    expect "a replay with its signature line re-encoded does not post again" $?
  done
  out=$(cd "$W/seat" && HPO_IDENTITY_DIR=$W/ap bash -c '. /dev/stdin; signed_by_approver 7 "$1" && echo verified' _ "$t" <<B 2>&1
$(sed -n '/^approver_key() {/,/^}/p;/^signed_by_approver() {/,/^}/p' "$ROOT/tools/audit/seat/bus.sh")
B
)
  [ -z "$out" ]; expect "a signature line that is not canonical base64 does not verify" $?

  # Raw refs are still checked before anything else.
  t=$(printf 'Fix review: approve %s\n' "$h1" | raw "" raw)
  git -C "$W/seat" push -q origin "$t:refs/heads/verdict/8"
  out=$(run watch --once --post)
  outhas -q "^BUS refused 8 $t: the first line is outside" && [ "$(calls)" = 2 ]
  expect "watch refuses a raw ref outside the grammar and posts nothing" $?
  out=$(run watch --once --post)
  [ -z "$out" ]; expect "a refused verdict is not retried on the next pass" $?
  t=$(printf 'Fix review: merge %s\n' "$h1" | raw "" raw)
  git -C "$W/seat" push -q origin "$t:refs/heads/review/10"
  out=$(run watch --once --post)
  outhas -q "^BUS refused 10 $t: no file under evidence/ names the head" && [ "$(calls)" = 2 ]
  expect "watch refuses a raw proposal whose only naming file is VERDICT.md" $?
  # The read side of the case check (unpack): a review/<pr> commit whose evidence/ holds HEAD.txt
  # and head.txt is refused on read, not only on push-verdict; distinct names are the null control.
  rawev() { # names... : VERDICT.md from stdin, evidence/<each name> naming $h1
    local b e tr n ents=""
    b=$(git -C "$W/seat" hash-object -w --stdin)
    e=$(printf '%s\n' "${EVBODY-measured at $h1}" | git -C "$W/seat" hash-object -w --stdin)
    for n in "$@"; do ents="$ents$(printf '100644 blob %s\t%s\n' "$e" "$n")"$'\n'; done
    e=$(printf '%s' "$ents" | git -C "$W/seat" mktree)
    tr=$(printf '100644 blob %s\tVERDICT.md\n040000 tree %s\tevidence\n' "$b" "$e" | git -C "$W/seat" mktree)
    git -C "$W/seat" commit-tree "$tr" -m x
  }
  t=$(printf 'Fix review: merge %s\n' "$h1" | rawev HEAD.txt head.txt)
  git -C "$W/seat" push -q origin "$t:refs/heads/review/40"
  out=$(run watch --once --post)
  outhas -q "^BUS refused 40 $t: evidence/ names collide case-insensitively: .*HEAD.txt and evidence/head.txt"
  expect "unpack refuses a proposal whose evidence names differ only by case, naming both (read side)" $?
  # Folded-source row: on APFS the extract has folded HEAD.txt and head.txt into one file that
  # may not name the head. So the refusal must come from the commit's own name list (ls-tree),
  # and name both, not "no file under evidence/ names the head".
  t=$(printf 'Fix review: merge %s\n' "$h1" | EVBODY="no head here" rawev HEAD.txt head.txt)
  git -C "$W/seat" push -q origin "$t:refs/heads/review/42"
  out=$(run watch --once --post)
  outhas -q "^BUS refused 42 $t: evidence/ names collide case-insensitively: .*HEAD.txt and evidence/head.txt" \
    && ! outhas -q "no file under evidence/ names the head"
  expect "unpack names both colliding names when the folded file would not name the head (ls-tree read)" $?
  got=$(git -C "$W/seat" ls-tree -r --name-only "$t" -- evidence | case_collision_names); r=$?
  [ "$r" = 0 ] && grep -q "HEAD.txt and evidence/head.txt" <<< "$got"
  expect "case_collision_names refuses a folded-source ls-tree name list, naming both" $?
  got=$(printf 'evidence/HEAD.txt\nevidence/other.txt\nevidence/sub/a\nevidence/sub/b\n' | case_collision_names); r=$?
  [ "$r" = 1 ] && [ -z "$got" ]; expect "case_collision_names lets a distinct ls-tree name list past (null control)" $?
  t=$(printf 'Fix review: merge %s\n' "$h1" | rawev HEAD.txt other.txt)
  git -C "$W/seat" push -q origin "$t:refs/heads/review/41"
  out=$(run watch --once --post)
  ! outhas -q "^BUS refused 41 .*collide case-insensitively" && outhas -q "^BUS undispatched 41 $t"
  expect "unpack lets distinct evidence names past the case check (null control, read side)" $?

  N9=$(run dispatch 9 "$h1" cmsg_S | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N9" > "$W/merge9.md"
  out=$(seat push-verdict 9 "$W/merge9.md" "$W/ev1")
  r9=$(tip review/9)
  : > "$W/train-argv"
  out=$(BUS_CLASSIFY_RC=1 run confirm 9 "$r9"); rc=$?; c9=$(calls)
  [ $rc != 0 ] && outhas -qF "a merge verdict at $h1 whose head is not ready: red-introduced, red: tests / fast gate (card C8)" \
    && ! grep -q "^9 " "$W/state/posted" && [ "$(calls)" = "$c9" ] && ! grep -q "^BUS posted" <<<"$out" \
    && outhas -qx "BUS signed-not-posted 9 $(tip verdict/9) a merge verdict at $h1 whose head is not ready: red-introduced, red: tests / fast gate (card C8)" \
    && grep -q "|--pr|9|--stage|verdict|--json|\$" <<< "$(tail -n 1 "$W/classifies")"
  expect "card C8: a merge verdict at a head the verdict stage reads not ready is refused, recorded nowhere, posts nothing, asks stage verdict, and names its signed tip signed-not-posted (the arm below is its GREEN null control)" $?
  out=$(BUS_CLASSIFY_RC=2 run confirm 9 "$r9")
  outhas -q "^BUS refused 9 .*cannot classify" && ! grep -q "^9 " "$W/state/posted"
  expect "card C8: an unreadable classification refuses a merge verdict" $?
  out=$(BUS_TEST_POSTER_FAIL=1 HPO_BUS_TRAIN_STATE=$W/train HPO_BUS_TRAIN_CMD="bash $W/addstub" run confirm 9 "$r9"); rc=$?
  outhas -q "^BUS refused 9 .*the poster refused" && ! grep -q "^9 " "$W/state/posted"
  expect "a poster refusal is reported and not recorded as posted" $?
  outhas -qx "BUS signed-not-posted 9 $(tip verdict/9) the poster refused ($W/poster): stub refusal" && ! outhas -q "^BUS posted" \
    && [ $rc != 0 ]
  expect "part B: a poster refusal after the signature names the signed tip signed-not-posted, with the poster's line as cause, and confirm exits nonzero (cloud_relay reads rc 0 as POSTED)" $?
  ! outhas -q "^BUS train-add" && [ ! -s "$W/train-argv" ]
  expect "a merge verdict the poster refused adds nothing to the train" $?
  out=$(HPO_BUS_TRAIN_CMD="bash $W/addstub" run post 9)
  outhas -q "^BUS posted 9 "; expect "post retries a refused verdict by hand" $?
  [ "$(printf '%s\n' "$out" | grep -c .)" = 1 ] && [ ! -s "$W/train-argv" ]
  expect "null control: with no HPO_BUS_TRAIN_STATE a posted merge verdict prints only its BUS posted line and adds nothing (the add is off by default)" $?
  # THE READ-BACK (part B): a post the poster reported landed that posted-verdict cannot find.
  nrb=$(run dispatch 39 "$h1" cmsg_RB | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$nrb" > "$W/merge39.md"
  out=$(seat push-verdict 39 "$W/merge39.md" "$W/ev1")
  out=$(BUS_POSTED_MISS=1 run confirm 39 "$(tip review/39)"); rc=$?
  [ $rc != 0 ] && ! outhas -q "^BUS posted" \
    && outhas -qx "BUS signed-not-posted 39 $(tip verdict/39) read-back: verdict/39 at planted is confirmed and not posted"
  expect "part B: a signed merge verdict the read-back does not find prints signed-not-posted, never posted" $?

  # THE AUTOMATIC CARRY (R11-OWNER-AUTO-CARRY): a merge verdict at h1 on #77 whose live head moved
  # past it. h1 is RED (the mutation lane before its pin); each live head is GREEN unless named. The
  # real review_carry.py decides each range. `acpin` is a bot `ci: pin killed mutants` commit inside
  # its paths (CARRY), `acown` a commit editing the PR's own file and `acconf` a main merge whose
  # conflict in that file is resolved by hand (FRESH-REVIEW, the null controls).
  printf '#!/bin/bash\nprintf "%%s\\n" "$BUS_LIVE"\n' > "$W/ghlive"
  git -C "$W/seat" checkout -q --detach "$h1"; mkdir -p "$W/seat/tests/mutation_ledger/killed_by"
  printf '{"k": 1}\n' > "$W/seat/tests/mutation_ledger/killed_by/ac.json"
  git -C "$W/seat" add tests/mutation_ledger/killed_by/ac.json
  GIT_AUTHOR_NAME='github-actions[bot]' GIT_COMMITTER_NAME='github-actions[bot]' \
    GIT_AUTHOR_EMAIL='41898282+github-actions[bot]@users.noreply.github.com' \
    GIT_COMMITTER_EMAIL='41898282+github-actions[bot]@users.noreply.github.com' \
    git -C "$W/seat" commit -q -m "ci: pin killed mutants"
  acpin=$(git -C "$W/seat" rev-parse HEAD)
  git -C "$W/seat" checkout -q --detach "$h1"; printf 'edited\n' >> "$W/seat/$ROW_DIR/9.md"
  git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q -am "fix: edit the PR's own file"
  acown=$(git -C "$W/seat" rev-parse HEAD)
  git -C "$W/seat" checkout -q --detach "$cbase"; mkdir -p "$W/seat/$ROW_DIR"; printf 'main side\n' > "$W/seat/$ROW_DIR/9.md"
  git -C "$W/seat" add "$ROW_DIR/9.md"; git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q -m "main edits the same file"
  acmain=$(git -C "$W/seat" rev-parse HEAD)
  git -C "$W/seat" checkout -q --detach "$h1"
  git -C "$W/seat" -c user.name=t -c user.email=t@t merge -q --no-ff -m "Merge remote-tracking branch 'origin/main' into carry" "$acmain" >/dev/null 2>&1
  printf 'resolved by hand\n' > "$W/seat/$ROW_DIR/9.md"; git -C "$W/seat" add "$ROW_DIR/9.md"
  git -C "$W/seat" -c user.name=t -c user.email=t@t commit -q --no-edit
  acconf=$(git -C "$W/seat" rev-parse HEAD)
  git -C "$W/seat" checkout -q main
  git -C "$W/seat" push -q origin "$acpin:refs/heads/ac-pin" "$acown:refs/heads/ac-own" "$acconf:refs/heads/ac-conf"
  nac=$(run dispatch 77 "$h1" cmsg_AC | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$nac" > "$W/merge77.md"
  out=$(seat push-verdict 77 "$W/merge77.md" "$W/ev1"); rac=$(tip review/77)
  ac() { BUS_GH="bash $W/ghlive" BUS_LIVE=$1 BUS_CLASSIFY_RED_AT=$2 run confirm 77 "$rac"; }
  lastcls() { tail -n 1 "$W/classifies" | cut -d'|' -f2; }
  out=$(ac "$acown" "$h1")
  outhas -qF "a merge verdict at $h1 whose head is not ready: red-introduced, red: tests / fast gate (card C8)" \
    && [ "$(lastcls)" = "$h1" ] && ! grep -q "^77 " "$W/state/posted" && [ ! -s "$W/state/carried" ]
  expect "null control (automatic carry): a commit editing the PR's own file is FRESH-REVIEW, so card C8 grades the verdict's red head and refuses" $?
  git -C "$W/seat" push -q -f origin "$acmain:refs/heads/main"
  out=$(ac "$acconf" "$h1")
  outhas -qF "a merge verdict at $h1 whose head is not ready: red-introduced" \
    && [ "$(lastcls)" = "$h1" ] && ! grep -q "^77 " "$W/state/posted" && [ ! -s "$W/state/carried" ]
  expect "null control (automatic carry): a main merge whose conflict in reviewed code is resolved by hand is FRESH-REVIEW, graded at the verdict's head" $?
  git -C "$W/seat" push -q -f origin "$cbase:refs/heads/main"
  out=$(ac "$acpin" "$acpin")
  outhas -qF "a merge verdict at $h1 whose head $acpin, carried to, is not ready: red-introduced" \
    && [ "$(lastcls)" = "$acpin" ] && ! grep -q "^77 " "$W/state/posted" && [ ! -s "$W/state/carried" ]
  expect "automatic carry: a carried head still red takes no merge verdict (card C8 graded at the live head), recorded nowhere" $?
  out=$(ac "$acpin" "$h1")
  outhas -q "^BUS posted 77 " && [ "$(lastcls)" = "$acpin" ] \
    && outhas -qxF "BUS carried 77 $h1 -> $acpin (review_carry: CARRY; card C8 graded at $acpin)" \
    && grep -q "^77 $h1 $acpin [0-9T:-]*Z\$" "$W/state/carried"
  expect "automatic carry: a mutation-pin commit carries the verdict, so the red it cured no longer refuses it; the carry is recorded in carried" $?

  git -C "$W/seat" push -q origin :refs/heads/handoff/t1
  out=$(run watch --once)
  outhas -qx "BUS handoff t1 gone"; expect "watch reports a deleted ref" $?

  git -C "$W/seat" push -q origin HEAD:refs/heads/handoff-body/t1
  out=$(run watch --every 1); rc=$?
  [ $rc = 0 ] && outhas -q "^BUS body t1 "; expect "watch without --once exits on its first event" $?
  # No `timeout`: it is GNU coreutils, absent from stock macOS (exit 127 there).
  (cd "$W/seat" && HPO_BUS_STATE=$W/state exec bash "$ROOT/tools/audit/seat/bus.sh" watch --every 1) > "$W/wait.out" 2>&1 &
  t=$!
  sleep 3
  kill -0 "$t" 2>/dev/null; rc=$?
  kill "$t" 2>/dev/null; wait "$t" 2>/dev/null
  [ $rc = 0 ] && [ ! -s "$W/wait.out" ]; expect "watch without --once keeps waiting while nothing changes" $?

  # ---- THE TIP IS WHAT THE REMOTE ANSWERED, NOT WHAT FETCH_HEAD HOLDS ----
  # R9-RC-BUS-FETCHHEAD. Both halves were measured on 2026-10-09: #2071's
  # round-4 reviewer's verdict commit was built parented on main's tip, and the
  # orchestrator's `git fetch -q origin <ref>` then `git -C <other worktree>
  # reset --hard FETCH_HEAD` answered `fatal: ambiguous argument 'FETCH_HEAD'`.
  # The perturbation is a fetch of an UNRELATED ref landing just after
  # append_commit's fetch of the bus ref, the window in which a tip read from
  # FETCH_HEAD is fooled by a sibling seat, the orchestrator or a watcher. It is
  # planted after that fetch, not before it. This was measured first, because it
  # decides whether this case can be green on the bug (probe 2026-10-09). A
  # `git fetch` rewrites FETCH_HEAD even when the ref is unchanged, so the
  # script's own fetch would overwrite any plant placed ahead of it and the case
  # would pass with the defect in place. So a git wrapper on
  # PATH performs the unrelated fetch after the first fetch it sees that writes
  # FETCH_HEAD (docs_gate's own, earlier, writes none), in this
  # checkout, once per run: the exact state another writer leaves behind.
  # The assertion is the PARENT SHA of the built commit, read off the ref, never
  # whether the push was accepted: a refused push IS today's behaviour on the
  # bug, and a case that passes on refusal proves nothing.
  mkdir -p "$W/shim"
  printf '%s\n' '#!/bin/bash' \
    'if [ "${1:-}" = fetch ] && [ "${3:-}" != --no-write-fetch-head ] && [ ! -e "$BUS_ST_WINDOW" ]; then' \
    '  : > "$BUS_ST_WINDOW"' \
    '  "$BUS_ST_REAL" "$@"' \
    '  rc=$?' \
    '  "$BUS_ST_REAL" -C "$PWD" fetch -q origin refs/heads/main >/dev/null 2>&1' \
    '  exit $rc' \
    'fi' \
    'exec "$BUS_ST_REAL" "$@"' > "$W/shim/git"
  chmod +x "$W/shim/git"
  realgit=$(command -v git)
  N3=$(run dispatch 21 "$h1" cmsg_F | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N3" > "$W/ff1.md"
  # A nonce binds to its dispatch's head (#2115), so the appended verdict, which
  # names $h2, takes a fresh dispatch at that head. The arm's subject — that the
  # append parents on the ref's tip and not on FETCH_HEAD — is unchanged.
  N3b=$(run dispatch 21 "$h2" cmsg_F | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: blocked %s harness: class-open x\n\nbus-nonce: %s\n' "$h2" "$N3b" > "$W/ff2.md"
  seat push-verdict 21 "$W/ff1.md" "$W/ev1" >/dev/null
  fa=$(tip review/21)
  rm -f "$W/window"
  out=$(BUS_ST_WINDOW=$W/window BUS_ST_REAL=$realgit PATH="$W/shim:$PATH" \
        seat push-verdict 21 "$W/ff2.md" "$W/ev2"); rc=$?
  [ $rc = 0 ] && [ "$(tip review/21)" != "$fa" ] && [ "$(tip review/21^)" = "$fa" ] \
    && [ "$(git -C "$W/seat" rev-parse FETCH_HEAD)" != "$fa" ]
  expect "an intervening fetch of an unrelated ref does not reparent the appended commit" $?

  # NULL CONTROL for the same fix: the ordinary append with no plant, which
  # already worked, is byte-for-byte the commit it always was. The expected
  # commit is re-derived here from the same staged content, the same parent and
  # the same message with both timestamps pinned to the same literals on each
  # side, so ONE sha carries tree, parent, message and identity at once. A
  # moved parent, a changed tree or a reworded message all fail it. The tree is
  # named too, because the claim the brief owes is a byte-identical ref tree.
  DT=2026-10-09T12:00:00+02:00
  # Fresh dispatches for pull request 22: a nonce is bound to its dispatch's
  # pull request and head (#2115), so 21's cannot mint 22's proposals.
  N3c=$(run dispatch 22 "$h1" cmsg_F | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N3c" > "$W/ff1-22.md"
  seat push-verdict 22 "$W/ff1-22.md" "$W/ev1" >/dev/null
  g1=$(tip review/22)
  N3d=$(run dispatch 22 "$h2" cmsg_F | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: blocked %s harness: class-open x\n\nbus-nonce: %s\n' "$h2" "$N3d" > "$W/ff2-22.md"
  t=$(raw "$h2" x < "$W/ff2-22.md")
  wanttree=$(git -C "$W/seat" rev-parse "$t^{tree}")
  want=$(GIT_AUTHOR_DATE=$DT GIT_COMMITTER_DATE=$DT git -C "$W/seat" commit-tree "$wanttree" \
         -p "$g1" -m "verdict: #22 $(head -n 1 "$W/ff2-22.md")")
  out=$(GIT_AUTHOR_DATE=$DT GIT_COMMITTER_DATE=$DT seat push-verdict 22 "$W/ff2-22.md" "$W/ev2")
  [ "$(tip review/22)" = "$want" ] && [ "$(tip 'review/22^{tree}')" = "$wanttree" ] \
    && [ "$(tip review/22^)" = "$g1" ]
  expect "an ordinary append with no intervening fetch is the same commit object as before" $?

  # P374: a verdict pushed twice appends once. The same verdict and evidence build one tree, and a
  # same-tree commit left the posted commit one behind the tip (#3173). Null control: the next
  # round's verdict (new nonce, new tree) still appends.
  g2=$(tip review/22)
  out=$(seat push-verdict 22 "$W/ff2-22.md" "$W/ev2"); rc=$?
  [ $rc = 0 ] && [ "$(tip review/22)" = "$g2" ] && [ "$out" = "review/22 $g2" ]
  expect "a repeated push-verdict of one verdict appends nothing and prints the existing tip (P374)" $?
  N3e=$(run dispatch 22 "$h2" cmsg_F | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: blocked %s harness: class-open x\n\nbus-nonce: %s\n' "$h2" "$N3e" > "$W/ff3-22.md"
  seat push-verdict 22 "$W/ff3-22.md" "$W/ev2" >/dev/null
  [ "$(tip review/22)" != "$g2" ] && [ "$(tip review/22^)" = "$g2" ]
  expect "null control: a verdict with a new nonce, so a new tree, still appends (P374)" $?

  # A COPY OF THE SCRIPT OUTSIDE A CHECKOUT REFUSES BEFORE ANY PUSH (#2074).
  # ROOT is three levels above the file, so a copy parked in a throwaway
  # directory derives its poster from a path that cannot exist. `confirm`
  # used to find that out only after signing and pushing verdict/<pr>: the
  # verdict ref moved to 7c64dd213, the comment never posted, and the record was
  # left saying "already posted" for the older tip. The guard is at load, so the
  # case asserts the ref never moved AND the poster was never called. HPO_BUS_POSTER
  # is deliberately not set on this one call: the derived default is the thing
  # under test. The `run` and `seat` helpers set it, which is this
  # case's own null control (a script run from the checkout is not refused).
  # The proposal is for a PR whose dispatch matches, or the unfixed script would
  # stop at dispatched_to and the case would be green on the defect (#2074's
  # confirm got past every check because it WAS dispatched at the tip).
  mkdir -p "$W/o/b/c" && cp "$ROOT/tools/audit/seat/bus.sh" "$W/o/b/c/bus.sh"
  N4=$(run dispatch 24 "$h1" cmsg_O | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N4" > "$W/oo.md"
  seat push-verdict 24 "$W/oo.md" "$W/ev1" >/dev/null
  ro=$(tip review/24)
  n0=$(calls)
  out=$( (cd "$W/seat" && HPO_BUS_STATE=$W/state HPO_IDENTITY_DIR=$W/ap \
          bash "$W/o/b/c/bus.sh" confirm 24 "$ro") 2>&1 ); rc=$?
  [ $rc != 0 ] && outhas -q "no executable poster" \
    && ! git -C "$W/seat" ls-remote --exit-code origin refs/heads/verdict/24 >/dev/null 2>&1 \
    && [ "$(calls)" = "$n0" ]
  expect "a copy outside a checkout refuses before it pushes the verdict ref" $?
  # --- orphans: the obligation a handoff-body ref mints, its three repairs and
  # the two null controls. Passing --min-age-h 0 drops the age window so a fresh ref is
  # testable; the green arm is a repaired remote (the carrying pull requests
  # pushed), never an exclusion. The helpers add one file off a parent without
  # touching the work tree, so the arms stay independent; HEAD is main's tip.
  mkc() { # <parent> <file> -> a commit on <parent> whose tree holds only <file>
    local p=$1 f=$2 b
    b=$(printf '%s content\n' "$f" | git -C "$W/seat" hash-object -w --stdin)
    printf 'add %s\n' "$f" | git -C "$W/seat" commit-tree "$(printf '100644 blob %s\t%s\n' "$b" "$f" | git -C "$W/seat" mktree)" -p "$p"
  }
  mkd() { # <parent> <dir> <file> -> a commit on <parent> whose tree holds only <dir>/<file>
    local p=$1 d=$2 f=$3 b sub
    b=$(printf '%s content\n' "$f" | git -C "$W/seat" hash-object -w --stdin)
    sub=$(printf '100644 blob %s\t%s\n' "$b" "$f" | git -C "$W/seat" mktree)
    printf 'add %s/%s\n' "$d" "$f" | git -C "$W/seat" commit-tree "$(printf '040000 tree %s\t%s\n' "$sub" "$d" | git -C "$W/seat" mktree)" -p "$p"
  }
  mkf() { # <parent> <file> <content> [<parent2>] -> a commit setting top-level <file> in <parent>'s tree
    local p=$1 f=$2 b t
    b=$(printf '%b' "$3" | git -C "$W/seat" hash-object -w --stdin)
    GIT_INDEX_FILE=$W/mkf.idx git -C "$W/seat" read-tree "$p"
    GIT_INDEX_FILE=$W/mkf.idx git -C "$W/seat" update-index --add --cacheinfo "100644,$b,$f"
    t=$(GIT_INDEX_FILE=$W/mkf.idx git -C "$W/seat" write-tree)
    printf 'set %s\n' "$f" | git -C "$W/seat" commit-tree "$t" -p "$p" ${4:+-p "$4"}
  }
  mb=$(git -C "$W/seat" rev-parse HEAD)
  # A stranded opener: owed, no pull request, no ancestor of main -> exit 1.
  o1=$(mkc "$mb" orph1)
  git -C "$W/seat" push -q origin "$o1:refs/heads/handoff/orph1" "$o1:refs/heads/handoff-body/orph1"
  out=$(run orphans --min-age-h 0); rc=$?
  outhas -qx "ORPHAN orph1 $o1 .* repair=opener" && [ $rc = 1 ]
  expect "orphans reports an owed handoff with no pull request as repair=opener, exit 1" $?
  # The level's merged-pull-request arm (#2721): a pull request of the topic merged at or after the tip's
  # commit time delivered it; one merged before it (a re-handoff committed later) leaves it owed.
  mrg_after=$(( $(date +%s) + 100 ))
  out=$(HPO_BUS_MERGED="printf fix/orph1\\t$mrg_after\\n" run orphans --min-age-h 0); rc=$?
  ! outhas -q "^ORPHAN orph1 " && [ $rc = 0 ] && outhas -q "merged-pr=1"
  expect "a handoff whose pull request merged at or after its tip is merged-pr, not ORPHAN" $?
  out=$(HPO_BUS_MERGED="printf fix/orph1\\t1\\n" run orphans --min-age-h 0); rc=$?
  outhas -qx "ORPHAN orph1 $o1 .* repair=opener" && [ $rc = 1 ] && outhas -q "merged-pr=0"
  expect "null control: a pull request merged before the tip leaves it ORPHAN" $?
  out=$(HPO_BUS_MERGED="printf nothing" run orphans --min-age-h 0); rc=$?
  outhas -qx "ORPHAN orph1 $o1 .* repair=opener" && [ $rc = 1 ] && outhas -q "merged pull requests unread"
  expect "null control: an unread listing says so and the refs-only answer stands" $?
  # Null control 1: the same ref inside the age window is in flight, not an orphan.
  out=$(run orphans); rc=$?
  ! outhas -q "^ORPHAN orph1 " && [ $rc = 0 ] && outhas -q "young="
  expect "null control: a ref inside the two-hour window is in flight, not an orphan" $?
  # Null control 2: a handoff ref with no body ref never owed a pull request.
  o2=$(mkc "$mb" nobody1)
  git -C "$W/seat" push -q origin "$o2:refs/heads/handoff/nb1"
  out=$(run orphans --min-age-h 0)
  ! outhas -q "^ORPHAN nb1 " && outhas -q "no-body="
  expect "null control: a handoff ref with no body ref is never owed" $?
  # A topic whose return is a seat or state ref owes no pull request (topic_grammar.py's owes_pr); one
  # beside such a family does.
  o3="audit-r12-find-x audit-r12-plan-late prepr-r12-x audit-r11-land-x r10-prepr-cap audit-r10-roster-land-2 audit-r11-register att1-r2"
  # shellcheck disable=SC2046,SC2086  # split into one refspec each, no name holds a space
  git -C "$W/seat" push -q origin $(printf "$o1:refs/heads/handoff/%s " $o3) $(printf "$o1:refs/heads/handoff-body/%s " $o3)
  out=$(run orphans --min-age-h 0)
  ! outhas -q "^ORPHAN \(audit-r12-find-x\|audit-r12-plan-late\|prepr-r12-x\) " && outhas -q "^orphans: .* no-pr-owed=3 "
  expect "a topic whose return is a seat or state ref is no ORPHAN, on its own count" $?
  outhas -q "^ORPHAN audit-r11-land-x " && outhas -q "^ORPHAN r10-prepr-cap " && outhas -q "^ORPHAN orph1 " \
    && outhas -q "^ORPHAN audit-r10-roster-land-2 " && outhas -q "^ORPHAN audit-r11-register "
  expect "null control: a topic beside a return family, and a plain one, stay ORPHAN" $?
  # An attempt whose base's pull request merged after its tip: named, never counted, never silent (#4083).
  out=$(HPO_BUS_MERGED="printf fix/att1\\t$mrg_after\\n" run orphans --min-age-h 0)
  outhas -qx "ATTEMPT att1-r2 $o1 base=att1" && ! outhas -q "^ORPHAN att1-r2 " && outhas -q "^orphans: 5 stranded, .* attempt=1;"
  expect "an attempt whose base merged after its tip is ATTEMPT, not stranded" $?
  out=$(HPO_BUS_MERGED="printf fix/att1\\t1\\n" run orphans --min-age-h 0)
  outhas -q "^ORPHAN att1-r2 $o1 " && ! outhas -q "^ATTEMPT "
  expect "null control: an attempt whose base merged before its tip stays ORPHAN" $?
  # shellcheck disable=SC2046,SC2086
  git -C "$W/seat" push -q origin $(printf ":refs/heads/handoff/%s " $o3) $(printf ":refs/heads/handoff-body/%s " $o3)
  # An update: the pull request is behind the ref, at a de-prefixed name so the
  # exact-name arm does not discharge it.
  u1=$(mkc "$mb" orph-upd-pr)
  u2=$(mkc "$u1" orph-upd-ref)
  git -C "$W/seat" push -q origin "$u1:refs/heads/fix/orp-upd-pr" \
    "$u2:refs/heads/handoff/r9-orp-upd" "$u2:refs/heads/handoff-body/r9-orp-upd"
  out=$(run orphans --min-age-h 0)
  outhas -qx "ORPHAN r9-orp-upd $u2 .* repair=update"
  expect "a pull request whose head is behind its ref is repair=update" $?
  # The same at the EXACT name (#2411's shape): a name whose head lacks the tip
  # is no discharge. Null control: the exact name at the tip discharges it.
  x1=$(mkc "$mb" orph-exact-pr)
  x2=$(mkc "$x1" orph-exact-ref)
  git -C "$W/seat" push -q origin "$x1:refs/heads/fix/orp-exact-pr" \
    "$x2:refs/heads/handoff/orp-exact" "$x2:refs/heads/handoff-body/orp-exact"
  out=$(run orphans --min-age-h 0)
  outhas -qx "ORPHAN orp-exact $x2 .* repair=update"
  expect "an exact-name pull request behind its newer handoff is repair=update, not discharged" $?
  git -C "$W/seat" push -q -f origin "$x2:refs/heads/fix/orp-exact-pr"
  out=$(run orphans --min-age-h 0)
  ! outhas -q "^ORPHAN orp-exact " && outhas -q "named=[1-9]"
  expect "null control: the exact-name pull request at the handoff tip is discharged by name" $?
  # A divergence: the ref and its pull request are siblings off main.
  c1=$(mkc "$mb" orph-rev-pr)
  c2=$(mkc "$mb" orph-rev-ref)
  git -C "$W/seat" push -q origin "$c1:refs/heads/fix/orp-rev" \
    "$c2:refs/heads/handoff/r9-orp-rev" "$c2:refs/heads/handoff-body/r9-orp-rev"
  out=$(run orphans --min-age-h 0)
  outhas -qx "ORPHAN r9-orp-rev $c2 .* repair=review"
  expect "a ref diverged from its pull request is repair=review, a human decision" $?
  # The content arm. Off the old main a ref adds tools/super.py; main then gains
  # the same basename under dev (EG-B7's moved-file, one-add shape), so the ref
  # is non-ancestral yet fully carried: SUPERSEDED on, stranded with --no-content.
  s1=$(mkd "$mb" tools super.py)
  git -C "$W/seat" push -q origin "$s1:refs/heads/handoff/orp-super" "$s1:refs/heads/handoff-body/orp-super"
  m1=$(mkd "$mb" dev super.py)
  git -C "$W/seat" push -q origin "$m1:refs/heads/main"
  out=$(run orphans --min-age-h 0)
  outhas -qx "SUPERSEDED orp-super $s1 .*"
  expect "a ref whose file main already carries under a moved path is SUPERSEDED" $?
  out=$(run orphans --min-age-h 0 --no-content)
  outhas -qx "ORPHAN orp-super $s1 .* repair=opener"
  expect "the content arm is load-bearing: --no-content reads the same ref as stranded" $?
  # The earlycutoff shape (#2397): a hunk another pull request landed into a file
  # main has since changed. The byte-identical arm read it stranded for 121.8 h.
  b0=$(mkf "$m1" hunk.txt 'a\nb\n'); git -C "$W/seat" push -q origin "$b0:refs/heads/main"
  e1=$(mkf "$b0" hunk.txt 'a\nb\nblock1\nblock2\n')
  git -C "$W/seat" push -q origin "$e1:refs/heads/handoff/orp-hunk" "$e1:refs/heads/handoff-body/orp-hunk"
  m2=$(mkf "$b0" hunk.txt 'z\na\nb\nblock1\nblock2\n'); git -C "$W/seat" push -q origin "$m2:refs/heads/main"
  out=$(run orphans --min-age-h 0)
  outhas -qx "SUPERSEDED orp-hunk $e1 .*"
  expect "a hunk main carries in a file that moved on is SUPERSEDED, not stranded (#2397's shape)" $?
  # A patch on main, context and all, whose removed line main still holds
  # elsewhere: only the reverse-apply arm sees it (applies reversed, not forward).
  r0=$(mkf "$m2" rev.txt 'x\nfi\ny\nfi\np\nq\nr\ns\nt\n'); git -C "$W/seat" push -q origin "$r0:refs/heads/main"
  r1=$(mkf "$r0" rev.txt 'x\nfi\ny\np\nq\nr\ns\nt\n')
  git -C "$W/seat" push -q origin "$r1:refs/heads/handoff/orp-rev2" "$r1:refs/heads/handoff-body/orp-rev2"
  m3=$(mkf "$r0" rev.txt 'x\nfi\ny\np\nq\nr\ns\nT\n'); git -C "$W/seat" push -q origin "$m3:refs/heads/main"
  out=$(run orphans --min-age-h 0)
  outhas -qx "SUPERSEDED orp-rev2 $r1 .*"
  expect "a patch that applies to main reversed and not forward is SUPERSEDED" $?
  # Null control: the same removal of a line main has NOT removed stays stranded.
  r2=$(mkf "$r0" rev.txt 'x\ny\nfi\np\nq\nr\ns\nt\n')
  git -C "$W/seat" push -q origin "$r2:refs/heads/handoff/orp-rev3" "$r2:refs/heads/handoff-body/orp-rev3"
  out=$(run orphans --min-age-h 0)
  outhas -qx "ORPHAN orp-rev3 $r2 .* repair=opener"
  expect "null control: a patch main does not hold stays stranded" $?
  # The merge-tip shape (a457acaf4): the tip merges a main commit with a commit
  # a live fix/* head carries; no non-merge commit is outside main and the heads.
  q1=$(mkf "$m3" mA.txt 'A\n'); git -C "$W/seat" push -q origin "$q1:refs/heads/main"
  q2=$(mkf "$m3" mB.txt 'B\n')
  q3=$(mkf "$q2" mA.txt 'A\n' "$q1"); qf=$(mkf "$q3" mC.txt 'C\n')
  q4=$(git -C "$W/seat" commit-tree "$q3^{tree}" -p "$q2" -p "$q1" -m 'merge main')
  git -C "$W/seat" push -q origin "$qf:refs/heads/fix/orp-merge-other" \
    "$q4:refs/heads/handoff/orp-merge" "$q4:refs/heads/handoff-body/orp-merge"
  out=$(run orphans --min-age-h 0)
  ! outhas -q "^ORPHAN orp-merge " && ! outhas -q "^SUPERSEDED orp-merge "
  expect "a tip outside main and the fix heads only by a clean merge is discharged with the ancestry" $?
  # Null controls: a merge carrying a resolution of its own, and one non-merge
  # commit outside main and every head, stay stranded.
  q5=$(mkf "$q3" evil.txt 'E\n'); q5=$(git -C "$W/seat" commit-tree "$q5^{tree}" -p "$q2" -p "$q1" -m 'evil merge')
  q6=$(mkf "$q2" mD.txt 'D\n')
  git -C "$W/seat" push -q origin "$q5:refs/heads/handoff/orp-evil" "$q5:refs/heads/handoff-body/orp-evil" \
    "$q6:refs/heads/handoff/orp-nonm" "$q6:refs/heads/handoff-body/orp-nonm"
  out=$(run orphans --min-age-h 0)
  outhas -qx "ORPHAN orp-evil $q5 .*" && outhas -qx "ORPHAN orp-nonm $q6 .*"
  expect "null control: a merge with its own resolution, or a non-merge commit absent everywhere, stays stranded" $?
  git -C "$W/seat" push -q origin :refs/heads/handoff/orp-rev3 :refs/heads/handoff/orp-evil :refs/heads/handoff/orp-nonm
  # Green: every stranded ref carries a pull request at its tip now; the
  # superseded ref stays, and neither is stranded -> exit 0.
  git -C "$W/seat" push -q origin "$o1:refs/heads/fix/orph1" \
    "$u2:refs/heads/fix/r9-orp-upd" "$c2:refs/heads/fix/r9-orp-rev"
  out=$(run orphans --min-age-h 0); rc=$?
  outhas -q "^orphans: 0 stranded" && [ $rc = 0 ]
  expect "green: with the pull requests pushed nothing is stranded and the run is 0" $?
  # A rewritten ref: the private namespace is a mirror, so a handoff ref that
  # the remote moved non-fast-forward after an earlier run must still be read.
  # Without the '+' the fetch is rejected and every later run refuses forever.
  f1=$(mkc "$mb" orph-force-1)
  f2=$(mkc "$mb" orph-force-2)
  git -C "$W/seat" push -q origin "$f1:refs/heads/handoff/orp-force" "$f1:refs/heads/handoff-body/orp-force"
  run orphans --min-age-h 0 >/dev/null
  git -C "$W/seat" push -q -f origin "$f2:refs/heads/handoff/orp-force"
  out=$(run orphans --min-age-h 0); rc=$?
  outhas -qx "ORPHAN orp-force $f2 .* repair=opener" && [ $rc = 1 ]
  expect "a handoff ref rewritten non-fast-forward after a run is still read, at its new tip" $?
  # Null control: a classifier that cannot answer refuses the run; it never
  # reads every tip as stranded (a loud list is still a wrong one).
  mkdir -p "$W/pyfail"; rp=$(command -v python3)
  printf '#!/bin/sh\ncase "$*" in *ledger.py\ landed*) exit 3 ;; esac\nexec "%s" "$@"\n' "$rp" > "$W/pyfail/python3"
  chmod +x "$W/pyfail/python3"
  out=$(PATH=$W/pyfail:$PATH run orphans --min-age-h 0); rc=$?
  outhas -q "REFUSE: orphans: ledger.py landed could not classify" && [ $rc != 0 ] \
    && ! outhas -q "^ORPHAN "
  expect "null control: a classifier that fails refuses orphans, never an all-ORPHAN list" $?
  printf '#!/bin/sh\ncase "$*" in *topic_grammar.py\ topics*) exit 3 ;; esac\nexec "%s" "$@"\n' "$rp" > "$W/pyfail/python3"
  out=$(PATH=$W/pyfail:$PATH run orphans --min-age-h 0); rc=$?
  outhas -q "REFUSE: orphans: topic_grammar.py could not read the topics" && [ $rc != 0 ] && ! outhas -q "^ORPHAN "
  expect "null control: an unread topic list refuses orphans" $?
  # Null control: a remote that cannot answer still refuses, never a clean zero.
  out=$(HPO_BUS_REMOTE=$W/nowhere.git run orphans --min-age-h 0); rc=$?
  [ $rc != 0 ] && outhas -q "could not fetch the refs of" && ! outhas -q "^orphans: "
  expect "null control: an unreachable remote still refuses the orphans run" $?
  # The delivery-row writer open_pr.sh and update_pr.sh share: its self-test
  # runs here, where CI runs this one, and its ROW_DIR must equal this script's.
  # `dispatch` reads no row (card C5).
  out=$(bash "$ROOT/tools/audit/seat/delivery_row.sh" --self-test 2>&1) \
    && outhas -q '^delivery_row self-test: [1-9][0-9]* checks, 0 failed$' \
    && [ "$(. "$ROOT/tools/audit/seat/delivery_row.sh"; echo "$ROW_DIR")" = "$ROW_DIR" ]
  expect "the shared delivery-row writer passes its self-test, at the ROW_DIR dispatch reads" $?
  # One writer: no other seat shell script defines its own write_row or makes
  # its own row commit (handoff_push.sh did, the shape #2390 and #2391 hit).
  out=$(cd "$ROOT/tools/audit/seat" && grep -lE '^[[:space:]]*write_row\(\)|record: the delivery row f[o]r' -- *.sh)
  [ "$out" = delivery_row.sh ]
  expect "delivery_row.sh is the one seat script that defines write_row or commits a row" $?

  # #2310: a blocked verdict (the grammar that carries free text) whose first line names a host path is refused by
  # append_commit's guard, and review/7 does not move; the same verdict with a
  # clean tail is its null control and proposes.
  # CARD 3: a head holding a merge verdict takes no second reviewer; a head with none does (null
  # control), and the autofix hold (P344) is exercised on the same pull request.
  N30=$(run dispatch 30 "$h1" cmsg_S | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$N30" > "$W/m30.md"
  seat push-verdict 30 "$W/m30.md" "$W/ev1" >/dev/null
  HPO_BUS_TRAIN_STATE=$W/train HPO_BUS_TRAIN_CMD="bash $W/addstub" run confirm 30 "$(tip review/30)" >/dev/null
  out=$(run dispatch 30 "$h1" cmsg_S2); rc=$?
  [ $rc != 0 ] && outhas -q "already holds a merge verdict" && [ "$(grep -c '^30 ' "$W/state/dispatched")" = 1 ]
  expect "a second reviewer at a head holding a merge verdict is refused, recording nothing" $?
  # Card C4's derive refuses that dispatch first; card 3's own check is reached when the caller names a
  # reviewed head with code since it (norow..h1 adds the rows), so C4's derive and carry both pass.
  out=$(run dispatch 30 "$h1" cmsg_S2b --reviewed-head "$norow"); rc=$?
  [ $rc != 0 ] && outhas -q "already holds a merge verdict, so no second reviewer is dispatched" && [ "$(grep -c '^30 ' "$W/state/dispatched")" = 1 ]
  expect "card 3 past card C4's derive: a named reviewed head with code since it still refuses a second reviewer at a merge-verdict head" $?
  out=$(run dispatch 30 "$h2c" cmsg_S3); rc=$?
  [ $rc = 0 ]; expect "null control: a head with no verdict, carrying code since the merge verdict (h2c; h2 alone carries under card C4), dispatches" $?
  # The stub stands in for `gh api` and prints the API's own JSON, so bus.sh's status filter runs:
  # $W/checks-in holds `name status` lines, rendered to {"check_runs":[{name,status}...]}.
  chk() { # no args: writes $W/checks, a stub reading `name status` lines from $W/checks-in
    printf '#!/bin/bash\nif [ -n "${BUS_TEST_CHECKS_FAIL:-}" ]; then echo "gh: Not Found (HTTP 404)" >&2; exit 1; fi\njq -Rn \x27{check_runs: [inputs | split(" ") | {name: .[0], status: .[1]}]}\x27 < "%s/checks-in"\n' "$W" > "$W/checks"
  }
  chk
  nd=$(grep -c . "$W/state/dispatched")
  printf 'mutation-autofix in_progress\nprelude completed\n' > "$W/checks-in"
  out=$(HPO_BUS_CHECKS="bash $W/checks" run dispatch 31 "$h1" cmsg_A); rc=$?
  [ $rc = 3 ] && outhas -q "HOLD.*mutation-autofix" && [ "$(grep -c . "$W/state/dispatched")" = "$nd" ]
  expect "a dispatch is held (rc 3, naming the job) while mutation-autofix is in progress, recording nothing (P344)" $?
  printf 'closures-autofix queued\n' > "$W/checks-in"
  out=$(HPO_BUS_CHECKS="bash $W/checks" run dispatch 31 "$h1" cmsg_A); rc=$?
  [ $rc = 3 ] && outhas -q "HOLD.*closures-autofix"; expect "a queued closures-autofix holds the dispatch too (P344)" $?
  out=$(HPO_BUS_CHECKS="bash $W/checks" run dispatch 31 "$h1" cmsg_A --force); rc=$?
  [ $rc = 0 ] && [ -s "$W/state/dispatch-force" ]; expect "--force dispatches over the hold and writes one ledger line (P344)" $?
  printf 'mutation-autofix completed\nclosures-autofix completed\nclaims-autofix completed\nprelude completed\n' > "$W/checks-in"
  out=$(HPO_BUS_CHECKS="bash $W/checks" run dispatch 32 "$h1" cmsg_A); rc=$?
  [ $rc = 0 ]; expect "all autofix jobs completed dispatches (P344)" $?
  printf 'claims-autofix completed\nprelude completed\n' > "$W/checks-in"
  out=$(HPO_BUS_CHECKS="bash $W/checks" run dispatch 32 "$h2" cmsg_A); rc=$?
  [ $rc = 0 ]; expect "a red completed autofix job is no commit coming: it dispatches (P344)" $?
  printf 'prelude completed\n' > "$W/checks-in"
  out=$(HPO_BUS_CHECKS="bash $W/checks" run dispatch 32 "$h1" cmsg_A2); rc=$?
  [ $rc = 0 ]; expect "null control: no autofix job at all dispatches (P344)" $?
  # A failed read says so: it neither holds nor passes in silence (a 404 is no read a retry rides out).
  out=$(BUS_TEST_CHECKS_FAIL=1 HPO_BUS_CHECKS="bash $W/checks" run dispatch 32 "$h2" cmsg_A3); rc=$?
  [ $rc = 0 ] && outhas -q "could not be read, so the autofix hold was NOT checked" && outhas -q "check-runs read: gh: Not Found"
  expect "a failed check-runs read is reported on a line, not swallowed (P344)" $?
  # P374 arm (b), #3173: a confirm whose poster refused leaves verdict/<pr> at its signed commit; a
  # second review commit with the SAME tree, confirmed, appends nothing and posts at that commit.
  N33=$(run dispatch 33 "$h1" cmsg_T | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: blocked %s harness: class-open x\n\nbus-nonce: %s\n' "$h1" "$N33" > "$W/t33.md"
  seat push-verdict 33 "$W/t33.md" "$W/ev1" >/dev/null
  rt1=$(tip review/33)
  BUS_TEST_POSTER_FAIL=1 run confirm 33 "$rt1" >/dev/null
  vt1=$(tip verdict/33)
  rt2=$(git -C "$W/seat" commit-tree "$rt1^{tree}" -p "$rt1" -m "second review commit, same tree" | tee "$W/rt2" )
  git -C "$W/seat" push -q origin "$rt2:refs/heads/review/33"
  out=$(run confirm 33 "$rt2"); rc=$?
  [ "$(tip verdict/33)" = "$vt1" ] && outhas -q "^BUS posted 33 $vt1 "
  expect "a confirm on a second review commit of the same tree leaves verdict/<pr> at the first signed commit and posts there (P374)" $?
  # P354: two concurrent confirms of one commit produce one verdict commit and one post.
  N34=$(run dispatch 34 "$h1" cmsg_U | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: blocked %s harness: class-open x\n\nbus-nonce: %s\n' "$h1" "$N34" > "$W/t34.md"
  seat push-verdict 34 "$W/t34.md" "$W/ev1" >/dev/null
  rt=$(tip review/34); c0=$(calls)
  # A barrier, not a race: the first confirm holds its lock inside the poster until the gate is
  # opened. The second starts only once the first is in there and is seen waiting on the lock, and
  # the gate opens after that. Neither the settle nor the start order decides the interleaving.
  rm -f "$W/gate34" "$W/gate34.in" "$W/waiting34"
  BUS_TEST_POSTER_GATE=$W/gate34 run confirm 34 "$rt" > "$W/cc1" & cp1=$!
  for _ in $(seq 300); do [ -e "$W/gate34.in" ] && break; sleep 0.1; done
  HPO_BUS_WAIT_MARK=$W/waiting34 BUS_TEST_POSTER_GATE=$W/gate34 run confirm 34 "$rt" > "$W/cc2" & cp2=$!
  for _ in $(seq 300); do [ -e "$W/waiting34" ] && break; sleep 0.1; done
  : > "$W/gate34"
  wait "$cp1" "$cp2"
  [ -e "$W/waiting34" ] && [ "$(git -C "$W/origin.git" rev-list --count "verdict/34")" = 1 ] && [ "$(( $(calls) - c0 ))" = 1 ] \
    && [ "$(cat "$W/cc1" "$W/cc2" | grep -c '^BUS posted 34 ')" = 1 ]
  expect "two concurrent confirms produce one verdict commit and one post (P354)" $?
  # An empty pid file is a holder still writing it: it waits out the settle, then is taken over.
  mkdir -p "$W/state/confirm.7.lock"; : > "$W/state/confirm.7.lock/pid"
  run confirm 7 "$r1" >/dev/null 2>&1 & cw=$!; sleep 1
  kill -0 "$cw" 2>/dev/null && [ -d "$W/state/confirm.7.lock" ]; expect "a lock whose pid is not yet written is a live holder inside the settle (P354)" $?
  wait "$cw" 2>/dev/null
  [ ! -d "$W/state/confirm.7.lock" ]; expect "null control: an empty pid left past the settle is a dead holder's, taken over (P354)" $?

  # The block below re-dispatches at $h1 many times; its merge verdict is retired first (the
  # refusal of a second reviewer at a merge-verdict head is exercised on pull request 30 above).
  git -C "$W/seat" push -q origin :refs/heads/verdict/7
  r7=$(tip review/7)
  NL=$(dhid 7 "$h1" cmsg_L | sed -n 's/^bus-nonce: //p')
  printf 'Fix review: blocked %s harness: /%s/exampleuser/x\n\nbus-nonce: %s\n' "$h1" Users "$NL" > "$W/merge-leak.md"
  out=$(seat push-verdict 7 "$W/merge-leak.md" "$W/ev1" 2>&1); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "would publish this host (#2310)"
  expect "push-verdict refuses a first line naming a host path, and review/7 does not move (#2310)" $?
  for kind in log address; do
    mkdir -p "$W/ev-$kind"; cp "$W/ev1/run.log" "$W/ev-$kind/run.log"
    case $kind in log) printf 'ran at /%s/alice/x\n' home ;; *) printf 'sent to alice@%s\n' mail.se ;; esac >> "$W/ev-$kind/run.log"
    printf 'Fix review: blocked %s harness: x\n\nbus-nonce: %s\n' "$h1" "$NL" > "$W/ev-$kind.md"
    out=$(seat push-verdict 7 "$W/ev-$kind.md" "$W/ev-$kind"); rc=$?
    [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "^CONTENT .*run.log"
    expect "push-verdict refuses an evidence file holding a host's $kind, and review/7 does not move" $?
  done
  printf 'Fix review: blocked %s harness: the planted host path removed\n\nbus-nonce: %s\n' "$h1" "$NL" > "$W/merge-clean.md"
  out=$(seat push-verdict 7 "$W/merge-clean.md" "$W/ev1" 2>&1); rc=$?
  [ $rc = 0 ] && [ "$(tip review/7)" != "$r7" ]
  expect "and proposes the same verdict with a clean first line (the null control)" $?
  # What review/7 publishes already is origin_scan.py's to report: it refuses no later verdict, and vouches for no new line.
  r7=$(tip review/7); git -C "$W/seat" fetch -q origin refs/heads/review/7
  rb=$( { git -C "$W/seat" ls-tree "$r7"; printf '100644 blob %s\told.log\n' "$(printf 'sent to alice@%s\n' mail.se | git -C "$W/seat" hash-object -w --stdin)"; } | git -C "$W/seat" mktree)
  git -C "$W/seat" push -q origin "$(git -C "$W/seat" -c user.name=t -c user.email=t@t commit-tree "$rb" -p "$r7" -m "an earlier round"):refs/heads/review/7"
  r7=$(tip review/7)
  sed 's/ removed/ gone/' "$W/merge-clean.md" > "$W/merge-next.md"
  out=$(seat push-verdict 7 "$W/ev-address.md" "$W/ev-address"); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "^CONTENT email .*run.log"
  expect "a round that adds an address is refused over an earlier round that holds one" $?
  out=$(seat push-verdict 7 "$W/merge-next.md" "$W/ev1" 2>&1); rc=$?
  [ $rc = 0 ] && [ "$(git -C "$W/seat" ls-remote origin refs/heads/review/7 | cut -f1)" != "$r7" ]
  expect "a clean round is sent over an earlier round that holds an address" $?
  # A ref deleted between the read of its tip and the push: what it held does not go out again.
  r7=$(tip review/7); mkdir -p "$W/gone"
  # shellcheck disable=SC2016 # the wrapper's own variables
  printf '#!/bin/sh\nfor a; do [ "$a" != push ] || "%s" --git-dir="%s" update-ref -d refs/heads/review/7; done\nexec "%s" "$@"\n' \
    "$(command -v git)" "$W/origin.git" "$(command -v git)" > "$W/gone/git"; chmod +x "$W/gone/git"
  sed 's/ removed/ away/' "$W/merge-clean.md" > "$W/merge-gone.md"
  out=$(PATH="$W/gone:$PATH"; seat push-verdict 7 "$W/merge-gone.md" "$W/ev1" 2>&1); rc=$?
  [ $rc != 0 ] && [ -z "$(git -C "$W/seat" ls-remote origin refs/heads/review/7)" ]
  expect "a round over a ref deleted before the push is refused, and what the ref held stays off origin" $?
  git -C "$W/seat" fetch -q "$W/origin.git" 2>/dev/null; git --git-dir="$W/origin.git" update-ref refs/heads/review/7 "$r7"

  # P76, P40/P207: a verdict refused before review/7 moves -- a line its post would refuse, a
  # finding item with no valid Carry: -- each beside the same verdict that proposes (null control).
  r7=$(tip review/7)
  rmk() { git -C "$W/seat" mktree; }
  rb=$(printf '{"groups": [{"group": "R10-LIVE", "resume": {"stage": "not-started"}}]}\n' | git -C "$W/seat" hash-object -w --stdin)
  rt=$(printf '100644 blob %s\twave-r10-groups.json\n' "$rb" | rmk); rt=$(printf '040000 tree %s\trosters\n' "$rt" | rmk)
  rt=$(printf '040000 tree %s\tprogramme\n' "$rt" | rmk); rt=$(printf '040000 tree %s\tdev\n' "$rt" | rmk)
  m0=$(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1)
  git -C "$W/seat" push -q origin "$(git -C "$W/seat" -c user.name=t -c user.email=t@t commit-tree "$rt" -p "$m0" -m roster):refs/heads/main"
  git -C "$W/seat" fetch -q origin main
  NG=$(dhid 7 "$h1" cmsg_G | sed -n 's/^bus-nonce: //p')
  vg() { printf 'Fix review: merge %s\n\nbus-nonce: %s\n\n## Findings\n\n- %s\n' "$h1" "$NG" "$1" > "$W/vg.md"; seat push-verdict 7 "$W/vg.md" "$W/ev1" 2>&1; }
  out=$(vg "A defect in x is left in place, not blocking."); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "1 finding item(s) with no valid Carry: (carry_audit.py); first: UNROUTED review push-verdict item [0-9a-f]\{8\} (## Findings)"
  expect "push-verdict refuses an unrouted finding item, naming it, and review/7 does not move (P40, P207)" $?
  out=$(vg "A defect in x is left in place, not blocking. Carry: R10-GONE"); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "first: BAD-DEST .*R10-GONE"
  expect "push-verdict refuses a finding routed to no live group (BAD-DEST)" $?
  out=$(vg "A defect in x is left in place, not blocking. Carry: R10-LIVE"); rc=$?
  [ $rc = 0 ] && [ "$(tip review/7)" != "$r7" ]
  expect "and proposes the same verdict once its finding names a live group (the null control)" $?
  r7=$(tip review/7)
  out=$(vg "A defect, its log at $W/hpo/x.log. Carry: R10-LIVE"); rc=$?  # $W is the HOME run() sets
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "its post would refuse .* at line 7: home-directory"
  expect "push-verdict refuses a home path at line 7, naming the line, and review/7 does not move (P76)" $?
  out=$(vg "A defect, its log at ~/hpo/x.log. Carry: R10-LIVE"); rc=$?
  [ $rc = 0 ] && [ "$(tip review/7)" != "$r7" ]
  expect "and proposes it with the path written ~/... (the null control)" $?
  # Owner ruling 2026-11-07 (card 2): a mutation-vacuous block lists every survivor its evidence's
  # driver output reports; another class over the same evidence is not read (null control).
  mkdir -p "$W/evmut"; printf '%s\n' "$h1" > "$W/evmut/head.txt"
  printf 'SURVIVED custom_components/x/a.py:12 GUARD_OFF  if False:\nSURVIVED custom_components/x/a.py:40 RETURN_DEL  pass\n' > "$W/evmut/mutants.log"
  vm() { printf 'Fix review: blocked %s %s\n\nbus-nonce: %s\n' "$h1" "$1" "$NG" > "$W/vm.md"; seat push-verdict 7 "$W/vm.md" "$W/evmut" 2>&1; }
  r7=$(tip review/7)
  out=$(vm "mutation-vacuous: custom_components/x/a.py:12 lives"); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "UNLISTED custom_components/x/a.py:40 .*names 1 of the 2 survivor"
  expect "push-verdict refuses a mutation-vacuous verdict naming one of two survivors, and review/7 does not move" $?
  out=$(vm "harness: custom_components/x/a.py:12 lives"); rc=$?
  [ $rc = 0 ] && [ "$(tip review/7)" != "$r7" ]
  expect "null control: another blocked class over the same evidence proposes" $?
  r7=$(tip review/7)
  out=$(vm "mutation-vacuous: custom_components/x/a.py:12 and custom_components/x/a.py:40 live"); rc=$?
  [ $rc = 0 ] && [ "$(tip review/7)" != "$r7" ]
  expect "and proposes the mutation-vacuous verdict once it lists both survivors" $?
  # THE CLASS WORD (#4511), asked of policy_lint.mjs --verdict-class before review/<pr> moves.
  r7=$(tip review/7)
  out=$(vm "zz-word: x"); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "^bus: REFUSE: push-verdict: .*zz-word.*seat-refused"
  expect "push-verdict refuses the untaught word zz-word with the taught list, and review/7 does not move" $?
  out=$(vm "test-gap: custom_components/x/a.py:12 lives"); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "^bus: REFUSE: push-verdict: .*test-gap.*write .mutation-vacuous"
  expect "push-verdict refuses the alias test-gap, naming mutation-vacuous, and review/7 does not move" $?
  mkdir -p "$W/badnode"; printf '#!/bin/sh\necho planted crash >&2; exit 3\n' > "$W/badnode/node"; chmod +x "$W/badnode/node"
  out=$(PATH="$W/badnode:$PATH"; vm "harness: x"); rc=$?
  [ $rc != 0 ] && [ "$(tip review/7)" = "$r7" ] && outhas -q "policy_lint.mjs --verdict-class failed (rc 3).*planted crash"
  expect "push-verdict refuses when the word check itself fails, naming the tool" $?
  out=$(HPO_VERDICT_RELAYED=1 vm "mutation-vacuous: custom_components/x/a.py:12 lives"); rc=$?
  [ $rc != 0 ] && outhas -q "UNLISTED custom_components/x/a.py:40"
  expect "HPO_VERDICT_RELAYED=1 lifts no survivor refusal" $?
  out=$(HPO_VERDICT_RELAYED=1; export HPO_VERDICT_RELAYED; vm "zz-word without a colon"; vg "A defect in x is left in place, not blocking."
        seat push-verdict 7 "$W/stale.md" "$W/ev2"; seat push-verdict 7 "$W/nononce.md" "$W/ev1"; seat push-verdict 7 "$W/vm.md" "$W/evnone")
  [ "$(tip review/7)" = "$r7" ] && outhas -q "outside fix-review.md's grammar" && outhas -q "no valid Carry:" \
    && outhas -q "was dispatched at head" && outhas -q "no 'bus-nonce:" && [ "$(grep -c '^bus: REFUSE: ' <<< "$out")" = 5 ]
  expect "nor the grammar's, the carry's, the nonce's or the evidence's, and review/7 does not move" $?
  out=$(HPO_VERDICT_RELAYED=1 vm "zz-word: x"); rc=$?
  [ $rc = 0 ] && [ "$(tip review/7)" != "$r7" ]
  expect "a relayed verdict (HPO_VERDICT_RELAYED=1) proposes zz-word as written: its seat has gone" $?
  miss=; k=0
  for c in $(awk '/^const VERDICT_CLASSES = \[/ { on = 1 } on; on && /^\]/ { exit }' "$ROOT/.claude/workflows/web-fix-wave.js" \
             | grep -v '^ *//' | grep -o "'[a-z][a-z0-9-]*'" | tr -d "'"); do
    k=$((k + 1)); vm "$c: a.py:12 custom_components/x/a.py:12 custom_components/x/a.py:40" > "$W/taught.out" || miss="$miss $c"
  done
  [ -z "$miss" ] && [ "$k" -ge 31 ]; expect "null control: every one of the $k taught words proposes (refused:${miss:- none})" $?
  GIT_TRACE2_EVENT=$W/tr2 GIT_TRACE2_CONFIG_PARAMS=http.postBuffer seat push-verdict 7 "$W/merge-clean.md" "$W/ev1" >/dev/null 2>&1
  grep -q '"param":"http.postbuffer","value":"524288000"' "$W/tr2"
  expect "the verdict push runs with a 500 MB http.postBuffer (#2563's HTTP 400)" $?
  git -C "$W/seat" push -q -f origin "$m0:refs/heads/main"

  # THE THREE-ROUND RULE (fixer.md, "Past three rounds"): verdict/<pr>'s history keeps every
  # round, so the distinct blocked heads on it are the rounds a dispatch would follow.
  blk() { git -C "$W/seat" commit-tree "$(git -C "$W/seat" rev-parse "$h1^{tree}")" ${2:+-p "$2"} \
            -m "verdict: #${3:-31} Fix review: blocked ${4:-$(printf '%040d' "$1")} harness: round $1"; }
  printf '#!/bin/bash\nprintf "%%s|" "$@" >> "%s/gh-argv"; echo >> "%s/gh-argv"; cat "%s/body31"\n' "$W" "$W" "$W" > "$W/ghstub"
  printf '## Summary\nround four, repaired\n' > "$W/body31"
  f1=$(blk 1); f2=$(blk 2 "$f1"); git -C "$W/seat" push -q origin "$f2:refs/heads/verdict/31"
  out=$(run dispatch 31 "$h1" cmsg_T); rc=$?
  # the carry landing reads the body on every dispatch (`.body // ""`); the re-cut rule's own read is `.body`
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' && ! grep -qx "api|repos/o/r/pulls/31|--jq|.body|" "$W/gh-argv"
  expect "null control: two blocked rounds dispatch, the re-cut rule reading no pull-request body" $?
  f1=$(blk 3 "$f2"); git -C "$W/seat" push -q origin "$f1:refs/heads/verdict/31"; n=$(grep -c . "$W/state/dispatched")
  out=$(run dispatch 31 "$h1" cmsg_T); rc=$?
  [ $rc != 0 ] && outhas -q "3 blocked round(s).*## Re-cut" && [ "$(grep -c . "$W/state/dispatched")" = "$n" ] \
    && grep -qx "api|repos/o/r/pulls/31|--jq|.body|" "$W/gh-argv"
  expect "a fourth round with no ## Re-cut note in the body is refused, and records nothing" $?
  printf '## Summary\nx\n\n## Re-cut\nreplaced at round four\n' > "$W/body31"
  out=$(run dispatch 31 "$h1" cmsg_T); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '; expect "the same fourth round dispatches once the body carries ## Re-cut" $?
  printf '## Summary\nno note\n' > "$W/body31"
  out=$(run dispatch 31 "$h1" cmsg_T --past-three "owner ruled one more round"); rc=$?
  [ $rc = 0 ] && grep -qE "^[^ ]+Z 31 $h1 cmsg_T owner ruled one more round\$" "$W/state/past-three"
  expect "--past-three dispatches the fourth round and logs its reason" $?
  f2=$(blk 4 "$f1"); git -C "$W/seat" push -q origin "$f2:refs/heads/verdict/31"
  printf '## Re-cut\nreplaced\n' > "$W/body31"
  out=$(run dispatch 31 "$h1" cmsg_T); rc=$?
  [ $rc != 0 ] && outhas -q "re-cut.*blocked again.*split or close"
  expect "a re-cut body blocked again is refused for the orchestrator's split-or-close" $?
  out=$(run dispatch 31 "$h1" cmsg_T --past-three); rc=$?
  [ $rc != 0 ] && outhas -q "past-three needs a reason"; expect "--past-three without a reason is refused" $?
  # #3247: five re-posts of one verdict at one head are one review round
  rp=$(blk 1 "" 32 "$h1"); for i in 2 3 4 5; do rp=$(blk $i "$rp" 32 "$h1"); done
  git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/32"
  out=$(run dispatch 32 "$h1" cmsg_T); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '; expect "five re-posts at one head count as one round and dispatch (#3247)" $?
  rp=$(blk 1 "" 35 "$(printf '%040d' 1)"); rp=$(blk 2 "$rp" 35 "$(printf '%040d' 2)")
  rp=$(blk 3 "$rp" 35 "$(printf "%040d" 3)"); git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/35"
  printf "## Summary\nno note\n" > "$W/body31"
  out=$(run dispatch 35 "$h1" cmsg_T); rc=$?
  [ $rc != 0 ] && outhas -q "3 blocked round(s).*## Re-cut"; expect "null control: three distinct blocked heads are three rounds and refuse without a note" $?
  # Carry 11 (owner directive, tvofi 2026-11-09): a latest block of a mechanical class never counts toward the rule.
  blkc() { git -C "$W/seat" commit-tree "$(git -C "$W/seat" rev-parse "$h1^{tree}")" ${2:+-p "$2"} \
             -m "verdict: #$3 Fix review: blocked $(printf '%040d' "$1") $4: round $1"; }
  blk4() { local rp; rp=$(blkc 1 "" "$1" harness); rp=$(blkc 2 "$rp" "$1" harness); rp=$(blkc 3 "$rp" "$1" "$2")
           rp=$(blkc 4 "$rp" "$1" "$2"); git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/$1"; }
  blk4 37 proof; blk4 38 nosuchclass
  printf "## Summary\nno note\n" > "$W/body31"
  # The exempt set is fixer.md's: the backticked class words of its "Never for a mechanical-only gap" paragraph
  # must be MECHANICAL_CLASSES exactly, and each is driven below by its own fourth round beside two it must refuse.
  pol=$(awk '/^\*\*Never for a mechanical-only gap\*\*/ { on = 1 } on && /^$/ { exit } on' "$ROOT/dev/governance/roles/fixer.md" \
        | grep -o '`[a-z][a-z-]*`' | tr -d '`' | sort -u | tr '\n' ' ')
  [ -n "$pol" ] && [ "$pol" = "$(printf '%s\n' $MECHANICAL_CLASSES | sort -u | tr '\n' ' ')" ]
  expect "fixer.md's mechanical-only paragraph names exactly MECHANICAL_CLASSES (carry 11)" $?
  # One vocabulary (D13-s2-01): a class this routes is one the wave's parseVerdict
  # keeps, so every MECHANICAL_CLASSES word is in web-fix-wave.js's VERDICT_CLASSES literal.
  vc=$(awk '/^const VERDICT_CLASSES = \[/ { on = 1 } on; on && /^\]/ { exit }' "$ROOT/.claude/workflows/web-fix-wave.js" \
       | grep -v '^ *//' | grep -o "'[a-z][a-z0-9-]*'" | tr -d "'" | sort -u)
  miss=$(printf '%s\n' $MECHANICAL_CLASSES | sort -u | comm -23 - <(printf '%s\n' "$vc"))
  [ -n "$vc" ] && [ -z "$miss" ]
  expect "every MECHANICAL_CLASSES word is a web-fix-wave.js VERDICT_CLASSES word (missing: ${miss//$'\n'/ })" $?
  n=41
  for c in $pol root-cause-unanswered preflight-mismatch; do
    blk4 $n "$c"; out=$(run dispatch $n "$h1" cmsg_T); rc=$?
    case " $pol " in
      *" $c "*) [ $rc = 0 ] && outhas -q '^bus-nonce: '; expect "a fourth round after a $c block dispatches with no note (carry 11)" $? ;;
      *) [ $rc != 0 ] && outhas -q "blocked round"; expect "null control: a fourth round after a $c block refuses (carry 11)" $? ;;
    esac
    n=$((n + 1))
  done
  out=$(run dispatch 37 "$h1" cmsg_T); rc=$?
  [ $rc != 0 ] && outhas -q "blocked round"; expect "null control: a fourth round after a proof-class block still refuses (carry 11)" $?
  out=$(run dispatch 38 "$h1" cmsg_T); rc=$?
  [ $rc != 0 ] && outhas -q "blocked round"; expect "null control: an unknown class refuses as before (carry 11)" $?
  rp=$(blkc 1 "" 40 ci-red); rp=$(blkc 2 "$rp" 40 ci-red); rp=$(blkc 3 "$rp" 40 ci-red); rp=$(blkc 4 "$rp" 40 harness)
  git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/40"
  out=$(run dispatch 40 "$h1" cmsg_T); rc=$?
  [ $rc != 0 ]; expect "only the LATEST block's class is read: mechanical rounds then a harness block refuses (carry 11)" $?
  # R11-RCA-3729-OPEN-AXIS: a second block on one unenumerated axis refuses at any round, with no ## Re-cut escape.
  blka() { git -C "$W/seat" commit-tree "$(git -C "$W/seat" rev-parse "$h1^{tree}")" ${2:+-p "$2"} \
             -m "verdict: #$3 Fix review: blocked $(printf '%040d' "$1") class-open: axis $4 unenumerated (e.g. seam $1)"; }
  rp=$(blka 1 "" 90 "dependency writers"); rp=$(blka 2 "$rp" 90 "dependency writers"); git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/90"
  printf '## Re-cut\nreplaced\n' > "$W/body31"; n=$(grep -c . "$W/state/dispatched")
  out=$(run dispatch 90 "$h1" cmsg_T); rc=$?
  [ $rc != 0 ] && outhas -q "second time on one unenumerated axis" && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "a second class-open block on one axis refuses at round two, a ## Re-cut body notwithstanding, and records nothing" $?
  out=$(run dispatch 90 "$h1" cmsg_T --past-three "axis narrowed to the package's own text"); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '; expect "--past-three dispatches past a repeated axis" $?
  rp=$(blka 1 "" 91 "dependency writers"); rp=$(blka 2 "$rp" 91 "logger spellings"); git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/91"
  out=$(run dispatch 91 "$h1" cmsg_T); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '; expect "null control: two blocks on two different axes dispatch" $?
  rp=$(blka 1 "" 92 "dependency writers"); rp=$(blka 1 "$rp" 92 "dependency writers"); git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/92"
  out=$(run dispatch 92 "$h1" cmsg_T); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '; expect "null control: an axis block re-posted at one head is one block and dispatches" $?
  rp=$(blka 1 "" 93 "dependency writers"); rp=$(blka 2 "$rp" 93 "dependency writers"); rp=$(blkc 3 "$rp" 93 harness)
  git -C "$W/seat" push -q origin "$rp:refs/heads/verdict/93"; printf '## Re-cut\nreplaced\n' > "$W/body31"
  out=$(run dispatch 93 "$h1" cmsg_T); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '; expect "null control: two blocks on one axis, then a later block of another class, dispatch" $?

  # THE REVIEW PACKET: dispatch names the packet rendered at its head and passes the
  # finder's harness through; a REFUSED head records nothing; a seat that cannot render
  # one dispatches anyway, names no packet, and says why (#2870).
  out=$(dhid 7 "$h1" cmsg_P --harness dev/audit/harnesses/x.py); rc=$?
  [ $rc = 0 ] && outhas -qx "review-packet: ~/state/packets/7-$h1.md" \
    && tail -n 1 "$W/packs" | grep -q "^render|--pr|7|--head|$h1|--out|$W/state/packets/7-$h1.md|--harness|dev/audit/harnesses/x.py|\$"
  expect "dispatch renders the packet at its head with the finder's harness and names its path" $?
  n=$(grep -c . "$W/state/dispatched")
  out=$(BUS_PACK_REFUSE=1 dhid 7 "$h1" cmsg_P); rc=$?
  [ $rc != 0 ] && outhas -q "REFUSE head-note: planted" && outhas -q "review packet refused" \
    && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "a refused packet refuses the dispatch, names the signal, and records nothing" $?
  out=$(BUS_PACK_HEAD=$h2 dhid 7 "$h1" cmsg_P); rc=$?
  [ $rc = 0 ] && outhas -q "^review-packet: unavailable -- .*does not name the head $h1" \
    && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ]
  expect "a packet naming another head dispatches, names no packet, and says why" $?
  out=$(BUS_PACK_UNAVAILABLE=1 dhid 7 "$h1" cmsg_P); rc=$?
  [ $rc = 0 ] && outhas -q "^review-packet: unavailable -- review_packet: UNAVAILABLE: planted: no gh$" \
    && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 2))" ]
  expect "a renderer this seat cannot run dispatches, names no packet, and says why" $?
  # THE REVIEWABLE HEAD (K15 (d); R11-INSTR-head-readiness part B): head_ready's review column.
  # Not ready owes the fixer a repair and records nothing; pending mints nothing and waits (rc 3);
  # ready mints (the null control); an unreadable answer refuses.
  n=$(grep -c . "$W/state/dispatched")
  out=$(BUS_CLASSIFY_RC=1 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 5 ] && outhas -qF "is not reviewable (cause: red-introduced): tests / fast gate=introduced" && ! outhas -q "REFUSE" \
    && [ "$(grep -c . "$W/state/dispatched")" = "$n" ] && grep -qx "classify|$h1|--repo|o/r|--pr|7|--stage|review|--json|" <<< "$(tail -n 1 "$W/classifies")"
  expect "null control (part B): a required red the head introduced is not dispatched, owes its fixer a repair (rc 5, REPAIR-OWED, no REFUSE), records nothing, and the review stage was asked" $?
  out=$(BUS_CLASSIFY_RC=1 BUS_CLASSIFY_INTRO=1 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 5 ] && outhas -qF "(cause: red-introduced): governance / instrument-self-tests=introduced" \
    && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "an introduced instrument-self-tests red owes REPAIR-OWED naming its class" $?
  out=$(BUS_CLASSIFY_RC=1 BUS_CLASSIFY_CAUSE=red-inherited BUS_CLASSIFY_CLASS=inherited dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 5 ] && outhas -qF "(cause: red-inherited): tests / fast gate=inherited" && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "row R as it stands: an inherited required red is not reviewable and names its class" $?
  out=$(BUS_CLASSIFY_RC=1 BUS_CLASSIFY_CAUSE=moved dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 1 ] && outhas -qF "REFUSE: dispatch: #7's head moved past $h1 (cause: moved)" && ! outhas -q "REPAIR-OWED" \
    && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "a moved head refuses (dispatch at the live head), owes no repair and records nothing" $?
  out=$(BUS_CLASSIFY_RC=0 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ]
  expect "null control: the same dispatch at a ready head mints and records" $?
  out=$(BUS_CLASSIFY_RC=3 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 3 ] && outhas -qxF "bus: PENDING $h1 waits on: tests / fast gate -- no reviewer is minted; dispatch again once they conclude" \
    && ! outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 1))" ]
  expect "part B: a head whose required checks still run (review pending) mints no nonce, records nothing, names what it waits on, rc 3" $?
  out=$(BUS_CLASSIFY_RC=4 dhid 7 "$h1" cmsg_K 2>&1); rc=$?
  [ $rc = 0 ] && outhas -q '^bus: APPROVAL-OWED '"$h1"' ' \
    && outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 2))" ]
  expect "P345: a raise whose only red is its owed approval (APPROVAL-OWED) dispatches, records, and prints the line" $?
  out=$(BUS_CLASSIFY_RC=2 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc != 0 ] && outhas -q "cannot classify .*never ready): REFUSE proof" \
    && [ "$(grep -c . "$W/state/dispatched")" = "$((n + 2))" ]
  expect "an unreadable classification refuses the dispatch, never ready" $?
  # R11-CIRED-INHERITED, read inside review_gate: a pending or not-ready head whose unit main is itself red on.
  n=$(grep -c . "$W/state/dispatched")
  out=$(BUS_CLASSIFY_RC=3 BUS_INHERITED_RC=1 BUS_INHERITED_TIP=red dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 3 ] && outhas -q "^bus: PENDING $h1 waits on: .*inherited from main (INHERITED tests / fast .*tip=red): it holds until the unit concludes" \
    && ! outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "R11: a pending head inheriting main's red (main tip red) holds (rc 3), names it, and records nothing" $?
  out=$(BUS_CLASSIFY_RC=3 BUS_INHERITED_RC=1 BUS_INHERITED_TIP=green dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 5 ] && outhas -q '^bus: REPAIR-OWED: .*remerge_main.sh' && ! outhas -q "REFUSE" && ! outhas -q '^bus: PENDING' \
    && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "R11: a pending head at an inherited red with main's tip green owes a remerge (rc 5, REPAIR-OWED) and records nothing" $?
  out=$(BUS_CLASSIFY_RC=3 BUS_INHERITED_RC=2 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 3 ] && outhas -q "inherited read unread (UNREAD planted)" && ! outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$n" ]
  expect "R11: a pending head with an unread inherited-red answer mints nothing, never read as CLEAR" $?
  out=$(BUS_CLASSIFY_RC=3 BUS_INHERITED_RC=0 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 3 ] && outhas -qxF "bus: PENDING $h1 waits on: tests / fast gate -- no reviewer is minted; dispatch again once they conclude"
  expect "null control (R11): a pending head with the inherited read CLEAR prints main's PENDING line unchanged" $?
  out=$(BUS_CLASSIFY_RC=1 BUS_INHERITED_RC=1 BUS_INHERITED_TIP=green dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 5 ] && outhas -q '^bus: REPAIR-OWED: .*(cause: red-introduced): tests / fast gate=introduced; inherited from main.*remerge_main.sh'
  expect "R11: a red the classifier reads introduced at main's tip but the run inherited from its merged base names the remerge" $?
  out=$(BUS_CLASSIFY_RC=1 BUS_INHERITED_RC=1 BUS_INHERITED_TIP=red dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 5 ] && outhas -q "^bus: REPAIR-OWED: .*inherited from main.*waits for main's fix"
  expect "R11: a red inherited with main's tip still red names the wait for main's fix" $?
  out=$(BUS_CLASSIFY_RC=1 BUS_INHERITED_RC=0 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 5 ] && outhas -q '^bus: REPAIR-OWED: ' && ! outhas -q 'inherited'
  expect "null control (R11): a red with the inherited read CLEAR says nothing of inheritance" $?
  out=$(BUS_CLASSIFY_RC=1 BUS_CLASSIFY_CAUSE=moved BUS_INHERITED_RC=1 BUS_INHERITED_TIP=green dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 1 ] && ! outhas -q 'inherited' && ! outhas -q REPAIR-OWED
  expect "R11: a moved head refuses before any inherited read" $?
  # R12-DESIGN-REVIEW-READINESS: dr-10 skip inherited_read, P833 MINT-REFUSED, P837 carry-shadow, P847 MINTED, mechanical_block aliases
  out=$(BUS_CLASSIFY_RC=3 BUS_CLASSIFY_CAUSE=claimnotes-conflict BUS_INHERITED_RC=1 BUS_INHERITED_TIP=green dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc = 3 ] && outhas -q 'claimnotes-conflict' && ! outhas -q 'inherited' && ! outhas -q 'REPAIR-OWED'
  expect "dr-10: claimnotes-conflict skips inherited_read and returns rc 3" $?
  out=$(BUS_PACK_REFUSE=1 dhid 7 "$h1" cmsg_K); rc=$?
  [ $rc != 0 ] && outhas -q '^bus: MINT-REFUSED #7 ' && grep -q '"event": "MINT-REFUSED"' "$W/state/mint-events.jsonl"
  expect "P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl" $?
  grep -q '"event": "MINTED"' "$W/state/mint-events.jsonl" && grep -q '"event": "MINT-CONFIRMED"' "$W/state/mint-events.jsonl"
  expect "P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl" $?
  [ -s "$W/state/carry-shadow.jsonl" ] && grep -q '"reviewed_head":' "$W/state/carry-shadow.jsonl"
  expect "P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl" $?
  rp=$(blkc 1 "" 48 tests-red); git -C "$W/seat" push -qf origin "$rp:refs/heads/verdict/48"
  (cd "$W/seat" && REMOTE=origin mechanical_block 48); expect "P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases" $?
  (cd "$W/seat" && REMOTE=origin HPO_BUS_ALIASES_CMD=false mechanical_block 48); [ $? = 1 ]
  expect "P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails" $?
  out=$(dhid 7 "$h1" cmsg_P --harness a --harness-file b); rc=$?
  [ $rc != 0 ] && outhas -q "takes one path, once"; expect "dispatch takes one finder's harness, never two" $?
  out=$(python3 -I "$ROOT/tools/audit/seat/review_packet.py" --self-test 2>&1) \
    && outhas -q '^review_packet self-test: [1-9][0-9]* checks, 0 failed$'
  expect "the packet renderer passes its self-test (each refusal signal, independence, byte identity)" $?

  # The design steps (decision 0014): the same append-only writers, a verdict
  # that must name the design tip it judged.
  git -C "$W/seat" fetch -q origin 2>/dev/null
  printf '# note\n' > "$W/dnote.md"
  out=$(cd "$W/seat" && run push-design R10-G1 "$W/dnote.md"); rc=$?
  d1=$(git -C "$W/origin.git" rev-parse refs/heads/design/R10-G1 2>/dev/null)
  [ $rc = 0 ] && [ -n "$d1" ] && [ "$(git -C "$W/origin.git" show "$d1:design.md")" = "# note" ]
  expect "push-design lands the note as design.md on design/<topic>" $?
  out=$(cd "$W/seat" && run push-design 'bad topic' "$W/dnote.md"); rc=$?
  [ $rc != 0 ] && outhas -q "is not letters, digits"; expect "push-design refuses a topic outside the ref grammar" $?
  printf 'Design review: approve %s\n- ok\n' "$d1" > "$W/dverd.md"
  out=$(cd "$W/seat" && run push-design-verdict R10-G1 "$W/dverd.md"); rc=$?
  v1=$(git -C "$W/origin.git" rev-parse refs/heads/design-verdict/R10-G1 2>/dev/null)
  [ $rc = 0 ] && [ -n "$v1" ] && git -C "$W/origin.git" show "$v1:verdict.md" | head -n 1 | grep -qx "Design review: approve $d1"
  expect "push-design-verdict lands verdict.md on design-verdict/<topic>" $?
  printf 'Design review: approve %s\n' "$(printf 'b%.0s' $(seq 40))" > "$W/dverd2.md"
  out=$(cd "$W/seat" && run push-design-verdict R10-G1 "$W/dverd2.md"); rc=$?
  [ $rc != 0 ] && outhas -q "moved under the review"; expect "a verdict naming a sha other than the design tip is refused" $?
  printf 'Design review: maybe %s\n' "$d1" > "$W/dverd3.md"
  out=$(cd "$W/seat" && run push-design-verdict R10-G1 "$W/dverd3.md"); rc=$?
  [ $rc != 0 ] && outhas -q "outside design-review.md's grammar"; expect "a verdict first line outside the grammar is refused" $?
  out=$(cd "$W/seat" && run push-design-verdict R10-G9 "$W/dverd.md"); rc=$?
  [ $rc != 0 ] && outhas -q "no design/R10-G9"; expect "a verdict for a topic with no design ref is refused" $?

  # CARRY 0 / P310: dispatch refuses a body carry its group does not hold, printing the roster op;
  # the same body passes once the group's carries name this pull request (null control).
  m0=$(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1)
  lroster() { # <carry json list>: origin/main's roster with R10-LIVE holding those carries
    local rb rt
    rb=$(printf '{"groups": [{"group": "R10-LIVE", "resume": {"stage": "not-started"}, "brief": "b", "carry": %s}]}\n' "$1" \
      | git -C "$W/seat" hash-object -w --stdin)
    rt=$(printf '100644 blob %s\twave-r10-groups.json\n' "$rb" | git -C "$W/seat" mktree); rt=$(printf '040000 tree %s\trosters\n' "$rt" | git -C "$W/seat" mktree)
    rt=$(printf '040000 tree %s\tprogramme\n' "$rt" | git -C "$W/seat" mktree); rt=$(printf '040000 tree %s\tdev\n' "$rt" | git -C "$W/seat" mktree)
    git -C "$W/seat" push -q -f origin "$(git -C "$W/seat" -c user.name=t -c user.email=t@t commit-tree "$rt" -p "$m0" -m roster):refs/heads/main"
    git -C "$W/seat" fetch -q origin main; }
  lroster '[]'; printf '## Forward-carry\n\n- The census misses the store seam. Carry: R10-LIVE\n' > "$W/body31"
  nd=$(grep -c . "$W/state/dispatched")
  out=$(dhid 7 "$h1" cmsg_L1); rc=$?
  [ $rc != 0 ] && outhas -q "^CARRY-MISSING R10-LIVE body item [0-9a-f]\{8\}: not in its brief or carries" \
    && outhas -q "^  roster op: python3 tools/audit/seat/roster_edit.py append-carry R10-LIVE 'From #7, body item " \
    && [ "$(grep -c . "$W/state/dispatched")" = "$nd" ]
  expect "dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)" $?
  lroster '["From #7: the store seam."]'
  out=$(dhid 7 "$h1" cmsg_L2); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '
  expect "and dispatches once the group's carries name the pull request (P310, the null control)" $?
  # R10-CARRY-AUDIT-P5 carry 4 / P605: a part-N body's `Carry N: not built here. Carry: <own group>` line
  # is a status when the pull request's head ref resolves to that group; the topic reaches carry_audit.
  printf '#!/bin/bash\nprintf "HEADREF:%%s\\n" "$HEADREF"; cat "%s/body31"\n' "$W" > "$W/ghstub2"
  printf '## Forward-carry\n\n- Carry 0: not built in this part. Carry: R10-LIVE\n' > "$W/body31"
  lroster '["From #99: the store seam."]'
  out=$(HEADREF=fix/r10-live BUS_GH="bash $W/ghstub2" run dispatch 7 "$h1" cmsg_L3 2>&1); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: '
  expect "a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)" $?
  out=$(HEADREF=fix/unrelated-x BUS_GH="bash $W/ghstub2" run dispatch 7 "$h1" cmsg_L4 2>&1); rc=$?
  [ $rc != 0 ] && outhas -q '^CARRY-MISSING R10-LIVE'
  expect "null control: the same line under another group's head ref is still refused" $?
  out=$(BUS_GH=false run dispatch 7 "$h1" cmsg_L5 2>&1); rc=$?
  outhas -q 'BUS carry-landing UNREAD #7: the body could not be read'
  expect "an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)" $?
  # the `&& echo x` sentinel keeps a body's last character: `R10-LIVE_x` names no group, so the gate has
  # nothing to land and the dispatch goes on. With the sentinel gone `${raw%x}` cuts it to
  # `R10-LIVE_`, read as `R10-LIVE`, which holds no carry (lroster '[]'). The dispatch is then
  # refused CARRY-MISSING. The premise is read from roster_lib.GROUP_NAME itself, so a widened
  # group-id shape that turns the sentinel token into a destination fails here, not as an
  # unexplained CARRY-MISSING below. The premise and the fixture read one variable, so neither can
  # be respelled alone.
  sentinel_tok=R10-LIVE_x
  python3 -I -c 'import re, sys; sys.path.insert(0, sys.argv[1]); import roster_lib as r
sys.exit(0 if not re.fullmatch(r.GROUP_NAME, sys.argv[2]) and re.fullmatch(r.GROUP_NAME, "R10-LIVE") else 1)' "$ROOT/tools/audit/seat" "$sentinel_tok"
  expect "the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)" $?
  printf '## Forward-carry\n\n- The census misses the store seam. Carry: %s\n' "$sentinel_tok" > "$W/body31"
  lroster '[]'
  out=$(HEADREF=fix/unrelated-x BUS_GH="bash $W/ghstub2" run dispatch 7 "$h1" cmsg_L6 2>&1); rc=$?
  [ $rc = 0 ] && ! outhas -q 'CARRY-MISSING' && outhas -q '^bus-nonce: '
  expect "a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)" $?
  printf '## Summary\nround four, repaired\n' > "$W/body31"
  git -C "$W/seat" push -q -f origin "$m0:refs/heads/main"; git -C "$W/seat" fetch -q origin main
  # P850 (R12-PROP-RETIRE-ABSORB-REVIEW): bus.sh dispatch refuses (mints no nonce, records nothing)
  # for an open same-repo handoff/selftest-absorb -> main PR authored by hpo-author[bot] (id 331381602)
  # at the dispatched head changing only tools/ci/selftest_closures.json in place. Any API error,
  # invalid JSON, head/author/ref/repo/state mismatch, conflict, changed_files != 1, or second/non-modified
  # path fails closed to normal dispatch.
  cat > "$W/ghabsorb" <<'G'
#!/bin/bash
printf '%s|' "$@" >> "$ABS_LOG"; echo >> "$ABS_LOG"
has_jq=; for a in "$@"; do [ "$a" = --jq ] && has_jq=1; done
if [ -n "$has_jq" ]; then
  printf 'HEADREF:fix/non-absorb\n'
  exit 0
fi
case "$*" in
  *"/files?per_page=100")
    [ -n "${ABS_FILES_RC:-}" ] && exit "$ABS_FILES_RC"
    printf '%s' "$ABS_FILES"
    ;;
  *"repos/o/r/pulls/"*)
    [ -n "${ABS_PR_RC:-}" ] && exit "$ABS_PR_RC"
    printf '%s' "$ABS_PR"
    ;;
esac
G
  abs_pr() {
    python3 -I -c 'import json, sys
h, uid, login, utype, href, hrepo, bref, brepo, state, mergeable, cf = sys.argv[1:12]
pr = {"number": 7, "state": state, "mergeable": {"true": True, "false": False, "none": None}[mergeable],
      "user": {"login": login, "type": utype, "id": int(uid)},
      "head": {"ref": href, "sha": h, "repo": {"full_name": hrepo}},
      "base": {"ref": bref, "repo": {"full_name": brepo}}}
if cf != "omit":
    pr["changed_files"] = True if cf == "true" else int(cf)
print(json.dumps(pr))' "$@"
  }
  abs_one='[{"filename":"tools/ci/selftest_closures.json","status":"modified"}]'
  abs_two='[{"filename":"tools/ci/selftest_closures.json","status":"modified"},{"filename":"tools/ci/gate.py","status":"modified"}]'
  abs_ren='[{"filename":"tools/ci/selftest_closures.json","status":"renamed","previous_filename":"tools/ci/x.json"}]'
  abs_del='[{"filename":"tools/ci/selftest_closures.json","status":"removed"}]'
  abs_run() { : > "$W/ghabsorb.log"; ABS_LOG="$W/ghabsorb.log" BUS_GH="bash $W/ghabsorb" run dispatch 7 "$h1" "$@"; }
  nd=$(grep -c . "$W/state/dispatched")
  out=$(ABS_PR="$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)" \
        ABS_FILES="$abs_one" abs_run cmsg_ABS0 2>&1); rc=$?
  [ $rc != 0 ] && outhas -q "table-only handoff/selftest-absorb" && ! outhas -q '^bus-nonce: ' \
    && [ "$(grep -c . "$W/state/dispatched")" = "$nd" ]
  expect "P850: table-only handoff/selftest-absorb PR by hpo-author[bot] dispatches no reviewer and records nothing" $?
  for spec in \
    "wrong-id|$(abs_pr "$h1" 1 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|$abs_one|1" \
    "wrong-login|$(abs_pr "$h1" 331381602 other Bot handoff/selftest-absorb o/r main o/r open true 1)|$abs_one|1" \
    "wrong-type|$(abs_pr "$h1" 331381602 'hpo-author[bot]' User handoff/selftest-absorb o/r main o/r open true 1)|$abs_one|1" \
    "wrong-head-ref|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot fix/other o/r main o/r open true 1)|$abs_one|1" \
    "fork-repo|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb fork/r main o/r open true 1)|$abs_one|1" \
    "wrong-base|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r dev o/r open true 1)|$abs_one|1" \
    "head-sha-mismatch|$(abs_pr "$h2" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|$abs_one|1" \
    "closed-pr|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r closed true 1)|$abs_one|1" \
    "conflict-pr|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open false 1)|$abs_one|1" \
    "changed-files-2|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 2)|$abs_one|1" \
    "changed-files-bool|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true true)|$abs_one|1" \
    "second-path|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|$abs_two|0" \
    "renamed-table|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|$abs_ren|0" \
    "deleted-table|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|$abs_del|0" \
    "empty-files|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|[]|0" \
    "bad-pr-json|not-json|$abs_one|1" \
    "list-pr-json|[]|$abs_one|1" \
    "bad-files-json|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|not-json|0" \
    "dict-files-json|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|{\"message\":\"err\"}|0" \
    "null-file-entry|$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)|[null]|0"
  do
    IFS='|' read -r aname apr afiles afast <<< "$spec"
    nd=$(grep -c . "$W/state/dispatched")
    out=$(ABS_PR="$apr" ABS_FILES="$afiles" abs_run "cmsg_A_$aname" 2>&1); rc=$?
    [ $rc = 0 ] && outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$((nd + 1))" ] \
      && { [ "$afast" != 1 ] || ! grep -q '/files?per_page=100' "$W/ghabsorb.log"; }
    expect "P850 fail-closed ($aname): dispatches full review" $?
  done
  nd=$(grep -c . "$W/state/dispatched")
  out=$(ABS_PR_RC=1 ABS_PR="" ABS_FILES="$abs_one" abs_run cmsg_A_prerr 2>&1); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$((nd + 1))" ]
  expect "P850 fail-closed (pulls API error): dispatches full review" $?
  nd=$(grep -c . "$W/state/dispatched")
  out=$(ABS_PR="$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)" \
        ABS_FILES_RC=1 ABS_FILES="" abs_run cmsg_A_fileserr 2>&1); rc=$?
  [ $rc = 0 ] && outhas -q '^bus-nonce: ' && [ "$(grep -c . "$W/state/dispatched")" = "$((nd + 1))" ]
  expect "P850 fail-closed (files API error): dispatches full review" $?
  out=$(ABS_PR="$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open none omit)" \
        ABS_FILES="$abs_one" abs_run cmsg_ABS1 2>&1); rc=$?
  [ $rc != 0 ] && outhas -q "table-only handoff/selftest-absorb" && ! outhas -q '^bus-nonce: '
  expect "P850: omitted changed_files and mergeable=null stay exempt when /files holds only the modified table" $?
  # --nonce re-record is left alone even on an exempt PR
  N_abs=$(ABS_PR="$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot fix/other o/r main o/r open true 1)" \
          ABS_FILES="$abs_one" abs_run cmsg_A_mint | sed -n 's/^bus-nonce: //p')
  out=$(ABS_PR="$(abs_pr "$h1" 331381602 'hpo-author[bot]' Bot handoff/selftest-absorb o/r main o/r open true 1)" \
        ABS_FILES="$abs_one" abs_run cmsg_A_re --nonce "$N_abs" 2>&1); rc=$?
  [ $rc = 0 ] && outhas -qx "bus-nonce: $N_abs"
  expect "P850: --nonce re-record is left alone on an exempt PR" $?
  # P102: a second watcher over the same state directory refuses, naming the holder; a dead
  # holder's lock is taken over; the lock is gone once a watcher exits.
  sleep 30 & wl=$!; mkdir -p "$W/state/watch.lock"; echo "$wl" > "$W/state/watch.lock/pid"
  out=$(run watch --once 2>&1); rc=$?
  [ $rc != 0 ] && outhas -q "another watcher (pid $wl) holds"
  expect "watch --once under a live watcher's lock refuses and names its pid (P102)" $?
  kill "$wl"; wait "$wl" 2>/dev/null
  out=$(run watch --once 2>&1); rc=$?
  [ $rc = 0 ] && [ ! -e "$W/state/watch.lock" ]
  expect "null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock" $?
  # ADOPTION (decision 0017). Its own origin, whose main is a copy of this tree's
  # programs, a fork as a second bare repository, and a `gh` answering from files.
  local A=$W/ad AM AH AC AN ah2 fx
  mkdir -p "$A/bin" "$A/api" "$A/gh/bankaifan" "$A/ev/ev"
  throwaway_git_init "$A/origin.git" -q --bare; throwaway_git_init "$A/gh/bankaifan/hpo.git" -q --bare
  git -C "$A/gh/bankaifan/hpo.git" config uploadpack.allowAnySHA1InWant true
  throwaway_git_init "$A/src" -q -b main; ag() { git -C "$A/src" -c user.name=t -c user.email=t@t "$@"; }
  ag remote add origin "$A/origin.git"; ag remote add fork "$A/gh/bankaifan/hpo.git"
  mkdir -p "$A/src/tests" "$A/src/.github" "$A/src/dev/governance/config" "$A/src/custom_components/x"
  cp -R "$ROOT/tools" "$A/src/tools"; cp "$ROOT/tests/layout.py" "$ROOT/tests/layout.json" "$ROOT/tests/closure.py" "$ROOT/tests/throwaway_git.sh" "$ROOT/tests/mutation_table.py" "$ROOT/tests/closures.json" "$ROOT/tests/comment_ratchet.py" "$A/src/tests/"
  cp "$ROOT/.github/CODEOWNERS" "$A/src/.github/"; echo a > "$A/src/custom_components/x/a.py"; echo r > "$A/src/README.md"
  printf '{"contributors": []}\n' > "$A/src/dev/governance/config/outside_contributors.json"
  ag add -A -f .; ag commit -q -m "main, no contributor yet"; ag push -q origin main
  throwaway_git_init "$A/seat" -q -b main; git -C "$A/seat" remote add origin "$A/origin.git"
  git -C "$A/seat" fetch -q origin main; git -C "$A/seat" checkout -q --detach origin/main   # the seat's origin/main: stale from here on
  printf '{"contributors": [{"login": "bankaifan", "id": 555001, "since": "2026-11-12", "decision": "0017"}]}\n' > "$A/src/dev/governance/config/outside_contributors.json"
  ag commit -qam "the owner adds the contributor"; AM=$(ag rev-parse HEAD); ag push -q origin main
  fx() { # name path... -> commits and prints a fork head off AM (aset pushes the pull ref)
    local n=$1 f; shift; ag checkout -q -B "f-$n" "$AM"
    for f in "$@"; do mkdir -p "$A/src/$(dirname "$f")"; echo "$n" >> "$A/src/$f"; ag add -f "$f"; done
    ag commit -q -m "fork: $n"; ag rev-parse HEAD
  }
  AH=$(fx good custom_components/x/a.py)
  # main moves on after the fork point, in a class-R path: a two-dot range would charge it to the fork.
  ag checkout -q main; echo later >> "$A/src/tools/pr/README.md"; ag commit -qam "main moves on in tools/"; AM=$(ag rev-parse HEAD); ag push -q origin main
  aset() { # head verdict-first-line [comment-first-line] [extra file in the review commit]: the pull ref, the fork's review commit, the API's answers
    local h=$1 vf=$2 cf=${3:-$2} extra=${4:-}
    git -C "$A/src" push -q -f origin "$h:refs/pull/7/head"
    rm -rf "$A/rc"; mkdir -p "$A/rc/ev"; printf '%s\n\nRESULT measured\n%s\n' "$vf" "${ADOPT_DOCS-Docs: none: a fixture | none | none}" > "$A/rc/VERDICT.md"; printf 'measured at %s\n' "$h" > "$A/rc/ev/run.log"
    [ -z "$extra" ] || { mkdir -p "$A/rc/$(dirname "$extra")"; echo x > "$A/rc/$extra"; }
    AC=$(cd "$A/rc" && export GIT_DIR="$A/src/.git" GIT_INDEX_FILE="$A/rc.index" GIT_WORK_TREE="$A/rc" && rm -f "$A/rc.index" \
         && git add -A -f . && git -c user.name=t -c user.email=t@t commit-tree "$(git write-tree)" -m "verdict 7 $h")
    git -C "$A/src" push -q -f fork "$AC:refs/heads/probe/rev-7"
    printf '{"number": 7, "state": "open", "title": "fix: a", "body": "## Head\\n\\nbody\\n", "user": {"login": "bankaifan", "id": 555001, "type": "User"}, "head": {"sha": "%s", "ref": "fix/a", "repo": {"full_name": "bankaifan/hpo", "owner": {"login": "bankaifan"}}}, "base": {"ref": "main", "repo": {"full_name": "o/r"}}}\n' "$h" > "$A/api/pull.json"
    python3 -I -c 'import json, sys; json.dump({"id": 31, "user": {"login": "bankaifan", "id": 555001, "type": "User"}, "issue_url": "https://api.github.com/repos/o/r/issues/7", "body": sys.argv[1] + "\nreview-commit: " + sys.argv[2] + "\n"}, open(sys.argv[3], "w"))' "$cf" "$AC" "$A/api/comment.json"
  }
  cat > "$A/bin/gh" <<'G'
#!/bin/bash
echo "$*" >> "$AD/gh.log"
case "$*" in
  *"repos/o/r/pulls/7/reviews"*|*"/commits/"*"/pulls"*|*"repos/o/r/pulls?"*) echo '[[]]' ;;
  *"repos/o/r/pulls/7") cat "$AD/api/pull.json" ;;
  *"repos/o/r/issues/comments/31") cat "$AD/api/comment.json" ;;
  *) echo "gh: Not Found (HTTP 404)" >&2; exit 1 ;;
esac
G
  printf '#!/bin/bash\necho "$*" >> "$AD/lint.log"\n[ ! -f "$AD/lint-refuses" ] || { echo "pr-body: planted refusal"; exit 1; }\n' > "$A/bin/lint"
  printf '#!/bin/bash\necho "$*" >> "$AD/carry.log"\n[ ! -f "$AD/carry-refuses" ] || { echo "UNROUTED planted"; exit 1; }\n' > "$A/bin/carryaudit"
  chmod +x "$A/bin/gh" "$A/bin/lint" "$A/bin/carryaudit"
  adopt_run() { (cd "$A/seat" && AD=$A PATH="$A/bin:$PATH" HPO_BUS_GH="$A/bin/gh" HPO_BUS_GITHUB="$A/gh" HPO_BUS_STATE=$A/state \
                 HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r HPO_BUS_BODYLINT="$A/bin/lint" HPO_BUS_CARRYAUDIT="$A/bin/carryaudit" \
                 HPO_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HOME=$W HPO_IDENTITY_DIR=${BUS_ID:-$W/noid} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }
  atip() { git -C "$A/origin.git" rev-parse -q --verify refs/heads/review/7 2>/dev/null || echo none; }
  ADOPT_DOCS= aset "$AH" "Fix review: merge $AH"
  out=$(adopt_run adopt 7 31); rc=$?
  [ $rc != 0 ] && outhas -q "no .Docs:. line, and the change alters the meaning of custom_components/x/a.py" && [ "$(atip)" = none ]
  expect "adopt: a contributor's verdict without the docs line its change owes is refused, and proposes nothing" $?
  aset "$AH" "Fix review: merge $AH"
  out=$(adopt_run adopt 7 31); rc=$?
  [ $rc = 0 ] || printf '%s\n' "$out" | tail -n 5
  [ $rc = 0 ] && [ "$(atip)" != none ]; expect "adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7" $?
  [ "$(git -C "$A/origin.git" show "$(atip):VERDICT.md" | head -n 1)" = "Fix review: merge $AH" ] \
    && git -C "$A/origin.git" show "$(atip):VERDICT.md" | grep -q "^bus-adopted: #7 comment 31 by bankaifan (id 555001), review-commit $AC, main $AM (decision 0017)\$" \
    && git -C "$A/origin.git" show "$(atip):evidence/run.log" | grep -q "$AH"
  expect "... its first line the contributor's, with the provenance line and the fork's evidence" $?
  AN=$(git -C "$A/origin.git" show "$(atip):VERDICT.md" | sed -n 's/^bus-nonce: //p')
  grep -q "^7 $AH outside:bankaifan $AN " "$A/state/dispatched"; expect "... under a dispatch record whose reviewer is outside:<login>" $?
  # (the seat's checkout predates the allowlist entry and the provenance names the new main: adopt fetched it)
  grep -q -- "--outside-author bankaifan" "$A/lint.log" && grep -q "check --body" "$A/carry.log"
  expect "... after main's policy_lint --pr-body and carry_audit.py ran over the live body" $?
  [ -z "$(git -C "$A/seat" worktree list --porcelain | grep -c '^worktree ' | grep -vx 1)" ]; expect "... and the throwaway worktree of main is gone" $?
  out=$(BUS_ID=$W/ap adopt_run confirm 7 "$(atip)"); rc=$?
  [ $rc = 0 ] && outhas -q "^BUS posted 7 .* Fix review: merge $AH"; expect "... and bus.sh confirm signs and posts it as any reviewer's proposal" $?
  # Each refusal: review/7 does not move.
  arefuse() { # name pattern
    local before; before=$(atip); out=$(adopt_run adopt 7 31); rc=$?
    [ $rc != 0 ] && outhas -q -- "$2" && [ "$(atip)" = "$before" ]; expect "adopt refuses $1, moving nothing" $?
  }
  for f in tools/pr/x.py .github/workflows/x.yml tests/closures.json tests/golden/x.json tests/structure_budgets.json dev/governance/config/outside_contributors.json newroot.txt scripts/x.sh; do
    ah2=$(fx "r" "$f"); aset "$ah2" "Fix review: merge $ah2"; arefuse "a head touching the class-R path $f" "class R: $f"
  done
  ah2=$(fx "o" tests/entities.py); aset "$ah2" "Fix review: merge $ah2"; arefuse "a head touching a class-O path with no owner read" "class O: tests/entities.py"
  aset "$AH" "Fix review: merge $norow" ; arefuse "a verdict naming a commit that is not the live head" "live head is $AH"
  aset "$AH" "Fix review: blocked $AH claims: moved"; arefuse "a blocked verdict" "only a merge verdict is adopted"
  aset "$AH" "Fix review: merge $AH" "Fix review:  merge $AH"; arefuse "a comment whose first line is outside the grammar" "outside fix-review.md's grammar"
  aset "$AH" "Fix review: merge $norow" "Fix review: merge $AH"; arefuse "a VERDICT.md whose first line is not the comment's" "byte for byte"
  aset "$AH" "Fix review: merge $AH" "" "run.sh"; arefuse "a review commit holding a file beside VERDICT.md and ev/" "VERDICT.md and ev/ and nothing else"
  aset "$AH" "Fix review: merge $AH" "" 'ev/a b.log'; arefuse "an evidence path with a space" "evidence path"
  aset "$AH" "Fix review: merge $AH"; : > "$A/lint-refuses"; arefuse "a body main's policy_lint refuses" "fails main's policy_lint"; rm "$A/lint-refuses"
  : > "$A/carry-refuses"; arefuse "a body main's carry_audit refuses" "fails main's carry_audit"; rm "$A/carry-refuses"
  sed -i.bak 's/"id": 555001, "type": "User"}, "issue_url"/"id": 4, "type": "User"}, "issue_url"/' "$A/api/comment.json"
  arefuse "a comment by an account that is not the allowlist entry" "is not the pull request author's allowlist entry"
  aset "$AH" "Fix review: merge $AH"; sed -i.bak 's/"ref": "fix\/a"/"ref": "a$(id)"/' "$A/api/pull.json"; arefuse "a head branch name a shell would expand" "head branch name"
  # main's copy decides: a main whose outside.py refuses everything refuses this adoptable head.
  aset "$AH" "Fix review: merge $AH"
  ag checkout -q main; printf 'print("REFUSE: MAIN-COPY-RAN")\nraise SystemExit(1)\n' > "$A/src/tools/pr/outside.py"; ag commit -qam "main's outside.py refuses"; ag push -q origin main
  arefuse "by MAIN's copy of outside.py, not this checkout's (which admits)" "MAIN-COPY-RAN"
  out=$(adopt_run adopt-from-main 7 31 "$AM"); rc=$?
  [ $rc != 0 ] && outhas -q "is not main's copy"; expect "adopt-from-main refuses to run from a tree that is not the main it was handed" $?
  ag rm -q tools/pr/outside.py; ag commit -qm "main without the contract"; ag push -q origin main
  arefuse "when main holds no outside contract" "holds no outside contract"
  # No probe in this file pipes a captured output into grep -q (outhas's comment): the matched
  # probe's echo dies on the closed pipe and pipefail fails it.
  ! grep -nE '^[^#]*(echo|printf)[^|#]*"\$[A-Za-z_0-9]+" *\| *grep +(-[A-Za-z]*q|"\$@")' "$ROOT/tools/audit/seat/bus.sh"
  expect "no probe pipes a captured output into grep -q under pipefail (job 132617815989)" $?
  # THE DOCS LINE (fix-review.md step 19), in a repository of its own: main holds the code each head changes.
  local DW=$W/docs dn dh dm drh dd
  throwaway_git_init "$DW/origin.git" -q --bare; throwaway_git_init "$DW/seat" -q
  dg() { git -C "$DW/seat" -c user.name=t -c user.email=t@t "$@"; }
  drun() { (cd "$DW/seat" && HPO_BUS_STATE=$DW/state HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r HPO_BUS_LEDGER=$DW/ledger/cloud-relay.log \
            HPO_BUS_GH="bash $W/ghstub" HPO_BUS_PACKER="bash ${DPACK:-$W/packer}" HPO_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" \
            HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} HOME=$W HPO_IDENTITY_DIR=$W/noid bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }  # home-ok: as run above
  dhead() { # <base> <shell edit> -> a commit on <base> holding the edit, on the remote
    dg checkout -q --detach "$1" && (cd "$DW/seat" && eval "$2") && dg add -A && dg commit -q -m edit && dg push -q origin "HEAD:refs/heads/h-$(dg rev-parse --short HEAD)" && dg rev-parse HEAD; }
  dpost() { # <head> <nonce> <word> <Docs line(s), or nothing> -> push-verdict's output and rc
    mkdir -p "$DW/ev"; printf 'measured at %s\n' "$1" > "$DW/ev/run.log"
    { if [ "$3" = merge ]; then printf 'Fix review: merge %s\n' "$1"; else printf 'Fix review: blocked %s harness: planted\n' "$1"; fi
      printf '\nbus-nonce: %s\n' "$2"; [ -z "$4" ] || printf '%s\n' "$4"; } > "$DW/v.md"
    drun push-verdict 7 "$DW/v.md" "$DW/ev"; }
  dnonce() { drun dispatch 7 "$@" | sed -n 's/^bus-nonce: //p'; }
  drefused() { [ "$rc" != 0 ] && outhas -q "$1" && outhas -qF 'Docs: <facts> | <words searched> | <sentences, or none>' && ! dg ls-remote --exit-code origin refs/heads/review/7 >/dev/null; }
  dtook() { [ "$rc" = 0 ] && dg push -q origin :refs/heads/review/7; }
  dg remote add origin "$DW/origin.git"; mkdir -p "$DW/seat/tools" "$DW/seat/tests" "$DW/seat/custom_components/p"
  printf 'from os import sep\n\nLIMIT = 3\n\n\ndef f():\n    """Say it."""\n    return [LIMIT, sep]\n\n\ndef g(a, b):\n    return a + b\n' > "$DW/seat/tools/x.py"
  printf 'from os import sep\n\nOTHER = sep\n' > "$DW/seat/tools/y.py"; printf 'LIMIT = 1\n' > "$DW/seat/tests/t.py"
  printf '#!/bin/bash\n# say it\necho one\n' > "$DW/seat/tools/z.sh"; printf '{"title": "See https://a.example/x"}\n' > "$DW/seat/custom_components/p/strings.json"
  dg add -A; dg commit -q -m base; dg push -q origin HEAD:refs/heads/main; dg fetch -q origin main; dm=$(dg rev-parse HEAD)
  dh=$(dhead "$dm" 'sed -i.b "s/LIMIT = 3/LIMIT = 4/" tools/x.py; rm tools/x.py.b'); dn=$(dnonce "$dh" cmsg_D)
  out=$(dpost "$dh" "$dn" merge ""); rc=$?
  drefused "tools/x.py"; expect "docs line: a merge verdict on a changed default without the line is refused, naming the file and the shape, and review/7 does not move" $?
  out=$(dpost "$dh" "$dn" blocked ""); rc=$?
  drefused "no .Docs:. line"; expect "docs line: a blocked verdict without it is refused too" $?
  out=$(HPO_VERDICT_RELAYED=1 dpost "$dh" "$dn" merge ""); rc=$?
  drefused "no .Docs:. line"; expect "docs line: a relayed verdict owes it too" $?
  while IFS= read -r dd; do
    out=$(dpost "$dh" "$dn" merge "$dd"); rc=$?
    drefused "malformed"; expect "docs line: refused as malformed: '$dd'" $?
  done <<'D'
Docs: default of LIMIT 3 to 4
Docs: default of LIMIT 3 to 4 | LIMIT
Docs: default of LIMIT 3 to 4 | | none
Docs: default of LIMIT 3 to 4 | none | none
Docs: default of LIMIT 3 to 4 | LIMIT |
Docs: | LIMIT | none
Docs: none | none | none
Docs: none: | none | none
Docs: none: none | none | none
Docs: none: None. | none | none
Docs: none: --- | none | none
Docs: none: <why> | none | none
Docs: <facts> | <words searched> | <sentences, or none>
D
  out=$(dpost "$dh" "$dn" merge "$(printf 'Docs: a default | LIMIT | none\nDocs: another | LIMIT | none')"); rc=$?
  drefused "malformed"; expect "docs line: two of them are refused" $?
  out=$(dpost "$dh" "$dn" merge 'Docs: default of LIMIT 3 to 4 | LIMIT, limit, three | README.md "| limit | 3 |"'); rc=$?
  dtook; expect "docs line null control: a whole line posts, a quoted table row in its last field included" $?
  out=$(dpost "$dh" "$dn" blocked 'Docs: none: LIMIT is read by no screen | none | none'); rc=$?
  dtook; expect "docs line null control: no noticeable fact, with its reason, posts" $?
  while IFS= read -r dd; do
    out=$(dpost "$dh" "$dn" merge "$dd"); rc=$?
    dtook; expect "docs line null control: a reason with a word in it posts: '$dd'" $?
  done <<'D'
Docs: none: `LIMIT` is read by no screen | none | none
Docs: none: "x" is internal | none | none
Docs: none: (internal) | none | none
Docs: None: internal | none | none
D
  # In flight: the record of a nonce minted before the rule has no docs-nonces line.
  printf '7 %s cmsg_old %s 2026-12-31T00:00:00Z -\n' "$dh" "$N0" >> "$DW/state/dispatched"
  out=$(dpost "$dh" "$N0" merge ""); rc=$?
  dtook; expect "docs line: a verdict whose nonce was minted before the rule still posts without it" $?
  while IFS='~' read -r dd want tt; do
    dh=$(dhead "$dm" "$tt"); dn=$(dnonce "$dh" cmsg_D); out=$(dpost "$dh" "$dn" merge ""); rc=$?
    if [ "$want" = free ]; then dtook; expect "docs line null control: $dd owes none" $?; else drefused "$want"; expect "docs line: $dd owes it" $?; fi
  done <<'D'
a change of comments and docstrings~free~printf '# a note\nfrom os import sep\n\nLIMIT = 3  # three\n\n\ndef f():\n    """Say more."""\n    return [LIMIT, sep]\n\n\ndef g(a, b):\n    return a + b\n' > tools/x.py; printf '#!/bin/bash\n# say more\necho one\n' > tools/z.sh
a change of layout~free~printf 'from os import sep\nLIMIT = 3\ndef f():\n    """Say it."""\n    return [\n        LIMIT,\n        sep]\ndef g(a,\n      b):\n    return (a + b)\n' > tools/x.py
a change of tests only~free~echo 'LIMIT = 2' > tests/t.py
a pure move of a function to another file~free~printf 'from os import sep\nfrom tools.y import g\n\nLIMIT = 3\n\n\ndef f():\n    """Say it."""\n    return [LIMIT, sep]\n' > tools/x.py; printf 'from os import sep\n\nOTHER = sep\n\n\ndef g(a, b):\n    return a + b\n' > tools/y.py
a file renamed whole~tools/w.sh~git mv tools/z.sh tools/w.sh
a generated closure table~free~mkdir -p tools/ci; echo '{}' > tools/ci/selftest_closures.json
a tool's own page~free~echo text > tools/x.md
a move that also changes the function~tools/x.py~printf 'from os import sep\nfrom tools.y import g\n\nLIMIT = 3\n\n\ndef f():\n    """Say it."""\n    return [LIMIT, sep]\n' > tools/x.py; printf 'from os import sep\n\nOTHER = sep\n\n\ndef g(a, b):\n    return a - b\n' > tools/y.py
an import pointed at another module~tools/x.py~sed -i.b 's/from os import sep/from ntpath import sep/' tools/x.py; rm tools/x.py.b
top-level statements put in another order~tools/y.py~printf 'OTHER = sep\n\nfrom os import sep\nOTHER = 1\n' > tools/y.py
a link in a string table, which no code reader compares~strings.json~sed -i.b 's,a.example/x,a.example/y,' custom_components/p/strings.json; rm custom_components/p/strings.json.b
Python that does not parse~tools/x.py~echo 'def (' > tools/x.py
a shell tool's printed word~tools/z.sh~printf '#!/bin/bash\n# say it\necho two\n' > tools/z.sh
a new tool~tools/n.py~echo 'print(1)' > tools/n.py
D
  # A delta review answers for its delta: the earlier head's own change was answered for in its own review.
  drh=$(dhead "$dm" 'echo "print(2)" > tools/n.py'); dh=$(dhead "$drh" 'echo "print(2)  # two" > tools/n.py'); dn=$(dnonce "$dh" cmsg_D --reviewed-head "$drh")
  out=$(dpost "$dh" "$dn" merge ""); rc=$?
  dtook; expect "docs line null control: a delta review whose delta is a comment owes none" $?
  # The packet's scope decides: one that reads the whole change answers for the whole change.
  printf '%s\n' 'while [ $# -gt 0 ]; do case $1 in --head) h=$2; shift 2 ;; --out) o=$2; shift 2 ;; *) shift ;; esac; done' \
    'mkdir -p "$(dirname "$o")" && printf "# Review packet\nhead: %s\n## Review scope: full (planted)\n" "$h" > "$o"' > "$DW/fullpacker"
  dh=$(dhead "$drh" 'echo "print(2)  # whole" > tools/n.py'); dn=$(DPACK=$DW/fullpacker dnonce "$dh" cmsg_D --reviewed-head "$drh"); out=$(dpost "$dh" "$dn" merge ""); rc=$?
  drefused "tools/n.py"; expect "docs line: a later round whose packet scope is the whole change owes what the whole change owes" $?
  dh=$(dhead "$drh" 'echo "print(3)" > tools/n.py'); dn=$(dnonce "$dh" cmsg_D --reviewed-head "$drh"); out=$(dpost "$dh" "$dn" merge ""); rc=$?
  drefused "tools/n.py"; expect "docs line: a delta review whose delta changes the code owes it" $?
  dh=$(dhead "$drh" 'rm tools/n.py'); dn=$(dnonce "$dh" cmsg_D --reviewed-head "$drh"); out=$(dpost "$dh" "$dn" merge ""); rc=$?
  drefused "tools/n.py"; expect "docs line: a delta that takes the reviewed change back owes it, though the pull request no longer holds the file" $?
  [ -n "${BUS_KEEP:-}" ] && echo "kept $W" || rm -rf "$W"
  printf 'bus self-test: %s checks, %s failed\n' "$((pass + fail))" "$fail"
  [ "$fail" = 0 ]
}

topic_ok() { [[ ${1:-} =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; }
design_tip() { # topic -> the 40-hex tip of design/<topic> on the remote, or nothing
  git ls-remote "$REMOTE" "refs/heads/design/$1" 2>/dev/null | awk 'NF { print $1; exit }'
}
one_file_tree() { # file name -> the tree of a commit holding the file as <name>, printed
  local t gd tree
  t=$(mktemp -d) || return 1
  mkdir -p "$t/w" && cp "$1" "$t/w/$2" || { rm -rf "$t"; return 1; }
  gd=$(git rev-parse --absolute-git-dir) || { rm -rf "$t"; return 1; }
  tree=$(cd "$t/w" && export GIT_DIR="$gd" GIT_INDEX_FILE="$t/index" GIT_WORK_TREE="$t/w" \
         && git add -A -f . && git write-tree) || { rm -rf "$t"; return 1; }
  rm -rf "$t"; printf '%s\n' "$tree"
}
push_design() { # topic design.md -> the designer's note on design/<topic>
  local topic=${1:-} f=${2:-} tree
  topic_ok "$topic" || die "push-design: the topic '$topic' is not letters, digits, . _ -"
  [ -s "$f" ] || die "push-design: no design note at '$f'"
  tree=$(one_file_tree "$f" design.md) || die "push-design: could not build the note's tree"
  append_commit design "$topic" "$tree" "design: $topic" || exit 1
}
push_design_verdict() { # topic verdict.md -> the reviewer's verdict on design-verdict/<topic>
  local topic=${1:-} v=${2:-} first sha tip tree
  topic_ok "$topic" || die "push-design-verdict: the topic '$topic' is not letters, digits, . _ -"
  [ -f "$v" ] || die "push-design-verdict: no verdict file at '$v'"
  first=$(head -n 1 "$v")
  if [[ $first =~ ^Design\ review:\ approve\ ([0-9a-f]{40})$ ]] \
     || [[ $first =~ ^Design\ review:\ revise\ ([0-9a-f]{40})\ [a-z-]+$ ]]; then sha=${BASH_REMATCH[1]}
  else die "push-design-verdict: the first line is outside design-review.md's grammar: '$first'"; fi
  tip=$(design_tip "$topic")
  [ -n "$tip" ] || die "push-design-verdict: no design/$topic on $REMOTE to judge"
  [ "$tip" = "$sha" ] || die "push-design-verdict: the verdict names $sha but design/$topic is at $tip; a design that moved under the review is a blocked verdict"
  tree=$(one_file_tree "$v" verdict.md) || die "push-design-verdict: could not build the verdict's tree"
  append_commit design-verdict "$topic" "$tree" "design verdict: $topic $first" || exit 1
}

case ${1:-} in
  push-verdict) shift; push_verdict "$@" ;;
  push-design) shift; push_design "$@" ;;
  push-design-verdict) shift; push_design_verdict "$@" ;;
  watch) shift; watch "$@" ;;
  dispatch) shift; dispatch "$@" ;;
  dispatch-handoff) shift; dispatch_handoff "$@" ;;
  rekey) shift; rekey "$@" ;;
  confirm) shift; confirm "$@" ;;
  adopt) shift; adopt "$@" ;;
  adopt-from-main) shift; adopt_from_main "$@" ;;
  post) shift; numeric "${1:-}" || die "post: give a pull-request number"; mkdir -p "$S"; post_verdict "$1" ;;
  mint-check) shift; python3 -I -c 'import datetime,sys; sys.path.insert(0,sys.argv[1]); import orchestrator_tick as ot; als=ot.mint_unfired_alerts(sys.argv[2], datetime.datetime.now(datetime.timezone.utc)); print("\n".join(als)) if als else None; sys.exit(1 if als else 0)' "$ROOT/tools/audit/seat" "$S" ;;
  orphans) shift; orphans "$@" ;;
  --self-test) [ -n "${PR_BOUND:-}" ] || { . "$(dirname -- "$0")/pr_args.sh"; pr_bounded bus bash "$0" --self-test; }; self_test ;;
  *) sed -n '2,8p' "$0" >&2; exit 2 ;;
esac
