#!/bin/bash
# SessionStart. Prints the facts about THIS clone that a seat otherwise assumes,
# and installs the per-clone hooks/drivers a clone lacks by default (claim driver, ledger driver, pre-push guard).
#
# WHY THESE. Each is a trap the handover records paying for:
#
#   is-shallow-repository   A shallow clone answers "no common ancestor" to
#                           `git merge-base origin/main HEAD`, and every scoped
#                           command then measures against nothing. The fiction
#                           is SILENT (HANDOVER.md: "A shallow clone turns
#                           'commits ahead' into fiction"), which is what makes it
#                           worth a line at session start rather than a rule.
#   merge.claimnotes.driver .gitattributes routes the two claim files to
#                           env_drift.merge_claim_file. The routing is tracked;
#                           the DRIVER is per-clone config that no clone has
#                           until someone runs the installer, and a missing
#                           driver silently degrades to the default merge that
#                           claim-files.md exists to prevent.
#   the branch              Not the directory. A checkout sitting on a stale
#                           branch reported current files as missing and cost a
#                           session a filed defect (HANDOVER, corrections).
#   the toolchain           A cloud seat's Bash call inherits the agent's
#                           environment, which no profile or BASH_ENV reaches;
#                           without the environment's variables `python3` is
#                           the system 3.11, which cannot parse the suite.
#                           Five merged bodies paid for it in one window
#                           (dev/audit/rca/R10-RCA-FIXER-MD-KEY.md). Where
#                           cloud-setup.sh --check refuses, the hook appends
#                           its own --env-lines (cloud-setup.sh --variables,
#                           each exported and quoted) to CLAUDE_ENV_FILE,
#                           which the harness sources before each Bash call,
#                           and the line says which of the two it read. The
#                           lines are built here, not by a new cloud-setup.sh
#                           flag: CI restores tools/audit/*.sh from main
#                           before it runs this hook's self-test, so a hook
#                           calling a flag its own PR adds there fails CI.
#   being BEHIND main       The fourth and fifth lines, and the trap the other
#                           three could not see (#1148). They were all present
#                           and all green while an orchestrator checkout sat
#                           **409 commits behind origin/main for 51 hours**
#                           (reflog: cb30d98, 2026-09-16 14:06 -> 2026-09-18
#                           17:08): `git merge-base origin/main HEAD` returns an
#                           ANCESTOR checkout's OWN SHA, which reads as healthy,
#                           so the line built for exactly this trap was blind to
#                           it by construction. Distance is the trap, so
#                           distance is what is now printed.
#
# THE DISTANCE LINES CARRY NO THRESHOLD, deliberately. This hook never blocks,
# so there is nothing to refuse and no number to derive -- a threshold nobody
# derived is the same defect in a new place. `behind main: 409 commits (65
# merges)` beside `shallow clone: false` is read the way `shallow clone: true`
# is: as a measured fact about the checkout a seat is in, before its first turn.
# `origin/main at:` is not decoration and closes the obvious hole: the count is
# measured against the LOCAL remote-tracking ref, which in a checkout nobody has
# fetched in days is itself stale, so `0 commits` against a two-day-old ref is
# still an alarm. origin/main takes a median 38 first-parent commits a day, so a
# tip dated yesterday is that alarm. NO `git fetch` HERE on purpose: 489 ms of
# network in a hook whose contract is that it never blocks.
#
# It never blocks. SessionStart output is context, and a session that cannot
# start is worse than one that starts uninformed.
#
#   .claude/hooks/session-start.sh --self-test
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0

env_lines() { # cloud-setup.sh --variables as lines a shell sources
  local line
  bash tools/audit/seat/cloud-setup.sh --variables | while IFS= read -r line; do
    printf 'export %s=%q\n' "${line%%=*}" "${line#*=}"
  done
}

