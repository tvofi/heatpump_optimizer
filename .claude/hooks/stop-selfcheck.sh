#!/bin/bash
# Stop. Refuses to let a seat end its turn with the policy corpus red, when the
# turn touched the policy corpus.
#
# WHY A STOP HOOK AND NOT A RULE. `prepr.sh` exists, `pr-contract` re-executes
# it, and neither runs at the moment a seat decides it is finished. The measured
# failure is not "the seat did not know" -- it is "the seat knew and the check
# ran after the push". Process state (b): the process existed and was not
# followed. A Stop hook is the only surface that fires exactly then.
#
# SCOPED, so an ordinary code turn pays nothing. It runs only when the branch's
# three-dot diff touches a policy or workflow path, which is the same set
# `policy_lint` measures. On every other turn it exits 0 having run `git diff
# --name-only`, which is milliseconds.
#
# IT FIRES ONCE. `stop_hook_active` is true when a previous Stop hook already
# forced this turn to continue; re-firing then would loop a seat that cannot fix
# the finding. So the second pass through always exits 0 and says so -- the
# refusal is a prompt to look, not a cage.
#
#   .claude/hooks/stop-selfcheck.sh --self-test
set -uo pipefail

# The paths whose contents `policy_lint` and the governance workflow measure.
# Deliberately a PREFIX list rather than the linter's own globs: this decides
# whether to RUN the linter, so it may be wider than what the linter reads, and
# a prefix that is too narrow is the failure that matters.
POLICY_PREFIXES='^(CLAUDE\.md|AGENTS\.md|\.claude/|\.cursor/|tools/audit/|dev/audit/README\.md|tests/README\.md|docs/HANDOVER\.md|\.github/|dev/governance/|dev/programme/)'

touches_policy() { # $1 the newline-separated changed-file list
  # Drained, never `grep -q`: under pipefail an early exit can SIGPIPE the
  # writer and read as "touches no policy" (R9-RCA-prepr-tmp).
  printf '%s\n' "$1" | grep -E "$POLICY_PREFIXES" >/dev/null
}

active() { # $1 the raw payload -- true when a Stop hook already continued this turn
  python3 - "$1" <<'PY'
import json, sys
try:
    print("yes" if json.loads(sys.argv[1]).get("stop_hook_active") else "no")
except Exception:
    print("no")
PY
}