seat_name_lines() { # the git name with this session's hash, over whatever name is set: tools/ci/seats.py says what it is for
  # Nothing in a clone that is no seat's: no cloud seat's prefix, and git not configured with the seats' address.
  local mail=70032254+tvofi@users.noreply.github.com base who
  [ -d "${HPO_PREFIX:-/opt/hpo}/venv-ci" ] || [ "$(git config user.email)" = "$mail" ] || return 0
  base=${GIT_AUTHOR_NAME:-$(git config user.name)}; base=${base%% *}
  case $base in tvofi|hpo-fixer) ;; *) base=hpo-fixer ;; esac  # a runner's default name is no seat's
  . tools/audit/seat/seat_name.sh && seat_name "$base" || return 0; who=$SEAT_WHO  # never long: the plain base after a few seconds
  printf 'export GIT_AUTHOR_NAME=%q GIT_COMMITTER_NAME=%q GIT_AUTHOR_EMAIL=%q GIT_COMMITTER_EMAIL=%q\n' "$who" "$who" "$mail" "$mail"
}

toolchain() { # the `toolchain:` line; a cloud seat is one with $HPO_PREFIX/venv-ci
  local prefix=${HPO_PREFIX:-/opt/hpo} setup=tools/audit/seat/cloud-setup.sh
  if [ ! -d "$prefix/venv-ci" ] || [ ! -f "$setup" ]; then
    echo "n/a -- no $prefix/venv-ci, not a cloud seat"; return
  fi
  if bash "$setup" --check >/dev/null 2>&1; then
    echo "OK -- the environment's variables put venv-ci's python3 first"; return
  fi
  if [ -n "${CLAUDE_ENV_FILE:-}" ] && env_lines >> "$CLAUDE_ENV_FILE" 2>/dev/null \
    && bash -c '. "$1" && bash "$2" --check' _ "$CLAUDE_ENV_FILE" "$setup" >/dev/null 2>&1 </dev/null; then
    echo "EXPORTED -- the environment's variables are unset; the hook's --env-lines appended to CLAUDE_ENV_FILE, under which --check reads OK"
    return
  fi
  echo "REFUSE -- the environment's variables are unset and no CLAUDE_ENV_FILE took them; start each Bash call with: eval \"\$(bash .claude/hooks/session-start.sh --env-lines)\""
}

push_guard() { # installs git's pre-push hook; a line only when it could not, as when the clone has a hook of its own
  local why
  [ -z "${HPO_SELFTEST_NO_GUARD:-}" ] && [ -f tools/audit/seat/content_guard.py ] || return 0
  why=$(python3 -I tools/audit/seat/content_guard.py --install 2>&1 >/dev/null </dev/null) \
    || printf 'push guard:     NOT INSTALLED -- %s; a push from this clone is not read\n' "$(printf '%s' "$why" | tail -1)"
}

report() {
  local shallow driver branch base behind merges tip
  shallow=$(git rev-parse --is-shallow-repository 2>/dev/null || echo unknown)
  branch=$(git branch --show-current 2>/dev/null); branch=${branch:-DETACHED}
  driver=$(git config --get merge.claimnotes.driver 2>/dev/null)
  if [ -z "$driver" ]; then
    python3 tests/env_drift.py --install-merge-driver >/dev/null 2>&1
    driver=$(git config --get merge.claimnotes.driver 2>/dev/null)
    [ -n "$driver" ] && driver="$driver (installed just now)"
  fi
  # The ledger driver is the same per-clone config, for the measured
  # ledgers and claims files (tools/merge/ledger_merge.py). Installed silently: its
  # absence only restores the plain text merge.
  if [ -z "$(git config --get merge.ledgermerge.driver 2>/dev/null)" ]; then
    python3 tools/merge/ledger_merge.py --install >/dev/null 2>&1
  fi
  # The pre-push hook: a push typed by hand, in a cloud seat or here, is read before it leaves
  # (tools/audit/seat/content_guard.py). Per-clone like the drivers, so no clone has it until this runs.
  # push_guard says so when the clone keeps a hook of its own.
  base=$(git merge-base origin/main HEAD 2>/dev/null)
  behind=$(git rev-list --count HEAD..origin/main 2>/dev/null)
  merges=$(git rev-list --count --first-parent HEAD..origin/main 2>/dev/null)
  tip=$(git log -1 --format=%cr origin/main 2>/dev/null)

  printf 'shallow clone:  %s%s\n' "$shallow" \
    "$([ "$shallow" = true ] && printf '  <- every scoped command measures against nothing; git fetch --unshallow origin')"
  printf 'branch:         %s\n' "$branch"
  printf 'merge-base:     %s\n' "${base:-NONE -- git merge-base origin/main HEAD does not resolve}"
  if [ -n "$behind" ]; then
    printf 'behind main:    %s commits (%s merges)\n' "$behind" "${merges:-unknown}"
  else
    printf 'behind main:    UNKNOWN -- git rev-list --count HEAD..origin/main did not resolve; git fetch origin main\n'
  fi
  printf 'origin/main at: %s\n' \
    "${tip:-UNKNOWN -- origin/main does not resolve; git fetch origin main}"
  printf 'claim driver:   %s\n' "${driver:-MISSING -- python3 tests/env_drift.py --install-merge-driver}"
  push_guard
  printf 'toolchain:      %s\n' "$(toolchain)"
  # Last, so it stands over the plain name the toolchain's lines set, and on every one of its answers.
  # A name without a hash where one was due is said here, on stdout too: a session does not see a hook's stderr.
  [ -z "${CLAUDE_ENV_FILE:-}" ] || { seat_name_lines 2>&1 >> "$CLAUDE_ENV_FILE"; } | while IFS= read -r l; do printf '%s\n' "$l"; printf '%s\n' "$l" >&2; done
}