if [ "${1:-}" = "--self-test" ]; then
  pass=0; fail=0
  st() { if [ "$1" = "$2" ]; then pass=$((pass+1)); printf '  ok   %s\n' "$3"
         else fail=$((fail+1)); printf '  FAIL %s (got %s, wanted %s)\n' "$3" "$1" "$2"; fi; }

  touches_policy 'custom_components/heatpump_optimizer/const.py'; st $? 1 "a production-only turn does not run the linter"
  touches_policy 'tests/plan_prices.py'                        ; st $? 1 "a suite-only turn does not run the linter"
  touches_policy 'CLAUDE.md'                                   ; st $? 0 "a CLAUDE.md turn runs it"
  touches_policy 'AGENTS.md'                                   ; st $? 0 "an AGENTS.md turn runs it"
  touches_policy '.claude/rules/gate-scoping.md'               ; st $? 0 "a rule turn runs it"
  touches_policy '.cursor/rules/gate-scoping.mdc'              ; st $? 0 "a generated cursor rule turn runs it"
  touches_policy 'tools/audit/seat/INSTRUMENTS.md'             ; st $? 0 "a tools/audit/ turn runs it"
  touches_policy 'dev/audit/README.md'                         ; st $? 0 "a dev/audit/README.md turn runs it"
  touches_policy 'tests/README.md'                             ; st $? 0 "a tests/README.md turn runs it"
  touches_policy 'dev/governance/roles/fixer.md'               ; st $? 0 "a contract turn runs it"
  touches_policy '.github/workflows/governance.yml'            ; st $? 0 "a workflow turn runs it"
  touches_policy 'docs/HANDOVER.md'                            ; st $? 0 "the handover runs it"
  touches_policy 'docs/plan-2026-09-open-issues.md'            ; st $? 1 "another docs/ file does not -- the prefix list names only the handover there"
  touches_policy 'dev/governance/rules/gate-scoping.md'        ; st $? 0 "the rules source runs it"
  touches_policy 'dev/programme/HANDOVER.md'                   ; st $? 0 "the moved handover runs it"
  touches_policy 'dev/programme/register/audit-2026-09.md'     ; st $? 0 "the register runs it"
  printf 'a\ncustom_components/x.py\n.claude/rules/y.md\nb\n' >/dev/null
  touches_policy "$(printf 'custom_components/x.py\n.claude/rules/y.md')"; st $? 0 "one policy path among several is enough"

  REPO_ROOT=$(cd "$(dirname -- "$0")/../.." && pwd)
  if command -v node >/dev/null 2>&1 && [ -f "$REPO_ROOT/tools/policy/policy_lint.mjs" ] && git -C "$REPO_ROOT" rev-parse --git-dir >/dev/null 2>&1; then
    if CORPUS=$(cd "$REPO_ROOT" && git ls-files | node tools/policy/policy_lint.mjs --corpus-filter) && [ -n "$CORPUS" ]; then
      UNCOVERED=$(printf '%s\n' "$CORPUS" | grep -vE "$POLICY_PREFIXES"); grc=$?
      if [ "$grc" -eq 1 ]; then
        st 0 0 "POLICY_PREFIXES covers every file policy_lint --corpus-filter selects"
      else
        st "$grc" 1 "POLICY_PREFIXES covers every file policy_lint --corpus-filter selects (missing: $(printf '%s' "$UNCOVERED" | tr '\n' ' '))"
      fi
    else
      st 1 0 "policy_lint --corpus-filter succeeded and returned non-empty corpus"
    fi
  else
    printf '  SKIP corpus-filter coverage: node, policy_lint.mjs or git repo unavailable\n'
  fi

  st "$(active '{"stop_hook_active":true}')"  yes "stop_hook_active true is read"
  st "$(active '{"stop_hook_active":false}')" no  "stop_hook_active false is read"
  st "$(active '{}')"                         no  "an absent flag reads as not-active"
  st "$(active 'not json')"                   no  "an unparseable payload reads as not-active (fail open, one refusal at most)"

  # AND THE SCRIPT ITSELF, end to end. Every case above drives a helper; none
  # touches the wrapper that reads the payload, asks git what changed and turns
  # a red linter into an exit status -- and that wrapper is where pre-edit.sh
  # was inert TWICE with its helpers all green. Without the end-to-end cases, replacing
  # this file's final `exit 2` with `exit 0` leaves 13 of 13 passing and the
  # hook completely inert in production.
  #
  # A scratch repository rather than a seam in production code: the linter is a
  # stub whose exit status this test chooses, so the refusal path and the
  # null-control path are both driven for real.
  # THE PAYLOAD IS A HERE-STRING, never `printf ... |`. Under pipefail a
  # pipeline's status is its last failing member's, and a hook path that exits
  # before reading stdin (the third WIRED case's, every time) leaves a racing
  # printf to take SIGPIPE: rc 141 where 0 is wanted, about 1 run in 3000,
  # which reddened main at 1059c04a (R11-HOTFIX-STOP-SELFCHECK). A here-string
  # has no writer process, so the status measured is the hook's alone.
  e2e() { # want-rc, project-dir, payload, label
    CLAUDE_PROJECT_DIR="$2" bash "$0" >/dev/null 2>&1 <<<"$3"
    local got=$?
    if [ "$got" -eq "$1" ]; then pass=$((pass+1)); printf '  ok   %s\n' "$4"
    else fail=$((fail+1)); printf '  FAIL %s (rc %s, wanted %s)\n' "$4" "$got" "$1"; fi
  }
  # Same driver, but keeping stderr: the mutation-arm finding is REPORTED rather
  # than refused, so its whole effect lands on the stream `e2e` discards.
  e2e_err() { # want-rc, project-dir, want-hits, needle, label
    local err got n
    err=$(CLAUDE_PROJECT_DIR="$2" bash "$0" 2>&1 >/dev/null <<<'{}'); got=$?
    n=$(printf '%s' "$err" | grep -c -- "$4")
    if [ "$got" -eq "$1" ] && [ "$n" -eq "$3" ]; then pass=$((pass+1)); printf '  ok   %s\n' "$5"
    else fail=$((fail+1)); printf '  FAIL %s (rc %s want %s; %s hit(s) want %s)\n' "$5" "$got" "$1" "$n" "$3"; fi
  }
  T=$(mktemp -d)
  # The scratch repository takes the shared helper (auto-maintenance off).
  # Its env is exported for the whole drive, the hook runs included: an
  # inherited GIT_CONFIG_PARAMETERS would outrank the repository's config.
  if [ -n "$T" ] && . "$(dirname -- "$0")/../../tests/throwaway_git.sh" && throwaway_git_env &&
      throwaway_git_init "$T" -q 2>/dev/null; then
    mkdir -p "$T/.claude/workflows"
    # The linter stub is untracked and would read as a new policy file; a real
    # clone tracks policy_lint.mjs, so the stub is ignored the way no real one is.
    printf '.claude/workflows/policy_lint.mjs\n' >>"$T/.git/info/exclude"
    printf 'seed\n' >"$T/CLAUDE.md"; printf 'seed\n' >"$T/prod.py"
    git -C "$T" add -A >/dev/null 2>&1
    git -C "$T" -c user.email=t@t -c user.name=t commit -qm seed >/dev/null 2>&1
    git -C "$T" update-ref refs/remotes/origin/main HEAD
    LINT="$T/.claude/workflows/policy_lint.mjs"

    printf 'changed\n' >"$T/CLAUDE.md"           # a policy path, tracked and modified
    printf 'process.exit(1)\n' >"$LINT"
    e2e 2 "$T" '{}' "END TO END: a red corpus on a policy-touching turn exits 2"
    e2e 0 "$T" '{"stop_hook_active":true}' "END TO END: the second pass exits 0 with the corpus still red"
    printf 'process.exit(0)\n' >"$LINT"
    e2e 0 "$T" '{}' "END TO END: a green corpus exits 0 (null control)"

    printf 'seed\n' >"$T/CLAUDE.md"              # restore it; touch a non-policy path only
    printf 'changed\n' >"$T/prod.py"
    printf 'process.exit(1)\n' >"$LINT"
    e2e 0 "$T" '{}' "END TO END: a production-only turn exits 0 without consulting the linter"
    printf 'seed\n' >"$T/prod.py"

    # THE INDEX AND THE UNTRACKED, with the corpus red (#1547). A policy change
    # that was `git add`ed is not in `git diff --name-only`, and a new policy
    # file nobody added is in no diff at all; each must still refuse the turn.
    printf 'staged\n' >"$T/CLAUDE.md"; git -C "$T" add CLAUDE.md
    e2e 2 "$T" '{}' "END TO END: a staged policy change on a red corpus exits 2"
    git -C "$T" reset -q -- CLAUDE.md; printf 'seed\n' >"$T/CLAUDE.md"
    mkdir -p "$T/.claude/rules"; printf 'new\n' >"$T/.claude/rules/new.md"
    git -C "$T" add .claude/rules/new.md
    e2e 2 "$T" '{}' "END TO END: a staged new policy file on a red corpus exits 2"
    git -C "$T" reset -q -- .claude/rules/new.md
    e2e 2 "$T" '{}' "END TO END: an untracked new policy file on a red corpus exits 2"
    rm -f "$T/.claude/rules/new.md"
    e2e 0 "$T" '{}' "END TO END: and a clean tree with the same red corpus exits 0 (null control)"

    # A MUTATION ARM: a tracked, committed production file altered and left --
    # what a stopped fixer leaves between breaking a check and restoring it. The
    # turn must still END (it is a report, not a cage) and the path must be
    # NAMED. Both halves, because a report nobody prints is the same as none.
    # Green stub first: this case is about the REPORT. With the red stub from the
    # case above still in place, both arm cases FAIL outright -- rc 2 where 0 is
    # wanted, hit counts still right -- which #671's round 1 measured, correcting
    # my claim that they would pass silently. A red self-test is the honest
    # failure mode; the stub is still required, for the smaller reason.
    printf 'process.exit(0)\n' >"$LINT"
    mkdir -p "$T/custom_components/heatpump_optimizer"
    printf 'x = 1\n' >"$T/custom_components/heatpump_optimizer/optimizer.py"
    git -C "$T" add -A >/dev/null 2>&1
    git -C "$T" -c user.email=t@t -c user.name=t commit -qm arm >/dev/null 2>&1
    printf 'x = 2\n' >"$T/custom_components/heatpump_optimizer/optimizer.py"
    e2e_err 0 "$T" 1 'optimizer.py' "END TO END: a mutation arm is named and the turn still ends"
    git -C "$T" checkout -- custom_components/heatpump_optimizer/optimizer.py >/dev/null 2>&1
    e2e_err 0 "$T" 0 'optimizer.py' "END TO END: and nothing is said once the arm is restored (null control)"

    # The other two states of the arm pattern.
    ARM=custom_components/heatpump_optimizer/optimizer.py
    printf 'x = 2\n' >"$T/$ARM"; git -C "$T" add "$ARM"
    e2e_err 0 "$T" 1 'optimizer.py' "END TO END: a staged mutation arm is named"
    printf 'x = 3\n' >"$T/$ARM"
    e2e_err 0 "$T" 1 'optimizer.py' "END TO END: an arm staged and modified again is named"
    git -C "$T" reset -q --hard

    # One state each: committed on the branch, and a policy file renamed out of
    # the corpus, which rename detection would list by its new name only.
    printf 'process.exit(1)\n' >"$LINT"
    git -C "$T" update-ref refs/remotes/origin/main HEAD
    git -C "$T" mv CLAUDE.md moved.txt
    e2e 2 "$T" '{}' "END TO END: a staged rename out of the corpus exits 2"
    git -C "$T" -c user.email=t@t -c user.name=t commit -qm mv
    e2e 2 "$T" '{}' "END TO END: a committed rename out of the corpus exits 2"
    git -C "$T" reset -q --hard refs/remotes/origin/main
    mv "$T/CLAUDE.md" "$T/moved.txt"; git -C "$T" add -N moved.txt
    e2e 2 "$T" '{}' "END TO END: an intent-to-add rename out of the corpus exits 2"
    git -C "$T" reset -q --hard; rm -f "$T/moved.txt"

    # The linter at its real path; the stub above sits at the retired one.
    printf 'changed\n' >"$T/CLAUDE.md"
    mkdir -p "$T/tools/policy"; mv "$LINT" "$T/tools/policy/policy_lint.mjs"
    e2e 2 "$T" '{}' "END TO END: a red linter at tools/policy/ exits 2"

    # A project dir that is gone must not fall back to the red corpus in the cwd.
    SELF=$(cd "$(dirname -- "$0")" && pwd)/$(basename -- "$0")
    (cd "$T" && CLAUDE_PROJECT_DIR="$T/absent" bash "$SELF" >/dev/null 2>&1 <<<'{}')
    st $? 0 "END TO END: a project dir that does not exist fails OPEN"

    # Two boxes that cannot answer, each with that same red corpus.
    N=$(mktemp -d); for b in bash cat git python3 grep head sed cut dirname; do ln -s "$(command -v "$b")" "$N/$b"; done
    PATH="$N" CLAUDE_PROJECT_DIR="$T" bash "$0" >/dev/null 2>&1 <<<'{}'
    st $? 0 "END TO END: no node on PATH fails OPEN"
    rm -rf "${N:?}"
    git -C "$T" update-ref -d refs/remotes/origin/main
    e2e 0 "$T" '{}' "END TO END: no origin/main fails OPEN"

    # THE COMMAND THAT WIRES THIS FILE, read from settings.json and run as the
    # harness runs it. A session whose project dir is not this repository (an
    # orchestrator in a scratch workspace) has no hook at "$CLAUDE_PROJECT_DIR";
    # the command finds the repository's own from its cwd, else does nothing,
    # and never fails the turn on a path (R10-FLY-CACHE-PROMPTS). The scratch
    # repository's hook is a stub exiting 3, so "ran it" and "skipped" differ.
    CMD=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["hooks"]["Stop"][0]["hooks"][0]["command"])' \
          "$(dirname -- "$0")/../settings.json")
    E=$(mktemp -d); mkdir -p "$T/.claude/hooks"; printf 'exit 3\n' >"$T/.claude/hooks/stop-selfcheck.sh"
    wired() { # want-rc, cwd, project-dir, label
      (cd "$2" && CLAUDE_PROJECT_DIR="$3" sh -c "$CMD" >/dev/null 2>&1 <<<'{}'); st $? "$1" "$4"
    }
    wired 3 "$T" "$T" "WIRED: the project dir's hook runs"
    wired 3 "$T" "$E" "WIRED: a project dir without the hook runs the repository's, found from the cwd"
    wired 0 "$E" "$E" "WIRED: no hook anywhere exits 0, never a missing-file error"
    rm -rf "$T" "$E"
  else
    # A box without a working `git init` cannot drive these. Say so rather than
    # counting the end-to-end cases as silent passes: a skipped drive that claims its pins is the
    # defect decision 0004 is about.
    printf '  SKIP END TO END: no scratch repository could be built on this box\n'
  fi

  printf '\n%s passed, %s failed\n' "$pass" "$fail"
  [ "$fail" -eq 0 ] || exit 2
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
PAYLOAD=$(cat)
[ "$(active "$PAYLOAD")" = yes ] && exit 0

# A MUTATION ARM LEFT IN THE TREE, reported before anything else, because it is
# the one finding that survives the seat. `fixer.md` proves a check by breaking
# the thing it checks and restoring it; a seat stopped between those two steps
# leaves a PRODUCTION file altered in its worktree, and the alteration looks
# exactly like an edit. Measured on this repository: ten worktrees carried an
# uncommitted change at once, six of them a single production file in a
# mutation worktree.
#
# Reported, never refused. The seat may legitimately be mid-edit, and a Stop
# hook that blocks on work in progress is a cage. This one names the files and
# lets the turn end -- what it buys is that nobody discovers the mutation days
# later in someone else's diff.
DIRTY_PROD=$(git status --porcelain -- custom_components 2>/dev/null | grep -E '^( M|M |MM)' | cut -c4- | head -10)
if [ -n "$DIRTY_PROD" ]; then
  printf 'stop-selfcheck: production file(s) modified and uncommitted in this worktree:\n%s\n\nIf this is a mutation arm from a proof, restore it now -- `git checkout --` the\npaths above. A stopped seat leaves the arm behind and it reads as an edit.\n' \
    "$(printf '%s' "$DIRTY_PROD" | sed 's/^/  /')" >&2
fi

BASE=$(git merge-base origin/main HEAD 2>/dev/null) || exit 0
[ -n "$BASE" ] || exit 0
# Every state a turn can leave a changed path in (#1547): committed on the
# branch, modified in the worktree, staged in the index, and new and not yet
# added. `git diff --name-only` alone compares the worktree with the INDEX, so a
# change that was `git add`ed is in neither of the first two lists.
CHANGED=$(git diff --no-renames --name-only "$BASE"...HEAD 2>/dev/null; git diff --no-renames --name-only 2>/dev/null
          git diff --no-renames --cached --name-only 2>/dev/null; git ls-files --others --exclude-standard 2>/dev/null)
touches_policy "$CHANGED" || exit 0

# No node, no verdict. Refusing a turn because the checker is absent would
# block a seat on a fact about its box rather than about its diff.
command -v node >/dev/null 2>&1 || exit 0
OUT=$(if test -f .claude/workflows/policy_lint.mjs; then node .claude/workflows/policy_lint.mjs 2>&1; else node tools/policy/policy_lint.mjs 2>&1; fi); RC=$?
[ "$RC" -eq 0 ] && exit 0
printf 'stop-selfcheck: this turn touched the policy corpus and policy_lint refuses it.\n%s\n\nRun `bash tools/pr/prepr.sh` before opening or updating a pull request.\n' \
  "$(printf '%s' "$OUT" | grep -E '^\s+(ERROR|WARN)|^TOTAL' | head -20)" >&2
exit 2