role_pack() { # the `role pack:` line, printed only when HPO_SEAT_ROLE is set
  # tools/policy/role_pack.py says why the pack is a file and not this stdout.
  local role=$1 out err
  out=$(git rev-parse --git-path "role-pack-$role.md" 2>/dev/null) || out=
  if [ -z "$out" ]; then
    printf 'role pack:      REFUSE -- no git directory to write it in; read your contract and INSTRUMENTS.md as before\n'; return
  fi
  if err=$(python3 -I tools/policy/role_pack.py render "$role" --out "$out" 2>&1 </dev/null); then
    printf 'role pack:      %s -- %s bytes: your dev/governance/roles/ contract, the rules its reads load and the INSTRUMENTS.md entries it names, verbatim; read it once in place of those files\n' \
      "$out" "$(wc -c < "$out" | tr -d ' ')"
  else
    printf 'role pack:      REFUSE -- %s; read your contract and INSTRUMENTS.md as before\n' "$(printf '%s' "$err" | tail -1)"
  fi
}

if [ "${1:-}" = "--env-lines" ]; then
  env_lines; seat_name_lines; exit 0
fi

if [ "${1:-}" = "--self-test" ]; then
  # The report is a pure read of git state, so what a self-test can assert is
  # that it ASKS -- that every one of the seven lines is present and none is
  # empty. A hook that silently prints six lines instead of seven is the failure
  # mode here: nobody reads a missing line.
  # THE CLOCK IS PINNED. `origin/main at:` is git's relative `%cr`, which moves
  # with the wall clock; the byte comparisons below call the report in
  # sequence, and one that straddles a tick of the clock ("2 minutes ago" to
  # "3 minutes ago") fails two rows at once with no defect in the hook. Main
  # 48af0864a failed that way minutes after its merge (R10-HOTFIX-MAIN-IST-RED).
  # `GIT_TEST_DATE_NOW` is git's own pin, inherited by every `bash "$0"` below.
  # A caller's pin stands, so a test can drive a ticking clock through it.
  : "${GIT_TEST_DATE_NOW:=$(date +%s)}"; export GIT_TEST_DATE_NOW
  # Every report below runs in this clone, whose hooks its linked worktrees share: the guard is installed in a throwaway one only.
  export HPO_SELFTEST_NO_GUARD=1
  unset CLAUDE_ENV_FILE  # the reports below would append to the session's own; an arm that wants one names it
  own=$(git rev-parse --git-path hooks/pre-push); own_was=$(cksum "$own" 2>/dev/null)
  out=$(report)
  pass=0; fail=0
  st() { if printf '%s' "$out" | grep -E "$1" >/dev/null; then pass=$((pass+1)); printf '  ok   %s\n' "$2"
         else fail=$((fail+1)); printf '  FAIL %s\n' "$2"; fi; }
  st '^shallow clone:  (true|false|unknown)$|^shallow clone:  true  <-' "the shallow state is printed and is one of the three answers"
  st '^branch:         .+$'                                            "the branch is printed"
  st '^merge-base:     .+$'                                            "the merge base is printed, or says it does not resolve"
  st '^behind main:    [0-9]+ commits \(([0-9]+|unknown) merges\)$|^behind main:    UNKNOWN --' "the distance from origin/main is printed as a count, or says it does not resolve"
  st '^origin/main at: .+$'                                            "origin/main's committer date is printed, or says it does not resolve"
  st '^claim driver:   .+$'                                            "the claim driver is printed, or says how to install it"
  st '^toolchain:      (OK|EXPORTED|REFUSE|n/a) -- '                     "the toolchain state is printed and is one of the four answers"
  # AND EACH ANSWER IS THE ONE ITS ENVIRONMENT EARNS, driven on a stub prefix:
  # a hook that printed OK by construction is the defect this line exists for.
  T=$(mktemp -d)
  mkdir -p "$T/hpo/venv-ci/bin" "$T/hpo/venv-ha/bin" "$T/sys"
  for f in "$T/hpo/venv-ci/bin/python3" "$T/hpo/venv-ha/bin/python" "$T/sys/python3"; do
    printf '#!/bin/sh\n' > "$f"; chmod +x "$f"; done
  hook() { env -i HOME="$T" PATH="$T/sys:/usr/bin:/bin" HPO_PREFIX="$T/hpo" "$@" bash -c "$(declare -f env_lines toolchain); toolchain" </dev/null; }
  ans() { if case $1 in "$2"*) true ;; *) false ;; esac; then pass=$((pass+1)); printf '  ok   %s\n' "$3"
          else fail=$((fail+1)); printf '  FAIL %s (got: %s)\n' "$3" "$1"; fi; }
  ans "$(hook)" "REFUSE -- " "no variables and no CLAUDE_ENV_FILE refuses, naming the per-call remedy"
  : > "$T/env.sh"
  ans "$(hook CLAUDE_ENV_FILE="$T/env.sh")" "EXPORTED -- " "no variables with a CLAUDE_ENV_FILE exports into it"
  ans "$(env -i PATH=/usr/bin:/bin bash -c '. "$1"; command -v python3' _ "$T/env.sh")" "$T/hpo/venv-ci/bin/python3" "a shell sourcing the exported file gets venv-ci's python3"
  : > "$T/sp.sh"; hook PATH="$T/sys:$T/a b:/usr/bin:/bin" CLAUDE_ENV_FILE="$T/sp.sh" >/dev/null
  ans "$(env -i PATH=/usr/bin:/bin bash -c '. "$1"; echo "$PATH"' _ "$T/sp.sh")" "$T/hpo/venv-ci/bin:$T/sys:$T/a b:" "a PATH entry holding a space survives the exported file"
  ans "$(env -i HOME="$T" PATH="$T/sys:/usr/bin:/bin" HPO_PREFIX="$T/hpo" bash -c 'eval "$(bash "$1" --env-lines)"; command -v python3' _ "$0" </dev/null)" "$T/hpo/venv-ci/bin/python3" "the REFUSE line's remedy, eval of this hook's --env-lines, gets venv-ci's python3"
  ans "$(hook PATH="$T/hpo/venv-ci/bin:$T/sys:/usr/bin:/bin" HPO_TYPING_PYTHON="$T/hpo/venv-ha/bin/python" OPENBLAS_CORETYPE=Haswell)" "OK -- " "the variables set read OK"
  ans "$(hook HPO_PREFIX="$T/none")" "n/a -- " "no venv-ci is not a cloud seat"
  rm -rf "$T"
  # THE SEAT'S GIT NAME, in a clone whose seats.py is this tree's: what a shell gets that sources the file the hook
  # wrote, or evaluates --env-lines. The name's line does not hang on the toolchain's answer.
  . tests/throwaway_git.sh; T=$(mktemp -d); throwaway_git_init "$T/c" -q
  mkdir -p "$T/c/tools/ci" "$T/c/tools/audit/seat" "$T/hpo/venv-ci/bin" "$T/hpo/venv-ha/bin"
  cp tools/ci/seats.py tools/ci/ghapi.py "$T/c/tools/ci/"; cp tools/audit/seat/cloud-setup.sh tools/audit/seat/seat_name.sh "$T/c/tools/audit/seat/"
  printf '#!/bin/sh\n' | tee "$T/hpo/venv-ci/bin/python3" > "$T/hpo/venv-ha/bin/python"; chmod +x "$T"/hpo/*/bin/*
  me=$(pwd)/$0; case $0 in /*) me=$0 ;; esac
  mail=70032254+tvofi@users.noreply.github.com; hash=$(python3 -I -c 'import hashlib; print(hashlib.sha256(b"0123").hexdigest()[:12])')
  PY3=$(dirname "$(python3 -I -c 'import sys; print(sys.executable)')")
  name() { # <file|env-lines> [VAR=value]...: the four variables of a shell in that clone after the hook
    local how=$1; shift; : > "$T/env"
    env -i HOME="$T" PATH="$PY3:/usr/bin:/bin" HPO_PREFIX="$T/none" CLAUDE_PROJECT_DIR="$T/c" HPO_SELFTEST_NO_GUARD=1 GIT_CONFIG_NOSYSTEM=1 "$@" \
      bash -c 'if [ "$1" = file ]; then CLAUDE_ENV_FILE=$3 bash "$2" > "$3.out" 2> "$3.err"; . "$3"; else eval "$(bash "$2" --env-lines 2> "$3.err")"; fi
        echo "${GIT_AUTHOR_NAME:-none} <${GIT_AUTHOR_EMAIL:-none}>|${GIT_COMMITTER_NAME:-none} <${GIT_COMMITTER_EMAIL:-none}>"' _ "$how" "$me" "$T/env" </dev/null 2>/dev/null
  }
  is() { ans "$1" "$2 <$mail>|$2 <$mail>" "$3"; }
  id=CLAUDE_CODE_SESSION_ID=cse_0123; cloud=HPO_PREFIX=$T/hpo
  is "$(name file $id "$cloud")" "hpo-fixer $hash" "a cloud seat whose toolchain reads EXPORTED gets its session's hash behind its name"
  is "$(name file $id "$cloud" GIT_AUTHOR_NAME="hpo-fixer 000000000000" GIT_COMMITTER_NAME="hpo-fixer 000000000000")" "hpo-fixer $hash" "an earlier session's hash is replaced"
  is "$(name file $id "$cloud" GIT_AUTHOR_NAME=Claude)" "hpo-fixer $hash" "a runner's default name is no seat's base"
  is "$(name env-lines $id "$cloud" GIT_AUTHOR_NAME="hpo-fixer $hash")" "hpo-fixer $hash" "--env-lines, which a seat evaluates in each call, ends with the hash"
  is "$(name file CLAUDE_CODE_REMOTE_SESSION_ID=cse_0123 CLAUDE_CODE_SESSION_ID=x "$cloud")" "hpo-fixer $hash" "the cloud session's id comes before the process's"
  ans "$(name file $id)" "none <none>|none <none>" "null control: a contributor's clone gets no name"
  git -C "$T/c" config user.email $mail
  for base in tvofi hpo-fixer; do git -C "$T/c" config user.name $base
    is "$(name file $id)" "$base $hash" "a local seat configured as $base, whose toolchain reads n/a, keeps its base"; done
  is "$(name file A=1)" "hpo-fixer" "null control: without a session id the name has no hash"
  ans "$(cat "$T/env.out" "$T/env.err" | grep -c '^seat name:')" 0 "... and nothing is said about it"
  # No hash to give: the plain base, said where the session reads it (stdout) and on stderr, and never a long wait.
  . tools/audit/seat/seat_name.sh
  for how in absent fails slow empty rubbish "no id"; do
    if [ "$how" = "no id" ]; then set -- HPO_SEAT_ID=fixer-1; else set -- $id "HPO_SEATS_PY=$(seat_name_fake "$how" "$T")"; fi
    SECONDS=0; is "$(name file "$cloud" "$@")" "hpo-fixer" "no hash to give ($how): the hook writes the plain base"
    if [ "$SECONDS" -lt 20 ] && [ "$(grep -c '^seat name: .* plain name hpo-fixer' "$T/env.out")" = 1 ] && [ "$(grep -c '^seat name: ' "$T/env.err")" = 1 ]; then
      pass=$((pass+1)); printf '  ok   %s\n' "... and says so once on stdout and once on stderr, in seconds ($how)"
    else fail=$((fail+1)); printf '  FAIL %s\n' "... and says so once on stdout and once on stderr, in seconds ($how, $SECONDS s)"; fi
    is "$(name env-lines "$cloud" "$@")" "hpo-fixer" "... and so does --env-lines ($how)"
    ans "$(grep -c '^seat name: ' "$T/env.err")" 1 "... with its line on stderr ($how)"
  done
  # THE LINE GOES TO THE OPEN STDERR. Its path opened again (tee /dev/stderr) truncates the file behind it,
  # which under a closed stderr was the hook itself.
  said() { env -i HOME="$T" PATH="$PY3:/usr/bin:/bin" CLAUDE_PROJECT_DIR="$T/c" HPO_SELFTEST_NO_GUARD=1 GIT_CONFIG_NOSYSTEM=1 \
    CLAUDE_ENV_FILE="$T/env" "$cloud" "$id" "HPO_SEATS_PY=$(seat_name_fake absent "$T")" bash "$1" >/dev/null </dev/null; }
  echo kept > "$T/log"; said "$me" 2>> "$T/log"
  ans "$(head -1 "$T/log")|$(grep -c '^seat name: ' "$T/log")" "kept|1" "stderr appended to a file keeps the file's line, and gets the name's line"
  cp "$me" "$T/hook.sh"; said "$T/hook.sh" 2>&-
  ans "$(cmp -s "$me" "$T/hook.sh" && echo whole || echo changed)" whole "a closed stderr leaves the hook's own bytes"
  rm -rf "$T"
  # AND THE LINE MUST CARRY THE DISTANCE, not a quantity that reads as healthy.
  # The precise defect #1148 records is that the hook printed `merge-base`, which
  # on an ancestor checkout IS that checkout's own SHA: a substitute -- or a
  # constant, or the merge base under a new label -- is exactly what the presence
  # assertion above cannot see. So the self-test recomputes the count and
  # requires the printed number to equal it. Skipped, not failed, when the ref
  # does not resolve here either: "I could not measure" and "it printed the
  # wrong number" are different answers.
  want=$(git rev-list --count HEAD..origin/main 2>/dev/null)
  if [ -n "$want" ]; then
    st "^behind main:    ${want} commits " "the printed distance is a fresh git rev-list --count HEAD..origin/main"
  fi
  # And the driver is actually installed by the time this returns, which is the
  # half that is an ACTION rather than a report.
  if [ -n "$(git config --get merge.claimnotes.driver 2>/dev/null)" ]; then
    pass=$((pass+1)); printf '  ok   %s\n' "the claimnotes merge driver is configured after a run"
  else
    fail=$((fail+1)); printf '  FAIL %s\n' "the claimnotes merge driver is configured after a run"
  fi
  # A clone whose pre-push hook is somebody else's gets no guard, and is told so.
  . tests/throwaway_git.sh; T=$(mktemp -d); throwaway_git_init "$T" -q; mkdir -p "$T/tools/audit/seat"; cp tools/audit/seat/{content_guard,ref_privacy}.py "$T/tools/audit/seat/"
  (cd "$T" && unset HPO_SELFTEST_NO_GUARD && report >/dev/null 2>&1)
  if grep -q 'content_guard.py --install' "$T/.git/hooks/pre-push" 2>/dev/null; then pass=$((pass+1)); printf '  ok   %s\n' "the pre-push content guard is installed after a run"
  else fail=$((fail+1)); printf '  FAIL %s\n' "the pre-push content guard is installed after a run"; fi
  told() { (cd "$T" && unset HPO_SELFTEST_NO_GUARD && push_guard); }
  if [ -z "$(told)" ] && [ -x "$T/.git/hooks/pre-push" ]; then pass=$((pass+1)); printf '  ok   %s\n' "a guard that installs says nothing (null control)"
  else fail=$((fail+1)); printf '  FAIL %s\n' "a guard that installs says nothing (null control)"; fi
  printf '#!/bin/sh\nexit 0\n' > "$T/.git/hooks/pre-push"
  ans "$(told)" "push guard:     NOT INSTALLED -- content_guard: REFUSE: pre-push exists" "a pre-push hook of somebody else's is reported, with the installer's reason"
  rm -rf "$T"
  # AND THE FACTS ARE THE CLONE'S, on repositories whose answers are known: a printed constant passes every presence row above.
  self=$(cd "$(dirname "$0")" && pwd)/$(basename "$0")
  T=$(mktemp -d); (
    throwaway_git_env
    throwaway_git_init "$T/up" -q -b main && git -C "$T/up" commit -q --allow-empty -m a && git -C "$T/up" commit -q --allow-empty -m b
    throwaway_git_clone -q "$T/up" "$T/full" && git -C "$T/full" checkout -q -b feature && git -C "$T/full" commit -q --allow-empty -m own
    throwaway_git_clone -q "$T/up" "$T/detached" && git -C "$T/detached" checkout -q --detach
    git -C "$T/up" commit -q --allow-empty -m ahead && git -C "$T/full" fetch -q
    throwaway_git_clone -q --depth 1 "file://$T/up" "$T/shallow"
  )
  at() { (throwaway_git_env; unset HPO_SEAT_ROLE; CLAUDE_PROJECT_DIR="$T/$1" bash "$self" </dev/null); }
  has() { # output, its exit status, a line it must hold (a prefix), label
    if [ "$2" -eq 0 ] && [[ $'\n'"$1" == *$'\n'"$3"* ]]; then pass=$((pass+1)); printf '  ok   %s\n' "$4"
    else fail=$((fail+1)); printf '  FAIL %s (rc %s: %s)\n' "$4" "$2" "$1"; fi
  }
  got=$(at shallow); rc=$?
  has "$got" "$rc" 'shallow clone:  true  <- ' "a depth-1 clone reads shallow, with its warning"
  got=$(at full); rc=$?
  has "$got" "$rc" $'shallow clone:  false\n' "a full clone reads not shallow (null control)"
  has "$got" "$rc" $'branch:         feature\n' "a named branch is printed by its name"
  has "$got" "$rc" "merge-base:     $(git -C "$T/up" rev-parse main~1)"$'\n' "the merge base of a branch with its own commit, behind main, is the fork point"
  got=$(at detached); rc=$?
  has "$got" "$rc" $'branch:         DETACHED\n' "a detached checkout reads DETACHED"
  rm -rf "$T"
  # THE ROLE PACK (tools/policy/role_pack.py). Unset, the hook prints exactly
  # what it printed before the pack existed: the same run with the variable
  # set must be that output plus one `role pack:` line, and nothing else.
  unset_out=$(env -u HPO_SEAT_ROLE bash "$0" </dev/null)
  set_out=$(HPO_SEAT_ROLE=fixer bash "$0" </dev/null)
  if [ "$unset_out" = "$(report)" ]; then pass=$((pass+1)); printf '  ok   %s\n' "unset, the hook prints the clone-fact report and not a byte more"
  else fail=$((fail+1)); printf '  FAIL %s\n' "unset, the hook prints the clone-fact report and not a byte more"; fi
  ans "$(printf '%s\n' "$unset_out" | grep -c '^role pack:')" "0" "unset, no role pack line is printed"
  ans "$set_out" "$unset_out
role pack:      " "set, the output is the unset output plus one role pack line"
  ans "$(printf '%s\n' "$set_out" | grep -c '^role pack:')" "1" "set, exactly one role pack line"
  ans "$(printf '%s\n' "$set_out" | wc -l | tr -d ' ')" "$(( $(printf '%s\n' "$unset_out" | wc -l) + 1 ))" "set, one line more than unset, and no other"
  P=$(git rev-parse --git-path role-pack-fixer.md)
  ans "$(python3 -I tools/policy/role_pack.py check fixer --pack "$P" 2>&1 | head -1)" "ok   fixer:" "the pack the line names checks clean as the fixer's"
  ans "$(HPO_SEAT_ROLE=planner bash "$0" </dev/null | tail -1)" "role pack:      REFUSE -- " "an unknown role prints a REFUSE line and still starts"
  ans "$(python3 -I tools/policy/role_pack.py --self-test 2>&1 | tail -1 | sed -n 's/^[1-9][0-9]* passed, \([0-9]*\) failed$/\1/p')" "0" "role_pack.py's self-test passes: every role clean, every rule's mutant refused"
  if [ "$(cksum "$own" 2>/dev/null)" = "$own_was" ]; then pass=$((pass+1)); printf '  ok   %s\n' "this clone's own pre-push hook is as it was"
  else fail=$((fail+1)); printf '  FAIL %s\n' "this clone's own pre-push hook is as it was"; fi
  printf '\n%s passed, %s failed\n' "$pass" "$fail"
  [ "$fail" -eq 0 ] || exit 2
  exit 0
fi

report
[ -n "${HPO_SEAT_ROLE:-}" ] && role_pack "$HPO_SEAT_ROLE"
exit 0
