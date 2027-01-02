#!/bin/bash
# Pre-PR self-check: everything a seat can refuse about its own branch before it
# asks anyone to look at it.
#
# WHY THIS EXISTS. `preflight.sh` reads a body for unmeasured claims. Nothing
# read the BRANCH. The 2026-09 governance audit measured the result: 55 percent
# of review verdicts blocked, a mean of 1.79 review rounds and one pull request
# at eleven, and the blocking reasons were dominated by things a script can
# decide -- a stale head SHA in the body, a claim file that should have been
# byte-identical, a MODE line nobody read, a carry destination that did not
# exist. A reviewer is the most expensive way to discover any of those.
#
# Every step refuses on non-zero. Run it before opening a pull request; the
# `pr-contract` job in .github/workflows/governance.yml re-executes the steps
# that are re-executable in CI, so the PRE-PR line this prints is a claim and
# the re-execution is the proof.
#
#   tools/pr/prepr.sh [--verbose] [body.md]   # issue numbers after it are ignored: step 7 derives them
#     stdout is the verdicts, each refusal's log lines and the result line naming
#     the full log; --verbose or PREPR_VERBOSE=1 prints the full log there instead
#   tools/pr/prepr.sh --body-check <abs body.md>   # step 7 alone (body_push.sh)
#
# Self-test (used by governance.yml's `instrument-self-tests` job, and by anyone
# changing this file):
#
#   tools/pr/prepr.sh --self-test
#
set -uo pipefail
# This file. A seat runs `bash tools/pr/prepr.sh`; CI may restore the base
# copy at tools/audit/prepr.sh and run that instead. Reads of the script use
# the path it was invoked as.
PREPR_PATH=$0
cd "$(git rev-parse --show-toplevel)" || exit 2

# --- the push-order verdict --------------------------------------------------
# WHY THIS EXISTS. Step 7 below gates `## Head` against the LOCAL head, the one
# head that is certain at the moment a body is written. `pr-contract` gates it
# against the PULL REQUEST's head, which is the remote tip. The two disagree for
# exactly as long as a commit sits unpushed, and #691 spent that window in it: at
# head b2cfbc9 a `synchronize` run passed at 19:53:33Z and the `edited` run that
# setting the body fired failed 54 seconds later -- "`## Head` does not name
# b2cfbc9, which is the head this ran on" -- because the body named the newer
# local commit. This script was green in between. The check that exists to refuse
# a stale head could not see the one staleness that reaches CI.
#
# WARN RATHER THAN REFUSE on an unpushed head, and the reason is policy, not
# taste. .claude/skills/steward/SKILL.md S10 PRESCRIBES passing through this
# state: of the two available orders it chooses "edit, then push", precisely so
# that the one refused run lands on a commit being abandoned rather than on the
# head a reviewer will read. #691 is that arm working -- head b2cfbc9 carries a
# green run at 19:53:33Z and a refused one 54 seconds later, and 99ee4b9 became
# the head. A refusal here would refuse the prescribed order, which is worse
# than the defect it answers. So the warning states the INVARIANT the two arms
# turn on -- a push must follow this body edit, or the refusal stays on your
# head -- rather than an order that contradicts the skill.
#
# What IS refused is the state no push repairs: the branch's own remote branch
# already carrying commits this head does not, where `## Head` names a SHA that
# pushing will not make current, because there is nothing to push. An autofix
# commit (S1) is exactly that shape -- S10's closing paragraph says to correct
# `## Head` after the bot pushes, and nothing checked it.
#
# THE ARM'S PREMISE IS THE RELATIONSHIP; WHAT VARIES IS WHICH REF IS COMPARED.
# A fresh local commit leaves HEAD ahead of the branch's own remote branch and
# never behind it, so on the ordinary path the refusing arm has nothing to fire
# on -- and that holds only because the compared ref is
# `refs/remotes/<remote>/<branch>`, derived from the branch's OWN name, which is
# the local mirror of `refs/heads/<branch>`, which is the pull request's head
# ref. The first version of this check read `@{u}` instead, and `@{u}` is not
# that ref: `git checkout -b foo origin/main` with `branch.autoSetupMerge` unset
# -- git's own default -- sets `branch.foo.merge = refs/heads/main`, so `@{u}`
# is `origin/main`, `behind` counts MAIN's own new commits, and the arm refused
# branches with nothing wrong with them while telling them "no push makes
# `## Head` the pull request's head" -- false there, because a push to
# `refs/heads/foo` is exactly the thing that does. The #694 review measured the
# configuration live in this repository's own clone; re-derive rather than carry
# a count, because it moves whenever a seat pushes with `-u`, and the rule is
# `git config --get branch.<name>.merge` not equal to `refs/heads/<name>`.
# `pr_head_ref` below is the repair and `main-tracking.case` pins it.
#
# NO NETWORK, EVER. The counts come from `refs/remotes/<remote>/<branch>`, a
# local mirror; nothing here fetches, because a check that hangs or fails
# offline is run with `|| true` inside a week. The cost is stated rather than
# hidden: a mirror not updated since somebody else pushed makes this too QUIET,
# never too loud -- it can report `ok` where the remote has since moved on, and
# it cannot invent an unpushed commit. A mirror that was never fetched at all is
# quiet in the same direction: the branch reads as never pushed and reaches the
# skip arm rather than a refusal. `git fetch origin "$(git branch
# --show-current)"` beforehand is what buys certainty, and the ok line names the
# ref it compared so that line is not read as CI's agreement.
#
# Arguments are DATA, not a repository: the compared ref is a function of the
# branch's name and its remote, the verdict a function of that ref's sha and the
# two counts, and of nothing else -- so --self-test drives both from fixtures
# that need no commits built and no refs written.
pr_head_ref() { # branch name ('' or '-' when detached), remote ('' or '-' -> origin)
  case "${1:-}" in ''|-) return 1 ;; esac   # a detached HEAD is nobody's head ref
  case "${2:-}" in
    ''|-) printf 'origin/%s\n' "$1" ;;
    *)    printf '%s/%s\n' "$2" "$1" ;;
  esac
}

# Steps 3e-3g: the graders CI pins to the base, run on THIS head's copy.
#
# WHY THIS EXISTS. A job that restores its check source from the base --
# `git checkout "$PINNED" --` with PINNED = base.sha || github.sha -- grades a
# pull request with the BASE's copy of every pinned file, and main's push with
# the HEAD's. The two verdicts differ exactly when the diff touches a pinned
# path, and the pull request's own run cannot show the difference: at #1633
# (R1a) head a897272a a leads fixture in `check-wave-script.mjs` quoted
# `boost.py`, `codeowners_gap.py --check` refused 2 files on that head, and
# `policy-docs` was green because it read the base's `check-wave-script.mjs`.
# The push to main would have gone red; the fix reviewer running the check by
# hand was the only detector. `graders-head-copy` in tests.yml answers this
# shape for the tests/ graders, keyed on the GRADER changing; a pinned file
# that another grader reads as DATA is outside that key, and nothing here ran
# `codeowners_gap.py` at all.
#
# So both lists are read from the workflows, not written here: a grader added
# to a pinned job, or a path added to a pin, reaches this script with no edit
# to it, and `pinned_unrun` refuses a grader this script neither runs nor
# names in PINNED_ELSEWHERE with the reason it cannot.
# The reader FAILS CLOSED (#1637 review): a job that names PINNED in a shape it
# does not know is refused as unclassified, and a script named on a pinned
# job's run line with no interpreter on that logical line is refused as
# unparsed. A reader that only matched what it expected passed nine of
# thirteen one-job perturbations of governance.yml silently; the second
# review found two more, a YAML-equal file indented four spaces and PINNED
# renamed, so jobs are found at the file's own indent and any checkout from a
# ref counts as naming a pin.
# Read, not $(cat <<'AWK'): bash 3.2 scans a substitution's here-document as shell text, and
# this program's comments do not balance as shell (bare_array.py's third rule).
IFS= read -r -d '' PIN_AWK <<'AWK' || :
function flush_job(   p) {
  if (job == "" && mentions)
    problems = problems "unclassified " jfile ": outside any job the reader found -- it names a pin or a checkout from one\n"
  if (job != "" && mentions && pinstyle != "both" && pinstyle != "pr")
    problems = problems "unclassified " jfile ":" job " -- it names a pin or a checkout from one, but has no `PINNED: ${{ github.event.pull_request.base.sha[ || github.sha] }}` line with a `git checkout \"$PINNED\" --` or `git show \"$PINNED\":` after it\n"
  if (job != "" && pinstyle == "both") {
    for (p in mentioned) if (!(p in invoked))
      problems = problems "unparsed " jfile ":" job " " p " -- named on a run line where no interpreter is read\n"
    for (p in invoked) graders[p] = 1
  }
  split("", mentioned); split("", invoked)
  job = ""; mentions = 0; pinstyle = ""; expr = ""; inpin = 0; buf = ""
}
FNR == 1 { flush_job(); injobs = 0; jind = ""; jfile = FILENAME }
# A job header is a key at the indent of the first key under `jobs:`, which
# YAML leaves to the file: two spaces here, four in an equal file.
injobs && /^ +[A-Za-z0-9_-]+:[[:space:]]*(#.*)?$/ {
  ind = $0; sub(/[^ ].*$/, "", ind)
  if (jind == "") jind = ind
  if (ind == jind) { flush_job(); job = $1; sub(/:$/, "", job); next }
}
/^[^ ]/ { flush_job(); injobs = ($0 ~ /^jobs:[[:space:]]*(#.*)?$/); jind = ""; next }
/^[[:space:]]*#/ { next }
{
  # A pin under another name is still a pin: a checkout that restores paths
  # from a ref counts as naming one, so a renamed PINNED is unclassified.
  if ($0 ~ /PINNED/ || $0 ~ /git (checkout|restore) [^#]*--/) mentions = 1
  # A ref's blob written out by `git show <ref>:<path> >` restores that file as surely
  # (R11-CARRY-PREDICT carry 8: mutation-pins ran the event base's mutation_table.py
  # from such a copy, under a name the census did not read); only a classified
  # PINNED source classifies it. The run's own commit is no pin: `git show
  # "${GITHUB_SHA}:<path>"` writes the tree under test, the one the checkout
  # already holds (release.yml's LICENSE and NOTICE, #4058), so it names nothing.
  if ($0 ~ /git show [^#|]*:[^ #|]+[[:space:]]*>/ && $0 !~ /git show "?\$(\{GITHUB_SHA\}|GITHUB_SHA)"?:/) { mentions = 1; if ($0 ~ /git show "\$(\{PINNED\}|PINNED)":/ && expr != "") pinstyle = expr }
  # The merge queue's base sits between the two (round-9 process review item 2):
  # a `merge_group` run has no pull request and grades like one, never like main.
  # A ci.yml callee's dispatch naming a PR takes its base before `github.sha`.
  if ($0 ~ /^[[:space:]]+PINNED:[[:space:]]*\$\{\{ ((inputs\.restore_source|needs\.(prelude|gate)\.outputs\.restore_source|steps\.source\.outputs\.sha) \|\| )?github\.event\.pull_request\.base\.sha( \|\| github\.event\.merge_group\.base_sha)?( \|\| \(inputs\.base && format\(.origin\/\{0\}., inputs\.base\)\))? \|\| github\.sha \}\}[[:space:]]*$/) expr = "both"
  # A workflow_call callee of ci.yml (R10-CI-LAYOUT P2b) adds the dispatched
  # PR's base, `format('origin/{0}', inputs.base)`: still never main's own SHA.
  else if ($0 ~ /^[[:space:]]+PINNED:[[:space:]]*\$\{\{ ((inputs\.restore_source|needs\.(prelude|gate)\.outputs\.restore_source|steps\.source\.outputs\.sha) \|\| )?github\.event\.pull_request\.base\.sha( \|\| github\.event\.merge_group\.base_sha)?( \|\| format\(.origin\/\{0\}., inputs\.base\))? \}\}[[:space:]]*$/) expr = "pr"
  # Either form may open with the restore source ci.yml's prelude resolves
  # (R10-HOTFIX-RESTORE-BASE-SKEW): the merge commit's first parent, which the
  # pull request cannot choose; any other leading alternative stays unclassified.
  # A listed restore (R9-RO-2) names its pathspecs on the `git diff` line.
  if ($0 ~ /git (checkout|diff --name-only -z .*) "\$PINNED" --( |$)/) { if (expr != "") pinstyle = expr; inpin = 1; next }
  if (inpin) {
    s = $0
    while (match(s, q "[^" q "]+" q)) {
      if (pinstyle == "both") pins[substr(s, RSTART + 1, RLENGTH - 2)] = 1
      s = substr(s, RSTART + RLENGTH)
    }
    if ($0 !~ /\\[[:space:]]*$/) inpin = 0
    next
  }
  if (pinstyle != "both") next
  buf = buf " " $0
  if ($0 ~ /\\[[:space:]]*$/) next
  l = buf; buf = ""
  # A presence test runs nothing. `if test -f <old>` is that test on its own
  # line; a one-line `if test; then node` still has an interpreter and is parsed.
  if (l ~ /(^|[[:space:]])(test|\[) +-[efs] / && l !~ /(^|[^A-Za-z0-9_.\/-])(node|python|python3|bash|sh)([[:space:]]|$)/) next
  interp = (l ~ /(^|[^A-Za-z0-9_.\/-])(node|python|python3|bash|sh)([[:space:]]|$)/)
  s = l
  while (match(s, /[A-Za-z0-9_.\/-]+\.(mjs|py|sh|js)([^A-Za-z0-9_]|$)/)) {
    p = substr(s, RSTART, RLENGTH); sub(/[^A-Za-z0-9_]$/, "", p)
    mentioned[p] = 1; if (interp) invoked[p] = 1
    s = substr(s, RSTART + RLENGTH)
  }
}
END {
  flush_job()
  if (mode == "graders") for (p in graders) print p
  if (mode == "paths") for (p in pins) print p
  if (mode == "problems") printf "%s", problems
}
AWK
pin_read() { # mode (graders|paths|problems), workflow files
  local mode=$1; shift
  awk -v mode="$mode" -v q="'" "$PIN_AWK" "$@" | sort -u
}
pinned_graders() { pin_read graders "$@"; }  # each program a pinned job that also grades main runs
pinned_paths() { pin_read paths "$@"; }      # each pathspec those jobs restore from the base
PINNED_ELSEWHERE='
.claude/workflows/policy_lint_envmatrix.mjs builds the six environment shapes CI declares, 50 s here, and whether they hold depends on the host
tools/policy/policy_lint_envmatrix.mjs builds the six environment shapes CI declares, 50 s here, and whether they hold depends on the host
.claude/workflows/budget_raise_gate.py reads a review off the GitHub API, not the tree; this script never reaches the network
tools/policy/budget_raise_gate.py reads a review off the GitHub API, not the tree; this script never reaches the network
tests/coverage_ratchet.py needs the coverage payload of a full gate run; coverage-grader-head-copy runs the head copy on the pull request
tools/ci/selftest_step.sh is the shell governance.yml gives a self-test step, so it grades a step where the step runs; this script runs no CI step, and the judge step holds the refusals of the wrapper
'
# No `| grep -q` below: under `pipefail` a grep that exits on its first match
# can SIGPIPE the writer, and the pipeline then reads as no match: the first
# draft of this guard named a grader unrun on 27 of 200 runs. Here-strings
# have no writer; this form named none in 200. A local run is a call on an
# interpreter line after `rc=0`: not a comment, not the helpers above it.
pinned_unrun() { # this script, workflow files -> each pinned grader with no local path
  local self=$1; shift
  local g
  for g in $(pinned_graders "$@"); do
    awk -v g="$g" 'index($0, g " ") == 1 { f = 1 } END { exit !f }' <<<"$PINNED_ELSEWHERE" && continue
    awk -v g="$g" '/^rc=0$/ { on = 1; next }
      on && !/^[[:space:]]*#/ && /(^|[^A-Za-z0-9_.\/-])(node|python|python3|bash)[[:space:]]/ && index($0, g) { f = 1 }
      END { exit !f }' "$self" || printf '%s\n' "$g"
  done
}
# Step 3g's verdict: rc 0 and nothing printed, or rc 1 and the reason.
pinned_verdict() { # this script, workflow files
  local self=$1; shift
  local problems unrun
  problems=$(pin_read problems "$@")
  if [ -n "$problems" ]; then printf '%s\n' "$problems" | head -3; return 1; fi
  if [ -z "$(pinned_graders "$@")" ]; then
    echo "no pinned grader found -- the pin reader no longer matches the workflows"; return 1
  fi
  unrun=$(pinned_unrun "$self" "$@")
  if [ -n "$unrun" ]; then
    echo "no local path for: $(echo $unrun) -- run it below rc=0, or name it in PINNED_ELSEWHERE with the reason"; return 1
  fi
  return 0
}
# Steps 3f and 4's trigger: does a changed path fall under a pin? Git's
# pathspec glob, where `*` crosses `/`, or a directory and what is under it.
pinned_touched() { # file of changed paths, pins (one per line)
  local f p
  while IFS= read -r f; do
    while IFS= read -r p; do
      [ -n "$p" ] || continue
      # shellcheck disable=SC2053 -- $p is a pattern on purpose
      if [[ $f == $p || $f == "$p"/* ]]; then return 0; fi
    done <<<"$2"
  done <"$1"
  return 1
}

# Step 7a2's whole body, and --body-check's: a body that stores a figure block is
# refused (read-only, offline; pr-contract runs the same verify, and renders the
# registered figures itself). A body with no block passes untouched.
figure_block_check() { # body file
  python3 -I tools/pr/figure_block.py verify "$1"
}

# Step 7a's whole body, so `--self-test` drives the code the step runs rather
# than a second copy of the command. A step wired into the run and demonstrated
# by a sibling command is a step nothing pins: the assertion passes while the
# call site names the wrong file, or no longer exists.
figures_check() { # body file
  if test -f .claude/workflows/figure_lint.mjs; then node .claude/workflows/figure_lint.mjs --pr-body "$1"; else node tools/policy/figure_lint.mjs --pr-body "$1"; fi
}

# Step 3f7's whole body, and --body-check's: `instrument-self-tests` runs
# `ref_privacy.py --check`, which judges every line the diff adds for a host
# path and every push site for its registry entry. prepr never called it, and
# #2625 (an unregistered push site) and #2735, #2738 and #2741 (home paths in
# docs-only batch files) each went red in CI on it (triage s6-batch9 P78).
# Under a second; it reads the diff from the merge base, never the whole tree.
privacy_line() { # -> one line; rc 0 nothing refused, 1 refused
  local out r
  # instrument-self-tests also runs bare_array.py --check (a bare "${arr[@]}" in a tools/ script,
  # R10-BODY-CONTRACT's body_patch.sh:146); seconds, so it rides this step.
  out=$(python3 -I tools/audit/seat/bare_array.py --check 2>&1) || { printf 'bare_array: %s' "$(tail -1 <<<"$out")"; return 1; }
  out=$(python3 -I tools/audit/seat/ref_privacy.py --check 2>&1); r=$?
  [ "$r" -eq 0 ] && { tail -1 <<<"$out"; return 0; }
  printf '%s-- %s' "$(grep -m3 '^ref_privacy: REFUSE' <<<"$out" | sed 's/^ref_privacy: REFUSE //' | tr '\n' ';')" "$(tail -1 <<<"$out")"
  return 1
}

# Step 3f8's whole body: the added lines of tools/**/*.sh judged by `shell_hazard.py`
# (a raw `wc -l` string compare, a stub over the host's padded `wc`, an early-exit
# reader on a pipe under pipefail, a suffixless `sed -i`, a planted HOME), then every
# tracked line of them for the host-dependent rules (`--check --all`), which Linux CI cannot see and the macOS seat
# and a large producer found three and three times (R10-RCA-PREPR-DARWIN-SELFTEST,
# R10-RCA-FAMILY-PIPEFAIL-SIGPIPE). About a second; the added lines are read from the merge base.
hazard_line() { # -> one line; rc 0 nothing refused, 1 refused
  local out
  out=$({ python3 -I tools/audit/seat/shell_hazard.py --check --base origin/main \
    && python3 -I tools/audit/seat/shell_hazard.py --check --all; } 2>&1) \
    && { printf 'no shell hazard on an added tools/**/*.sh line, no host hazard on any'; return 0; }
  printf '%s' "$(grep -m3 . <<<"$out" | cut -c1-220 | tr '\n' ';')"
  return 1
}

# Step 3f9's whole body, over the tree in `$1` (default: this one): the static half of
# `tests/harness_headers.py`, which CI's `fast` ran alone, so a harness whose inlined
# `repo_root` drifted from `tools/audit/repo_root.py` passed every local step and went
# red there (r10-rca-ci-critpath-3 item ce268b05; f0b75645). Under a second.
inline_walk_line() { # [root] -> one line; rc 0 every walk matches, 1 one differs
  local out
  out=$(cd "${1:-.}" && python3 -I -c "import sys; sys.path.insert(0, 'tests'); import harness_headers; raise SystemExit(harness_headers.inline_scan())" 2>&1) \
    && { printf 'every inlined repo_root walk matches the canonical helper'; return 0; }
  printf '%s' "$(grep -m3 . <<<"$out" | cut -c1-220 | tr '\n' ';')"
  return 1
}

# Step 3f10's whole body (P806): check_scopes.py's D5/D6 ledger.max_units cap,
# run only when $base...$head touches a D5 or D6 ledger file (or scopes.json,
# check_scopes.py, text_ledger.py). Reuses check_scopes.py's resolver, ledger_units
# and text_ledger.units_of, batch-reading blobs at $head with git cat-file --batch.
# Only affected seat(s) are counted. rc 0 within max_units, 1 over/error, 3 skipped.
scopes_ledger_line() { # base, [head]
  local base=$1 head=${2:-HEAD} cs_dir out r
  cs_dir="$PWD/tools/audit"
  [ -f "$cs_dir/check_scopes.py" ] || cs_dir="$(cd "$(dirname -- "$PREPR_PATH")/../audit" 2>/dev/null && pwd || true)"
  [ -f "$cs_dir/check_scopes.py" ] || { echo "tools/audit/check_scopes.py is not available"; return 3; }
  out=$(python3 -I - "$PWD" "$base" "$head" "$cs_dir" <<'PY' 2>&1
import json, subprocess, sys
repo, base, head, cs_dir = sys.argv[1:5]
sys.path.insert(0, cs_dir)
import check_scopes

def git_out(*args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout

def git_show(ref, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{ref}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

try:
    tree_head = set(git_out("ls-tree", "-r", "--name-only", head).splitlines())
except subprocess.CalledProcessError as e:
    print(f"could not list tree at {head}: {e.stderr.strip()}")
    sys.exit(1)
if "dev/audit/config/scopes.json" not in tree_head:
    print(f"no dev/audit/config/scopes.json at {head}")
    sys.exit(3)
try:
    changed = set(git_out("diff", "--no-renames", "--name-only", f"{base}...{head}").splitlines())
except subprocess.CalledProcessError as e:
    print(f"could not diff {base}...{head}: {e.stderr.strip()}")
    sys.exit(1)
if not changed:
    print("no changed files")
    sys.exit(3)
try:
    scopes_head = json.loads(git_show(head, "dev/audit/config/scopes.json") or "")
except Exception as e:
    print(f"could not parse scopes.json at {head}: {e}")
    sys.exit(1)
dims = {k: v for k, v in scopes_head.items() if k in ("D5", "D6") and isinstance(v, dict) and "ledger" in v}
if not dims:
    print("no D5 or D6 ledger configured")
    sys.exit(3)

def seat_files(dim_cfg, tree):
    _, files_of = check_scopes.resolver(dim_cfg, tree)
    step = dim_cfg["ledger"]["step"]
    return {
        seat: set().union(*[files_of(b) for b in blocks if step in b["steps"]] or [set()])
        for seat, blocks in dim_cfg["seats"].items()
    }

head_map = {dim: seat_files(d, tree_head) for dim, d in sorted(dims.items())}
base_raw = git_show(base, "dev/audit/config/scopes.json")
scopes_base = {}
base_map = {}
if base_raw is not None:
    try:
        scopes_base = json.loads(base_raw)
        tree_base = set(git_out("ls-tree", "-r", "--name-only", base).splitlines())
        base_map = {
            dim: seat_files(scopes_base[dim], tree_base)
            for dim in head_map
            if dim in scopes_base and isinstance(scopes_base[dim], dict) and "ledger" in scopes_base[dim]
        }
    except Exception:
        scopes_base = {}
        base_map = {}

cfg_changed = "dev/audit/config/scopes.json" in changed
tool_changed = bool(changed & {"tools/audit/check_scopes.py", "tools/audit/text_ledger.py"})
selected = {}
for dim, seats in head_map.items():
    base_dim = scopes_base.get(dim) if isinstance(scopes_base, dict) else None
    ledger_changed = cfg_changed and (
        not isinstance(base_dim, dict) or base_dim.get("ledger") != scopes_head[dim].get("ledger")
    )
    for seat, files in sorted(seats.items()):
        bfiles = base_map.get(dim, {}).get(seat)
        if tool_changed or ledger_changed or (cfg_changed and (bfiles is None or bfiles != files)) or (files & changed) or (bfiles and (bfiles & changed)):
            selected.setdefault(dim, {})[seat] = files
if not selected:
    print("no D5 or D6 ledger file changed")
    sys.exit(3)

needed = sorted(f for seats in selected.values() for files in seats.values() for f in files if f in tree_head)
blobs = {}
if needed:
    proc = subprocess.run(
        ["git", "-C", repo, "cat-file", "--batch"],
        input="".join(f"{head}:{f}\n" for f in needed).encode(),
        capture_output=True, check=True,
    )
    buf, pos = proc.stdout, 0
    for f in needed:
        nl = buf.index(b"\n", pos)
        parts = buf[pos:nl].decode().split()
        pos = nl + 1
        if len(parts) >= 3 and parts[1] == "blob":
            sz = int(parts[2])
            data = buf[pos:pos + sz]
            pos += sz + 1
            try:
                blobs[f] = data.decode("utf-8")
            except UnicodeDecodeError:
                blobs[f] = ""
        else:
            blobs[f] = ""
cache = {}
def units(dim, f):
    k = (dim, f)
    if k not in cache:
        cache[k] = len(check_scopes.text_ledger.units_of(f, blobs.get(f, ""), dim))
    return cache[k]

over, summary = [], []
for dim in sorted(selected):
    d = dims[dim]
    mx = d["ledger"]["max_units"]
    sub = dict(d, seats={s: d["seats"][s] for s in sorted(selected[dim])})
    _, files_of = check_scopes.resolver(d, tree_head)
    per_seat = check_scopes.ledger_units(dim, sub, files_of, units)
    for s, n in sorted(per_seat.items()):
        summary.append(f"{dim}:{s}={n}")
        if n > mx:
            over.append(f"{dim} {s} holds {n} units (max {mx})")
if over:
    print("; ".join(over))
    sys.exit(1)
print(f"D5/D6 ledger seat(s) within max_units ({', '.join(summary)})")
PY
); r=$?
  printf '%s' "$(tail -1 <<<"$out")"
  return "$r"
}

# Step 3f11's whole body (P841, advisory -- never gates): run tools/pr/lang_subsets.py
# on $base...$head. rc 0 none found, 2 advisory SUBSET hit(s) printed to stderr, 3 skipped.
lang_subsets_line() { # base, [head]
  local base=$1 head=${2:-HEAD} tool out r n
  tool="$PWD/tools/pr/lang_subsets.py"
  [ -f "$tool" ] || tool="$(dirname -- "$PREPR_PATH")/lang_subsets.py"
  [ -f "$tool" ] || { echo "tools/pr/lang_subsets.py is not in this tree"; return 3; }
  n=$(git ls-tree --name-only "$head:custom_components/heatpump_optimizer/translations" 2>/dev/null | grep -c '\.json$' || true)
  [ "${n:-0}" -ge 2 ] || { echo "fewer than two shipped translation catalogues at $head"; return 3; }
  out=$(python3 -I "$tool" --diff "$base...$head" "$PWD" 2>&1); r=$?
  if [ "$r" -ne 0 ]; then
    echo "lang_subsets.py exited $r: $(tail -1 <<<"$out") (advisory)"
    return 2
  fi
  if grep -q '^SUBSET ' <<<"$out"; then
    grep '^SUBSET ' <<<"$out" | sed 's/^/           /' >&2
    printf '%s (answer each as a precondition or widen; advisory)' "$(tail -1 <<<"$out")"
    return 2
  fi
  echo "no added literal names a strict subset of shipped languages"
  return 0
}

# Step 7d advisory rule C (P839, never gates): for each LINE_REVERT mutant
# mutant_run.py --diff $base...$head --list draws, warn if the body names no
# result beside <file>:<line> (or <basename>:<line>). rc 0 all named, 2 advisory
# line(s) printed to stderr, 3 skipped / no LINE_REVERT drawn.
line_revert_advisory() { # body, base, [head]
  local body=$1 base=$2 head=${3:-HEAD} mr listf out r
  mr="$PWD/tools/audit/seat/mutant_run.py"
  [ -f "$mr" ] || mr="$(cd "$(dirname -- "$PREPR_PATH")/../audit/seat" 2>/dev/null && pwd || true)/mutant_run.py"
  [ -f "$mr" ] || { echo "tools/audit/seat/mutant_run.py is not in this tree"; return 3; }
  [ -f "$body" ] || { echo "no body file"; return 3; }
  listf=$(mktemp) || return 3
  python3 -I "$mr" --root "$PWD" --diff "$base...$head" --list >"$listf" 2>&1; r=$?
  if [ "$r" -ne 0 ]; then
    echo "mutant_run.py --list exited $r: $(tail -1 "$listf") (advisory)"
    rm -f "$listf"; return 3
  fi
  out=$(python3 -I - "$body" "$listf" <<'PY'
import os, re, sys
body_lines = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines()
outcome = re.compile(
    r"(?<!\bno )(?<!\bnot )(?<!\bwithout )(?<!\bpending )(?<!\bmissing )\b(proof|killed|survived|vacuous|forkcap|hand-owed|equivalent)\b",
    re.I,
)
sites = []
with open(sys.argv[2], encoding="utf-8", errors="replace") as fh:
    for ln in fh:
        parts = ln.split()
        if len(parts) >= 3 and parts[0] in ("MUTANT", "HAND-OWED") and parts[2] == "LINE_REVERT":
            if ":" in parts[1]:
                sites.append(parts[1])
if not sites:
    sys.exit(3)
missing = []
for site in sites:
    rel, line = site.rsplit(":", 1)
    base = os.path.basename(rel)
    names = sorted({re.escape(rel), re.escape(base)}, key=len, reverse=True)
    pat = re.compile(rf"(?:^|[^A-Za-z0-9_./-])(?:{'|'.join(names)}):{re.escape(line)}(?![0-9])")
    if not any(pat.search(bl) and outcome.search(" ".join(bl.split())) for bl in body_lines):
        missing.append(site)
for s in missing:
    print(f"ADVISORY rule C: {s} LINE_REVERT has no result named in the body")
if missing:
    print(f"{len(missing)} of {len(sites)} LINE_REVERT site(s) have no result named in the body (advisory)")
    sys.exit(2)
print(f"all {len(sites)} LINE_REVERT site(s) have a result named in the body")
PY
); r=$?
  rm -f "$listf"
  if [ "$r" -eq 2 ]; then
    grep '^ADVISORY ' <<<"$out" | sed 's/^/           /' >&2
  fi
  printf '%s' "$(tail -1 <<<"$out")"
  return "$r"
}

# Step 4's trigger: what check-wave-script.mjs reads, as `pinned_touched` globs.
# The briefs are `briefListing()`'s two directories; the pre-move briefs glob
# matched no file, so a role-contract-only diff printed `skip` and went red on
# CI's unconditional job (#2736, P75).
WAVE_INPUTS='.claude/workflows/web-fix-wave.js
tools/policy/check-wave-script.mjs
.claude/workflows/wave-*-groups.json
dev/governance/roles/*.md
dev/governance/dimensions/*.md'

# Step 6g's whole body: the D6 claims register `tests/harness_headers.py`
# executes in `fast`, rerun on a copy of the tree when the diff touches the
# documents it reads. #2609 (ff83a3d7) moved README.md's link count, ran prepr
# with PREPR_SKIP_CLOSURES=1, and reached CI with claims.json and claims.md
# stale. The generator writes into the tree it runs in, so it runs on a copy
# and the committed files are compared, never rewritten.
# The trigger is the generator's whole read set (CLAIMS_INPUTS and the generator,
# defined below as CLAIMS_READS), not the two document globs it began with: a diff
# to strings.json or the card moves the register as a README edit does (carry 7,
# #2853 review bbb4d32f).
CLAIMS_GEN=dev/audit/rounds/round4/D6/claims.py
# What the copy must hold: `git archive` of the whole tree writes 135 MB, of
# which dev/audit's round evidence is 82 MB the generator never opens, and it
# cost 2.7-3.7 s of the step's 7.4-8.2 s of CPU (R10-FLOW-JIDOKA's review,
# 2026-10-26) where a copy of these entries costs 0.2 s. Each is a read in
# `claims.py`, not a guess: the files and docs it parses, the package it
# imports and scans, the `tests` modules it puts on `sys.path`, its own
# directory (which holds the committed register it is compared against), and
# the targets outside `docs/` that its C108/C110 arms `exists()`-test. A
# renamed entry makes `git archive` refuse the whole pathspec, so a short copy
# fails the step loudly: it never grades a tree the generator did not read.
# THIS LIST IS NOT THE GENERATOR'S WHOLE READ SET, and treating it as one was
# #2853's review: C108 resolves every relative link in the docs against the
# copy root, and that set is data -- whatever path a documentation edit names.
# `claims_reg_line` therefore also copies the link targets the generator
# itself reports (`--print-link-targets`), so a link to an in-tree file this
# list does not name still resolves in the copy. Keep this list to the
# generator's own imports and parses; the link targets are derived.
CLAIMS_INPUTS='README.md
DISCLAIMER.md
LICENSE
NOTICE
VERSION
hacs.json
docs
.github/workflows
custom_components
tests/README.md
tests/harness.py
tests/golden.py
tests/entities.py
tests/rolling.py
tests/profiles.py
tests/hastub
dev/README.md
dev/archive/README.md
dev/archive/backlog.md
tools/audit/archscore/ABOUT.md
dev/audit/rounds/round4/D6'
CLAIMS_READS="$CLAIMS_INPUTS
$CLAIMS_GEN"
claims_reg_line() { # changed-paths file, tree copy -> one line; rc 0 current, 1 stale, 3 skipped
  local d out r f stale="" hdr
  pinned_touched "$1" "$CLAIMS_READS" || { echo "no change to anything the claims generator reads"; return 3; }
  [ -f "$2/$CLAIMS_GEN" ] || { echo "no $CLAIMS_GEN in the tree"; return 3; }
  d=$(dirname "$2/$CLAIMS_GEN")
  # The verdict is the generator's output against the register committed
  # beside it. A copy holding the generator but not the register would compare
  # against nothing and read as stale, so it is named instead.
  [ -f "$d/claims.json" ] && [ -f "$d/claims.md" ] \
    || { echo "the copy has no committed $d/claims.json and claims.md beside $CLAIMS_GEN, so nothing was compared"; return 1; }
  # THE COPY HOLDS EVERY TARGET THE DOCS LINK TO, not only the generator's
  # enumerated inputs. C108 resolves each relative link with `.exists()`
  # against the copy root, so a documentation edit that links an in-tree file
  # the enumeration does not name was graded broken in the copy though the
  # repository held it -- and the refusal's own remedy re-records the tree,
  # which changes nothing (#2853's review). The target list comes from the
  # generator's own extractor (`--print-link-targets`, run before its heavy
  # imports), so the copy step cannot drift from what C108 resolves; each
  # missing target is taken from HEAD, so the copy resolves exactly as a
  # whole-tree `git archive HEAD` copy does, and a target the repository lacks
  # is still graded broken. Today's targets are all in CLAIMS_INPUTS, so an
  # ordinary docs diff adds no archive here. The normalisation is done in the
  # shell, not by spawning an interpreter per target: a `python3 -I -c` here
  # cost this check 2.84-3.12 s of CPU across the 84 targets and put it over the
  # owner's 5 s cap (#2853's round-2 review). A leading `..` still escapes the
  # copy the way `os.path.normpath` refused it; a `docs/../x` form is left as
  # written, which `test -e` and git both resolve.
  local repo=$PWD t rel
  if [ -f "$repo/$CLAIMS_GEN" ] && grep -q -e '--print-link-targets' "$2/$CLAIMS_GEN" 2>/dev/null; then
    while IFS= read -r t; do
      [ -n "$t" ] || continue
      rel=${t#./}; case $rel in /*|..|../*) continue;; esac
      [ -n "$rel" ] || continue
      [ -e "$2/$rel" ] && continue
      [ -n "$(git -C "$repo" ls-tree --name-only HEAD -- "$rel" 2>/dev/null)" ] || continue
      { git -C "$repo" archive HEAD -- "$rel" 2>/dev/null | tar -x -C "$2" 2>/dev/null; } || true
    done < <(cd "$2" && python3 -I "$CLAIMS_GEN" --print-link-targets 2>/dev/null)
  fi
  mkdir -p "$2/.was"
  cp "$d/claims.json" "$d/claims.md" "$2/.was/"
  out=$(cd "$2" && PYTHONPATH=tests/hastub python3 "$CLAIMS_GEN" 2>&1); r=$?
  [ "$r" -eq 0 ] || { echo "$CLAIMS_GEN exited $r: $(tail -1 <<<"$out")"; return 1; }
  for f in claims.json claims.md; do cmp -s "$2/.was/$f" "$d/$f" || stale="$stale $f"; done
  hdr=$(python3 -I -c 'import contextlib, io, sys; sys.path[:0] = ["tests", "tests/hastub"]; from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()): import harness_headers as h
e, g = h.expected_from(Path(sys.argv[1])), h.printed_from(sys.stdin.read())
print(" ".join(f"{k}={g.get(k)} (header {v})" for k, v in e.items() if g.get(k) != v))' "$2/$CLAIMS_GEN" <<<"$out") \
    || { echo "the header comparison did not run"; return 1; }
  if [ -n "$stale$hdr" ]; then
    echo "${stale:+committed${stale} not what $CLAIMS_GEN writes; }${hdr:+header RESULT moved: $hdr; }re-run it and commit"
    return 1
  fi
  echo "$CLAIMS_GEN rewrites claims.json and claims.md byte-identical, its header RESULTs hold"
}

# Steps 6a and 6b: the two failures CI already repairs, refused before the push.
# `claims-autofix` and `closures-autofix` fire only after `fast` or `closures`
# has gone red, so every repair they make costs a gate run, a held-run approval
# and a bot commit on a head a reviewer may already be reading. In the week to
# 2026-09-24 they were the most frequent repairable reds (the census and its
# per-job tables are /mnt/project-files/ci-autofix/). The checks are CI's own
# commands, so this is the cheaper detector for the same refusal, never a
# second opinion, and the jobs stay as the backstop.
#
# CI's `fast` passes the MERGE BASE and names the head as CLAIM_HEAD, so the
# claim list is compared with its own fork point (#1361). Main's tip would
# refuse a docs-only branch whenever main moved its list after the fork, and
# pass one that inherits a list main later dropped -- the #1591 review
# measured 38 of 188 main commits moving a list. So the base is derived here,
# not passed in: a caller cannot hand it the tip.
claims_check() { # prints env_drift's verdict; rc 0 holds, 1 refused, 2 no base
  local base
  base=$(git merge-base origin/main HEAD 2>/dev/null) || { echo "no merge base with origin/main"; return 2; }
  CLAIM_HEAD=$(git rev-parse HEAD) PYTHONPATH=tests/hastub \
    python3 tests/env_drift.py --claims-only "$base"
}

# The remedy each refusal names, keyed on what env_drift printed: the two
# refusals want opposite repairs, so one fixed hint is wrong for one of them.
claims_remedy() { # env_drift output file
  local base; base=$(git merge-base origin/main HEAD 2>/dev/null)
  case "$(cat "$1")" in
    *"INHERITED CLAIMS"*) echo "run \`python3 tests/env_drift.py --drop-inherited $base\` and commit what it empties, the commit claims-autofix would push" ;;
    *"RECORD PR CLAIMS"*) echo "restore both claim files to $base's content: this branch claims nothing" ;;
    *) echo "run \`python3 tests/env_drift.py --claims-only $base\` for the whole refusal" ;;
  esac
}

# Which scripts this machine may record for the closure check. Python lanes
# record through `sys.addaudithook`, so any platform is sound for them; a node
# recording on a machine without strace is not the recording CI compares, and
# ci-autofix.md forbids it replacing a Linux one, so it is left to CI. A
# script the EXCLUSIVE lease guards (`gate_lock.py needs-lease` answers `lease`:
# stress.py and harness_headers.py, which measure the machine) is left to CI
# too: a push is no place to take a lease another seat holds. A `slot` answer
# is NOT deferred -- this run already holds a slot (step 1b), so the recording
# runs inside it (R10-PREPR-CAP, #2267).
# Every unescaped backtick inside a double-quoted string, as `file:line: text`.
# In double quotes a bare backtick is a command substitution, so a label meant to
# print `slot` runs it (prepr.sh line 1738, #2267). Single quotes, comments and
# heredocs with a QUOTED or escaped delimiter are skipped; an unquoted heredoc body
# is double-quoted text, so a bare backtick there is reported too; $( ) opens a
# fresh quoting context.
dq_backticks() {
  python3 - "$@" <<'PY'
import re, sys
for path in sys.argv[1:]:
    stack, hd = ['u'], None
    for n, line in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        if hd:
            if line.strip() == hd[0]: hd = None
            elif hd[1]:   # an unquoted delimiter: the body is double-quoted text
                j = 0
                while j < len(line):
                    if line[j] == '\\': j += 1
                    elif line[j] == '`': print(f"{path}:{n}: {line.strip()[:150]}"); break
                    j += 1
            continue
        i, seen = 0, False
        while i < len(line):
            c, m = line[i], stack[-1]
            if m == 's':
                if c == "'": stack.pop()
            elif m == 'd':
                if c == '\\': i += 1
                elif c == '"': stack.pop()
                elif c == '`' and not seen: print(f"{path}:{n}: {line.strip()[:150]}"); seen = True
                elif c == '$' and line[i+1:i+2] == '(': stack.append('u'); i += 1
            else:
                if c == '\\': i += 1
                elif c in "'\"": stack.append('s' if c == "'" else 'd')
                elif c == '#' and (i == 0 or line[i-1] in ' \t;'): break
                elif c == '$' and line[i+1:i+2] == '(': stack.append('u'); i += 1
                elif c == ')' and len(stack) > 1: stack.pop()
                elif line[i:i+2] == '<<' and line[i:i+3] != '<<<':
                    mm = re.match(r"<<-?\s*(\\?)(['\"]?)([A-Za-z_]\w*)\2", line[i:])
                    if mm: hd = (mm.group(3), not (mm.group(1) or mm.group(2)))
            i += 1
PY
}

closure_lane() { # script, strace present (1 or 0)
  local one; one=$(mktemp)
  printf '%s\n' "$1" > "$one"
  if [ "$(python3 tests/gate_lock.py needs-lease "$one" 2>/dev/null)" = lease ]; then
    rm -f "$one"; echo needs-lease; return
  fi
  rm -f "$one"
  case "$1" in
    *.mjs|*.js) if [ "$2" = 1 ]; then echo record; else echo node-needs-linux; fi ;;
    *) echo record ;;
  esac
}

# The closures recorder's interpreter, resolved deliberately. WHY THIS EXISTS.
# derive_closures.sh records under `${PYTHON:-python3}`, the first python3 on
# PATH. On a seat whose PATH still resolves to pyenv 3.11 that interpreter
# cannot parse the tree -- the nested same-quote f-string in tests/entities.py
# is 3.12 syntax -- so the recording dies at compile, and step 6b refuses it
# as "failed while being recorded ... fix the script first": advice pointed at
# the wrong artifact, and R9-FR-3 and R9-WEB-5 each lost a full prepr pass to
# exactly that. The interpreter a recording runs under is a property of the
# recording, not of the shell it inherits (#1091/#1099/#1095 are the same
# class at the mypy census, where an unpinned interpreter fails rather than
# measuring), so it is resolved here, in one place, in this order:
#
#   1. $HPO_RECORDER_PYTHON -- an override in the style of HPO_TYPING_PYTHON.
#      CHECKED, never trusted and never skipped past: an override that cannot
#      parse the tree refuses the run, because a seat that named one asked for
#      it by name and silently recording under something else is the defect.
#   2. the seat venv tools/audit/seat/seat_venv.sh builds, whose pins are what
#      the recorded scripts import, at $HPO_STATE_DIR/venv-ci/bin/python3.
#   3. the ambient python3 -- the adaptation, not the default: a candidate is
#      kept only if it parses the tree, so a seat already running under a good
#      interpreter gets the recording it always got, byte-unchanged.
#
# None of those parsing the tree is a refusal naming the build command, before
# anything is recorded. A recording taken under an interpreter that cannot
# parse the tree is not a shorter recording but a wrong one, and the refusal
# a truncated recording produces ("fix the script first") is worse than none.
recorder_parses() { # candidate interpreter -> rc 0 when it parses every source the recorder may run or import
  "$1" - <<'PY' 2>/dev/null
import ast, pathlib, sys
bad = 0
for p in [*sorted(pathlib.Path("tests").glob("*.py")),
          *sorted(pathlib.Path("custom_components").rglob("*.py"))]:
    try:
        ast.parse(p.read_text(), filename=str(p))
    except SyntaxError:
        bad += 1
sys.exit(1 if bad else 0)
PY
}
# One prepr resolves the interpreter once (V148): `recorder_parses` costs ~5 s, and
# step 6a and step 6c's `copies_line` both ask. The main flow sets
# PREPR_RECORDER_CACHE to a file; a command substitution cannot share a variable,
# a file it can. Unset (every self-test fixture), each call resolves afresh.
recorder_python() { # -> the interpreter on stdout; rc 1 with the remedy when none parses
  local cache=${PREPR_RECORDER_CACHE:-} out r
  if [ -n "$cache" ] && [ -s "$cache" ]; then
    printf '%s\n' "$(tail -n +2 "$cache")"; return "$(head -n 1 "$cache")"
  fi
  out=$(recorder_python_resolve); r=$?
  [ -z "$cache" ] || printf '%s\n%s\n' "$r" "$out" > "$cache"
  printf '%s\n' "$out"; return "$r"
}
recorder_python_resolve() { # the uncached resolution
  local c state=${HPO_STATE_DIR:-$HOME/.local/state/hpo}
  if [ -n "${HPO_RECORDER_PYTHON:-}" ]; then
    if recorder_parses "$HPO_RECORDER_PYTHON"; then
      printf '%s\n' "$HPO_RECORDER_PYTHON"; return 0
    fi
    echo "\$HPO_RECORDER_PYTHON=$HPO_RECORDER_PYTHON cannot parse the tree -- point it at one that can or unset it, or build the seat venv: tools/audit/seat/seat_venv.sh"
    return 1
  fi
  for c in "$state/venv-ci/bin/python3" "python3"; do
    command -v "$c" >/dev/null 2>&1 || continue
    if recorder_parses "$c"; then printf '%s\n' "$c"; return 0; fi
  done
  echo "no interpreter that parses the tree was found (tried the seat venv at $state/venv-ci/bin/python3 and the ambient python3) -- build the seat venv: tools/audit/seat/seat_venv.sh"
  return 1
}

# The verdict over a directory of `--record-only` recordings. A recording's
# own `rc` is read from its JSON, as `closure.py merge` reads it for
# `skip-failed-recording`: derive_closures.sh echoes the recording WRAPPER's
# status, which is 0 when the script under it died (the #1591 review's G).
# A failed recording is refused as that, never as UNDER-SCOPED, whose remedy
# (re-derive) ci-autofix.md says records the same truncation.
closures_verdict() { # recording dir; prints one detail line; rc 0 covered, 1 refused
  local failed out
  failed=$(python3 - "$1" <<'PY'
import json, pathlib, sys
for p in sorted(pathlib.Path(sys.argv[1]).glob("*.json")):
    rec = json.loads(p.read_text())
    if rec.get("rc", 1) != 0:
        print(f"{rec.get('script', p.stem)} (exit {rec.get('rc')})")
PY
) || { echo "the recordings could not be read"; return 1; }
  if [ -n "$failed" ]; then
    echo "failed while being recorded: $(echo $failed) -- fix the script first; a re-derive would record the same truncation"
    return 1
  fi
  out=$(PYTHONPATH=tests/hastub python3 tests/closure.py check --in-dir "$1" --partial 2>&1) && {
    echo "scoped recordings are covered"; return 0; }
  echo "$(grep -m1 'UNDER-SCOPED\|NOT A FILE' <<< "$out") -- $(python3 tools/pr/ci_predict.py --closure-remedy <<< "$out")"
  return 1
}

# Step 6d's whole body: tools/pr/ci_predict.py over the three-dot diff. Its
# default arms read the diff statically; the fifth argument adds the gated
# arms (`GATED_ARMS`), which run code: a changed file's own self-test a gate
# script runs (SELF-TEST READS), every program of each restoring job the diff
# keys (GRADER, its jobs side by side), each instrument-self-tests step the
# diff keys (STEP REPLAY, bounded by HPO_STEP_REPLAY_BUDGET_S, the rest left
# to CI) and SELFTEST SCOPE. It costs seconds only on a diff keying none of
# them: one the gate cannot scope runs GRADER's slowest job for minutes, which
# dev/audit/rca/open_prepr_6d.sh times at one head (R10-RCA-OPEN-PREPR-SLOW,
# C4). Step 6b's recordings are left to CI under the owner's heavy-scripts
# rule (2026-10-07). It predicts `closures`'s
# UNDER-SCOPED and INERT READS, entities' unclassified file and
# a STALE PIN the diff itself stales (a stale pin main carries only warns),
# which R9-RO-11's pre-study measured reddening this round's fix heads after
# the handoff while the autofix jobs repaired none of them; those refuse. For
# INERT READS that premise lapsed (#2049, #2129: the bot now repairs it after a
# red run), and it still refuses because the bot's repair lands on the
# reviewed head; `ci_predict.py --apply-inert` is the pre-push repair. The
# `mutation` sites the diff adds are a WARNING, never a refusal: ci-autofix.md
# has `mutation-autofix` pin them after the push, so the step lists them into
# a file and step 7's `unpinned_line` asks the body for each one's disposition.
# Every PREDICT line prints above the step line; the step line is the last.
predict_line() { # base ref, [file the unpinned site keys are written to], [body file], [one arm to run], [record]; rc 0 none, 1 predicted, 3 skipped
  local out r only="" rec=""
  if [ ! -f tools/pr/ci_predict.py ]; then
    echo "tools/pr/ci_predict.py is not in this tree"; return 3
  fi
  local bf=""; [ -n "${3:-}" ] && [ -f "$3" ] && bf=$3   # pr-contract's carry check, when a body exists
  [ -n "${4:-}" ] && only="--only $4"   # a caller that needs one arm's answer, not every arm's
  [ -n "${5:-}" ] && rec="--record-self-tests"   # 6d itself: the gated arms, which run code (`GATED_ARMS`, above)
  # shellcheck disable=SC2086 # $only is empty or exactly "--only <arm>"; $rec is empty or one flag
  out=$(PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base "$1" ${bf:+--body "$bf"} $only $rec 2>&1); r=$?
  [ -n "${2:-}" ] && printf '%s\n' "$out" \
    | sed -nE 's/^PREDICT tests \/ mutation +ADDED UNPINNED ([^ ]+ [A-Z_]+(\*[0-9]+)?): .*/\1/p' > "$2"
  case "$r" in
    0|1) printf '%s\n' "$out" | grep '^PREDICT' | sed 's/^/           /' >&2
         printf '%s\n' "$out" | tail -1; return "$r" ;;
    *) echo "the predictor did not run: $(printf '%s\n' "$out" | tail -1)"; return 1 ;;
  esac
}

# Step 7d's whole body: every unpinned site step 6d listed has a line under
# `## Unpinned sites` naming it by its `file:line KIND` key (`*N` when one line
# holds N mutants of the operator), with its disposition (pinned by
# `mutation-autofix`, a value check, or a written triage). A key matches whole:
# `f.py:12 CONST` is not named by `f.py:12 CONST_X`. rc 3 when no site is owed,
# so a body that adds none needs no section. Rule A (P-R11-MUTATION-VACUOUS)
# refuses a sentence saying a site in/from/inside `f` was deleted while the head
# still draws a changed-line mutant in `f`; rule B refuses "pinned by
# mutation-autofix" for the one drawn site of a function the body records as
# equivalent or all-surviving. Each prints its repair.
unpinned_line() { # body, site-key file; rc 0 disposed, 1 refused, 3 none owed
  local sec missing n near whole why='' top rule sites
  # One function, so a harness that extracts it whole still runs it.
  whole='{ s = $0; while ((i = index(s, k)) > 0) {
      b = (i == 1) ? "" : substr(s, i - 1, 1); a = substr(s, i + length(k), 1)
      if (b !~ /[A-Za-z0-9_.\/-]/ && a !~ /[A-Za-z0-9_*]/) { f = 1; exit }
      s = substr(s, i + 1) } } END { exit !f }'
  n=$(grep -c . "$2" 2>/dev/null); n=${n:-0}
  if [ "$n" -eq 0 ]; then echo "the diff adds no unpinned mutation site"; return 3; fi
  sec=$(awk '/^## /{on=($0 ~ /^## Unpinned sites[[:space:]]*$/)} on' "$1")
  if [ -z "$sec" ]; then
    near=$(grep -im1 '^## *unpinned' "$1")
    echo "$n unpinned site(s) the diff adds and no section headed exactly \`## Unpinned sites\`${near:+ (found \`$near\`)} -- give each its key and disposition"
    return 1
  fi
  missing=$(while read -r k; do awk -v k="$k" "$whole" <<<"$sec" || printf '%s; ' "$k"; done < "$2")
  [ -n "$missing" ] && why="\`## Unpinned sites\` omits: ${missing%; }"
  top=$(git rev-parse --show-toplevel 2>/dev/null)
  # Each drawn site with its enclosing `def` (empty off a readable .py file): key, file, function.
  sites=$(while IFS= read -r k; do
      [ -n "$k" ] || continue
      f=${k%%:*}; l=${k#*:}; l=${l%% *}; case "$f" in (*.py) ;; (*) f='';; esac
      [ -z "$f" ] || [ -f "$f" ] || { [ -f "$top/$f" ] && f="$top/$f"; } || f=''  # absolute, or relative to toplevel
      printf '%s\t%s\t%s\n' "$k" "$f" "$l"
    done < "$2" | awk -F'\t' '
      function encl(f, l,   n, ln, name) { name = ""; n = 0
        while ((getline ln < f) > 0) { if (++n > l) break
          if (match(ln, /^[ \t]*(async[ \t]+)?def[ \t]+[A-Za-z_][A-Za-z0-9_]*/)) { name = substr(ln, RSTART, RLENGTH); sub(/^.*def[ \t]+/, "", name) } }
        close(f); return name }
      { print $1 "\t" $2 "\t" (($2 != "" && $3 ~ /^[0-9]+$/) ? encl($2, $3) : "") }')
  # Rule A: body line (outside fences) "in|from|inside `f`" + deleted/removed/no longer exists, where
  # `f` is a drawn site's file (whole, or a trailing path) or the function enclosing it (RCA 6.1).
  rule=$(awk -v sites="$sites" 'BEGIN { nk = split(sites, S, "\n"); for (i = 1; i <= nk; i++) { split(S[i], x, "\t"); K[i] = x[1]; F[i] = x[3] } }
    /^[[:space:]]*(```|~~~)/ { fence = !fence; next }
    fence { next }
    tolower($0) !~ /deleted|removed|no longer exists/ { next }
    { o = $0; s = tolower(o)
      while (match(s, /(^|[^a-z])(in|from|inside) ?`[^`]+`/)) {
        t = substr(o, RSTART, RLENGTH); s = substr(s, RSTART + RLENGTH); o = substr(o, RSTART + RLENGTH)
        sub(/^[^`]*`/, "", t); sub(/`$/, "", t); sub(/:[0-9]+$/, "", t)
        for (i = 1; i <= nk; i++) { p = K[i]; sub(/ .*/, "", p); sub(/:[0-9]+$/, "", p)
          if (t != "" && (p == t || F[i] == t || (length(p) > length(t) && substr(p, length(p) - length(t)) == "/" t)))
            out = out (out ? ", " : "") K[i] }
        if (out) { printf "rule A: %s\n", out " -- body says a site in `" t "` was deleted: " $0; out = "" } } }' "$1")
  if [ -n "$rule" ]; then
    while IFS= read -r k; do why="${why:+$why; }${k} -- repair: delete the site, or give it a killing check or a \`survivor_triage\`"; done <<<"$rule"
  fi
  # Rule B: the one drawn site of a function the body records as equivalent / all-surviving.
  rule=$(awk -F'\t' '$3 != "" { k = $1; sub(/ .*/, "", k); cnt[$2 SUBSEP $3]++; fn[++n] = $3; file[n] = $2; kk[n] = k }
      END { for (i = 1; i <= n; i++) if (cnt[file[i] SUBSEP fn[i]] == 1) print kk[i] "\t" fn[i] }' <<<"$sites")
  while IFS=$'\t' read -r k name; do
    [ -n "$k" ] || continue
    awk -v k="$k" "$whole" <<<"$(grep -F -- "$k" <<<"$sec" | grep -i 'pinned by `\?mutation-autofix')" || continue
    awk -v nm="$name" '/^## /{on=($0 ~ /^## Unpinned sites[[:space:]]*$/)} !on && (index($0, "`" nm "`") || index($0, nm "(")) && tolower($0) ~ /equivalent|surviv/ { f = 1 } END { exit !f }' "$1" || continue
    why="${why:+$why; }rule B: $k is the one drawn site of \`$name\`, which the body records as equivalent or surviving, yet is \"pinned by mutation-autofix\" -- repair: delete the site, or give it a killing check or a \`survivor_triage\`"
  done <<<"$rule"
  if [ -n "$why" ]; then echo "$why"; return 1; fi
  echo "\`## Unpinned sites\` disposes of all $n site(s) step 6d listed"
}

# `--fill-red`'s whole body (triage s6-batch8 P67). An unpinned site is a red
# `mutation` by construction (`body_line` feeds it), and 5 of 28 opens bounced
# on "check `mutation` is red and `## Red checks` does not name it", a median
# 49 min each. The red is derived exactly, so it is written, not asked for:
# one line, only when a site is listed and the section lacks the name
# (policy_lint's own test, a substring). The line names the check's full
# name, `tests / mutation`: pr-contract matches the red it reads in the head's
# history by that name, so a bare `mutation` passes prepr and is refused there
# (#4116 at e80285823c). Nothing else is ever written.
fill_red() { # body file, site-key file, head sha; rc 0 wrote the line, 3 nothing written, 1 failed
  local n sec t
  n=$(grep -c . "$2" 2>/dev/null); n=${n:-0}
  [ "$n" -gt 0 ] || { echo "the diff adds no unpinned mutation site; nothing written"; return 3; }
  grep -q '^## Red checks[[:space:]]*$' "$1" || { echo "no \`## Red checks\` section; nothing written"; return 3; }
  sec=$(awk '/^## /{on=($0 ~ /^## Red checks[[:space:]]*$/); next} on' "$1")
  case "$sec" in *'tests / mutation'*) echo "\`## Red checks\` already names tests / mutation; nothing written"; return 3 ;; esac
  t=$(mktemp)
  awk -v L="- \`tests / mutation\` at ${3:0:12}: red by construction on the $n site(s) under \`## Unpinned sites\`; mutation-autofix pins killed sites after the push." '
    function out(  i, last, w) {
      for (i = 1; i <= k; i++) if (b[i] ~ /[^[:space:]]/) { last = i; w = w b[i] }
      gsub(/[`.[:space:]]/, "", w)
      if (tolower(w) == "none") last = 0
      for (i = 1; i <= last; i++) print b[i]
      if (!last) print ""
      print L; print ""; k = 0
    }
    /^## / { if (on) out(); on = ($0 ~ /^## Red checks[[:space:]]*$/); print; next }
    on { b[++k] = $0; next }
    { print }
    END { if (on) out() }' "$1" > "$t" && mv -f "$t" "$1" \
    || { rm -f "$t"; echo "the body could not be rewritten; nothing written"; return 1; }
  echo "wrote \`tests / mutation\` under \`## Red checks\` for $n unpinned site(s)"
}

# Steps 6a and 6b whole, as the lines the step prints: the step is `step
# <name> $? <line>` over these, so `--self-test` drives the decisions the
# step makes rather than a copy of them (the #1591 review: 10 of 12 mutants
# of the call sites survived a self-test that drove only `closure_lane`).
claims_line() { # rc 0 holds, 1 refused
  local out r; out=$(mktemp)
  claims_check >"$out" 2>&1; r=$?
  if [ "$r" -eq 0 ]; then tail -1 "$out"
  else echo "$(grep -m1 -E '[A-Z]{4}' "$out") -- $(claims_remedy "$out")"; r=1; fi
  rm -f "$out"; return "$r"
}

# Off Linux the scoped recordings are CI's job, not the handoff's. Its
# required `closures` context records them, and `closures-autofix` commits the
# recording for an UNDER-SCOPED run; a local recording here buys only the
# round trip that bot commit then costs (a GITHUB_TOKEN head runs no
# `pull_request` event, so the required contexts stay absent and the train
# recarries it). A lane that needs a first-green head, so no bot commit at
# all, sets PREPR_RECORD_CLOSURES=1 and records here anyway. Linux is
# unchanged: every decision the step made before this predicate stands.
closures_records_here() { # rc 0 record scoped closures on this machine, 1 leave them to CI
  [ "${PREPR_RECORD_CLOSURES:-}" = 1 ] && return 0
  case "$(uname -s 2>/dev/null)" in Linux*) return 0 ;; esac
  return 1
}

# The recorder is `derive_closures.sh` unless PREPR_RECORD names another one
# taking the same arguments, which only `--self-test` does. rc 3 is a skip.
closures_line() { # merge base; rc 0 covered, 1 refused, 3 skipped
  local cw kind s v left="" strace=0 r=0 rp=""
  cw=$(mktemp -d)
  if git diff --no-renames --name-only "$1"...HEAD > "$cw/changed.txt"; then
    python3 tests/closure.py affected --files-from "$cw/changed.txt" --workdir "$cw/aff" >/dev/null 2>&1
    kind=$(cat "$cw/aff/affected.case" 2>/dev/null)
  else
    kind=""
  fi
  case "$kind" in
    skip) echo "the diff reaches no selectable script's closure"; r=3 ;;
    full) echo "the diff cannot be scoped, so CI re-records every closure; a full derive here is forbidden"; r=3 ;;
    scoped)
      command -v strace >/dev/null && strace=1
      # R1 (the round-9 merge-path pre-study): the recordable subset goes to
      # the recorder as ONE --scripts-from lane run, which shards it across
      # lanes (bounded: four heavy slots on this box) instead of paying the
      # serial SUM of a --single per script. The per-script decisions below --
      # which recordings this machine takes and which are left to CI -- are
      # unchanged, and the recordings are the same recordings.
      : > "$cw/record.txt"
      while read -r s; do
        [ -n "$s" ] || continue
        if [ "$(closure_lane "$s" "$strace")" != record ]; then left="$left $s"; continue; fi
        printf '%s\n' "$s" >> "$cw/record.txt"
      done < "$cw/aff/affected.scripts"
      rp=""
      # Resolved only when this machine will actually record something, so a
      # diff whose recordings are all left to CI owes no interpreter (and
      # `closure_lane` above still ran on the ambient python3 it always did).
      # `closures_records_here` is the second half of that condition: off Linux
      # the scoped recordings are CI's unless PREPR_RECORD_CLOSURES names a
      # lane that needs a first-green head.
      if [ -s "$cw/record.txt" ] && closures_records_here; then
        rp=$(recorder_python) || { echo "$rp"; r=1; }
      fi
      if [ "$r" -ne 1 ] && [ -n "$rp" ]; then
        # THE RECORDER DIES WITH THE PREPR (`heavy_run` below): `$$` stays
        # the top-level prepr inside this function's job, and `closures_step`
        # keeps the prepr's own signal traps prompt.
        heavy_run "$cw/derive.out" env GOLDEN_REF=origin/main PYTHON="$rp" ${PREPR_RECORD:-./tests/derive_closures.sh} \
          --scripts-from "$cw/record.txt" --record-only --out-dir "$cw/rec"
      fi
      if [ "$r" -eq 1 ]; then : # the interpreter refusal is already printed
      elif [ ! -d "$cw/rec" ]; then
        if closures_records_here; then
          echo "nothing scoped can be recorded on this machine; left to CI:$left"
        else
          echo "the scoped recordings are left to CI: its required \`closures\` context records them and \`closures-autofix\` commits the recording; set PREPR_RECORD_CLOSURES=1 to record them locally on this non-Linux seat (a lane that needs a first-green head)"
        fi
        r=3
      else
        v=$(closures_verdict "$cw/rec"); r=$?
        echo "$v${left:+; left to CI:$left}"
      fi ;;
    *) echo "closure.py affected derived no case from $1...HEAD"; r=1 ;;
  esac
  rm -rf "$cw"; return "$r"
}

# rc 0 when `closures_line` would run the recorder, i.e. the slot is owed.
closures_owes_slot() { # merge base
  local cw k r=1
  closures_records_here || return 1
  cw=$(mktemp -d)
  if git diff --no-renames --name-only "$1"...HEAD > "$cw/changed.txt" \
     && python3 tests/closure.py affected --files-from "$cw/changed.txt" --workdir "$cw/aff" >/dev/null 2>&1; then
    k=$(cat "$cw/aff/affected.case" 2>/dev/null)
    [ "$k" = scoped ] && [ -s "$cw/aff/affected.scripts" ] && r=0
  fi
  rm -rf "$cw"; return "$r"
}

# Step 6b runs `closures_line` as a job the prepr `wait`s on, never inside
# `$(...)`: a trapped signal ends that `wait` at once, where the prepr would
# defer its own TERM trap until a command substitution's recorder finished --
# 20 minutes and more. The line is read back from a file once the job ends.
closures_step() { # merge base; sets CLOSURES_LINE, returns closures_line's rc
  local out r
  out=$(mktemp)
  closures_line "$1" > "$out" & wait "$!"; r=$?
  CLOSURES_LINE=$(cat "$out"); rm -f "$out"; return "$r"
}

# THE HEAVY STEP DIES WITH THE PREPR. A stopped prepr used to leave
# derive_closures.sh reparented to launchd and running to completion -- two
# such orphans ran 20 and 38 minutes on 2026-10-20, and they fed the box's
# load -- and steps 3 to 3h ran in the foreground, where bash defers a TERM
# trap until the command exits and a KILL leaves it running: the 3h
# self-test and the 3a mutants drive run minutes (R10-PREPR-CAP, carried from
# #2528). So every heavy command runs here: in its own process group
# (`set -m`), `wait`ed on, so a trapped signal ends the wait at once, and a
# watchdog reaps that group once the prepr (`$$`) is gone -- a KILL, a TERM
# to the prepr alone and a signal to its group all end it. The log is
# appended, so a chain of two commands shares one.
heavy_run() { # log file, command... -> the command's rc
  local log=$1 hpid wpid r m=""
  shift
  case $- in *m*) m=1 ;; esac
  set -m
  "$@" >>"$log" 2>&1 & hpid=$!
  ( while kill -0 "$$" 2>/dev/null; do sleep 1; done
    kill -TERM -- -"$hpid" 2>/dev/null ) & wpid=$!
  wait "$hpid"; r=$?
  kill "$wpid" 2>/dev/null; wait "$wpid" 2>/dev/null
  [ -n "$m" ] || set +m
  return "$r"
}

# The signals bash does not already turn into an exit do so, so the EXIT trap
# runs on them (step 1b's slot release) and a `wait` they interrupt ends here.
exit_on_signals() { trap 'exit 130' INT; trap 'exit 143' TERM; trap 'exit 129' HUP; }

# Step 7's body check, and the path list the `## Approval` gate is keyed on.
# Same argument as `figures_check` above: the step calls these, so `--self-test`
# drives the code the step runs rather than a second copy of the command.
#
# WHY THE PATHS ARE PASSED AT ALL. `checkPrBody` requires a `## Approval`
# heading when the change is a policy change, and since R3-D11-03 that is keyed
# on the DIFF, not on the title -- a title is written by the same seat the
# section exists to constrain, so a one-word title change switched the
# requirement off. `pr-contract` passes `--paths-file`; this script passed
# `--pr-body`, `--head` and `--title` and nothing else, so `policyPaths` was
# empty on every branch and the requirement could not fire here at all. That is
# not a check that disagreed with CI: it is a check that reported `ok` on the
# one question it had no input for. #1053 is the cost -- the body passed this
# script, the push went out, and `pr-contract` refused it with "no `## Approval`
# section, and this diff touches `docs/HANDOVER.md`".
#
# THREE-DOT, AND `--no-renames`, FOR CI'S OWN TWO REASONS. `$BASE` is the merge
# base, so `"$BASE"...HEAD` names what the BRANCH changed; a two-dot diff
# against `origin/main` attributes main's own newer commits to the branch and
# would demand `## Approval` for a policy file the branch never touched. And a
# rename is reported by its DESTINATION only, so `--no-renames` is what keeps
# moving `CLAUDE.md` to `RENAMED.md` inside the gate rather than outside it.
#
# FAIL CLOSED, AND THE LOAD-BEARING KEY IS THE RETURN CODE. A range that does
# not resolve makes this return non-zero and the caller refuses instead of
# running the check: `policy_lint.mjs` refuses an empty `--paths-file` for the
# same reason, because an empty list reads as "touches no policy file", which is
# the fail-open the keying exists to close. A seat in a shallow clone must not be
# told its body is clean when nothing looked.
#
# THE ABSENCE OF THE FILE IS THE SECOND KEY, and it is deliberate rather than
# incidental. Writing straight to `$2` would truncate it before `git` ran, so a
# failed derivation left a 0-BYTE FILE behind -- measured at rc=128 with the file
# present, by the #1054 review. Nothing in this script keyed on the file, so that
# was harmless the day it was written and exactly the shape that stops being
# harmless later: a caller added afterwards, reading the list because it is
# there, would satisfy every assertion below while reading an empty diff as
# "touches no policy file". Writing through `.part` and renaming only on success
# makes both keys agree. If a later edit drops the rename, the return code is
# still the one a caller must read.
#
# THE CLEANUP IS UNCONDITIONAL, AND THAT IS THE #1054 REVIEW'S FINDING. The
# first form cleaned up only on the redirect's failure, so a failing `mv` left
# `.part` behind -- and the caller's cleanup names `$2`, not `$2.part`, so
# nothing removed it. 138 bytes, on a path that needs `mv` to fail. Removing it
# here rather than adding a word to the caller is the point: the function owns
# the temp file it invents, under every outcome, and no caller has to know the
# name exists. `rm` runs after `$?` is captured so it cannot overwrite the
# status being returned.
diff_paths() { # merge base, out file
  local rc
  git diff --no-renames --name-only "$1"...HEAD > "$2.part" 2>/dev/null \
    && mv -f "$2.part" "$2"
  rc=$?
  rm -f "$2.part"
  return "$rc"
}

body_check() { # body file, head sha, title, paths file, red names...
  # The red names ride the SAME flags CI's pr-contract job passes: one `--red`
  # per name, never a comma-joined value, so a check name containing a comma
  # reaches `## Red checks` whole (policy_lint splits only a LONE `--red`
  # value). Step 7's `body_line` passes `budget-raise-gate` when the diff
  # raises a budget leaf; step 7c passes every red the branch's pushed
  # commits carry -- one implementation, `policy_lint.mjs --pr-body`, decides
  # whether the body answers a red in both callers.
  # The paths the base already had go along as `--existing-file`, the list
  # pr-contract derives with `--diff-filter=a`: without it policy_lint counts
  # every delivery row, the pull request's own new row included, as a touch of
  # what `delivery-status` reads, and refuses a main-graded red CI exempts
  # (#2028). No resolvable BASE, no list: the stricter reading stands.
  local args=(--pr-body "$1" --head "$2" --title "$3" --paths-file "$4") n rc
  local ex=/tmp/prepr-existing.$$
  shift 4
  for n in "$@"; do args+=(--red "$n"); done
  if [ -n "${BASE:-}" ] && git diff --no-renames --name-only --diff-filter=a "$BASE"...HEAD > "$ex" 2>/dev/null; then
    args+=(--existing-file "$ex")
  fi
  # The base too, so a raise whose body has no `## Raise justification` is
  # refused here (policy_lint's raise arm reads the diff with the gate's own
  # raises_between), and at body_push.sh's --body-check, not first at the train.
  [ -n "${BASE:-}" ] && args+=(--base "$BASE")
  # The required set a red is judged against (owner ruling tvofi 2026-11-07):
  # policy_lint reads it live through `merge_train.py owed-reds` unless
  # PREPR_REQUIRED_FILE names it -- the self-test's, so no fixture reads a ruleset.
  [ -n "${PREPR_REQUIRED_FILE:-}" ] && args+=(--required-file "$PREPR_REQUIRED_FILE")
  if test -f .claude/workflows/policy_lint.mjs; then node .claude/workflows/policy_lint.mjs "${args[@]}"; else node tools/policy/policy_lint.mjs "${args[@]}"; fi  # never-empty: args starts with the literal --pr-body list
  rc=$?
  rm -f "$ex"
  return "$rc"
}

# --body-check's body-text privacy arm (P317): the comment/review gate's own
# `body_refusal` (ref_privacy.py body-lines), so a host path in a PR body is
# refused at the handoff, not first at review_packet.py's backstop.
body_privacy_line() { # body file -> one line; rc 0 nothing refused, 1 refused
  local out
  out=$(python3 -I tools/audit/seat/ref_privacy.py body-lines "$1" 2>&1) && { echo "no host identity in the body"; return 0; }
  printf '%s' "$out"; return 1
}

# --- the predicted head reds (#1951, R9-FR-12) ---------------------------------
# WHY THIS EXISTS. Every root-cause-unanswered block of the v6.7.16 window named
# a red standing at the reviewed head, and step 7c reads only commits already
# pushed, so it cannot see the first red the handoff push itself produces. Two
# of those reds are functions of the diff alone and are predicted here, before
# that push (pre-study R9-FR-1 round 2, section 3).
#
# THE BUDGET RED IS THE BASE'S GATE, RUN OFFLINE. `budget-raise-gate.yml`
# restores `.claude/workflows/*.py` from the base and runs `gate()`, which is
# red on any raise until the owner approves at the head. So the base's copy of
# budget_raise_gate.py is loaded and its own `gate()` run with the review read
# replaced by a refusal: the enumeration, the schema and `file_raises` are the
# gate's, never copied here, and no network is reached. Its `__file__` is this
# tree's path, so its `tests/layout.py` import is the head's, as in CI. A raise
# feeds one extra `--red budget-raise-gate` to `body_check`: the same body check
# pr-contract runs, fed one more name. A base without the gate, or a gate
# without `gate()`, is a skip; an answer that does not parse is a refusal,
# because a gate that ran and was not read is not a gate that found nothing.
raise_red() { # merge base, head -> one line; rc 0 no raise, 4 raised, 3 skipped, 1 unread
  local src out r n total
  src=$(mktemp)
  if git show "$1:.claude/workflows/budget_raise_gate.py" >"$src" 2>/dev/null \
     || git show "$1:tools/policy/budget_raise_gate.py" >"$src" 2>/dev/null; then
    :
  else
    rm -f "$src"
    echo "the merge base carries no budget_raise_gate.py, so no budget raise was predicted"
    return 3
  fi
  if [ -f "$PWD/tools/policy/budget_raise_gate.py" ]; then brg_home=$PWD/tools/policy/budget_raise_gate.py
  else brg_home=$PWD/.claude/workflows/budget_raise_gate.py; fi
  out=$(python3 -I - "$src" "$1" "$2" "$brg_home" 2>&1 <<'PY'
import sys, types
src, base, head, home = sys.argv[1:]
m = types.ModuleType("budget_raise_gate")
m.__file__ = home
sys.modules[m.__name__] = m
exec(compile(open(src).read(), f"{base[:12]}:.claude/workflows/budget_raise_gate.py", "exec"), m.__dict__)
for name in ("gate", "_reviews", "_mandate"):
    if not callable(getattr(m, name, None)):
        print(f"SKIP the merge base's budget_raise_gate.py has no {name}()")
        sys.exit(3)
def offline(*_a):
    raise RuntimeError("offline: prepr.sh never reads a review")
m._reviews = m._mandate = offline
sys.exit(m.gate(base, head, "0", "offline/offline"))
PY
); r=$?
  rm -f "$src"
  if [ "$r" -eq 3 ] && [ "${out#SKIP }" != "$out" ]; then echo "${out#SKIP }, so no budget raise was predicted"; return 3; fi
  total=$(printf '%s\n' "$out" | sed -n 's/^RESULT budget_raises=\([0-9][0-9]*\) count$/\1/p')
  n=$(printf '%s\n' "$out" | grep -c '^RAISE ')
  if [ -z "$total" ] || [ "$total" != "$n" ]; then
    echo "the base's budget_raise_gate.py answered without a readable RESULT line ($(printf '%s\n' "$out" | tail -1)), so the raises are UNREAD"
    return 1
  fi
  if [ "$n" -eq 0 ]; then echo "no budget leaf raised over $(git rev-parse --short "$1")...$(git rev-parse --short "$2")"; return 0; fi
  echo "$n budget raise(s), budget-raise-gate red until tvofi approves at the head: $(printf '%s\n' "$out" | sed -n 's/^RAISE //p' | head -1)"
  return 4
}

# The one line a refused body check is reported by: the red gate's own
# sentence when a red went unnamed, else the first ERROR policy_lint printed,
# else its count line. The count alone (`PR-BODY: N error(s)`) names no
# ground, and step 7 appends its budget verdict to it, so three refusals for a
# prose `## Friction` line read as a budget refusal (R10-FLY-BUDGET-LEAF).
body_refusal() { # policy_lint output file -> one line
  local l
  l=$(grep -m1 'does not name it' "$1") || l=$(grep -m1 'ERROR' "$1") || l=$(tail -1 "$1")
  printf '%s (%s error line(s) in all)' "${l#"${l%%[! ]*}"}" "$(grep -c 'ERROR' "$1")"
}

# Step 7's whole body: the predicted budget red, then the body check fed it.
# rc 0 the body answers, 1 refused.
#
# AN UNPINNED SITE STEP 6D LISTED IS A RED `mutation` (R10-PREPR-UNPINNED-RED,
# found on #2435): `mutation` fails on a mutant no pin kills, and the autofix
# job may pin it only after the push, so the reviewed head carries that red.
# The optional seventh argument is the file step 6d wrote the unpinned sites
# to; when it holds one, `mutation` rides `--red` like `budget-raise-gate`, and
# a body whose `## Red checks` does not name it is refused here rather than by
# `pr-contract` after the push. Absent or empty, nothing is fed (the null arm).
body_line() { # body file, head sha, title, paths file, merge base, head, [unpinned-sites file]
  local raised r out reds=()
  raised=$(raise_red "$5" "$6"); r=$?
  case "$r" in
    4) reds=(budget-raise-gate) ;;
    1) printf 'REFUSE: %s' "$raised"; return 1 ;;
  esac
  [ -n "${7:-}" ] && [ -s "$7" ] && reds+=(mutation)
  out=$(mktemp)
  body_check "$1" "$2" "$3" "$4" ${reds[@]+"${reds[@]}"} >"$out" 2>&1; r=$?
  if [ "$r" -eq 0 ]; then printf '%s -- %s' "$(tail -1 "$out")" "$raised"
  else printf '%s -- %s' "$(body_refusal "$out")" "$raised"; fi
  [ -z "${BODY_LOG:-}" ] || cp -f "$out" "$BODY_LOG"   # --body-check prints every ERROR
  rm -f "$out"; return "$r"
}

# Step 1a3's early `## Head` arm (P208, carry 23): the SAME body check step 7
# runs, invoked before any heavy step, and reduced to its `## Head` refusal --
# no second parser. The `## Approval` arm needs the diff's path list and stays
# late; the other body refusals stay step 7's, so a run with a matching `## Head`
# does exactly what it did. rc 0 the body names this head (or no body to read),
# 1 it does not: the refusal line is the one policy_lint prints.
head_arm() { # body file, merge base -> refusal line on stdout
  local out paths r
  out=$(mktemp); paths=$(mktemp)
  diff_paths "$2" "$paths" || { rm -f "$out" "$paths"; return 0; }
  body_check "$1" "$(git rev-parse HEAD)" "$(git log -1 --format=%s)" "$paths" >"$out" 2>&1
  if grep -q '`## Head` does not name' "$out"; then
    grep -m1 '`## Head` does not name' "$out" | sed 's/^[[:space:]]*//'
    r=1
  else r=0; fi
  rm -f "$out" "$paths"; return "$r"
}

# Step 7e's whole body, so `--self-test` drives the code the step runs.
# WHY THIS EXISTS (R10-FLOW-JIDOKA). `pr-contract` decides a body's markers only
# after the push, with `carry_audit.py check --body`; this is that same checker on
# the body this run is handed, so a missing or dead marker is refused before review.
# It does NOT judge the `carry-missing` verdict, which is fix-review.md step 10
# (the destination holds the finding and its control): carry_audit's test is a
# marker that names a live destination. That gap is process state (c), the step
# followed and short of its intent: dev/audit/rca/R10-RCA-JIDOKA-YIELD.md.
#
# THE ROSTER IS THE ROUND'S BRANCH, FETCHED NOW. fix-review.md step 10 opens a
# carry at the round's `handoff/audit-r<N>-roster`, never in this worktree, so
# a group added only to the worktree's roster passed an offline check and was
# still `carry-missing` at review. `--roster-ref` makes carry_audit read the
# groups and carry files at that ref alone; the ref is `roster_lib.round_ref`'s
# and is fetched first, because a stale mirror reads like a current one. The
# design choice: a group on main and not yet on the round branch is refused
# here though pr-contract, which reads the tree too, passes it -- the reviewer
# reads the branch. A ref that cannot be named or fetched refuses: an unread
# roster is not an empty one.
carry_line() { # body file -> one line; rc 0 every finding item routed, 1 refused
  local ref out r
  ref=$(python3 -I -c 'import sys; sys.path.insert(0, "tools/audit/seat"); import roster_lib as r; print(r.round_ref(r.git_in(".")) or "")' 2>/dev/null)
  if [ -z "$ref" ]; then
    printf 'REFUSE: roster_lib.round_ref names no round roster branch at origin/main, so no destination was read where fix-review step 10 reads it'
    return 1
  fi
  if ! git fetch -q --no-tags origin "+refs/heads/${ref#origin/}:refs/remotes/$ref" >/dev/null 2>&1; then
    printf 'REFUSE: %s could not be fetched, so no destination was read where fix-review step 10 reads it (a stale mirror reads like a current one)' "${ref#origin/}"
    return 1
  fi
  out=$(python3 -I tools/audit/carry_audit.py --roster-ref "$ref" check --body "$1" 2>&1); r=$?
  if [ "$r" -eq 0 ]; then
    printf '%s, at %s %s' "$(tail -1 <<<"$out")" "$ref" "$(git rev-parse --short "$ref")"
    return 0
  fi
  printf '%s -- %s, at %s %s' "$(grep -m1 -E '^(UNROUTED|BAD-DEST|carry_audit: REFUSED)' <<<"$out")" \
    "$(tail -1 <<<"$out")" "$ref" "$(git rev-parse --short "$ref" 2>/dev/null)"
  return 1
}

# Step 7's preflight, with the intended list pr-contract derives, never the
# caller's. #2838 round 1: `prepr.sh <body> 2428` forwarded 2428 by hand, so
# the local preflight accepted `Closes #2428` while pr-contract, deriving the
# list from the rosters (closes minus never: a roster `issues` number no group
# names in `fixes`), refused it. INTENDED_JQ is pr-contract.yml's program,
# byte for byte; the self-test refuses the day the two differ. Forwarded
# numbers are ignored and named, so a seat sees its list was not used.
INTENDED_JQ='. as $r | [$r[].groups[]? | .fixes[]?] as $fixes | [$r[].groups[]? | .issues[]?] as $issues | [$issues[] | select(. as $n | ($fixes | index($n)) == null)] as $never | [ $body | match("\\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\\s*:?\\s+(?:https?://[^ ]*/issues/|[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#|GH-|#)([0-9]+)"; "gi") | .captures[0].string | tonumber ] as $closes | [$closes[] | select(. as $n | ($never | index($n)) == null)] | unique | sort | map(tostring) | join(" ")'
preflight_body() { # body file, roster dir, [forwarded numbers...] -> preflight's output; its rc
  local body=$1 dir=$2 intended
  shift 2
  intended=$(jq -rs --rawfile body "$body" "$INTENDED_JQ" "$dir"/wave-r*-groups.json) || { echo "  REFUSE   the intended list did not derive from $dir"; return 1; }
  [ "$#" -eq 0 ] || echo "  note     forwarded issue number(s) $* ignored; intended list derived as pr-contract does: ${intended:-none}"
  if test -f tools/audit/preflight.sh; then bash tools/audit/preflight.sh $intended < "$body"; else bash tools/pr/preflight.sh $intended < "$body"; fi
}

# THE COPY CLAIM IS CI'S OWN COMMAND. `tests.yml`'s closures job runs
# `tests/closure.py no-copies` on both arms and nothing local ran it: a diff
# that can introduce a copy -- a `.py` under tests/ (a new definition) or under
# custom_components/ (a new production name a test already defines) -- runs it
# here. The scan reads the whole tree, so its wall time is paid only then.
copies_line() { # tree root, changed-paths file -> one line; rc 0 clean, 1 a copy, 3 skipped
  local out r py
  if ! grep -qE '^(tests|custom_components)/.*\.py$' "$2" 2>/dev/null; then
    echo "the diff changes no .py under tests/ or custom_components/, so no test can newly share a production name"
    return 3
  fi
  [ -f "$1/tests/closure.py" ] || { echo "no tests/closure.py under $1, so no-copies was not run"; return 3; }
  # The interpreter that parses the tree (V148): the bare `python3` is the system
  # one on a seat whose PATH still resolves to 3.11, which cannot parse it.
  py=$(cd "$1" && recorder_python) || { printf '%s\n' "$py"; return 1; }
  out=$(cd "$1" && PYTHONPATH=tests/hastub "$py" tests/closure.py no-copies 2>&1); r=$?
  if [ "$r" -eq 0 ]; then printf '%s\n' "$out" | tail -1; return 0; fi
  echo "$(printf '%s\n' "$out" | grep -m1 '^COPY-CLAIMED' || printf '%s\n' "$out" | tail -1) ($(printf '%s\n' "$out" | grep -c '^COPY-CLAIMED') in all) -- import the production symbol instead (tests/README.md), or the closures job refuses it"
  return 1
}

# THE RAW-GIT CHECK IS CI'S OWN COMMAND (R10-PREPR-UNPINNED-RED, folded in from
# R10-CI-LAYOUT's carry). governance.yml runs `tests/throwaway_git.py --check`,
# which refuses a raw `git init` or `git clone` in a tracked script -- a
# repository git >= 2.54 may repack after the temporary directory is removed --
# and no local path ran it, so an instrument self-test building one with a raw
# `git init` reddened only after the push. It greps the COMMITTED tree at HEAD
# (`git grep`), so an uncommitted site is invisible to it here as to CI.
throwaway_line() { # tree root -> one line; rc 0 clean, 1 refused, 3 skipped
  local out r
  [ -f "$1/tests/throwaway_git.py" ] || { echo "no tests/throwaway_git.py under $1, so the raw-git check was not run"; return 3; }
  out=$(cd "$1" && python3 -I tests/throwaway_git.py --check 2>&1); r=$?
  if [ "$r" -eq 0 ]; then printf '%s\n' "$out" | tail -1; return 0; fi
  echo "$(printf '%s\n' "$out" | grep -m1 '^REFUSE\|^STALE ALLOW' || printf '%s\n' "$out" | tail -1) -- build it with tests/throwaway_git.py (throwaway_git_init / throwaway_git_clone, or the .sh twin), or governance.yml refuses it"
  return 1
}

# THE LAYOUT GUARD IS CI'S OWN COMMAND. `tests.yml`'s fast job runs `tests/layout.py`,
# whose guard refuses a diff that re-adds a path the reorganisation moved (a new
# file under a directory that has since moved); that took ~30 min to
# surface on #2065 (29m50s to 30m48s on the three PRs) and runs in 0.44 to 2.10 s here, and no local path ran it
# (R9-RCA-harness-path). The merge base is passed explicitly, so a stale
# `origin/main` ref cannot move what is compared.
moved_line() { # tree root, merge base -> one line; rc 0 clean, 1 refused, 3 skipped
  local out r
  [ -f "$1/tests/layout.py" ] || { echo "no tests/layout.py under $1, so the layout guard was not run"; return 3; }
  out=$(cd "$1" && python3 -I tests/layout.py --guard --base "$2" 2>&1); r=$?
  if [ "$r" -eq 0 ]; then printf '%s\n' "$out" | tail -1; return 0; fi
  local first hint; first=$(grep -m1 '^    ' <<<"$out" | sed 's/^ *//')
  case "$first" in
    new-reference:*|unswept:*) hint="re-point the citation to its new path in tests/layout.json" ;;
    *'it lives at'*) hint="move it to the new path" ;;
    *) hint="place it where tests/layout.json says" ;;
  esac
  echo "$first -- $hint, or the fast job refuses it"
  return 1
}

# THE DIFF'S ADDED LINES MUTATED (R10-MUTANT-RUN-DRIVER, card 4; fixer.md step 2
# makes running it the fixer's). `mutant_run.py --diff` applies its
# operators to each added Python line outside tests/ and dev/, the first
# MUTANT_MAX (40) in file order, and runs MUTANT_CMD once per mutant. A run that
# measured nothing -- the command failing on the unedited tree, a killed NULL, a
# refusal -- is rc 1, never the "no survivor" an empty SURVIVED list would read
# as: R10-FIXER-MD-SPELLING-CORPUS-P2 measured three of five fixer self-tests
# failing in the git-archive copy, which `MUTANT_IN_PLACE=1` (`--in-place`) runs.
mutants_line() { # tree root, base, command -> one line; rc 0 no survivor, 2 survivors (report only), 1 nothing measured, 3 skipped
  [ -n "$3" ] || { echo "MUTANT_CMD unset -- set it to the group's self-test or features_block.py call (fixer.md step 2)"; return 3; }
  [ -f "$1/tools/audit/seat/mutant_run.py" ] || { echo "tools/audit/seat/mutant_run.py is not in this tree"; return 3; }
  local out r n
  out=$(cd "$1" && python3 -I tools/audit/seat/mutant_run.py --diff "$2...HEAD" --cmd "$3" \
    --max-mutants "${MUTANT_MAX:-40}" --report-only ${MUTANT_IN_PLACE:+--in-place} 2>&1); r=$?
  if [ "$r" -ne 0 ]; then
    echo "mutant_run rc=$r measured nothing: $(grep -v '^SURVIVED ' <<<"$out" | grep . | tail -1 | cut -c1-160) -- fix MUTANT_CMD, or set MUTANT_IN_PLACE=1 for a self-test that needs a git checkout"
    return 1
  fi
  n=$(grep -c '^SURVIVED ' <<<"$out")
  if [ "$n" -gt 0 ]; then
    grep '^SURVIVED ' <<<"$out"
    echo "$n survivor(s) on the diff's added lines -- each owes a killing check or a line under ## Unpinned sites (fixer.md step 2)"
    return 2
  fi
  echo "no survivor among the diff's first ${MUTANT_MAX:-40} mutant(s) under: $3" | cut -c1-200
  return 0
}

# --- closure-reachability skips for the heavy steps ---------------------------
# WHY THIS EXISTS. A pull request whose diff is one delivery row, or one file
# under tools/ or docs/, paid for prepr's heavy battery -- the mutants drive,
# field coverage, the register check -- although the closure table proves those
# checks' read-sets are disjoint from the diff (measured twice on 2026-10-12,
# minutes each on a row-only branch). The scoped gate already expresses the
# principle: a row-only diff prints `MODE: SCOPED -- 0 script(s) run`. This is
# that principle inherited, not a new scope decision: the reachability engine
# is `tests/closure.py affected`, the gate's own MEASURED derivation, never a
# second opinion written here.
#
# THE RULE, AND EVERY BOUNDARY FAILS OPEN TO RUNNING, NEVER TO SKIPPING.
#   * The derivation below must succeed and `closure.py affected` must return
#     case `skip` or `scoped`. Anything else -- an unreadable diff, a tool
#     that failed, a changed gate file, `no recorded closure mentions ...` --
#     runs every heavy step exactly as before.
#   * A diff touching any script the closure table itself measures (a key of
#     tests/closures.json) runs every heavy step: a changed gate script is
#     exactly the input no hand-declared read-set can be trusted against.
#   * A step skips only when the three-dot diff intersects nothing in its
#     read-set -- the measured closure of every script the step drives that
#     the table records, plus the step's declared path list where no closure
#     exists. Every skip prints prepr's `say skip` line WITH the reason: which
#     closure, which declared list, which disjointness. A silent skip is the
#     defect class this programme refuses.
# Nothing is cached across invocations: the plan is derived per run and
# removed with the run's temp files.
#
# THE AGREEMENT LANE IS DELIBERATELY NOT HERE. agreement_py.py reads the
# branch's OWN merge-subject history (`git log --first-parent` since the tag
# through HEAD) to compare its delivery-status and stamp readers against, so
# every branch that adds a commit provably reaches it -- no file table can
# call that read inert. It stays unconditional and says so nowhere but here.
heavy_declared() { # step id -> one `dir <prefix>` or `file <path>` or `closure <script>` per line
  case "$1" in
    # policy_lint_mutants.mjs reads its own directory (the mutated TARGET,
    # counts.mjs, render_md.mjs, the fixtures beside them) and drives
    # policy_lint.mjs, whose corpus is POLICY_GLOBS: the two entry points,
    # the rule/skill/brief trees, and the READMEs the corpus caps. Declared
    # wider than any one read, never narrower: an over-approximated read-set
    # only ever costs a skip.
    mutants)
      printf '%s\n' \
        "dir tools/policy/" "dir .claude/workflows/" "dir .claude/rules/" \
        "dir .claude/skills/" "dir .cursor/rules/" "dir dev/governance/" \
        "file CLAUDE.md" "file AGENTS.md" "file .github/PULL_REQUEST_TEMPLATE.md" \
        "file tests/README.md" "file tools/audit/README.md" "file dev/audit/README.md" ;;
    # field_coverage.mjs reads .claude/settings.json, the workflow fixtures,
    # the budget object and the policy files it caps, tools/release/stamp.py
    # as text, codeowners_gap.py's walk of .github/, and SPAWNS
    # `python3 tests/structure.py` -- whose read-set the closure table has
    # measured, so the measured closure stands in for that spawn.
    field\ coverage)
      printf '%s\n' \
        "dir .claude/" "dir .github/" "dir tools/policy/" "dir tools/release/" \
        "dir dev/audit/rounds/round6/" "dir dev/governance/"
      printf 'closure %s\n' tests/structure.py ;;
    # fold_ledger.py `check` reads the bug-class ledger, the finding schema,
    # every dev/audit/rounds/round*/JUDGE.json and the dev/audit/rca/ documents
    # the ledger's rca keys must resolve to; `--self-test` plants only
    # tempfile trees and reads none of this one.
    register\ check)
      printf '%s\n' \
        "dir dev/audit/config/" "dir dev/audit/rounds/" "dir dev/audit/rca/" ;;
    *) return 1 ;;
  esac
}

heavy_plan() { # merge base, out plan file -> rc 0 plan written, 1 no proof
  local tmp
  tmp=${2%.json}
  [ -f tests/closure.py ] && [ -f tests/closures.json ] || return 1
  git diff --no-renames --name-only "$1"...HEAD > "$tmp.changed" 2>/dev/null || return 1
  python3 tests/closure.py affected --files-from "$tmp.changed" --json > "$2" 2>/dev/null || { rm -f "$tmp.changed"; return 1; }
  rm -f "$tmp.changed"
  return 0
}

heavy_skip() { # step id, plan file -> reason on stdout; rc 0 skip, 1 run
  local s=$1
  [ -f "$2" ] || { echo "no reachability plan was derived, so nothing was proven"; return 1; }
  # The spec rides the environment because the python heredoc cannot call a
  # shell function; HEAVY_SPEC is one line per heavy_declared entry.
  HEAVY_SPEC=$(heavy_declared "$s") python3 - "$s" "$2" <<'PY'
import json, os, sys

step, plan_path = sys.argv[1], sys.argv[2]

def run(reason):
    print(reason)
    sys.exit(1)

def skip(reason):
    print(reason)
    sys.exit(0)

try:
    plan = json.load(open(plan_path))
except Exception:
    run("the reachability plan did not parse, so nothing was proven")
case = plan.get("case")
if case not in ("skip", "scoped"):
    run(f"the closure derivation cannot scope the diff ({plan.get('reason', 'no reason')}), so nothing was proven")
changed = plan.get("changed", [])
if not changed:
    run("no changed files could be determined, so nothing was proven")
try:
    closures = json.load(open("tests/closures.json"))["closures"]
except Exception:
    run("tests/closures.json could not be read, so no read-set is measured")
touched = sorted(s for s in closures if s in set(changed))
if touched:
    run("the diff touches measured gate script(s) " + " ".join(touched)
        + ", so no declared read-set is proven against it")
spec = {"mutants": [], "field coverage": [], "register check": []}
if step not in spec:
    run(f"no read-set is declared for {step}")
dirs, files, meas = [], [], []
for line in os.environ.get("HEAVY_SPEC", "").splitlines():
    kind, _, val = line.partition(" ")
    if kind == "dir":
        dirs.append(val)
    elif kind == "file":
        files.append(val)
    elif kind == "closure":
        if val not in closures:
            run(f"no measured closure for {val}, so {step}'s read-set is not proven")
        meas.append(val)
        files.extend(closures[val])
hits = sorted({f for f in changed if f in set(files) or any(f.startswith(d) for d in dirs)})
if hits:
    run(f"{step} reads " + ", ".join(hits[:4]) + (", ..." if len(hits) > 4 else ""))
if not dirs and not files:
    run(f"{step} declares an empty read-set, which could prove nothing")
skip(f"the diff changes no file {step} reads -- no hit in its declared path list"
     + (f" nor in the measured closure(s) of {', '.join(meas)}" if meas else "")
     + f"; the closure table maps all {len(changed)} changed file(s), so no read is reached")
PY
}

# --- the ancestry red-check arm (#1860, R9-FR-2) -------------------------------
# WHY THIS EXISTS. defect-root-cause.md's enforced trigger fires on "a check
# that went red on a commit in the branch", but the push-time enforcement that
# existed read only the HEAD: `pr-contract` lists the head's check runs, and a
# red an earlier push carried and a later push cleared leaves no check-run
# record at the head at all -- so the fix reviewer was the first reader of it,
# at the most expensive moment. The round-9 friction sweep measured the class:
# `root-cause-unanswered` blocked 8 of W14's 14 merges, 6 of the 8 on reds a
# branch check-run sweep sees (pre-study R9-FR-1, #1860). This arm is that
# trigger moved to push time -- the cheaper detector the rule itself prefers.
#
# THE RED KEY IS pr-contract.yml's OWN ("List the red checks at this head"),
# reused verbatim rather than re-worded: status completed, conclusion failure,
# check-run name not `pr-contract` (this repository's only job by that name;
# an id-keyed exclusion would let its own red back in and deadlock), sorted
# unique. The refusal is the SAME body check's: step 7c feeds each name to
# `body_check` above as one `--red`, so one implementation decides whether the
# body answers a red, not two. The nightly-status/delivery-status exemption is
# deliberately NOT copied here: it already lives in policy_lint's `--pr-body`
# machinery, which the `--red` flags feed, and a second copy would drift.
#
# THE RANGE IS THE COMMITS THE REMOTE ALREADY HAS, derived through
# `pr_head_ref` (step 7b's rule, never `@{u}`): the branch's own remote branch
# is the local mirror of the pull request's head ref, so the arm reads exactly
# the history a reviewer of the pull request reads. A run before the first
# push has nothing to read and says so. policy_lint's own red-history
# derivation (inside `--pr-body`) covers the same range but only when a token
# sits in the environment -- CI's pr-contract step exports none and a seat's
# credential usually lives in `gh`'s store, which is exactly the gap this arm
# closes by asking `gh` itself.
#
# SKIP, NEVER REFUSE, AT EVERY BOUNDARY OF WHAT THE ARM CAN SEE: `gh` absent,
# no credential, origin not a GitHub remote, no merge base, nothing pushed, no
# pushed commit carrying any check run, or a read that failed. policy_lint's
# internal derivation REFUSES a failed read because it runs in CI holding a
# granted token; this arm runs on a seat at push time, where a hung or
# rate-limited call must not block a push, so it prints what went UNCHECKED
# instead -- the push-order arm's NO NETWORK argument, relaxed only to reads
# that print their own skip line. This is the CI determinism bound too: no
# job that re-executes this script exports a credential to it, so there the
# arm prints its skip line and stays local-only-deterministic, the position
# PREPR_SKIP_CLOSURES holds for the closures step.
# One read per sha carries all three facts the arm needs, as lines: `T <total_count>` (per
# page), `P` per run not yet completed, `R <name>` per red. The total used to be a second
# read of every commit on an all-green branch (PC-1113-13 / ANCESTRY-REDS-PER-COMMIT-READS).
REDS_JQ='(.total_count | "T \(.)"),
         (.check_runs[] | select(.status != "completed") | "P"),
         (.check_runs[] | select(.status == "completed") | "C \(.completed_at)"),
         (.check_runs[]
          | select(.status == "completed" and .conclusion == "failure")
          | select(.name != "pr-contract / pr-contract" and .name != "gate")
          | "R \(.name)")'
# A sha's read is kept under the state dir for PREPR_ANCESTRY_TTL_S (default 3600 s) when it holds a
# run, no run at it was still going, and its newest run completed PREPR_ANCESTRY_SETTLE_S (default
# 3600 s) before the read (`C <completed_at>` per completed run): `update_pr` and each prepr run
# re-read the same ancestry. A read with a run pending, or with no run at all (CI not yet queued on
# a just-pushed commit), is never kept: a red may still land. Nor is one whose runs completed inside
# the settle window (R11-CARRY-PREDICT carry 9): a workflow held or chained behind another creates
# its run after every earlier one completed -- on fc11b95d8a `tests / nightly-status`, a failure,
# started 47 s after the last earlier run completed. Nor, whatever its age, is the read of a sha a
# remote ref points at (R11-PREDICT-RESIDUE carry 3): an event's runs attach to the sha its ref
# then points at, so a tip gains runs whenever its pull request opens or is re-triggered -- 4637 s
# after the last completion on fc11b95d8a, 26980 s on a pull request head, no bound a window can
# take -- while a commit a later push superseded gained none
# (dev/audit/harnesses/ancestry_tip_runs.py, which prints both).
gh_credential() { # gh binary -> the token on stdout, rc 1 when none
  case "${GITHUB_TOKEN:-}" in ?*) printf '%s' "$GITHUB_TOKEN"; return 0 ;; esac
  case "${GH_TOKEN:-}" in ?*) printf '%s' "$GH_TOKEN"; return 0 ;; esac
  command -v "$1" >/dev/null 2>&1 || return 1
  "$1" auth token 2>/dev/null
}

alert_reds() { # the branch's own remote head ref -> rc 0: alert lines (maybe none); else the last line says why unread
  local ghc tok url repo
  ghc=${PREPR_GH:-gh}
  [ -z "${PREPR_NO_ALERTS:-}" ] || { echo "code-scanning alerts NOT READ: PREPR_NO_ALERTS is set"; return 3; }
  tok=$(gh_credential "$ghc") || { echo "code-scanning alerts NOT READ: no token"; return 3; }
  url=$(git remote get-url origin 2>/dev/null); repo=${url##*github.com[:/]}; repo=${repo%.git}
  case "$repo" in */*) ;; *) echo "code-scanning alerts NOT READ: origin is not a GitHub remote"; return 3 ;; esac
  GITHUB_TOKEN=$tok python3 -I "${PREPR_LOCAL_ALERTS:-tools/pr/local_alerts.py}" --repo "$repo" --branch "${1#origin/}" 2>&1
}

# A file's age in whole seconds (GNU stat, else BSD's); unreadable prints nothing, so the
# caller's numeric test fails and the read is fresh. A bound of 0 is the no-cache branch above
# it: `find -mmin` aged in whole minutes, so a bound under 60 s kept nothing on GNU and was
# re-measured per platform (R11-INSTR-prepr-once, Carry 2).
file_age_s() { # path -> seconds since its mtime
  local m; m=$(stat -c %Y "$1" 2>/dev/null || stat -f %m "$1" 2>/dev/null) || return 1
  echo $(( $(date +%s) - m ))
}
ancestry_reds() { # the branch's own remote head ref
  # -> rc 0: the red names, one per line, sorted unique
  #    rc 3: the skip reason (one line)
  local ghc tok url repo base shas sha out names any n
  ghc=${PREPR_GH:-gh}   # --self-test replaces the gh binary word, argv identical
  command -v "$ghc" >/dev/null 2>&1 || { echo "gh is absent, so no branch check run could be read"; return 3; }
  tok=$(gh_credential "$ghc") || { echo "no token: GITHUB_TOKEN and GH_TOKEN are unset and \`$ghc auth token\` refuses, so no branch check run could be read"; return 3; }
  url=$(git remote get-url origin 2>/dev/null)
  case "$url" in
    *github.com:*) repo=${url##*github.com:} ;;
    *github.com/*) repo=${url##*github.com/} ;;
    *) repo="" ;;
  esac
  repo=${repo%.git}
  case "$repo" in */*) ;; *) echo "origin is not a GitHub remote, so no check run could be read"; return 3 ;; esac
  base=$(git merge-base origin/main HEAD 2>/dev/null) || { echo "no merge base with origin/main, so no ancestry could be enumerated"; return 3; }
  shas=$(git rev-list "$base..$1" 2>/dev/null) || { echo "$1 could not be read, so no ancestry was enumerated"; return 3; }
  [ -n "$shas" ] || { echo "no commit of this branch is on $1 yet -- the first push has no ancestry to read"; return 3; }
  local cdir f fresh runs ttl=${PREPR_ANCESTRY_TTL_S:-3600} settle=${PREPR_ANCESTRY_SETTLE_S:-3600} cutoff newest tips
  cdir=${HPO_STATE_DIR:-$HOME/.local/state/hpo}/prepr-ancestry
  tips=$(git for-each-ref --format='%(objectname)' refs/remotes 2>/dev/null)
  # the newest completion a kept read may hold; unset (no date can say it), nothing is kept
  cutoff=$(( $(date +%s) - settle ))
  cutoff=$(date -u -d "@$cutoff" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -r "$cutoff" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null) || cutoff=""
  names=""; any=""; runs=0
  for sha in $shas; do
    f=$cdir/${repo//\//_}-$sha
    fresh=""
    if [ "$ttl" -gt 0 ] 2>/dev/null && [ -f "$f" ] && [ "$(file_age_s "$f")" -lt "$ttl" ] 2>/dev/null; then
      out=$(cat "$f")
    else
      out=$("$ghc" api --paginate "repos/$repo/commits/$sha/check-runs" --jq "$REDS_JQ" 2>/dev/null) || {
        echo "the check runs at $sha could not be read, so the ancestry reds are UNCHECKED this run, not confirmed empty"; return 3; }
      # a read that did not answer in the lines' shape is UNCHECKED, never confirmed empty
      case "$out" in "T "*) ;; *)
        echo "the check runs at $sha could not be read, so the ancestry reds are UNCHECKED this run, not confirmed empty"; return 3 ;; esac
      fresh=1
    fi
    n=$(printf '%s\n' "$out" | sed -n 's/^T //p' | sort -n | tail -1)
    [ "${n:-0}" -gt 0 ] 2>/dev/null && runs=1
    # a fresh read is kept only when the commit carries a run, none is still going, the newest
    # completed before the settle cutoff (ISO-8601 UTC orders as text; `null` sorts last), and no
    # remote ref points at it
    newest=$(sed -n 's/^C //p' <<<"$out" | sort | tail -1)
    if [ -n "$fresh" ] && [ "${n:-0}" -gt 0 ] 2>/dev/null && ! grep -qx P <<<"$out" \
       && ! grep -qxF "$sha" <<<"$tips" \
       && [ -n "$cutoff" ] && [[ "$newest" < "$cutoff" ]] && mkdir -p "$cdir" 2>/dev/null; then
      printf '%s\n' "$out" >"$f.$$" 2>/dev/null && mv -f "$f.$$" "$f" 2>/dev/null || rm -f "$f.$$"
    fi
    n=$(printf '%s\n' "$out" | sed -n 's/^R //p')
    [ -n "$n" ] && { names="$names$n"$'\n'; any=1; }
  done
  # Nothing failed anywhere: say whether that was MEASURED or merely unpopulated -- a branch
  # whose commits never ran CI owes no answer and confirms nothing; the totals came with the reads.
  if [ -z "$any" ] && [ "$runs" -eq 0 ]; then
    echo "no pushed commit carries any check run, so there is no red to answer and none confirmed absent"; return 3
  fi
  printf '%s' "$names" | sort -u
}

# Step 7c's whole body, so `--self-test` drives the code the step runs (the
# #1591 lesson: a self-test that drove only a helper left the call site
# unpinned). rc 0 answered or no red, 1 an unanswered red, 3 a skip boundary.
reds_line() { # body file, head sha, title, paths file, remote head ref
  local names r n out reds=()
  names=$(ancestry_reds "$5"); r=$?
  [ "$r" -eq 3 ] && { printf '%s\n' "$names"; return 3; }
  # The alert listing pr-contract adds to its red list (R4-1): the same
  # tools/ci/alert_list.py, through tools/pr/local_alerts.py. A pre-check, so
  # an unread listing is said and left to pr-contract, which fails closed.
  local alerts ar unread=""
  alerts=$(alert_reds "$5"); ar=$?
  if [ "$ar" -ne 0 ]; then unread="[$(printf '%s' "$alerts" | tail -1)] "; alerts=""
  elif [ -n "$alerts" ]; then names=$(printf '%s\n%s\n' "$names" "$alerts" | grep .); fi
  if [ -z "$names" ]; then
    printf '%sno red check run stands on any commit this branch pushed' "$unread"
    return 0
  fi
  while IFS= read -r n; do [ -n "$n" ] && reds+=("$n"); done <<<"$names"
  out=$(mktemp)
  body_check "$1" "$2" "$3" "$4" ${reds[@]+"${reds[@]}"} >"$out" 2>&1; r=$?
  if [ "$r" -eq 0 ]; then
    printf '%sthe body answers every red this branch pushed (%s)' "$unread" "$(echo $names)"
  else
    # The refusal printed is the red gate's own sentence, not this wrapper's,
    # so the row that reads it pins WHICH check refused.
    printf '%sRED UNANSWERED (%s): %s' "$unread" "$(echo $names)" "$(body_refusal "$out")"
  fi
  rm -f "$out"; return "$r"
}

# Step 7c's own read of the pull request's head ref. 7b compares the local
# mirror and never the network, by design; 7c gated on that same mirror, and a
# mirror nobody fetched read as "no branch yet" -- a fixer pushes
# `handoff/<topic>` and never fetches the `fix/<topic>` head `handoff_push.sh`
# opens, so the arm skipped on the revision rounds whose earlier heads already
# carried reds (R10-FLOW-JIDOKA: 6 of the 24 reds round 10's
# root-cause-unanswered and ci-red verdicts cite stood on a commit pushed
# before the blocked head). 7c reads check runs over the network anyway, so it
# fetches the ref first. An unfetchable ref is a skip, as every unread 7c input is.
reds_head_sha() { # remote head ref <remote>/<branch> -> its sha, fetched now; rc 3 none on the remote
  git fetch -q --no-tags "${1%%/*}" "+refs/heads/${1#*/}:refs/remotes/$1" >/dev/null 2>&1 || return 3
  git rev-parse --verify --quiet "refs/remotes/$1" || return 3
}

# Step 7c's whole read, as ONE function so the main flow can run it BEFORE the
# heavy slot is taken (P351) and `--body-check --pr-branch` can run it at the
# handoff. WHY EARLY: 7c is a refusal on a body, and a body is known at the start;
# #3049's run held slot 1 for 57 minutes (mutants, the self-test) before 7c
# refused it, and 9 update runs were refused there in two days. The arm needs
# only the body, the base and the remote head ref, none of which a heavy step
# produces. rc 0 answered or no red, 1 an unanswered red, 3 a skip (the line says why).
reds_arm() { # body file, base, [remote head ref <remote>/<branch>, default the checkout's own], [head sha, default HEAD]
  local upref=${3:-} head=${4:-} br pf line r
  [ -n "$head" ] || head=$(git rev-parse HEAD)
  if [ -z "$upref" ]; then
    br=$(git branch --show-current 2>/dev/null)
    upref=$(pr_head_ref "$br" "$(git config --get "branch.$br.remote" 2>/dev/null)") || {
      echo "HEAD is detached or the branch unnamed, so no remote branch of this repository is the pull request's head"; return 3; }
  fi
  reds_head_sha "$upref" >/dev/null || {
    echo "no $upref on the remote, fetched now; the push creates it, so no commit of this branch has check runs to read"; return 3; }
  pf=$(mktemp)
  diff_paths "$2" "$pf" || { rm -f "$pf"; echo "no changed-path list, so the body check this arm feeds was not run"; return 3; }
  line=$(reds_line "$1" "$head" "$(git log -1 --format=%s)" "$pf" "$upref"); r=$?
  rm -f "$pf"
  printf '%s\n' "$line"; return "$r"
}

# A BODY IN A SHARED ROOT IS ANOTHER SEAT'S BODY WAITING TO HAPPEN. Seats of one
# session are all told the same scratchpad, and a machine has one `/tmp`, so a
# `body.md` written directly in either is overwritten by the next seat that picks
# the obvious name -- five destroyed files and one pattern kill on 2026-09-16/17,
# in the root-cause comment on #201 for the pull request that added this.
#
# SCOPE: a directory handed to more than one seat -- a `scratchpad`, its
# `claude-<uid>` parent, the system temp roots, `$TMPDIR` and `$HOME`. A worktree
# root is out of it: a worktree is one seat's by contract. The FILE is resolved
# first, so a link in a seat's own directory pointing at a shared root refuses.
# Plain `mktemp` names a unique file directly in `$TMPDIR` and is refused too:
# deliberately, since telling a unique name from a chosen one is guessing, and
# `mktemp -d` costs two characters. `<abs-scratch>/<seat>/body.md` passes.
shared_root() { # body path -> 0 when the file sits directly in a shared root
  local f d r
  f=$(realpath -- "$1" 2>/dev/null) || f=$1
  d=$(cd "$(dirname -- "$f")" 2>/dev/null && pwd -P) || return 1
  case "$d" in /tmp|/private/tmp|/var/tmp|/private/var/tmp) return 0 ;; esac
  for r in "${TMPDIR:-}" "${HOME:-}"; do
    [ -n "$r" ] && [ "$d" = "$(cd "$r" 2>/dev/null && pwd -P)" ] && return 0
  done
  case "$(basename -- "$d")" in scratchpad|claude-[0-9]*) return 0 ;; esac
  return 1
}

push_order() { # own remote branch's sha ('' or '-' for none), behind, ahead
  case "${1:-}" in ''|-) return 3 ;; esac   # 3 no remote branch: nothing to compare
  if [ "${2:-0}" -gt 0 ]; then
    if [ "${3:-0}" -gt 0 ]; then return 5; fi # 5 both moved: a non-fast-forward
    return 1                                  # 1 it holds commits HEAD lacks
  fi
  if [ "${3:-0}" -gt 0 ]; then return 4; fi # 4 HEAD is not on it yet
  return 0                                  # 0 it is at this head
}

stamp_paths() { # name-only diff over VERSION, unified diffs of manifest.json and RELEASE_NOTES.md
  # Step 5's predicate, a pure function of its inputs so --self-test can
  # drive it. Prints the stamp-shaped paths it finds, space-separated; empty
  # means the branch touched no version.
  #
  # KEYED ON THE FIELD, NOT THE FILE. CLAUDE.md rule 4 forbids touching
  # "VERSION, the manifest VERSION, or the RELEASE_NOTES.md heading"; the
  # first form of this step diffed manifest.json by NAME and so refused every
  # manifest edit, including the one that adds `quality_scale` -- a predicate
  # wider than the rule it enforced, found by the first branch that made a
  # legitimate non-version manifest edit. The manifest's other keys are
  # ordinary production state; only its `version` line is the stamp's.
  local out=""
  if [ -n "${1// /}" ]; then out="VERSION"; fi
  # `grep >/dev/null`, never `grep -q`: -q exits on the first match and can
  # SIGPIPE the writer, which `pipefail` reads as no match -- a version edit
  # passed as none on a large diff (R9-RCA-prepr-tmp; the note above
  # `pinned_unrun`). A reader that drains its input cannot do that.
  if printf '%s\n' "$2" | grep -E '^[-+][[:space:]]*"version"[[:space:]]*:' >/dev/null; then
    out="${out:+$out }custom_components/heatpump_optimizer/manifest.json(version)"
  fi
  # The notes: a `## ` line added or removed is a release heading, which only
  # the stamp writes. `### ` subsections do not match, because the pattern
  # needs the space straight after two hashes.
  if printf '%s\n' "${3:-}" | grep -E '^[-+]## ' >/dev/null; then
    out="${out:+$out }RELEASE_NOTES.md(heading)"
  fi
  printf '%s' "$out"
}

# Step 5's whole body, and the one command `pr-contract` runs for it, so CLAUDE.md
# rule 4 is refused by CI rather than only by a seat that remembered to run this
# script. Before this, the step ran locally and nowhere else: `pr-contract` ran
# `--self-test`, which drives `stamp_paths` over strings and never reads a diff,
# so a pull request bumping VERSION was refused by no check at all.
#
# THREE-DOT, FROM THE MAIN REF, NOT FROM A MERGE BASE A CALLER COMPUTED. `git diff
# A...B` takes the merge base itself, so a main that has stamped since the branch
# forked contributes nothing -- the stamp is main's commit, not the branch's. The
# argument is the main ref precisely so that `...` is load-bearing: handed a
# precomputed merge base, two dots and three would print the same diff, and a
# regression to two dots would pass every fixture. The moved-main fixture in
# --self-test is the arm that refuses two dots.
#
# FAIL CLOSED: a range that does not resolve returns 2, never an empty list,
# because an empty list is this function's all-clear.
#
# THE DIFF IS FORCED TEXTUAL, because two of the three matchers read diff BODY
# and the branch under test owns the attributes that decide whether a body is
# printed at all. `.gitattributes` is a tracked file, so a pull request adds
# `custom_components/heatpump_optimizer/manifest.json -diff` in the same commit
# that bumps the version, and `git diff` prints `Binary files a/... and b/...
# differ` with no `+  "version":` line anywhere -- `stamp_paths` then finds
# nothing and this function returns its all-clear. `--text` overrides the
# attribute and restores the hunks; `--no-textconv` covers the other half of the
# same surface, a `diff=<driver>` attribute whose driver has a textconv, so the
# matchers read the blob rather than a rendering of it. Neither flag changes
# what an ordinary diff prints, which is the null control in --self-test.
# `--name-only` is not attribute-sensitive -- VERSION cannot be hidden this way,
# and `tests/entities.py` pins the manifest version to VERSION besides -- but
# the flags are passed on all three so no later edit has to re-derive which
# call reads a body.
version_edit() { # main ref, head -> prints the stamp-owned items the range moved
  local names manifest notes out
  git rev-parse --verify --quiet "$1^{commit}" >/dev/null || return 2
  git rev-parse --verify --quiet "$2^{commit}" >/dev/null || return 2
  names=$(git diff --no-renames --text --no-textconv --name-only "$1...$2" -- VERSION 2>/dev/null) || return 2
  manifest=$(git diff --text --no-textconv "$1...$2" -- custom_components/heatpump_optimizer/manifest.json 2>/dev/null) || return 2
  notes=$(git diff --text --no-textconv "$1...$2" -- RELEASE_NOTES.md 2>/dev/null) || return 2
  out=$(stamp_paths "$names" "$manifest" "$notes")
  printf '%s' "$out"
  [ -z "$out" ]
}

# --- transport files in the code head's ancestry -------------------------------
# WHY THIS EXISTS. A pull-request body used to travel as a commit above the code
# head, under `tools/audit/handoff/`, with resume notes under `handoff/`, and any
# commit a seat then added on top dragged the transport into the code head. The
# round-9 process review counted at least seven such incidents, every one found
# by a reviewer or by a re-cut (#1783 re-cut as #1785, #1801, #1815). Transport
# now travels on an orphan ref (`fixer.md` step 6), so no commit a branch adds
# writes under either root, and a reviewer never has to look.
#
# `--full-history` because default history simplification follows only the
# first parent of a merge whose tree matches it, which hides a side branch that
# added a body and deleted it again: the exact shape a re-cut leaves.
# `-c` because a merge's combined diff lists only a file that matches none of
# its parents: a body written while resolving a merge of main is read, and
# main's own files, which match main's parent, stay out (`--no-merges` read
# neither, so a conflict resolution was a bypass). Deletions pass, so a branch removing a stray file main still
# carries is not refused. Fail-closed: a range git cannot read returns 2.
TRANSPORT_ROOTS=(tools/audit/handoff/ handoff/)
transport_in_ancestry() { # merge base, head -> 0 clean, 1 found (prints `<sha> <path>`), 2 unreadable
  local out
  out=$(git log --full-history -c --diff-filter=ACMRT --name-only \
        --format='@%h' "$1..$2" -- "${TRANSPORT_ROOTS[@]}" 2>/dev/null) || return 2  # never-empty: TRANSPORT_ROOTS is a literal two-path list
  out=$(printf '%s\n' "$out" | awk '/^@/{c=substr($0,2);next} NF{print c" "$0}')
  [ -z "$out" ] && return 0
  printf '%s\n' "$out"
  return 1
}

# --- whether a diff owes the self-test -----------------------------------------
# WHY THIS EXISTS. #1811 went red in CI's `governance` job on a self-test row its
# own diff had made stale, a run of seconds here; its fixer named this as the
# cheaper detector. The rows drive this script, the programs it shells out to
# and their fixtures, so a change to any of them can move a row. The program
# list is derived from this file, never carried: every tracked script path it
# names. A path named only in a comment over-selects, which costs one self-test
# run; a carried list under-selects the day a step is added. The two modules
# named after it are imported by `policy_lint.mjs`, not named here, and its
# `--pr-body` rows move when they do.
SELFTEST_FIXTURES=tools/policy/fixtures/
[ -d .claude/workflows/fixtures ] && SELFTEST_FIXTURES=.claude/workflows/fixtures/
selftest_inputs() { # -> one path per line; a trailing / is a directory prefix
  { printf '%s\n' "$PREPR_PATH"
    grep -oE '(\.claude/workflows|tools|tests)/[A-Za-z0-9_./-]+\.(mjs|js|py|sh)' "$PREPR_PATH"
  } | sort -u | while read -r p; do
    git ls-files --error-unmatch -- "$p" >/dev/null 2>&1 && printf '%s\n' "$p"
  done
  if [ -f tools/policy/counts.mjs ]; then
    printf '%s\n' tools/policy/counts.mjs tools/policy/render_md.mjs
  else
    printf '%s\n' .claude/workflows/counts.mjs .claude/workflows/render_md.mjs
  fi
  printf '%s\n' "$SELFTEST_FIXTURES"
}
# --- the receipt and the merged tree (P386, R10-HANDOFF-PATH part 1) --------
# A full run that passes with a body writes `<HEAD sha> <tree sha>` to
# hpo-prepr-receipt in this checkout's git dir. body_push.sh carries it onto the
# handoff-body/<topic> commit as a `Prepr:` trailer when its sha is the handoff's
# code head, which `receipt_cover` reads as a legacy source beside the tree-keyed
# receipt refs (below), so a fixer's run is not repeated at open or update. A run that sets any PREPR_SKIP_* but
# PREPR_SKIP_CLOSURES (closures-autofix repairs that one on the pull request)
# writes none, PREPR_SKIP_CODE included; so does a run over a dirty tree, whose
# HEAD is not what ran. `--body-check` and `--fill-red` exit before the main
# flow, which removes an earlier receipt first, so a failing run leaves none.
# The receipt names the HEAD the run STARTED on, read where the main flow starts
# (`receipt_line`); a HEAD that moved while the steps ran is refused, since a
# commit landing mid-run is code the steps never saw.
receipt_file() { # -> the receipt's path in this checkout's git dir
  local g; g=$(git rev-parse --absolute-git-dir 2>/dev/null) || return 1
  printf '%s/hpo-prepr-receipt\n' "$g"
}
receipt_skips() { # -> the PREPR_SKIP_* variables set non-empty, PREPR_SKIP_CLOSURES aside
  local v out=""
  for v in $(compgen -v PREPR_SKIP_); do
    [ "$v" = PREPR_SKIP_CLOSURES ] || [ -z "${!v}" ] || out="$out $v"
  done
  printf '%s' "${out# }"
}
receipt_line() { # -> `<HEAD sha> <tree sha>`, the receipt's one line, or nothing
  local h t
  h=$(git rev-parse --verify -q HEAD 2>/dev/null) && t=$(git rev-parse --verify -q 'HEAD^{tree}' 2>/dev/null) || return 0
  printf '%s %s\n' "$h" "$t"
}
receipt_write() { # rc, body, the run's starting receipt_line -> one line; the receipt only for a passing full run with a body over a clean, unmoved tree
  local f s
  f=$(receipt_file) || { say skip "receipt" "no git dir, so none written"; return 0; }
  [ "$1" = 0 ] || { say skip "receipt" "rc=$1, so none written"; return 0; }
  [ -n "$2" ] || { say skip "receipt" "no body passed, so none written"; return 0; }
  s=$(receipt_skips)
  [ -z "$s" ] || { say skip "receipt" "$s set, so no full run and none written"; return 0; }
  [ -z "$(git status --porcelain --untracked-files=no 2>/dev/null)" ] \
    || { say skip "receipt" "the tree is dirty, so HEAD is not what ran and none written"; return 0; }
  [ -n "${3:-}" ] || { say skip "receipt" "the run's starting HEAD was not read, so none written"; return 0; }
  [ "$3" = "$(receipt_line)" ] \
    || { step "receipt" 1 "HEAD is $(receipt_line | cut -c1-12), not ${3:0:12} where this run started: the steps never saw the commit(s) between, so none written -- run prepr again"; return 0; }
  printf '%s\n' "$3" > "$f" \
    && say ok "receipt" "$(cut -c1-12 "$f") written for body_push.sh's Prepr: trailer"
}

# The tree-keyed receipt (R11-INSTR-prepr-once; tools/pr/prepr_receipt.py owns it). `receipt_cover`
# runs before the code lane: covered skips it as a PREPR_SKIP_CODE run does, uncovered narrows the
# self-test's trigger to the paths no receipt measured, none changes nothing. `receipt_ref_write`
# records a passing run whose code lane ran over a clean, unmoved tree, scoped runs included, as a
# local ref every worktree of the clone sees; body_push.sh and app_push.sh publish it.
receipt_cover() { # uncovered-paths file -> the RECEIPT line; rc 0 covered, 1 uncovered, 2 none
  local out r
  out=$(python3 -I "$(dirname -- "$PREPR_PATH")/prepr_receipt.py" cover --uncovered "$1" 2>&1); r=$?
  printf '%s\n' "$out" | tail -1
  return "$r"
}
receipt_ref_write() { # rc, the run's starting receipt_line, lanes -> one line
  local s ref
  [ "$1" = 0 ] || return 0
  s=$(receipt_skips)
  [ -z "$s" ] || { say skip "receipt ref" "$s set, so the code lane did not run and none written"; return 0; }
  [ -z "$(git status --porcelain --untracked-files=no 2>/dev/null)" ] && [ -n "$2" ] && [ "$2" = "$(receipt_line)" ] \
    || { say skip "receipt ref" "the tree is dirty or HEAD moved since the run started, so none written"; return 0; }
  ref=$(python3 -I "$(dirname -- "$PREPR_PATH")/prepr_receipt.py" write --tree "${2#* }" --lanes "$3" --wall-s "$SECONDS" \
    --run "caller=${PREPR_CALLER:-fixer} base=${BASE:-} main=$(git rev-parse -q --verify origin/main 2>/dev/null)" 2>&1) \
    && say ok "receipt ref" "${ref#refs/prepr-receipts/} written (lanes $3)" \
    || say WARN "receipt ref" "none written: $ref"
}

# HEAD merged with origin/main: HEAD itself when it holds main's tip, else the
# clean `git merge-tree` result committed unreferenced (rc 1 on a conflict, the
# pull request's DIRTY). Carry 4: #3052 went red on tests/structure.py at a merge
# no step had measured.
merged_head() { # -> the merged sha on stdout
  local t
  if git merge-base --is-ancestor origin/main HEAD 2>/dev/null; then git rev-parse HEAD; return; fi
  t=$(git merge-tree --write-tree HEAD origin/main 2>/dev/null) || return 1
  git -c user.name=prepr -c user.email=prepr@invalid commit-tree "$t" -p HEAD -p origin/main -m "prepr: HEAD merged with origin/main"
}
merged_run() { # merged sha, command... -> the command's rc, run at that sha's tree in a throwaway worktree
  local m=$1 d r; shift
  if [ "$m" = "$(git rev-parse HEAD)" ]; then "$@"; return; fi
  d=$(mktemp -d) || return 1
  git worktree add -q --detach "$d/t" "$m" >/dev/null 2>&1 \
    || { echo "no worktree of ${m:0:12} could be made"; rm -rf "$d"; return 1; }
  ( cd "$d/t" && "$@" ); r=$?
  git worktree remove --force "$d/t" >/dev/null 2>&1; rm -rf "$d"; git worktree prune 2>/dev/null
  return "$r"
}
# The steps keyed to the merge: tests/structure.py on the merged tree, always,
# and under PREPR_SKIP_CODE the ci predict step 6d runs on HEAD otherwise, there,
# static: without step 6d's `--record-self-tests`, which re-runs each changed
# file's own self-test (minutes on a tools diff, measured on this group's) to
# record its reads against the closures -- a closures question, which
# PREPR_SKIP_CLOSURES already leaves to closures-autofix, and heavy work this
# mode takes no slot for.
merged_steps() { # body, unpinned-site key file -> step lines
  local m out r b=""
  [ -z "$1" ] || [ ! -f "$1" ] || b=$(cd "$(dirname -- "$1")" && pwd)/$(basename -- "$1")
  if ! m=$(merged_head); then
    step "merged tree" 1 "HEAD and origin/main do not merge cleanly, so no merged tree exists to check -- merge origin/main"
    return
  fi
  out=$(merged_run "$m" python3 tests/structure.py 2>&1); r=$?
  step "merged structure" "$r" "$(printf '%s\n' "$out" | tail -1 | cut -c1-160) (tests/structure.py at ${m:0:12}, HEAD merged with origin/main)"
  [ -n "${PREPR_SKIP_CODE:-}" ] || return 0
  out=$(merged_run "$m" predict_line origin/main "$2" "$b"); r=$?
  case $r in
    3) say skip "ci predict" "$out" ;;
    0) step "ci predict" 0 "$out (at ${m:0:12}, HEAD merged with origin/main)" ;;
    *) step "ci predict" 1 "$out (at ${m:0:12}, HEAD merged with origin/main)" ;;
  esac
}

# A hotfix group's branch runs the scoped prepr by default (tvofi, 2026-11-09: "hotfixes should
# have aggressively scoped or no prepr"; the main de.json hotfix spent about 40 min in a full
# one while 7 PRs waited). The class is the roster's, through gate_priority.py's own
# derivation of the group's dispatch rank -- the one the gate lease already trusts -- so a
# branch name alone never decides it, and an unreadable roster answers 0, a full run. Only an
# UNSET variable takes the default: a caller's value, set empty included, wins per variable.
# The scope is code and closures; the merged-tree structure ratchet, ci predict and the body
# and contract checks (`merged_steps`, steps 1a-1a3, 6, 7) stay, as under any PREPR_SKIP_CODE.
# The defaults are not exported: only this shell reads them, and a child (the self-test step,
# a merged-tree command) must not inherit a skip the roster chose for this run alone.
hotfix_class() { # branch -> 1 when the roster classes its group a hotfix, else 0
  python3 tools/pr/gate_priority.py --hotfix --branch "$1" 2>/dev/null
}
# P806: scoped prepr is the default for app_push/open_pr/update_pr/cloud_relay;
# a full run requires PREPR_FULL='<reason>'. Blank PREPR_FULL refuses (exit 2).
full_optin_check() {
  if [ -n "${PREPR_FULL+x}" ]; then
    if [ -z "${PREPR_FULL//[[:space:]]/}" ]; then
      say REFUSE "full opt-in" "PREPR_FULL is set without a reason -- pass PREPR_FULL='<reason>'"
      exit 2
    fi
    unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES
    say ok "full opt-in" "$PREPR_FULL"
    return 0
  fi
  case "${PREPR_CALLER:-}" in
    app_push:*)
      [ -n "${PREPR_SKIP_CODE+x}" ] || { PREPR_SKIP_CODE=1; SCOPED_DEFAULT=1; }
      [ -n "${PREPR_SKIP_CLOSURES+x}" ] || PREPR_SKIP_CLOSURES=1
      ;;
  esac
}
hotfix_scope() { # branch -> sets the unset skips (this shell's, never exported); prints one line when it scoped
  [ -z "${PREPR_FULL+x}" ] || return 0
  if [ -n "${PREPR_SKIP_CODE+x}" ] && [ -n "${PREPR_SKIP_CLOSURES+x}" ]; then return 0; fi
  [ "$(hotfix_class "$1")" = 1 ] || return 0
  HOTFIX_SCOPED=1
  [ -n "${PREPR_SKIP_CODE+x}" ] || PREPR_SKIP_CODE=hotfix
  [ -n "${PREPR_SKIP_CLOSURES+x}" ] || PREPR_SKIP_CLOSURES=1
  say ok "hotfix scope" "$1 is a hotfix group's branch: code and closure steps skipped; merged structure, ci predict, body and contract checks run (a caller's PREPR_SKIP_CODE / PREPR_SKIP_CLOSURES, set empty included, wins)"
}

code_steps_line() { # REUSE -> the main flow's code-steps line; HOTFIX_SCOPED / SCOPED_DEFAULT name the defaults
  if [ -n "${HOTFIX_SCOPED:-}" ] && [ "$1" = hotfix ]; then say ok "code steps" "hotfix scope: no heavy slot, and the steps keyed to the code alone are dropped"
  elif [ -n "${SCOPED_DEFAULT:-}" ] || [ "$1" = 1 ]; then say ok "code steps" "scoped default (PREPR_SKIP_CODE=$1): no heavy slot, and the steps keyed to the code alone are dropped (set PREPR_FULL='<reason>' for a full run)"
  elif [ -n "$1" ]; then say ok "code steps" "reused from the receipt at ${1:0:12}: no heavy slot, and the steps keyed to the code alone are dropped"; fi
}

selftest_owed() { # changed-paths file -> 0 when a changed path is a self-test input
  awk 'NR==FNR { if ($0 ~ /\/$/) d[$0]=1; else f[$0]=1; next }
       ($0 in f) { hit=1; exit }
       { for (p in d) if (index($0, p) == 1) { hit=1; exit } }
       END { exit !hit }' <(selftest_inputs) "$1"
}

# app_push.sh --recarry's question about a merged tree (#4553), so selftest_owed
# keeps one owner: rc 0 owed, 1 not owed, 2 unreadable.
if [ "${1:-}" = "--selftest-owed" ]; then
  [ -f "${2:-}" ] && [ -r "$2" ] || { echo "selftest-owed: unreadable ${2:-}" >&2; exit 2; }
  selftest_owed "$2"; so=$?
  case $so in 0) echo "selftest-owed: yes" ;; 1) echo "selftest-owed: no" ;; *) exit 2 ;; esac
  exit "$so"
fi

# `pr-contract`'s entry point: `prepr.sh --version-edit <main ref> <head>`. It
# exits before anything below, which needs a body, node and the closures.
if [ "${1:-}" = "--version-edit" ]; then
  found=$(version_edit "${2:-}" "${3:-}"); ve=$?
  case $ve in
    0) printf 'no version edit: %s...%s moves none of VERSION, the manifest version or a notes heading\n' "${2:-}" "${3:-}" ;;
    1) printf 'REFUSE no version edit: %s...%s moves %s\n' "${2:-}" "${3:-}" "$found"
       printf 'CLAUDE.md rule 4: versions are assigned after the merge by tools/release/stamp.py; restore these to the merge base.\n' ;;
    *) printf 'REFUSE no version edit: %s...%s did not resolve, so nothing was compared -- fetch the main ref and full history\n' "${2:-}" "${3:-}" ;;
  esac
  exit "$ve"
fi

# `body_push.sh`'s entry point: `prepr.sh --body-check <body.md>`, step 7's
# pr-body check alone (`body_line`, so the predicted budget red rides along),
# over this checkout's HEAD against `origin/main`. A cloud fixer's body reached
# `open_pr.sh` unlinted and bounced there, one orchestrator round per refusal
# (dev/audit/rca/R10-RCA-BODY-LINT.md). Offline: the red history is read at the
# open, never here. Step 6d's unpinned sites are not fed: the open still is.
# Step 7e's carry check runs too (`carry_line`, which fetches the round's
# roster branch): pr-contract's carry step had no twin before the open, and
# four bodies this gate passed went red there (R10-RCA-BODY-CHECK-PARITY).
# Step 7's preflight runs too, with pr-contract's roster-derived intended list
# (`preflight_body`): #2838's `Closes #2428` passed this gate and went red there.
# Step 7a's figure lint runs too (`figures_check`, a function of the body: 6 of
# 152 handoff-body tips failed it first at the open), and step 3f7's
# `privacy_line` over the code head being handed off.
if [ "${1:-}" = "--body-check" ]; then
  [ -f "${2:-}" ] || { echo "REFUSE pr-body: no body at ${2:-}"; exit 2; }
  BASE=$(git merge-base origin/main HEAD 2>/dev/null) || { echo "REFUSE pr-body: HEAD has no merge base with origin/main; fetch it"; exit 1; }
  # `--pr-branch fix/<topic>` (body_push.sh passes it when origin holds that
  # ref, P351): the one network read here, so a fixer meets an unanswered red at
  # its handoff. Without it this check stays offline.
  if [ "${3:-}" = "--pr-branch" ] && [ -n "${4:-}" ]; then
    rline=$(reds_arm "$2" "$BASE" "origin/$4"); rr=$?
    case "$rr" in
      0) echo "ancestry reds ok: $rline" ;;
      3) echo "ancestry reds skipped: $rline" ;;
      *) echo "REFUSE ancestry reds: $rline"; BODY_CHECK_REDS_RC=1 ;;
    esac
  fi
  P=$(mktemp); BODY_LOG=$(mktemp)
  if diff_paths "$BASE" "$P"; then
    line=$(unset GITHUB_TOKEN GH_TOKEN; body_line "$2" "$(git rev-parse HEAD)" "$(git log -1 --format=%s)" "$P" "$BASE" HEAD); r=$?
    grep 'ERROR' "$BODY_LOG"
  else line="the changed-path list did not derive from $BASE...HEAD"; r=1; fi
  rm -f "$P" "$BODY_LOG"
  if [ "$r" -eq 0 ]; then echo "pr-body ok: $line"; else echo "REFUSE pr-body: $line"; fi
  cline=$(carry_line "$2"); cr=$?
  if [ "$cr" -eq 0 ]; then echo "carry ok: $cline"; else echo "REFUSE carry: $cline"; fi
  [ "$r" -ne 0 ] || r=$cr
  pout=$(preflight_body "$2" dev/programme/rosters); pr=$?
  if [ "$pr" -eq 0 ]; then echo "preflight ok"; else echo "REFUSE preflight: $(grep -m1 'REFUSE' <<<"$pout" | sed 's/^ *REFUSE *//')"; fi
  [ "$r" -ne 0 ] || r=$pr
  fout=$(figures_check "$2" 2>&1); fr=$?
  if [ "$fr" -eq 0 ]; then echo "figures ok: $(tail -1 <<<"$fout")"; else echo "REFUSE figures: $(tail -1 <<<"$fout")"; fi
  [ "$r" -ne 0 ] || r=$fr
  gout=$(figure_block_check "$2" 2>&1); gr=$?
  if [ "$gr" -eq 0 ]; then echo "figure blocks ok: $(tail -1 <<<"$gout")"; else printf '%s\n' "$gout"; echo "REFUSE figure blocks: $(tail -1 <<<"$gout")"; fi
  [ "$r" -ne 0 ] || r=$gr
  vline=$(privacy_line); vr=$?
  if [ "$vr" -eq 0 ]; then echo "ref_privacy ok: $vline"; else echo "REFUSE ref_privacy: $vline"; fi
  [ "$r" -ne 0 ] || r=$vr
  bline=$(body_privacy_line "$2"); br=$?
  if [ "$br" -eq 0 ]; then echo "ref_privacy (body) ok: $bline"; else echo "REFUSE ref_privacy (body): $bline"; fi
  [ "$r" -ne 0 ] || r=$br
  [ -z "${BODY_CHECK_REDS_RC:-}" ] || r=1
  exit "$r"
fi

# `body_push.sh`'s second entry point: `prepr.sh --fill-red <body.md>` runs
# step 6d's predictor over HEAD and `fill_red` on the body. It never refuses:
# a predictor that did not run lists no site, so nothing is written. It asks
# the predictor one arm -- `mutation`, the only one whose sites it writes --
# because the other arms cost 4 s of the 5 s a seat's added check may take
# (eight others when measured, R10-FLOW-JIDOKA's review, 2026-10-26).
if [ "${1:-}" = "--fill-red" ]; then
  [ -f "${2:-}" ] || { echo "fill-red: no body at ${2:-}"; exit 2; }
  S=$(mktemp)
  predict_line origin/main "$S" "" mutation >/dev/null 2>&1
  echo "fill-red: $(fill_red "$2" "$S" "$(git rev-parse HEAD)")"
  rm -f "$S"; exit 0
fi

# --- the class: an early-exit grep reading a pipe under pipefail ---------------
# `printf|echo ... | grep -q` under `set -o pipefail` reads a SIGPIPE'd writer
# (141) as no match, on a tiny input too: driven 3,000 times at load 90-110,
# stamp_paths's form missed once (R9-RCA-prepr-tmp). PIPE_GREP_Q_FILES are the
# scripts whose sites were drained; this lists any that came back. Comment
# lines are skipped; the pattern is built from parts so this file's own
# definition of it does not match itself.
PIPE_GREP_Q_FILES=(tools/pr/prepr.sh .claude/hooks/session-start.sh .claude/hooks/stop-selfcheck.sh
  .claude/hooks/pre-edit.sh tools/pr/approve_held_runs.sh tools/audit/worktree_gc.sh)
pipe_grep_q_sites() { # files... -> one `file:line: text` per site; rc 0 none, 1 found
  local pat out
  pat='(printf|echo)[^|]*[|][[:space:]]*grep[[:space:]]+-[a-zA-Z]*'"q"
  out=$(grep -nE "$pat" "$@" 2>/dev/null | grep -vE '^[^:]+:[0-9]+:[[:space:]]*#')
  [ -z "$out" ] && return 0
  printf '%s\n' "$out"; return 1
}

# --- the self-test's own environment (R9-RCA-prepr-tmp) ----------------------
# THE FLOOR IS THE SELF-TEST'S MEASURED PEAK, TWICE. One run's temporary files
# peaked at SELFTEST_PEAK_KB (measured with `du -sk` on its root every second
# over a full run); a box with less free than twice that cannot finish one run,
# and what it prints then is a list of false failures -- `No space left on
# device` from a fixture's `git commit` reads as 14 broken checks. Below the
# floor the self-test refuses as an ENVIRONMENT fault, rc 3, before building
# anything. A free space `df` cannot read is not a refusal: it runs.
SELFTEST_PEAK_KB=223124
tmp_floor_check() { # dir, floor KB -> rc 0 room or unmeasured, 3 below; one line
  local avail
  avail=$(df -Pk "$1" 2>/dev/null | awk 'NR==2 {print $4}')
  case "$avail" in
    ''|*[!0-9]*) printf 'temp floor: free space under %s is unmeasured; running anyway\n' "$1"; return 0 ;;
  esac
  if [ "$avail" -lt "$2" ]; then
    printf 'ENVIRONMENT: %s has %s KB free, under the self-test floor of %s KB (twice its measured peak). Free space and re-run; this is not a test failure.\n' "$1" "$avail" "$2"
    return 3
  fi
  return 0
}
# ONE ROOT FOR EVERY TEMPORARY PATH, REMOVED ON ANY EXIT THE SHELL SEES. The
# fixtures each `mktemp -d` and `rm -rf` at their own end, so a run killed in
# between left its clones in $TMPDIR: 492 directories, 7.1 GB, on the box that
# ran out. `mktemp` is wrapped rather than $TMPDIR alone being set, because
# macOS's `mktemp` with no template ignores $TMPDIR; children (git, python)
# read $TMPDIR, so it is set too. TERM, INT and HUP become exits so the EXIT
# trap runs, and QUIT too; a KILL cannot be trapped, and leaves one root, not
# one per fixture.
selftest_tmp_root() {
  ST_ROOT=$(command mktemp -d "${TMPDIR:-/tmp}/prepr-st.XXXXXXXX") || return 1
  export TMPDIR="$ST_ROOT"
  mktemp() {
    local a
    for a in "$@"; do case $a in *XXX*) command mktemp "$@"; return ;; esac; done
    command mktemp "$@" "$ST_ROOT/tmp.XXXXXXXX"
  }
  trap 'rm -rf "$ST_ROOT"' EXIT
  trap 'exit 129' HUP; trap 'exit 130' INT; trap 'exit 131' QUIT; trap 'exit 143' TERM
}

# --- self-test ---------------------------------------------------------------
# A check that cannot be shown failing does not merge. This drives the two steps
# that are pure functions of their input -- the body checks -- against the rot
# fixtures, and asserts the healthy one stays silent. The branch-shape steps
# (merge base, gate mode, version edit, claim files) are demonstrated by the
# `pr-contract` job running this script on every pull request.
if [ "${1:-}" = "--self-test" ]; then
  # The rows set or leave unset these themselves; a caller exporting one
  # (update_pr.sh exports PREPR_SKIP_CLOSURES=1; fixer.md step 2 has a seat
  # export MUTANT_IN_PLACE=1, which `mutants_line` reads, and the archive-copy
  # row then ran in place: 552 passed, 1 failed) must not reach a row, nor a
  # fixture child shell, where an assignment to an exported name keeps it exported.
  scrub_caller_env() { unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES PREPR_FULL MUTANT_IN_PLACE MUTANT_MAX; }
  scrub_caller_env
  # Every throwaway repository below takes the shared helper: auto-maintenance
  # off and no inherited git config (R9-RCA-stamp-race). The cwd is the top level.
  . tests/throwaway_git.sh || exit 2
  # ...and every git call it makes takes the env, its own and the step code's
  # under test: an inherited GIT_CONFIG_PARAMETERS outranks a repository's own
  # config, so the repository layer alone does not hold (the #2054 review).
  throwaway_git_env
  # The box first, then the root every later path lives under (above).
  tmp_floor_check "${TMPDIR:-/tmp}" "${PREPR_SELFTEST_FLOOR_KB:-$((2 * SELFTEST_PEAK_KB))}" || exit 3
  selftest_tmp_root || { echo "ENVIRONMENT: no temporary directory could be made"; exit 3; }
  D=tools/policy/fixtures/policy-rot/prepr
  ZERO=0000000000000000000000000000000000000000
  # A base that DOES resolve, for the success arm below. HEAD always resolves
  # and needs no remote, so this arm runs in a clone with no `origin` too.
  BASE_ST=HEAD
  st_pass=0; st_fail=0
  # `$1` is a return code for most assertions and a ref NAME for the push-order
  # fixtures' first one, so the failure line says `got`, not `rc`.
  st() { if [ "$1" = "$2" ]; then st_pass=$((st_pass+1)); printf '  ok   %s\n' "$3";
         else st_fail=$((st_fail+1)); printf '  FAIL %s (got %s, wanted %s)\n' "$3" "$1" "$2"; fi; }

  # A refusal row names the fixture, what the refusal must say, and the call. An
  # absent fixture is a FAIL of its own, and an exit 1 for another reason is one
  # too: an unreadable file exits 1 as well, so a status alone held for none of
  # these rows once its fixture was deleted (#5362), and NOT WIRED answered for
  # four hook verdicts that no longer existed (#5361).
  refused() { # <fixture> <text the refusal says> <label> <command...>
    local o rc
    if [ ! -f "$1" ]; then st absent 1 "$3"; return; fi
    o=$("${@:4}" 2>&1 < /dev/null); rc=$?
    case $o in *"$2"*) ;; *) rc="$rc without '$2'" ;; esac
    st "$rc" 1 "$3"
  }
  while IFS='|' read -r f say; do
    refused "$D/$f.md" "$say" "a body with $f is refused, by name" node tools/policy/policy_lint.mjs --pr-body "$D/$f.md" --head "$ZERO"
  done <<'ROWS'
missing-section|no `## Friction` section
no-figures|no `## Figures` section
empty-section|`## Mutation proof` is empty
wrong-head|`## Head` does not name 0000000
dead-carry|D99-never-existed.md`, which is not in the tree
bad-friction|line does not parse: "the contracts were confusing
backtick-bad-event|line does not parse: "`budgets`: `annoying`
bare-na|`## Mutation proof` is a bare "n/a"
folded-entry|line does not parse: "index: Cost:
bullet-after-entry|line does not parse: "- a second bullet
attribution|carries a tool's attribution (session-link, generated-footer)
ROWS
  refused "$D/unnamed-red.md" 'check `fast (3.14)` is red and `## Red checks` does not name it' \
    "a body that does not name its red check is refused, by name" \
    node tools/policy/policy_lint.mjs --pr-body "$D/unnamed-red.md" --head "$ZERO" --red 'fast (3.14)'
  # TWO null controls, not one. `good-none.md` answers every section with the
  # accepted WORD; `good.md` answers `## Friction` with a well-formed line. A
  # single fixture covering only `none` left the friction parser's accept path
  # unexercised, and the first real body written against this check was refused
  # for writing its rule id the way every other file in this corpus writes an
  # identifier. A rot fixture proves a check fires; only a healthy one that
  # exercises the same code path proves it fires for the right reason.
  if test -f .claude/workflows/policy_lint.mjs; then node .claude/workflows/policy_lint.mjs --pr-body "$D/good.md" --head "$ZERO" >/dev/null 2>&1; else node tools/policy/policy_lint.mjs --pr-body "$D/good.md" --head "$ZERO" >/dev/null 2>&1; fi
  st $? 0 "a healthy body with a well-formed friction line is silent (null control)"
  if test -f .claude/workflows/policy_lint.mjs; then node .claude/workflows/policy_lint.mjs --pr-body "$D/good-none.md" --head "$ZERO" >/dev/null 2>&1; else node tools/policy/policy_lint.mjs --pr-body "$D/good-none.md" --head "$ZERO" >/dev/null 2>&1; fi
  st $? 0 "a healthy body answering every section with a word is silent (null control)"
  if test -f .claude/workflows/policy_lint.mjs; then node .claude/workflows/policy_lint.mjs --pr-body "$D/good-claude-ai.md" --head "$ZERO" >/dev/null 2>&1; else node tools/policy/policy_lint.mjs --pr-body "$D/good-claude-ai.md" --head "$ZERO" >/dev/null 2>&1; fi
  st $? 0 "a healthy body naming claude.ai in another sense is silent (the attribution arm's null control)"

  # The hooks check, driven over one fixture per way a wiring can be wrong.
  # `empty` and `broken` matter most: a settings file with no hooks, and one
  # that does not parse, both read exactly like a working one to anybody who
  # only looks at whether the file is there.
  while IFS='|' read -r f say; do
    refused "$D/../hooks/$f.json" "$say" "a settings file whose hook is $f is refused, by name" \
      node tools/policy/policy_lint.mjs --hooks "$D/../hooks/$f.json"
  done <<'ROWS'
missing|  MISSING           PreToolUse    .claude/hooks/never-written.sh
empty|wires no hooks at all
unreadable|  UNREADABLE        Stop          echo hello
broken|broken.json does not parse
self-test-fails|  SELF-TEST FAILED  Stop          .claude/hooks/always-fails.sh
bad-matcher|  MATCHER BLIND     PreToolUse    .claude/hooks/pre-edit.sh
bad-type|  BAD TYPE          Stop
bash-under-edit-matcher|  MATCHER BLIND     PreToolUse    .claude/hooks/pre-bash.sh
ROWS
  if test -f .claude/workflows/policy_lint.mjs; then hk=$(node .claude/workflows/policy_lint.mjs --hooks 2>&1); else hk=$(node tools/policy/policy_lint.mjs --hooks 2>&1); fi
  r=$?; st "$r" 0 "this repository's own wired hooks pass (null control)"
  [ "$r" -eq 0 ] || printf '%s\n' "$hk" | grep -v '^  ok' | sed 's/^/       | /' | tail -12

  # The session-start hook's self-test under a git whose clock advances 70 s per
  # call: `origin/main at:` is git's relative `%cr`, so a self-test that
  # compares two reports byte for byte fails on a clock tick, as main did
  # minutes after a merge (R10-HOTFIX-MAIN-IST-RED, 22 passed 2 failed). The
  # shim sets the clock only when the self-test has not pinned one, so the row
  # passes when the self-test pins its own and fails when it does not.
  tk=$(mktemp -d); mkdir -p "$tk/bin"; gt=$(command -v git)
  printf '#!/bin/bash\nf="%s/clk"; n=$(( $(cat "$f" 2>/dev/null || echo 0) + 70 )); echo "$n" > "$f"\nexport GIT_TEST_DATE_NOW="${GIT_TEST_DATE_NOW:-$(( $(date +%%s) + n ))}"\nexec "%s" "$@"\n' "$tk" "$gt" > "$tk/bin/git"
  chmod +x "$tk/bin/git"
  hk=$(PATH="$tk/bin:$PATH" bash .claude/hooks/session-start.sh --self-test 2>&1); r=$?
  st "$r" 0 "the session-start self-test passes while git's clock ticks between its reports (null control)"
  [ "$r" -eq 0 ] || printf '%s\n' "$hk" | grep -v '^  ok' | sed 's/^/       | /' | tail -12
  rm -rf "$tk"

  # A missing matcher, `""` and `"*"` are Claude Code's own "match every tool"
  # spellings, not a pattern to compile -- `"*"` alone threw out of `RegExp`
  # and read as MATCHER BLIND on a group that in fact fires on every edit
  # (Cloud reviewer 2, PR #1692). Each fixture below is otherwise a complete,
  # correctly-wired settings file, so a regression here shows up as this
  # loop's REFUSE, not as the bad-matcher.json loop's silence.
  # The output is kept, and printed when a row fails: this row failed once
  # in five serial runs on a loaded box (R9-RCA-prepr-tmp) and did not
  # reproduce in 18 more, and a discarded output left nothing to read.
  for f in star-matcher no-matcher empty-matcher bash-matcher; do
    if test -f .claude/workflows/policy_lint.mjs; then hk=$(node .claude/workflows/policy_lint.mjs --hooks "$D/../hooks/$f.json" 2>&1); else hk=$(node tools/policy/policy_lint.mjs --hooks "$D/../hooks/$f.json" 2>&1); fi
    r=$?; st "$r" 0 "a settings file whose PreToolUse matcher is $f passes (null control)"
    [ "$r" -eq 0 ] || printf '%s\n' "$hk" | grep -v '^  ok' | sed 's/^/       | /' | tail -12
  done

  # The push-order verdict, one fixture per branch shape. Named in a list rather
  # than globbed, for the same reason the two loops above are: a glob that
  # matches nothing runs no assertions and prints the same "0 failed" a passing
  # set does. A missing file is a FAIL, not a skip.
  #
  # TWO assertions per fixture, because the #694 review found the defect in the
  # half that had none: the verdict function was right and the CALL SITE fed it
  # the wrong ref. So each fixture states which ref the shape must be compared
  # against as well as what the comparison must return, and `@{u}` is not among
  # the fields -- removing it from the input set is the repair.
  for f in detached no-upstream remote-at-head unpushed-head remote-ahead diverged main-tracking; do
    c="$D/upstream/$f.case"
    if [ ! -f "$c" ]; then st 1 0 "the $f push-order fixture is present"; continue; fi
    IFS=' ' read -r br rem up behind ahead want wantref why < <(grep -vE '^#|^[[:space:]]*$' "$c" | head -1)
    got=$(pr_head_ref "$br" "$rem") || got='-'
    st "$got" "${wantref:-?}" "${why:-$f} -- compared against ${wantref:-?}"
    push_order "$up" "$behind" "$ahead"
    st $? "${want:-?}" "${why:-$f}"
  done

  # Step 7a, driven through `figures_check` -- the function the step calls, so
  # a call site that stops calling it fails here. The rot fixture is the #715
  # defect itself, `--arg` passed to `gh api`; the null control is the same
  # fixture set's healthy body, whose figure names an in-tree instrument.
  # The exit status alone does not pin WHICH instrument the step runs: another
  # body check refuses the same rot fixture and passes the same healthy one, so
  # a `figures_check` rewired to it would satisfy a status-only assertion. Each
  # arm therefore also reads a string only this instrument prints.
  figures_check tools/policy/fixtures/figures/gh-arg.md >"$ST_ROOT/figst.$$" 2>&1
  st $? 1 "a body whose figure command cannot resolve is refused"
  grep -q -- 'has no `--arg` flag' "$ST_ROOT/figst.$$"
  st $? 0 "and the step's own output names the flag, so the step runs the figure check"
  figures_check "$D/good.md" >"$ST_ROOT/figst.$$" 2>&1
  st $? 0 "a body whose figure command resolves is silent (null control)"
  grep -q '0 refused' "$ST_ROOT/figst.$$"
  st $? 0 "and it reached a verdict rather than examining nothing (null control)"
  rm -f "$ST_ROOT/figst.$$"

  # Step 7's body check, driven through `body_check` -- the function the step
  # calls -- over ONE body and three path lists. One arm alone would pin a check
  # that always fires or never does, and "never does" is the state this script
  # shipped in: with no `--paths-file`, `policyPaths` was empty, `## Approval`
  # could not be required, and every branch read `ok pr-body`.
  #
  # `needs-approval.md` is the fixture for both directions because it differs
  # from the healthy body in exactly one thing -- no `## Approval` -- so the
  # only variable across these arms is the diff.
  #
  # THE NON-POLICY ARM IS THE CONTROL THAT MATTERS MORE. Over-firing here would
  # refuse every ordinary pull request in this repository, and a refusal that
  # fires on everything pins nothing. The exit status alone does not pin WHICH
  # refusal fired -- this body is refusable on other grounds by other flags -- so
  # the policy arm also reads the approval gate's own sentence.
  body_check "$D/needs-approval.md" "$ZERO" '' "$D/paths-real.txt" >"$ST_ROOT/bodyst.$$" 2>&1
  st $? 1 "a body with no \`## Approval\` is refused when the diff touches a policy path"
  grep -q 'no `## Approval` section' "$ST_ROOT/bodyst.$$"
  st $? 0 "and the refusal is the approval gate's own, so the paths reached the check"
  body_check "$D/needs-approval.md" "$ZERO" '' "$D/paths-nonpolicy.txt" >/dev/null 2>&1
  st $? 0 "the same body is silent when the diff touches no policy path (null control)"
  body_check "$D/needs-approval.md" "$ZERO" '' "$D/paths-empty.txt" >/dev/null 2>&1
  st $? 1 "a path list that derived nothing is refused, not read as \"touches no policy file\""
  rm -f "$ST_ROOT/bodyst.$$"

  # Step 7c, driven through `reds_line` -- the function the step calls -- over
  # a throwaway repository whose two pushed commits carry OFFLINE check-run
  # fixtures under tools/policy/fixtures/red-ancestry/, one per way the
  # ancestry can look. The commits are built with fixed dates so their SHAs are
  # deterministic and the fixtures are keyed by them: a later edit to this
  # construction changes the SHAs, the stub finds no fixture, and these rows
  # FAIL rather than pass vacuously. The stub replaces the `gh` binary word
  # (`PREPR_GH`) with identical argv, so the URL and the jq key are built by
  # the production code the step runs, and real `jq` applies that key over the
  # fixture JSON -- no network, in CI's self-test job exactly as here.
  #
  # The throwaway repository is reached through GIT_DIR rather than `cd`: the
  # body check must still run from THIS tree, because policy_lint.mjs's entry
  # guard compares `process.argv[1]` with the realpath of its own module and a
  # copy or symlink reached from another directory silently runs nothing.
  DABS=$(cd "$D" && pwd -P)
  RAFIX=$(cd tools/policy/fixtures/red-ancestry && pwd -P)
  RA=$(mktemp -d)
  export PREPR_NO_ALERTS=1   # the rows below never reach code scanning; the alert rows opt in
  export PREPR_ANCESTRY_TTL_S=0 HPO_STATE_DIR; HPO_STATE_DIR=$(mktemp -d)   # no kept read crosses a fixture; the cache rows below opt in
  (
    set -e; throwaway_git_env; cd "$RA"; throwaway_git_init . -q -b main
    git config user.name st; git config user.email st@st
    git remote add origin https://github.com/tvofi/heatpump_optimizer.git
    # The identity is pinned through the environment, not only `git config`:
    # GIT_AUTHOR_NAME in a seat's ambient environment outranks user.name and
    # changes both commit SHAs, so every fixture below went unfound (7 rows).
    export GIT_AUTHOR_NAME=st GIT_AUTHOR_EMAIL=st@st GIT_COMMITTER_NAME=st GIT_COMMITTER_EMAIL=st@st
    export GIT_AUTHOR_DATE='2005-04-07T22:13:13 +0000'
    export GIT_COMMITTER_DATE='2005-04-07T22:13:13 +0000'
    echo a > code; git add -A; git -c commit.gpgsign=false commit -qm base
    git -c commit.gpgsign=false checkout -q -b fix
    echo b > code; git -c commit.gpgsign=false commit -qam one
    echo c > code; git -c commit.gpgsign=false commit -qam two
    git update-ref refs/remotes/origin/fix fix
    git update-ref refs/remotes/origin/main main
  ) >/dev/null 2>&1
  cat >"$RA/gh" <<'EOS'
#!/bin/bash
# serves $REDFIX/<sha>.json through the jq filter prepr passed, like gh api
set -u
filter=""; url=""; prev=""
for a in "$@"; do
  [ "$prev" = "--jq" ] && filter=$a
  case "$a" in repos/*/commits/*/check-runs) url=$a ;; esac
  prev=$a
done
[ -n "$filter" ] && [ -n "$url" ] || exit 5
[ -z "${CALLS:-}" ] || echo "$url" >>"$CALLS"
sha=${url#*/commits/}; sha=${sha%/check-runs}
[ -f "$REDFIX/$sha.json" ] || exit 1
exec jq -r "$filter" "$REDFIX/$sha.json"
EOS
  chmod +x "$RA/gh"
  printf '#!/bin/bash\nexit 1\n' >"$RA/ghdead"; chmod +x "$RA/ghdead"
  ra() { # case dir, body file, remote ref -> "<rc>:$line"
    local out r
    out=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/$1" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
      reds_line "$DABS/$2" "$ZERO" '' "$DABS/paths-nonpolicy.txt" "${3:-origin/fix}")
    r=$?
    echo "$r:$out"
  }
  got=$(ra red unnamed-red.md)
  st "${got%%:*}" 1 "a red an earlier pushed commit carried and the body does not name is refused"
  case "$got" in *'fast (3.14)'*'does not name it'*) st 1 1 "and the refusal is the red gate's own, naming the check";; *) st 0 1 "and the refusal is the red gate's own, naming the check";; esac
  got=$(ra red red-answered.md)
  st "${got%%:*}" 0 "the same ancestry with a body that names the red passes (null control)"
  case "$got" in *'answers every red'*) st 1 1 "and the ok line names what was answered";; *) st 0 1 "and the ok line names what was answered";; esac
  # A refusal on any ground but the red prints THAT ground, not only the count
  # (R10-FLY-BUDGET-LEAF): #2545, #2558 and #2582 were refused for a prose
  # `## Friction` line and the step printed `PR-BODY: N error(s)`, so the
  # reason had to be re-derived by hand. The plant is the answered fixture
  # with its Friction line turned to prose; red-answered.md above is its null.
  sed '/^## Friction/,/^## Contribution licence/ s/^none$/The scoped scripts need the seat venv./' "$DABS/red-answered.md" >"$RA/friction-prose.md"
  got=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/red" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
    reds_line "$RA/friction-prose.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" origin/fix)
  st $? 1 "an answered red with a prose ## Friction line is refused"
  case "$got" in *'`## Friction` line does not parse'*) st 1 1 "and the refusal prints the error, not only its count";; *) st 0 1 "and the refusal prints the error, not only its count";; esac
  # BOTH GROUNDS IN ONE BODY: body_refusal's precedence, pinned. Each pair of
  # its three alternatives (the red's sentence, the first ERROR, the count
  # line) gets a body carrying both, asserting which one wins: red over count
  # and ERROR over count are the two rows above; this is red over ERROR. The
  # plant is unnamed-red.md with its Friction line turned to prose, so
  # policy_lint prints the Friction ERROR FIRST and only the precedence makes
  # the red's sentence win. The count suffix is the one sign a second error
  # exists, so the row reads it too. The single-error rows above are its null.
  sed '/^## Friction/,/^## Contribution licence/ s/^none$/The scoped scripts need the seat venv./' "$DABS/unnamed-red.md" >"$RA/both-grounds.md"
  got=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/red" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
    reds_line "$RA/both-grounds.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" origin/fix)
  st $? 1 "an unnamed red AND a prose ## Friction line is refused"
  case "$got" in *'fast (3.14)'*'does not name it'*'(2 error line(s) in all)') st 1 1 "and the refusal is the red's sentence, not the earlier Friction error, with both counted";; *) st 0 1 "and the refusal is the red's sentence, not the earlier Friction error, with both counted";; esac
  got=$(ra green red-answered.md)
  st "${got%%:*}" 0 "an ancestry whose only failure is pr-contract's own run passes (the exclusion key)"
  case "$got" in *'no red check run stands'*) st 1 1 "and the ok line says no red stands, so green was measured, not assumed";; *) st 0 1 "and the ok line says no red stands, so green was measured, not assumed";; esac
  got=$(ra bare red-answered.md)
  st "${got%%:*}" 3 "an ancestry no commit of which carries any check run skips, never refuses"
  case "$got" in *'no pushed commit carries any check run'*) st 1 1 "and the skip line names the boundary";; *) st 0 1 "and the skip line names the boundary";; esac
  got=$(ra red red-answered.md origin/main)
  st "${got%%:*}" 3 "a branch nothing of which is pushed past the merge base skips"
  got=$(ra red red-answered.md origin/never-pushed)
  st "${got%%:*}" 3 "a remote head ref that does not resolve skips"
  out=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/red" GITHUB_TOKEN= GH_TOKEN= PREPR_GH="$RA/ghdead" \
    reds_line "$DABS/red-answered.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" origin/fix)
  st $? 3 "no credential gh can use skips the arm (never refuses)"
  case "$out" in *no\ token*) st 1 1 "and the skip line says why";; *) st 0 1 "and the skip line says why";; esac
  out=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/red" GITHUB_TOKEN=selftest PREPR_GH="$RA/no-such-gh" \
    reds_line "$DABS/red-answered.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" origin/fix)
  st $? 3 "an absent gh skips the arm (never refuses)"
  case "$out" in *gh\ is\ absent*) st 1 1 "and the skip line says why";; *) st 0 1 "and the skip line says why";; esac
  # PC-1113-13 / ANCESTRY-REDS-PER-COMMIT-READS: the calls one ancestry read makes grow with the
  # branch's commits, so they are counted (the stub appends each url to $CALLS) over a 520-commit
  # branch whose every commit is green, then with a red on an ancestor, then warm.
  LONG=$(mktemp -d); LFIX=$(mktemp -d); LCALLS="$LONG.calls"
  (
    set -e; throwaway_git_env; cd "$LONG"; throwaway_git_init . -q -b main
    git config user.name st; git config user.email st@st
    git remote add origin https://github.com/tvofi/heatpump_optimizer.git
    export GIT_AUTHOR_NAME=st GIT_AUTHOR_EMAIL=st@st GIT_COMMITTER_NAME=st GIT_COMMITTER_EMAIL=st@st
    export GIT_AUTHOR_DATE='2005-04-07T22:13:13 +0000' GIT_COMMITTER_DATE='2005-04-07T22:13:13 +0000'
    echo a > code; git add -A; git -c commit.gpgsign=false commit -qm base
    tree=$(git write-tree); parent=$(git rev-parse HEAD)
    for i in $(seq 1 520); do parent=$(git commit-tree "$tree" -p "$parent" -m "c$i"); done
    git update-ref refs/remotes/origin/long "$parent"; git update-ref refs/remotes/origin/main main
  ) >/dev/null 2>&1
  long_shas=$(GIT_DIR="$LONG/.git" git rev-list main..origin/long)
  for sha in $long_shas; do
    printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"2020-01-01T00:00:00Z"}]}' >"$LFIX/$sha.json"
  done
  lreds() { # ttl, extra env... -> "<rc>:<names joined>:<calls>"
    local ttl=$1 out r; shift; : >"$LCALLS"
    out=$(GIT_DIR="$LONG/.git" REDFIX="$LFIX" CALLS="$LCALLS" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
      PREPR_ANCESTRY_TTL_S="$ttl" HPO_STATE_DIR="$LSTATE" ancestry_reds origin/long); r=$?
    echo "$r:$(echo $out):$(wc -l <"$LCALLS" | tr -d ' ')"
  }
  LSTATE=$(mktemp -d)
  got=$(lreds 0)
  st "$got" "0::520" "an all-green 520-commit branch reads each commit once: 520 calls, the total_count read with it (the merge base made 520 and then one more for the total)"
  got=$(lreds 3600); got2=$(lreds 3600)
  st "$got2" "0::1" "a second run in the hour reads the branch tip alone: every other commit's runs were final and are kept"
  oldest=$(printf '%s\n' $long_shas | sed -n 100p)
  printf '{"total_count":2,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"2020-01-01T00:00:00Z"},{"name":"closures","status":"completed","conclusion":"failure","completed_at":"2020-01-01T00:00:00Z"}]}' >"$LFIX/$oldest.json"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  got=$(lreds 3600); got2=$(lreds 3600)
  st "$got" "0:closures:520" "a red on an ancestor commit is named on the cold read"
  st "$got2" "0:closures:1" "and on the warm read, from the kept lines (no answered red lost)"
  pending=$(printf '%s\n' $long_shas | sed -n 7p)
  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"in_progress","conclusion":null}]}' >"$LFIX/$pending.json"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  lreds 3600 >/dev/null; got2=$(lreds 3600)
  st "$got2" "0:closures:2" "a commit with a run still pending is read again each time (never kept), as is the tip; the other 518 are kept"
  got=$(lreds 0)
  st "$got" "0:closures:520" "null control: with the keeping off (TTL 0) every commit is read, so the 2 above is the cache's"
  # The kept reads' age is set, not waited for: main's run 47443200354 read 520 calls here when the
  # TTL-0 pass above took over 30 s on a loaded runner, so every file it wrote was too old by the
  # time this pass read it. Each kept file is stamped 5 s before a clock `date +%s` answers from.
  LCLOCK="$LONG.clock"; mkdir -p "$LCLOCK"
  printf '#!/bin/sh\n[ "$1" = "+%%s" ] && [ -n "$FAKE_NOW" ] && { echo "$FAKE_NOW"; exit 0; }\nexec /bin/date "$@"\n' >"$LCLOCK/date"
  chmod +x "$LCLOCK/date"
  lage() { # seconds -> every kept read's mtime that many seconds before FAKE_NOW
    python3 -I -c 'import glob, os, sys
t = int(sys.argv[2]) - int(sys.argv[3])
for p in glob.glob(os.path.join(sys.argv[1], "prepr-ancestry", "*")): os.utime(p, (t, t))' "$LSTATE" "$FAKE_NOW" "$1"
  }
  FAKE_NOW=$(date +%s); export FAKE_NOW
  lage 5; got=$(PATH="$LCLOCK:$PATH" lreds 30)
  st "$got" "0:closures:2" "a bound under a minute keeps a read made seconds ago: the age is whole seconds (find -mmin's whole minutes made 30 s a bound of 0)"
  lage 40; got=$(PATH="$LCLOCK:$PATH" lreds 30)
  st "$got" "0:closures:520" "and a read 40 s old is read again under the same bound and clock (null control: the bound bites)"
  unset FAKE_NOW
  # A commit carrying no check run yet (just pushed, CI not queued) has no final runs: its read
  # is never kept, so a red that lands on it within the hour is named on the next read.
  for sha in "$oldest" "$pending"; do
    printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"2020-01-01T00:00:00Z"}]}' >"$LFIX/$sha.json"
  done
  tip=$(printf '%s\n' $long_shas | sed -n 1p) zero=$(printf '%s\n' $long_shas | sed -n 2p)
  printf '{"total_count":0,"check_runs":[]}' >"$LFIX/$zero.json"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  got=$(lreds 3600)
  st "$got" "0::520" "a commit with no check run yet is read cold with the other 519 (no red stands)"
  printf '{"total_count":1,"check_runs":[{"name":"closures","status":"completed","conclusion":"failure","completed_at":"2020-01-01T00:00:00Z"}]}' >"$LFIX/$zero.json"
  got2=$(lreds 3600)
  st "$got2" "0:closures:2" "a red landing on that commit in the hour is named on the warm read: it and the tip alone are read again, never kept"
  # R11-CARRY-PREDICT carry 9: a commit whose runs all completed inside the settle window may still
  # gain one (a workflow held or chained behind another), so its read is not kept either.
  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$zero.json"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  lreds 3600 >/dev/null; got2=$(lreds 3600)
  st "$got2" "0::2" "a commit whose runs completed inside the settle window is read again, never kept"
  printf '{"total_count":2,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"2020-01-01T00:00:00Z"},{"name":"late","status":"completed","conclusion":"failure","completed_at":"%s"}]}' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$zero.json"
  got2=$(lreds 3600)
  st "$got2" "0:late:2" "so the run created after the others completed is named on the warm read"
  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":null}]}' >"$LFIX/$zero.json"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  lreds 3600 >/dev/null; got2=$(lreds 3600)
  st "$got2" "0::2" "a completed run with no completion time is never kept (no time, no settle)"
  t=$(( $(date +%s) - 120 ))
  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
    "$(date -u -d "@$t" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -r "$t" +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$zero.json"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  lreds 3600 >/dev/null; got2=$(lreds 3600)
  st "$got2" "0::2" "a run completed 120 s ago is inside the default window: read again"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  PREPR_ANCESTRY_SETTLE_S=60 lreds 3600 >/dev/null; got2=$(PREPR_ANCESTRY_SETTLE_S=60 lreds 3600)
  st "$got2" "0::1" "null control: past a 60 s window the same read is kept, so the 2 above is the window's"
  # R11-PREDICT-RESIDUE carry 3: a remote ref's tip gains runs whenever its pull request's events
  # fire (4637 s after the last completion on fc11b95d8a), past any settle window, so its read is
  # never kept; the same read on a commit no ref points at is (null control).
  t=$(( $(date +%s) - 4637 ))
  t=$(date -u -d "@$t" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -r "$t" +%Y-%m-%dT%H:%M:%SZ)
  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
    "$t" >"$LFIX/$zero.json"
  cp "$LFIX/$zero.json" "$LFIX/$tip.json"
  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
  lreds 3600 >/dev/null
  printf '{"total_count":2,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"},{"name":"late","status":"completed","conclusion":"failure","completed_at":"%s"}]}' \
    "$t" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$tip.json"
  got2=$(lreds 3600)
  st "$got2" "0:late:1" "a run created on the branch tip 4637 s after its others completed is named on the warm read: a tip is never kept"
  cp "$LFIX/$tip.json" "$LFIX/$zero.json"
  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
    "$t" >"$LFIX/$tip.json"
  got2=$(lreds 3600)
  st "$got2" "0::1" "null control: the same late run on a commit no ref points at is not read, its read 4637 s settled is kept"
  : >"$LCALLS"
  GIT_DIR="$RA/.git" REDFIX="$RAFIX/green" CALLS="$LCALLS" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
    PREPR_ANCESTRY_TTL_S=0 HPO_STATE_DIR="$(mktemp -d)" ancestry_reds origin/fix >/dev/null
  st "$(wc -l <"$LCALLS" | tr -d ' ')" 2 "null control: a 2-commit all-green branch makes 2 calls (the merge base made 3), never more than before"
  rm -rf "$LONG" "$LFIX" "$LONG.calls" "$LONG.clock" "$LSTATE"
  # The alert listing (R4-1): `alert_reds` runs tools/pr/local_alerts.py, replaced here
  # by a script printing one alert line (the plant) or none (the null). An alert is a
  # red the body must name; a listing that could not be read says so and never refuses.
  printf '#!/usr/bin/env python3\nprint("code-scanning alert 5 (py/x)")\n' >"$RA/alerts-one.py"
  printf '#!/usr/bin/env python3\n' >"$RA/alerts-none.py"
  got=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/green" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
    PREPR_NO_ALERTS= PREPR_LOCAL_ALERTS="$RA/alerts-one.py" \
    reds_line "$DABS/red-answered.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" origin/fix)
  st $? 1 "an open code-scanning alert the body does not name is refused"
  case "$got" in *'code-scanning alert 5 (py/x)'*'does not name it'*) st 1 1 "and the refusal names the alert";; *) st 0 1 "and the refusal names the alert";; esac
  got=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/green" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
    PREPR_NO_ALERTS= PREPR_LOCAL_ALERTS="$RA/alerts-none.py" \
    reds_line "$DABS/red-answered.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" origin/fix)
  st $? 0 "a listing with no alert passes (null control)"
  got=$(GIT_DIR="$RA/.git" REDFIX="$RAFIX/green" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
    reds_line "$DABS/red-answered.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" origin/fix)
  st $? 0 "alerts that were not read leave the arm passing, never refusing"
  case "$got" in '[code-scanning alerts NOT READ'*) st 1 1 "and the line says they were not read";; *) st 0 1 "and the line says they were not read";; esac
  # P351: `reds_arm`, the one read step 1a2 runs BEFORE the heavy slot and
  # `--body-check --pr-branch` runs at the handoff. The ref fetch and the path
  # list are stubbed (no remote here); the check runs, the jq key and the body
  # check are the production ones.
  arm() { # case dir, body file, remote head ref -> "<rc>:$line"
    local out r
    out=$(reds_head_sha() { return 0; }; diff_paths() { cp "$DABS/paths-nonpolicy.txt" "$2"; }
      GIT_DIR="$RA/.git" REDFIX="$RAFIX/$1" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
      reds_arm "$DABS/$2" x "$3" "$ZERO" 2>&1); r=$?
    echo "$r:$out"
  }
  got=$(arm red unnamed-red.md origin/fix)
  st "${got%%:*}" 1 "reds_arm refuses a body that leaves an ancestry red unanswered (P351)"
  case "$got" in *'does not name it'*) st 1 1 "and the refusal is the red gate's own sentence";; *) st 0 1 "and the refusal is the red gate's own sentence";; esac
  got=$(arm red red-answered.md origin/fix)
  st "${got%%:*}" 0 "reds_arm passes the body that answers it (null control)"
  got=$(arm red unnamed-red.md origin/never-pushed)
  st "${got%%:*}" 3 "reds_arm skips, never refuses, when the remote head ref has no check runs to read"
  rm -rf "${RA:?}"

  # Step 7's budget arm, driven through `body_line` -- the function the step
  # calls -- over a throwaway repository reached through GIT_DIR, for the reason
  # 7c's rows give. Its base commit carries THIS tree's budget_raise_gate.py, so
  # the rows grade the gate the pull request will restore; `nogate` is a base
  # with none. Each arm also reads a string only its own path prints, because a
  # body check that refused on other grounds would satisfy a status alone.
  BR=$(mktemp -d)
  (
    set -e; throwaway_git_env; cd "$BR"; throwaway_git_init . -q -b main
    git config user.name st; git config user.email st@st
    echo a > README; git add -A; git -c commit.gpgsign=false commit -qm nogate; git tag nogate
    mkdir -p .claude/workflows tests
    cp "$OLDPWD/tools/policy/budget_raise_gate.py" .claude/workflows/
    printf '{\n "recorded_at": "x",\n "foo_loc": 10\n}\n' > tests/structure_budgets.json
    git add -A; git -c commit.gpgsign=false commit -qm base; git tag base
    git checkout -q -b raise base
    printf '{\n "recorded_at": "x",\n "foo_loc": 11\n}\n' > tests/structure_budgets.json
    git -c commit.gpgsign=false commit -qam raise
    git checkout -q -b lower base
    printf '{\n "recorded_at": "y",\n "foo_loc": 9\n}\n' > tests/structure_budgets.json
    git -c commit.gpgsign=false commit -qam lower
    git checkout -q -b docs base
    echo b > README; git -c commit.gpgsign=false commit -qam docs
  ) >/dev/null 2>&1
  bl() { # base, head, body -> "<rc>:$line"
    local out r
    out=$(GIT_DIR="$BR/.git" body_line "$DABS/$3" "$ZERO" '' "$DABS/paths-nonpolicy.txt" "$1" "$2")
    r=$?
    echo "$r:$out"
  }
  got=$(bl base raise unnamed-red.md)
  st "${got%%:*}" 1 "a diff raising a budget leaf with a body silent on budget-raise-gate is refused before the push"
  case "$got" in *'budget-raise-gate'*'does not name it'*) st 1 1 "and the refusal is the red gate's own, naming budget-raise-gate";; *) st 0 1 "and the refusal is the red gate's own, naming budget-raise-gate";; esac
  got=$(bl base raise budget-answered.md)
  st "${got%%:*}" 0 "the same raise with a body naming budget-raise-gate passes (null control)"
  case "$got" in *'1 budget raise'*'foo_loc'*) st 1 1 "and the ok line names the raise it fed";; *) st 0 1 "and the ok line names the raise it fed";; esac
  got=$(bl base lower unnamed-red.md)
  st "${got%%:*}" 0 "a budget re-recorded down owes no answer"
  case "$got" in *'no budget leaf raised'*) st 1 1 "and the ok line says no raise was found, so the gate ran";; *) st 0 1 "and the ok line says no raise was found, so the gate ran";; esac
  got=$(bl base docs unnamed-red.md)
  st "${got%%:*}" 0 "a diff touching no budget file passes"
  # Step 1a3's early arm (P208, carry 23), driven through `head_arm` over the same
  # fixture: a body whose `## Head` names another sha is refused with the
  # policy_lint line; the body naming this head passes (null control).
  BRH=$(git --git-dir="$BR/.git" rev-parse HEAD)
  sed "s/$ZERO/$BRH/g" "$DABS/budget-answered.md" > "$BR/head-ok.md"
  got=$(GIT_DIR="$BR/.git" head_arm "$DABS/budget-answered.md" base); r=$?
  st "$r" 1 "head_arm refuses a body whose ## Head names another sha, before any heavy step"
  case "$got" in *'`## Head` does not name'*) st 1 1 "and prints policy_lint's own line";; *) st 0 1 "and prints policy_lint's own line";; esac
  got=$(GIT_DIR="$BR/.git" head_arm "$BR/head-ok.md" base); r=$?
  st "$r" 0 "head_arm passes a body naming this head (null control)"
  hflow_ok=$(awk '/^# --- 1a3\./{f=1} /^# --- 1b0\./{exit} f' "$PREPR_PATH")
  st "$(grep -cF 'head_arm "$1" "$BASE"' <<<"$hflow_ok")" 1 "the main flow runs the early ## Head arm between the red-check arm and the priority/slot steps"
  # The same plant through step 7 (R10-FLY-BUDGET-LEAF): no raise, so the
  # line ends `no budget leaf raised`, and what precedes it must be the error.
  # `bl base docs unnamed-red.md` above is its null control.
  sed '/^## Friction/,/^## Contribution licence/ s/^none$/The scoped scripts need the seat venv./' "$DABS/unnamed-red.md" >"$BR/friction-prose.md"
  got=$(GIT_DIR="$BR/.git" body_line "$BR/friction-prose.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" base docs)
  st $? 1 "a body with a prose ## Friction line is refused before the push"
  case "$got" in *'`## Friction` line does not parse'*'no budget leaf raised'*) st 1 1 "and the refusal prints the error ahead of the budget verdict";; *) st 0 1 "and the refusal prints the error ahead of the budget verdict";; esac
  # Red over ERROR through step 7 (the pair rule above, at body_line's call
  # site): a raise makes budget-raise-gate a red the prose body also omits.
  got=$(GIT_DIR="$BR/.git" body_line "$BR/friction-prose.md" "$ZERO" '' "$DABS/paths-nonpolicy.txt" base raise)
  st $? 1 "a raise with a body silent on it AND a prose ## Friction line is refused"
  case "$got" in *'budget-raise-gate'*'does not name it'*'(2 error line(s) in all)'*) st 1 1 "and the refusal is the red's sentence, not the earlier Friction error, with both counted";; *) st 0 1 "and the refusal is the red's sentence, not the earlier Friction error, with both counted";; esac
  got=$(bl nogate raise unnamed-red.md)
  case "$got" in *'carries no budget_raise_gate.py'*) st 1 1 "a merge base with no gate skips the arm and says so";; *) st 0 1 "a merge base with no gate skips the arm and says so";; esac
  st "${got%%:*}" 0 "and the body check still runs, fed nothing (skip, never refuse)"
  # The mutation arm (R10-PREPR-UNPINNED-RED): an unpinned site step 6d listed
  # makes `mutation` a red the body must name. Plant: a site file holding one
  # key and a body silent on it. Null controls: the same site with the body
  # naming it, and an empty and an absent site file with the silent body.
  printf 'custom_components/heatpump_optimizer/away.py:12 CONST\n' > "$BR/unpinned-sites.txt"
  : > "$BR/no-sites.txt"
  blm() { # base, head, body, sites file -> "<rc>:$line"
    local out r
    out=$(GIT_DIR="$BR/.git" body_line "$DABS/$3" "$ZERO" '' "$DABS/paths-nonpolicy.txt" "$1" "$2" ${4:+"$4"})
    r=$?
    echo "$r:$out"
  }
  got=$(blm base docs unnamed-red.md "$BR/unpinned-sites.txt")
  st "${got%%:*}" 1 "an unpinned site with a body whose ## Red checks omits mutation is refused before the push"
  case "$got" in *'`mutation`'*'does not name it'*) st 1 1 "and the refusal is the red gate's own, naming mutation";; *) st 0 1 "and the refusal is the red gate's own, naming mutation";; esac
  got=$(blm base docs mutation-answered.md "$BR/unpinned-sites.txt")
  st "${got%%:*}" 0 "the same unpinned site with a body naming mutation passes (null control)"
  got=$(blm base docs unnamed-red.md "$BR/no-sites.txt")
  st "${got%%:*}" 0 "a diff with no unpinned site is unaffected by the silent body (null control)"
  got=$(blm base docs unnamed-red.md)
  st "${got%%:*}" 0 "and so is a caller passing no site file (null control)"
  got=$(blm base raise mutation-answered.md "$BR/unpinned-sites.txt")
  st "${got%%:*}" 1 "an unpinned site does not answer a budget raise: both reds are owed"
  rm -rf "${BR:?}"

  # Step 6c, driven through `copies_line` -- the function the step calls --
  # over a fixture tree holding THIS tree's tests/closure.py, one production
  # module and one test file, so the copy claim is the only variable.
  CR=$(mktemp -d)
  mkdir -p "$CR/tests" "$CR/custom_components/heatpump_optimizer"
  cp tests/closure.py "$CR/tests/"
  printf 'def heat_loss(x):\n    return x\n' > "$CR/custom_components/heatpump_optimizer/model.py"
  printf 'tests/thermal.py\n' > "$CR/changed-py.txt"
  printf 'README.md\ntests/golden/a.json\n' > "$CR/changed-none.txt"
  printf 'def heat_loss(x):\n    return 2 * x\n' > "$CR/tests/thermal.py"
  got=$(copies_line "$CR" "$CR/changed-py.txt"); r=$?
  st "$r" 1 "a test file defining a production top-level name is refused"
  case "$got" in *"COPY-CLAIMED: tests/thermal.py defines 'heat_loss'"*) st 1 1 "and the refusal is no-copies' own line";; *) st 0 1 "and the refusal is no-copies' own line";; esac
  printf 'def local_loss(x):\n    return 2 * x\n' > "$CR/tests/thermal.py"
  got=$(copies_line "$CR" "$CR/changed-py.txt"); r=$?
  st "$r" 0 "the same test with the name renamed passes (null control)"
  case "$got" in *'no test file defines a symbol production also defines'*) st 1 1 "and the ok line is no-copies' own, so it ran";; *) st 0 1 "and the ok line is no-copies' own, so it ran";; esac
  printf 'def heat_loss(x):\n    return 2 * x\n' > "$CR/tests/thermal.py"
  got=$(copies_line "$CR" "$CR/changed-none.txt"); r=$?
  st "$r" 3 "a diff touching no .py under tests/ or custom_components/ skips, even over a copy"
  case "$got" in *'changes no .py under tests/ or custom_components/'*) st 1 1 "and the skip line names the boundary";; *) st 0 1 "and the skip line names the boundary";; esac
  # V148: the interpreter is recorder_python's, never the bare PATH python3.
  CPB=$(mktemp -d); mkdir -p "$CPB/bin" "$CPB/good" "$CPB/state/venv-ci/bin" "$CPB/empty"
  printf '#!/bin/sh\nexit 1\n' > "$CPB/bin/python3"; chmod +x "$CPB/bin/python3"
  printf '#!/bin/sh\nexit 0\n' > "$CPB/state/venv-ci/bin/python3"; chmod +x "$CPB/state/venv-ci/bin/python3"
  printf '#!/bin/sh\necho "venv ran: $*"\n' > "$CPB/good/pyrun"; chmod +x "$CPB/good/pyrun"
  # A PATH whose first python3 cannot parse the tree, plus a parsing seat venv:
  # the venv runs (a wrapper that parses AND prints, so the run is visible).
  printf '#!/bin/sh\n[ "$1" = - ] && exit 0\necho "no-copies ran under the venv"\n' > "$CPB/state/venv-ci/bin/python3"
  got=$(HPO_STATE_DIR="$CPB/state" PATH="$CPB/bin:$PATH" copies_line "$CR" "$CR/changed-py.txt"); r=$?
  st "$r" 0 "a PATH python3 that cannot parse the tree is skipped for the parsing seat venv"
  case "$got" in *'no-copies ran under the venv'*) st 1 1 "and no-copies ran under that venv, not the bare python3";; *) st 0 1 "and no-copies ran under that venv, not the bare python3";; esac
  got=$(HPO_STATE_DIR="$CPB/empty" PATH="$CPB/bin:$PATH" copies_line "$CR" "$CR/changed-py.txt"); r=$?
  st "$r" 1 "with no interpreter that parses the tree no-copies is refused, never read as clean or skipped"
  case "$got" in *seat_venv.sh*) st 1 1 "and the refusal names seat_venv.sh";; *) st 0 1 "and the refusal names seat_venv.sh";; esac
  printf '#!/bin/sh\n[ "$1" = - ] && exit 0\necho "no-copies ran under the override"\n' > "$CPB/good/pyrun"
  got=$(HPO_RECORDER_PYTHON="$CPB/good/pyrun" HPO_STATE_DIR="$CPB/empty" PATH="$CPB/bin:$PATH" copies_line "$CR" "$CR/changed-py.txt"); r=$?
  case "$got" in *'under the override'*) st 1 1 "HPO_RECORDER_PYTHON naming a parsing interpreter is the one that runs (null control)";; *) st 0 1 "HPO_RECORDER_PYTHON naming a parsing interpreter is the one that runs (null control)";; esac
  # One resolution per run: with the cache set, the second ask replays the first.
  RC_CACHE="$CPB/cache"; : > "$RC_CACHE"
  first=$(PREPR_RECORDER_CACHE="$RC_CACHE" HPO_RECORDER_PYTHON="$CPB/good/pyrun" recorder_python)
  second=$(PREPR_RECORDER_CACHE="$RC_CACHE" HPO_RECORDER_PYTHON=/bin/false recorder_python)
  st "$second" "$first" "a second recorder_python in one run replays the cached resolution"
  rm -rf "${CPB:?}"
  rm -f "$CR/tests/closure.py"
  got=$(copies_line "$CR" "$CR/changed-py.txt"); r=$?
  st "$r" 3 "a tree with no tests/closure.py skips, never refuses"
  rm -rf "${CR:?}"

  # The layout guard, driven through `moved_line` over a throwaway repo that
  # holds THIS tree's tests/layout.py and layout.json: the base has a file at
  # the new home, so the move has landed, and a branch then adds one file.
  LR=$(mktemp -d)
  mkdir -p "$LR/tests" "$LR/dev/audit/harnesses"
  cp tests/layout.py tests/layout.json "$LR/tests/"
  echo "# h" > "$LR/dev/audit/harnesses/seed.py"
  lg() { git -C "$LR" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "$@"; }
  (lg init -q && lg checkout -q -b main && lg add -A && lg commit -qm base) >/dev/null 2>&1
  LB=$(lg rev-parse HEAD)
  # The retired directory is spelled in two halves: layout.py's own new-reference
  # arm refuses a literal citation of it in a live file.
  RD=tools/audit; RD=$RD/harnesses
  lg checkout -q -b retired >/dev/null 2>&1; mkdir -p "$LR/$RD"; echo "# h" > "$LR/$RD/new.py"
  lg add -A >/dev/null 2>&1; lg commit -qm retired >/dev/null 2>&1
  got=$(moved_line "$LR" "$LB"); r=$?
  st "$r" 1 "a new file under a landed-retired directory is refused"
  case "$got" in *'re-adds a moved path'*'dev/audit/harnesses/'*) st 1 1 "and the refusal names the new path";; *) st 0 1 "and the refusal names the new path";; esac
  lg checkout -q main >/dev/null 2>&1; lg checkout -q -b clean >/dev/null 2>&1; echo "# h" > "$LR/dev/audit/harnesses/new.py"
  lg add -A >/dev/null 2>&1; lg commit -qm clean >/dev/null 2>&1
  got=$(moved_line "$LR" "$LB"); r=$?
  st "$r" 0 "the same file at dev/audit/harnesses/ passes (null control)"
  case "$got" in *'GUARD: 0 refusal'*) st 1 1 "and the ok line is the guard's own, so it ran";; *) st 0 1 "and the ok line is the guard's own, so it ran";; esac
  lg checkout -q main >/dev/null 2>&1; lg checkout -q -b cite >/dev/null 2>&1; printf '# see %s/x.py\n' "$RD" >> "$LR/dev/audit/harnesses/seed.py"
  lg add -A >/dev/null 2>&1; lg commit -qm cite >/dev/null 2>&1
  got=$(moved_line "$LR" "$LB"); r=$?
  st "$r" 1 "a new line citing a retired path is refused"
  case "$got" in *'re-point the citation'*) st 1 1 "and the hint says to re-point the citation, not to place a file";; *) st 0 1 "and the hint says to re-point the citation, not to place a file";; esac
  lg checkout -q main >/dev/null 2>&1; lg checkout -q -b nocat >/dev/null 2>&1; mkdir -p "$LR/zz_no_category"; echo "# h" > "$LR/zz_no_category/x.md"
  lg add -A >/dev/null 2>&1; lg commit -qm nocat >/dev/null 2>&1
  got=$(moved_line "$LR" "$LB"); r=$?
  st "$r" 1 "a new file in no category is refused"
  case "$got" in *'place it where tests/layout.json says'*) st 1 1 "and a refusal with no new path does not say to move it there";; *) st 0 1 "and a refusal with no new path does not say to move it there";; esac
  rm -f "$LR/tests/layout.py"
  got=$(moved_line "$LR" "$LB"); r=$?
  st "$r" 3 "a tree with no tests/layout.py skips, never refuses"
  rm -rf "${LR:?}"

  # The diff-mutant step, driven through `mutants_line` over a throwaway repo
  # holding THIS tree's mutant_run.py: a branch adds lib.py (two mutable lines)
  # and a check under tests/ (never mutated) that pins both.
  MR=$(mktemp -d)
  mkdir -p "$MR/tools/audit/seat" "$MR/dev/audit/harnesses" "$MR/tests" "$MR/custom_components/heatpump_optimizer"
  echo '{}' > "$MR/custom_components/heatpump_optimizer/manifest.json"  # mutant_guard's repo-root marker
  cp tools/audit/seat/mutant_run.py "$MR/tools/audit/seat/"
  cp dev/audit/harnesses/mutant_guard.py "$MR/dev/audit/harnesses/"
  mg() { git -C "$MR" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "$@"; }
  (mg init -q && mg checkout -q -b main && mg add -A && mg commit -qm base) >/dev/null 2>&1
  MB=$(mg rev-parse HEAD)
  printf 'def f(x):\n    if x > 0:\n        return 1\n    return 0\n' > "$MR/lib.py"
  printf 'import sys\nsys.path.insert(0, ".")\nfrom lib import f\nsys.exit(0 if [f(v) for v in (-2, 0, 1, 2)] == [0, 0, 1, 1] else 1)\n' > "$MR/tests/check.py"
  (mg add -A && mg commit -qm branch) >/dev/null 2>&1
  got=$(MUTANT_IN_PLACE= mutants_line "$MR" "$MB" "false"); r=$?
  st "$r" 1 "a MUTANT_CMD failing on the unedited tree is refused, never read as no survivor"
  case "$got" in *'BASELINE FAILS'*) st 1 1 "and the refusal quotes mutant_run's own reason";; *) st 0 1 "and the refusal quotes mutant_run's own reason";; esac
  got=$(MUTANT_IN_PLACE= mutants_line "$MR" "$MB" "python3 tests/check.py"); r=$?
  st "$r" 0 "a check killing every mutant of the added lines passes (null control)"
  # A check that needs the checkout (git) fails the archive copy's baseline and
  # passes in place: the case MUTANT_IN_PLACE exists for, measured on 3379. The
  # archive-copy rows clear MUTANT_IN_PLACE: a fixer runs prepr with it set (fixer.md step 2).
  got=$(MUTANT_IN_PLACE= mutants_line "$MR" "$MB" "sh -c 'git rev-parse HEAD >/dev/null && python3 tests/check.py'"); r=$?
  st "$r" 1 "a check needing a git checkout measures nothing in the archive copy, and is refused"
  st "$( (export MUTANT_IN_PLACE=1 MUTANT_MAX=1; scrub_caller_env; echo "${MUTANT_IN_PLACE-unset},${MUTANT_MAX-unset}") )" "unset,unset" "and the entry scrub drops a caller's MUTANT_IN_PLACE and MUTANT_MAX, which that row's mutants_line reads"
  got=$(MUTANT_IN_PLACE=1 mutants_line "$MR" "$MB" "sh -c 'git rev-parse HEAD >/dev/null && python3 tests/check.py'"); r=$?
  st "$r" 0 "the same check under MUTANT_IN_PLACE=1 runs in the checkout and passes"
  # BSD/macOS wc pads its count ("       0"); the comparison is a string compare, so
  # it runs under a padding wc first on PATH, which Linux CI never sees (P676).
  # Both stubs ignore the host wc's width (strip, then emit one fixed form), so the
  # check is the same on GNU and BSD hosts: PW pads to 8, PN never pads.
  PW=$(mktemp -d); PN=$(mktemp -d)
  printf '#!/bin/sh\nn=$(/usr/bin/wc "$@" | tr -d " ")\nprintf "%%8s\\n" "$n"\n' > "$PW/wc"
  printf '#!/bin/sh\n/usr/bin/wc "$@" | tr -d " "\n' > "$PN/wc"
  chmod +x "$PW/wc" "$PN/wc"
  st "$(PATH="$PW:$PATH"; printf 'x\n' | wc -l)" "       1" "the padding wc stub pads its count, so the next comparison is measured under it (null control)"  # wc-raw: asserts the stub's own padding
  st "$(PATH="$PN:$PATH"; printf 'x\n' | wc -l)" "1" "the non-padding wc stub does not pad its count (null control)"  # wc-raw: asserts the stub's own padding
  st "$(PATH="$PW:$PATH"; mg status --porcelain | wc -l | tr -d ' ')" 0 "and the in-place run leaves the work tree clean, under a wc that pads its count"
  st "$(PATH="$PN:$PATH"; mg status --porcelain | wc -l | tr -d ' ')" 0 "and the in-place run leaves the work tree clean, under a wc that does not pad"
  rm -rf "${PW:?}" "${PN:?}"
  got=$(mutants_line "$MR" "$MB" "true"); r=$?
  st "$r" 2 "a command killing nothing reports its survivors, report only"
  nl=$(cd "$MR" && python3 -I tools/audit/seat/mutant_run.py --diff "$MB...HEAD" --cmd true --list | grep -c '^MUTANT lib.py:')
  st "$(grep -c '^SURVIVED lib.py:' <<<"$got"):$(grep -c '^SURVIVED' <<<"$got")" "$nl:$nl" "and names every listed mutant of lib.py, none of tests/check.py"
  got=$(mutants_line "$MR" "$MB" ""); r=$?
  st "$r" 3 "MUTANT_CMD unset skips"
  rm -rf "${MR:?}"

  # The raw-git check, driven through `throwaway_line` over a shared clone of
  # THIS tree (so the check's allow-list finds the files it names and no entry
  # reads stale): a raw `git init` committed into an instrument self-test is the
  # plant; the unplanted clone is the null control.
  TG=$(mktemp -d)
  throwaway_git_clone -q --shared . "$TG/r" >/dev/null 2>&1
  tg() { git -C "$TG/r" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "$@"; }
  got=$(throwaway_line "$TG/r"); r=$?
  st "$r" 0 "a tree with no raw repository build passes the raw-git check (null control)"
  case "$got" in *' 0 raw '*'site(s) refused, 0 stale allow'*) st 1 1 "and the ok line is the check's own, so it ran";; *) st 0 1 "and the ok line is the check's own, so it ran";; esac
  G=g; G=${G}it; I=in; I=${I}it   # spelled in halves: the check greps THIS file too
  printf '#!/bin/bash\n# an instrument self-test\n%s %s -q "$T"\n' "$G" "$I" > "$TG/r/tools/audit/probe_selftest.sh"
  tg add -A >/dev/null 2>&1; tg commit -qm raw >/dev/null 2>&1
  got=$(throwaway_line "$TG/r"); r=$?
  st "$r" 1 "a raw repository build in an instrument self-test is refused"
  case "$got" in *'REFUSE tools/audit/probe_selftest.sh:3'*'throwaway_git_init'*) st 1 1 "and the refusal names the file, the line and the helper";; *) st 0 1 "and the refusal names the file, the line and the helper";; esac
  rm -f "$TG/r/tests/throwaway_git.py"
  got=$(throwaway_line "$TG/r"); r=$?
  st "$r" 3 "a tree with no tests/throwaway_git.py skips, never refuses"
  rm -rf "${TG:?}"

  # The call site. Driving the two functions above does not pin that a step
  # calls them: the #1591 self-test drove a helper while the step kept calling
  # the old one. The main flow is the text after this self-test returns.
  flow=$(awk 'f{print} /^rc=0$/{f=1}' "$PREPR_PATH")
  case "$flow" in *'body_line "'*) true ;; *) false ;; esac
  st $? 0 "the pr-body step calls body_line, so a predicted raise reaches the body check before the push"
  case "$flow" in *'copies_line "'*) true ;; *) false ;; esac
  st $? 0 "the no-copies step calls copies_line, so a python diff runs closure.py no-copies before the push"
  case "$flow" in *'moved_line "'*) true ;; *) false ;; esac
  st $? 0 "the layout step calls moved_line, so a re-added moved path is refused before the push"
  case "$flow" in *'mutants_line "$PWD" "$BASE" "${MUTANT_CMD:-}"'*) true ;; *) false ;; esac
  st $? 0 "the diff-mutant step calls mutants_line, so a MUTANT_CMD that measures nothing is refused before the push"
  case "$flow" in *'throwaway_line "'*) true ;; *) false ;; esac
  st $? 0 "the repository-build step calls throwaway_line, so a raw build is refused ahead of the handoff"
  case "$flow" in *'"$BASE" HEAD "$UNPINNED_SITES"'*) true ;; *) false ;; esac
  st $? 0 "the pr-body step hands body_line the unpinned-site file, so mutation reaches the red check before the push"
  case "$(declare -f body_check)" in *'args+=(--base "$BASE")'*) true ;; *) false ;; esac
  st $? 0 "body_check hands policy_lint the base, so a raise with no \`## Raise justification\` is refused here and at body_push, not first at the train"

  # The degraded arm, asserted on BOTH keys because the first version of it
  # asserted a property the code did not have. A range that does not resolve must
  # make the DERIVATION fail, so the step refuses rather than handing the check a
  # list nothing wrote -- and it must leave no list behind either, so a caller
  # added later that reads the file rather than the status fails closed as well.
  # `git diff` exits 128 on an unknown revision, not 1, so the first assertion is
  # on the branch taken rather than on the number.
  rm -f "$ST_ROOT/bodyst.$$" "$ST_ROOT/bodyst.$$".part
  if diff_paths "$ZERO" "$ST_ROOT/bodyst.$$" >/dev/null 2>&1; then dp=0; else dp=1; fi
  st "$dp" 1 "a base that does not resolve makes the path derivation fail"
  if [ -e "$ST_ROOT/bodyst.$$" ] || [ -e "$ST_ROOT/bodyst.$$".part ]; then fp=1; else fp=0; fi
  st "$fp" 0 "and leaves no list behind, not even an empty one, so the file key fails closed too"
  rm -f "$ST_ROOT/bodyst.$$" "$ST_ROOT/bodyst.$$".part
  # The SUCCESS path's own temp-file assertion, which nothing pinned before: a
  # derivation that works must also leave no `.part` behind.
  #
  # WHAT IT DOES NOT PIN, measured rather than assumed. A first version of this
  # comment claimed the arm would catch a later edit replacing `mv` with `cp`.
  # It does not: driven, `cp -f` leaves `--self-test` at 48/0, because the
  # unconditional cleanup above removes the copy's leftover too. That is the
  # fix working rather than a hole -- under either verb no `.part` survives --
  # but the arm's reach is the PROPERTY, not the verb, and saying otherwise
  # would be a claim stronger than the check that backs it.
  diff_paths "$BASE_ST" "$ST_ROOT/bodyst.$$" >/dev/null 2>&1; dp=$?
  if [ -e "$ST_ROOT/bodyst.$$".part ]; then fp=1; else fp=0; fi
  st "$dp" 0 "a base that resolves makes the path derivation succeed (null control)"
  st "$fp" 0 "and leaves no \`.part\` behind either, so the temp file is the function's own"
  rm -f "$ST_ROOT/bodyst.$$" "$ST_ROOT/bodyst.$$".part

  # THE `mv`-FAILURE ARM, and it exists because the #1054 review measured the
  # leak rather than reasoning about it: the first form cleaned up only on the
  # redirect's failure, so a failing `mv` left 138 bytes of `.part` behind and
  # the caller's `rm -f "$PATHS"` did not name it.
  #
  # The shape is buildable, which is the only reason this is an arm rather than
  # a disclosure. `$2` is an existing DIRECTORY holding a non-empty directory
  # called `<basename>.part`, so the redirect succeeds -- `$2.part` is an
  # ordinary file beside it -- and `mv` then refuses, because moving that file
  # into `$2` would have to replace a directory that is not empty. Source and
  # destination share a parent by construction, so every permission-based way of
  # failing `mv` fails the redirect first and never reaches this path; this is
  # the one route that separates them.
  MVD=$(mktemp -d)
  mkdir -p "$MVD/d/d.part/occupied"
  diff_paths "$BASE_ST" "$MVD/d" >/dev/null 2>&1; dp=$?
  if [ -e "$MVD/d.part" ]; then fp=1; else fp=0; fi
  st "$dp" 1 "a derivation whose rename fails is refused"
  st "$fp" 0 "and cleans up after itself, so a failing \`mv\` leaks no \`.part\`"
  rm -rf "$MVD"

  # Step 5, driven through `stamp_paths` -- the function the step calls. The
  # over-fire control is the arm that matters: the step shipped keyed on the
  # manifest's file name and refused every manifest edit, so the arm that pins
  # "a non-version manifest edit passes" is the one the old predicate fails.
  # The other three are the stamp's own shapes, each of which must still refuse.
  got=$(stamp_paths '' '+  "quality_scale": "platinum",')
  st "$got" '' "a manifest edit that is not the version field passes (over-fire control)"
  got=$(stamp_paths '' '-  "version": "6.5.1",
+  "version": "6.5.2",')
  st "$got" 'custom_components/heatpump_optimizer/manifest.json(version)' "a manifest version bump is refused, and named by field"
  got=$(stamp_paths 'VERSION' '')
  st "$got" 'VERSION' "a VERSION edit is refused"
  got=$(stamp_paths 'VERSION' '-  "version": "6.5.0",
+  "version": "6.5.1",
+  "quality_scale": "platinum",')
  st "$got" 'VERSION custom_components/heatpump_optimizer/manifest.json(version)' "a stamp-shaped diff is refused on both, and the added key does not mask it"
  got=$(stamp_paths '' '' '+## v6.5.2')
  st "$got" 'RELEASE_NOTES.md(heading)' "a release-notes heading is refused, and named"
  got=$(stamp_paths '' '' '+### Fixed
+- a line under an existing release')
  st "$got" '' "a notes subsection or bullet passes (over-fire control)"

  # `version_edit` over real commits, because what it adds to `stamp_paths` is
  # the RANGE, and a range is only exercised by a history. One throwaway
  # repository: `base` forks `main` and every PR shape; `main` then stamps.
  # Each refusing arm is one file matcher, so dropping any matcher fails its
  # own line; the moved-main arm is the one two dots fail, because a two-dot
  # diff reports the stamp main made after the fork as the branch's; and the
  # merged arm is the ordinary state of a branch updated with `git merge`.
  VER=$(mktemp -d)
  (
    set -e; throwaway_git_env; cd "$VER"; throwaway_git_init . -q -b main
    git config user.name st; git config user.email st@st
    mkdir -p custom_components/heatpump_optimizer docs
    printf '6.5.1\n' > VERSION
    printf '{\n  "domain": "x",\n  "version": "6.5.1"\n}\n' > custom_components/heatpump_optimizer/manifest.json
    printf '# Notes\n\n## v6.5.1\n\n- a\n' > RELEASE_NOTES.md
    printf 'doc\n' > docs/a.md
    git add -A; git commit -qm base; git tag base
    pr() { git checkout -q -b "$1" base; shift; "$@"; git add -A; git commit -qm pr; }
    pr ver sh -c 'printf "6.5.2\n" > VERSION'
    pr man sh -c 'sed -i.bak "s/6.5.1/6.5.2/" custom_components/heatpump_optimizer/manifest.json && rm custom_components/heatpump_optimizer/manifest.json.bak'
    pr notes sh -c 'printf "# Notes\n\n## v6.5.2\n\n- b\n\n## v6.5.1\n\n- a\n" > RELEASE_NOTES.md'
    pr docs sh -c 'printf "more\n" >> docs/a.md'
    # THE BLINDED PAIR. `.gitattributes` is tracked, so the branch that bumps a
    # version owns whether its own diff has a body: `-diff` makes git print
    # `Binary files ... differ` instead of the hunks the two body matchers read.
    # Each is a separate branch so a regression on one file cannot be masked by
    # the other still refusing. `attr-only` is their null control -- the same
    # `.gitattributes` line with no version edit under it still passes, so an
    # implementation that simply refused any branch touching `.gitattributes`
    # fails here rather than reading as a fix.
    pr manattr sh -c 'sed -i.bak "s/6.5.1/6.5.2/" custom_components/heatpump_optimizer/manifest.json && rm custom_components/heatpump_optimizer/manifest.json.bak && printf "custom_components/heatpump_optimizer/manifest.json -diff\n" > .gitattributes'
    pr notesattr sh -c 'printf "# Notes\n\n## v6.5.2\n\n- b\n\n## v6.5.1\n\n- a\n" > RELEASE_NOTES.md && printf "RELEASE_NOTES.md -diff\n" > .gitattributes'
    pr attronly sh -c 'printf "custom_components/heatpump_optimizer/manifest.json -diff\nRELEASE_NOTES.md -diff\n" > .gitattributes'
    # AND THE OTHER HALF OF THE SAME SURFACE, which `--text` alone does not
    # cover. `diff=<driver>` with a `textconv` makes git diff a RENDERING of the
    # blob rather than the blob, and `--text` does not override it -- only
    # `--no-textconv` does. A driver whose textconv prints nothing therefore
    # produces a diff with no body at all, on a file git never called binary, so
    # the two body matchers read an empty string and the function returns its
    # all-clear. Without these arms `--no-textconv` is unpinned: dropping that
    # one flag passed every other check in this file while reopening the vector.
    # The driver is repo-local config, which is the shape a contributor controls
    # (`.git/config` is not tracked, but a `diff=` attribute IS, and a seat or a
    # runner that has ever set up a driver by that name supplies the other half).
    git config diff.blind.textconv true
    pr mantc sh -c 'sed -i.bak "s/6.5.1/6.5.2/" custom_components/heatpump_optimizer/manifest.json && rm custom_components/heatpump_optimizer/manifest.json.bak && printf "custom_components/heatpump_optimizer/manifest.json diff=blind\n" > .gitattributes'
    pr notestc sh -c 'printf "# Notes\n\n## v6.5.2\n\n- b\n\n## v6.5.1\n\n- a\n" > RELEASE_NOTES.md && printf "RELEASE_NOTES.md diff=blind\n" > .gitattributes'
    pr tconly sh -c 'printf "custom_components/heatpump_optimizer/manifest.json diff=blind\nRELEASE_NOTES.md diff=blind\n" > .gitattributes'
    git checkout -q main
    printf '6.5.2\n' > VERSION
    sed -i.bak 's/6.5.1/6.5.2/' custom_components/heatpump_optimizer/manifest.json && rm custom_components/heatpump_optimizer/manifest.json.bak
    printf '# Notes\n\n## v6.5.2\n\n- b\n\n## v6.5.1\n\n- a\n' > RELEASE_NOTES.md
    git commit -qam 'v6.5.2 stamp'
    git checkout -q -b merged docs; git merge -q --no-edit main
  ) >/dev/null 2>&1
  ve() { (cd "$VER" && version_edit "$@"); }
  # THE ATTRIBUTE ARMS NEED THE BRANCH CHECKED OUT, and that is not a fixture
  # convenience -- it is the shape CI runs in. `git diff` resolves attributes
  # from the WORKING TREE, not from the commits in the range, so a branch's own
  # `.gitattributes` only takes effect once that branch is what is checked out.
  # `pr-contract` checks the pull request out and then runs `--version-edit`, so
  # the branch's line is live there. Diffing the same two commits from a
  # different checkout -- which is what the arms above do -- reads the hunks
  # whatever the branch declared, and would have passed with no fix at all.
  veco() { (cd "$VER" && git checkout -q "$2" && version_edit "$@"); }
  got=$(ve base ver); st "$?:$got" '1:VERSION' "a pull request editing VERSION is refused"
  got=$(ve base man); st "$?:$got" '1:custom_components/heatpump_optimizer/manifest.json(version)' "a pull request editing the manifest version is refused"
  got=$(ve base notes); st "$?:$got" '1:RELEASE_NOTES.md(heading)' "a pull request adding a notes heading is refused"
  got=$(veco base manattr); st "$?:$got" '1:custom_components/heatpump_optimizer/manifest.json(version)' "a manifest version edit hidden by a .gitattributes -diff line is still refused"
  got=$(veco base notesattr); st "$?:$got" '1:RELEASE_NOTES.md(heading)' "a notes heading hidden by a .gitattributes -diff line is still refused"
  got=$(veco base attronly); st "$?:$got" '0:' "a .gitattributes-only pull request passes (over-fire control for the two arms above)"
  got=$(veco base mantc); st "$?:$got" '1:custom_components/heatpump_optimizer/manifest.json(version)' "a manifest version edit hidden by a diff=<driver> textconv is still refused"
  got=$(veco base notestc); st "$?:$got" '1:RELEASE_NOTES.md(heading)' "a notes heading hidden by a diff=<driver> textconv is still refused"
  got=$(veco base tconly); st "$?:$got" '0:' "a diff=<driver> line with no version edit under it passes (over-fire control for the two arms above)"
  (cd "$VER" && git checkout -q main)
  got=$(ve base docs); st "$?:$got" '0:' "a docs-only pull request passes (null control)"
  got=$(ve main docs); st "$?:$got" '0:' "a pull request whose main has stamped since it forked passes (the arm two dots fail)"
  got=$(ve main merged); st "$?:$got" '0:' "a pull request that merged a stamped main passes (null control)"
  got=$(ve no-such-ref docs); st "$?:$got" '2:' "a main ref that does not resolve is refused, not read as no edit"
  # The call site `pr-contract` runs, not only the function.
  out=$(cd "$VER" && bash "$OLDPWD/tools/pr/prepr.sh" --version-edit base ver 2>&1); st $? 1 "--version-edit exits non-zero on a VERSION edit"
  case "$out" in *"REFUSE no version edit"*VERSION*) st 1 1 "and names what it refused";; *) st 0 1 "and names what it refused";; esac
  (cd "$VER" && bash "$OLDPWD/tools/pr/prepr.sh" --version-edit main merged >/dev/null 2>&1); st $? 0 "--version-edit exits zero on a merged, stamped main (null control)"
  rm -rf "$VER"

  # The shared-root refusal, over real directories because the predicate resolves
  # them. The defect's two shapes refuse; a seat's own subdirectory and a bare
  # `mktemp -d` pass, so a predicate refusing every temp path fails here.
  SRD=$(mktemp -d); mkdir -p "$SRD/scratchpad/seat" "$SRD/t" "$SRD/h" "$SRD/claude-501"
  shared_root "$SRD/scratchpad/body.md"; st $? 0 "a body directly in a scratchpad is refused"
  shared_root /tmp/body.md; st $? 0 "a body directly in /tmp is refused"
  TMPDIR="$SRD/t" shared_root "$SRD/t/body.md"; st $? 0 "a body directly in \$TMPDIR is refused"
  MKF=$(mktemp); shared_root "$MKF"; st $? 0 "a plain mktemp file is refused (the stated choice)"; rm -f "$MKF"
  HOME="$SRD/h" shared_root "$SRD/h/body.md"; st $? 0 "a body directly in \$HOME is refused"  # home-ok: shared_root runs path tools only, no python
  shared_root "$SRD/claude-501/body.md"; st $? 0 "a body directly in a claude-<uid> root is refused"
  : > "$SRD/scratchpad/real.md"; ln -s "$SRD/scratchpad/real.md" "$SRD/scratchpad/seat/link.md"
  shared_root "$SRD/scratchpad/seat/link.md"; st $? 0 "a link in a seat directory to a root file is refused"
  : > "$SRD/scratchpad/seat/real.md"; ln -s "$SRD/scratchpad/seat/real.md" "$SRD/h/link.md"
  shared_root "$SRD/h/link.md"; st $? 1 "a link to a seat-directory file passes (null control)"
  shared_root "$SRD/scratchpad/seat/body.md"; st $? 1 "a body in the seat's own subdirectory passes (null control)"
  shared_root "$SRD/body.md"; st $? 1 "a body in a mktemp -d directory passes (null control)"
  # The call site, not only the function: the run stops after the body-path step.
  out=$(PREPR_BODY_PATH_ONLY=1 bash tools/pr/prepr.sh "$SRD/scratchpad/body.md" 2>&1); st $? 2 "prepr.sh refuses a root body at its call site"
  case "$out" in *"REFUSE   body path"*) st 1 1 "and names the step";; *) st 0 1 "and names the step";; esac
  out=$(PREPR_BODY_PATH_ONLY=1 bash tools/pr/prepr.sh "$SRD/scratchpad/seat/body.md" 2>&1); st $? 0 "and passes a seat body there (null control)"
  case "$out" in *"ok       body path"*) st 1 1 "printing an ok line, so a skipped step is visible";; *) st 0 1 "printing an ok line, so a skipped step is visible";; esac
  rm -rf "$SRD"

  [ "$(closure_lane tests/card_drift.mjs 0)" = node-needs-linux ]; st $? 0 "a node script is not recorded without strace"
  [ "$(closure_lane tests/card_drift.mjs 1)" = record ]; st $? 0 "and is recorded with it (null control)"
  [ "$(closure_lane tests/entities.py 0)" = record ]; st $? 0 "a Python script is recorded without strace"
  [ "$(closure_lane tests/stress.py 1)" = needs-lease ]; st $? 0 "stress.py is left to CI: a push takes no gate lease"
  st "$(closure_lane tests/entities.py 1)" record "a \`slot\` script is recorded here, inside the slot this run holds (#2267)"
  # The label above once sat in double quotes with bare backticks, so the shell ran
  # `slot` as a command and printed "line 1738: slot: command not found" in the
  # run's output (the label was also shifted by a stray argument). Drive the reader
  # over a planted line (null control) and over every script in tools/pr/.
  DQ=$(mktemp -d)
  printf '%s\n' 'echo "a `slot` b"' > "$DQ/bad.sh"
  printf '%s\n' 'echo "a \`slot\` b" '"'"'c `d` e'"'"' # f "`g`"' 'cat <<'"'"'X'"'"'' 'say "`h`"' 'X' > "$DQ/ok.sh"
  [ -n "$(dq_backticks "$DQ/bad.sh")" ]; st $? 0 "a backtick inside a double-quoted string is reported (null control)"
  [ -z "$(dq_backticks "$DQ/ok.sh")" ]; st $? 0 "and an escaped one, a single-quoted one, a comment and a heredoc are not"
  [ -z "$(dq_backticks tools/pr/*.sh)" ]; st $? 0 "no script in tools/pr/ runs a command inside a double-quoted label"
  # An unquoted (or escaped) heredoc delimiter runs a bare backtick in its body
  # (carry 6, #2386 e414e101); only a QUOTED delimiter hides it.
  printf '%s\n' 'cat <<X' 'say `h`' 'X' > "$DQ/hd-unquoted.sh"
  printf '%s\n' 'cat <<X' 'say "`h`"' 'X' > "$DQ/hd-unquoted-dq.sh"
  printf '%s\n' 'cat <<\X' 'say `h`' 'X' > "$DQ/hd-escaped.sh"
  printf '%s\n' 'cat <<-"X"' 'say `h`' 'X' 'echo "a `slot` b"' > "$DQ/hd-quoted-then-bad.sh"
  [ -n "$(dq_backticks "$DQ/hd-unquoted.sh")" ]; st $? 0 "a bare backtick in an unquoted heredoc body is reported"
  [ -n "$(dq_backticks "$DQ/hd-unquoted-dq.sh")" ]; st $? 0 "... also inside double quotes in that body"
  [ -z "$(dq_backticks "$DQ/hd-escaped.sh")" ]; st $? 0 "an escaped delimiter (<<\\X) hides its body (null control)"
  got=$(dq_backticks "$DQ/hd-quoted-then-bad.sh"); case "$got" in *:4:*) st 1 1 "a quoted heredoc hides its body and the scan resumes after it";; *) st 0 1 "a quoted heredoc hides its body and the scan resumes after it";; esac
  rm -rf "$DQ"

  # The heavy steps' closure-reachability skips (`heavy_declared`, `heavy_plan`
  # and `heavy_skip` above), over a throwaway clone with one fixture branch per
  # diff shape: a row-only diff skips every step with a provable read-set and
  # the skip names its disjointness; a diff to a measured gate script, a file
  # no measured table knows, and the agreement lane (which reads the branch's
  # own merge-subject history and is deliberately outside this) all run. The
  # weakening-mutation arms delete one skip condition at a time and require the
  # matching healthy arm to redden -- the gate may only ever ADD skips with
  # proven empty reachability, so a mutation that makes a skip fire without its
  # proof, or that takes a proof away, must be caught here, not on a reviewer.
  HS=$(mktemp -d)
  ORIG_MAIN=$(git rev-parse origin/main)
  (set -e; throwaway_git_clone -q --shared . "$HS/r"; cd "$HS/r"
    startbr=$(git symbolic-ref --quiet --short HEAD || :)
    git checkout -q --detach
    { [ -z "$startbr" ] || git branch -q -D "$startbr"; }
    git checkout -q -b hbase "$ORIG_MAIN"
    git checkout -q -b hrow; mkdir -p dev/programme/delivery; echo row > dev/programme/delivery/9999.md
    git add -A; git commit -qm row
    git checkout -q -b hfeat hbase; echo "# planted" >> tests/features.py; git commit -qam feat
    git checkout -q -b hunmapped hbase; echo "X = 1" > custom_components/heatpump_optimizer/zz_heavy_planted.py
    git add -A; git commit -qm unmapped) >/dev/null 2>&1
  hskip() { # branch, step, [function] -> "<rc>:<reason>"
    local out r
    out=$(cd "$HS/r" && git checkout -q "$1" && heavy_plan "$ORIG_MAIN" "$HS/plan.json" \
      && "${3:-heavy_skip}" "$2" "$HS/plan.json"); r=$?
    echo "$r:$out"
  }
  for s in "mutants" "field coverage" "register check"; do
    got=$(hskip hrow "$s")
    st "${got%%:*}" 0 "a row-only diff skips $s (the arm the mutation rows redden)"
    case "$got" in *"no hit in its declared path list"*) st 1 1 "and $s's skip line names the disjointness";; *) st 0 1 "and $s's skip line names the disjointness";; esac
  done
  got=$(hskip hrow "agreement lane")
  st "${got%%:*}" 1 "the agreement lane is never skipped: it reads the branch's own merge-subject history"
  case "$got" in *"no read-set is declared"*) st 1 1 "and says that no provable read-set exists for it";; *) st 0 1 "and says that no provable read-set exists for it";; esac
  for s in "mutants" "field coverage" "register check"; do
    got=$(hskip hfeat "$s")
    st "${got%%:*}" 1 "a diff to a measured gate script runs $s"
  done
  got=$(hskip hfeat "mutants")
  case "$got" in *"touches measured gate script(s) tests/features.py"*) st 1 1 "and the run reason names the gate script";; *) st 0 1 "and the run reason names the gate script";; esac
  for s in "mutants" "field coverage" "register check"; do
    got=$(hskip hunmapped "$s")
    st "${got%%:*}" 1 "a file no measured table knows runs $s (fail open, never skip)"
  done
  got=$(hskip hunmapped "mutants")
  case "$got" in *"cannot scope the diff"*) st 1 1 "and the run reason is the closure derivation's own";; *) st 0 1 "and the run reason is the closure derivation's own";; esac
  # THE WEAKENING MUTATIONS, one skip condition each. `nospec` deletes the
  # mutants entry from the spec, so its row-only skip has no proof left and
  # arm (a) reddens; `notouch` deletes the gate-script guard, so the features
  # diff would be skipped unproven and arm (b) reddens; `nocase` deletes the
  # unscopable-diff guard, so the unmapped file would be and arm (c) reddens.
  eval "$(declare -f heavy_skip | sed 's/^heavy_skip ()/heavy_skip_nospec ()/; s/"mutants": \[\], "field coverage"/"mutants_x": [], "field coverage"/')"
  got=$(hskip hrow "mutants" heavy_skip_nospec)
  st "${got%%:*}" 1 "MUTATION nospec: deleting one step's read-set reddens arm (a) -- no skip without its proof"
  eval "$(declare -f heavy_skip | sed 's/^heavy_skip ()/heavy_skip_notouch ()/; s/^if touched:$/if False:/')"
  got=$(hskip hfeat "mutants" heavy_skip_notouch)
  st "${got%%:*}" 0 "MUTATION notouch: deleting the gate-script guard reddens arm (b) -- the unproven skip fires"
  eval "$(declare -f heavy_skip | sed 's/^heavy_skip ()/heavy_skip_nocase ()/; s/^if case not in ("skip", "scoped"):$/if False:/')"
  got=$(hskip hunmapped "mutants" heavy_skip_nocase)
  st "${got%%:*}" 0 "MUTATION nocase: deleting the unscopable-diff guard reddens arm (c) -- the unproven skip fires"
  rm -f "$HS/plan.json"
  rm -rf "$HS"

  # R9-FR-5: the closures recorder's interpreter, resolved deliberately.
  # R9-FR-3 and R9-WEB-5 each lost a full prepr pass to the same defect:
  # derive_closures.sh records under the first python3 on PATH, and on a seat
  # whose PATH still resolves to pyenv 3.11 that interpreter cannot parse the
  # tree (the nested same-quote f-string in tests/entities.py is 3.12 syntax),
  # so the recording died at compile and step 6b refused it as "failed while
  # being recorded ... fix the script first" -- advice pointed at the wrong
  # artifact. The stub interpreters here stand for parse outcomes, so the
  # resolution logic is hermetic; the live probe's discrimination (this tree's
  # own 3.11 refused, the seat venv passed) is a body figure, not an arm.
  FB=$(mktemp -d); mkdir -p "$FB/bin" "$FB/goodbin" "$FB/empty"
  printf '#!/bin/sh\nexit 0\n' > "$FB/bin/goodpy"; chmod +x "$FB/bin/goodpy"
  printf '#!/bin/sh\nexit 1\n' > "$FB/bin/python3"; chmod +x "$FB/bin/python3"
  cp "$FB/bin/goodpy" "$FB/goodbin/python3"
  mkdir -p "$FB/state/venv-ci/bin"; cp "$FB/bin/goodpy" "$FB/state/venv-ci/bin/python3"
  mkdir -p "$FB/badstate/venv-ci/bin"; cp "$FB/bin/python3" "$FB/badstate/venv-ci/bin/python3"
  got=$(HPO_RECORDER_PYTHON=/bin/false PATH="$FB/goodbin:$PATH" recorder_python)
  st $? 1 "an override that cannot parse the tree is refused, never skipped past"
  grep -q 'HPO_RECORDER_PYTHON' <<<"$got"
  st $? 0 "and that refusal names the override, so it is not read as a missing venv"
  got=$(HPO_RECORDER_PYTHON="$FB/bin/goodpy" HPO_STATE_DIR="$FB/empty" PATH="$FB/bin:$PATH" recorder_python)
  st "$got" "$FB/bin/goodpy" "an override that parses the tree wins over every candidate behind it"
  got=$(HPO_STATE_DIR="$FB/state" PATH="$FB/goodbin:$PATH" recorder_python)
  st "$got" "$FB/state/venv-ci/bin/python3" "a parsing seat venv outranks a parsing ambient"
  got=$(HPO_STATE_DIR="$FB/badstate" PATH="$FB/goodbin:$PATH" recorder_python)
  st "$got" "python3" "a venv that cannot parse is skipped for a parsing ambient: the guard is the parse, not the path"
  got=$(HPO_STATE_DIR="$FB/empty" PATH="$FB/goodbin:$PATH" recorder_python)
  st "$got" "python3" "a parsing ambient is used as-is, so a recording under it is byte-unchanged (null control)"
  got=$(HPO_STATE_DIR="$FB/empty" PATH="$FB/bin:$PATH" recorder_python)
  st $? 1 "no candidate parsing the tree is refused before anything is recorded"
  grep -q 'seat_venv.sh' <<<"$got"
  st $? 0 "and that refusal names the venv build command, not the recording"

  # Steps 6a and 6b over a throwaway clone, driven through the functions the
  # steps print (`claims_line`, `closures_line`). Main claims a lane AFTER the
  # branches fork. Two fork from that main: one edits the claim file and keeps
  # main's list (refused as inherited); one never edits it (passes: a file
  # byte-identical to the fork point's claims nothing, R9-F10.8). One forked before
  # it writes only a delivery row (passes: CI compares with the fork point,
  # and main's tip would refuse it -- the #1591 review's E); one writes its
  # own claim (passes). For 6b a branch edits a selectable script and a stub
  # recorder hands back a recording built from the committed closure, so no
  # script runs: covered passes, an unlisted read refuses as UNDER-SCOPED,
  # the same read by a recording that exited 3 refuses as a failed recording.
  CLM=$(mktemp -d)
  G="git -c user.name=prepr -c user.email=prepr@selftest -c commit.gpgsign=false"
  # `git clone` of a local, non-bare repository checks out a branch with the
  # SAME NAME the source has checked out -- so on a push to `main` (where
  # this self-test's own checkout IS `main`) the clone starts on a branch
  # already named `main`, and the synthetic `$G checkout -q -b main fork`
  # below collides with it ("a branch named 'main' already exists"),
  # aborting this whole `&&` chain before `inh` is ever created. Detach and
  # delete whatever the clone started on first, so the fixture is hermetic
  # to the outer checkout's branch name -- `main` included.
  (throwaway_git_clone -q --shared . "$CLM/r" && cd "$CLM/r" \
    && startbr=$($G symbolic-ref --quiet --short HEAD || :) \
    && $G checkout -q --detach \
    && { [ -z "$startbr" ] || $G branch -q -D "$startbr"; } \
    && $G checkout -q -b fork \
    && $G checkout -q -b rec && mkdir -p docs/delivery && echo row > docs/delivery/9999.md \
    && $G add -A && $G commit -qm rec \
    && $G checkout -q -b sk fork && mkdir -p dev/governance/rules && echo note > dev/governance/rules/9999.md \
    && $G add -A && $G commit -qm sk \
    && $G checkout -q -b own fork && echo "# own" >> custom_components/heatpump_optimizer/away.py \
    && echo "own_lane  # this branch's claim" >> tests/golden/claimed_drift.txt && $G commit -qam own \
    && $G checkout -q -b cl fork && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam cl \
    && $G checkout -q -b fl fork && echo "# a gate file" >> tests/closure.py && $G commit -qam fl \
    && $G checkout -q -b main fork && echo "main_lane  # claimed on main after the fork" >> tests/golden/claimed_drift.txt \
    && $G commit -qam main && git update-ref refs/remotes/origin/main main \
    && $G checkout -q -b unt && echo "# unt" >> custom_components/heatpump_optimizer/away.py \
    && $G commit -qam unt \
    && $G checkout -q -b inh main && echo "# inh" >> custom_components/heatpump_optimizer/away.py \
    && echo "# a note this branch wrote" >> tests/golden/claimed_drift.txt \
    && $G commit -qam inh) >/dev/null 2>&1
  claims_at() { (cd "$CLM/r" && git checkout -q "$1" && got=$(claims_line); echo "$?:$(printf '%s' "$got" | grep -o -e '--drop-inherited' -e 'restore both' | head -1)"); }
  got=$(claims_at inh); st "$got" '1:--drop-inherited' "6a refuses a branch that edited the claim file and kept main's list, naming --drop-inherited"
  got=$(claims_at unt); st "$got" '0:' "6a passes a branch that never edited the claim file it inherited (R9-F10.8)"
  got=$(claims_at rec); st "$got" '0:' "6a passes a row-only branch forked before main claimed (the fork point, not the tip)"
  got=$(claims_at own); st "$got" '0:' "6a passes a branch that writes its own claim (null control)"
  # #2028: body_check hands policy_lint the paths the base already had
  # (`--existing-file`), as pr-contract does. Without it every delivery row the
  # diff names voids the main-reporter exemption -- the pull request's OWN new
  # row included -- so open_pr.sh's row push refused a body for a red main
  # carried (`delivery-status`, `nightly-status`) that CI's contract exempts.
  (cd "$CLM/r" && $G checkout -q -b rowadd fork && mkdir -p dev/programme/delivery \
    && echo row > dev/programme/delivery/9999.md && $G add -A && $G commit -qm rowadd \
    && $G checkout -q -b rowedit rowadd && echo edited > dev/programme/delivery/9999.md \
    && $G commit -qam rowedit) >/dev/null 2>&1
  # An EMPTY required file is an unreadable set, so these two arms drive the
  # exemption as it stood before the 2026-11-07 ruling; the third gives the set.
  : > "$CLM/req-unread"; echo gate > "$CLM/req-gate"
  row_red() { (cd "$CLM/r" && git checkout -q "$1" \
    && git diff --no-renames --name-only "$2"...HEAD > "$CLM/rowpaths" \
    && BASE=$2 PREPR_REQUIRED_FILE=$3 body_check "$D/good-none.md" "$ZERO" "" "$CLM/rowpaths" "governance / delivery-status" \
    >/dev/null 2>&1; echo $?); }
  st "$(row_red rowadd fork "$CLM/req-unread")" 0 "pr-body exempts a main-graded red when the diff only ADDS its own delivery row"
  st "$(row_red rowedit rowadd "$CLM/req-unread")" 1 "and still owes it when the diff edits a row the base had (null control)"
  st "$(row_red rowedit rowadd "$CLM/req-gate")" 0 "under a read required set, delivery-status is owed nothing even on an edited base row (tvofi 2026-11-07)"

  mkdir "$CLM/ok" "$CLM/under" "$CLM/dead" "$CLM/over" "$CLM/fast" "$CLM/mixed"
  python3 - "$CLM" <<'PY'
import json, pathlib, subprocess, sys
d = pathlib.Path(sys.argv[1])
cl = json.loads(pathlib.Path("tests/closures.json").read_text())["closures"]
tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split()
def make_rec(s, over=None):
    files = cl[s]
    extra = next(f for f in tracked if f not in files and f.endswith(".md"))
    rec = {"script": s, "rc": 0, "seconds": 0.1, "files": files, "spawned": [], "how": "audithook+sys.modules", "argv": [s]}
    return dict(rec, **({"files": files + [extra]} if over is None else over))
s = "tests/wood_advisor.py"
for sub, over in (("ok", {}), ("under", None), ("dead", {"rc": 3, "files": make_rec(s)["files"]})):
    (d / sub / "wood_advisor.py.json").write_text(json.dumps(make_rec(s, over)))
for sub, sc in (("over", "tests/entities.py"), ("fast", "tests/golden.py")):
    (d / sub / (pathlib.Path(sc).name + ".json")).write_text(json.dumps(make_rec(sc)))
    (d / "mixed" / (pathlib.Path(sc).name + ".json")).write_text(json.dumps(make_rec(sc)))
PY
  printf '#!/bin/bash\n[ -n "${CALLLOG:-}" ] && printf '"'"'%%s\\n'"'"' "$1" >> "$CALLLOG"\nmkdir -p "$5"\nif [ "$1" = "--scripts-from" ]; then\n  while read -r s; do\n    [ -n "$s" ] || continue\n    cp "$FIXTURE_REC/$(basename "$s").json" "$5/"\n    [ -n "${PYLOG:-}" ] && printf '"'"'%%s\\n'"'"' "${PYTHON-}" >> "$PYLOG"\n  done < "$2"\nelse\n  cp "$FIXTURE_REC/$(basename "$2").json" "$5/"\n  [ -n "${PYLOG:-}" ] && printf '"'"'%%s\\n'"'"' "${PYTHON-}" >> "$PYLOG"\nfi\nexit 0\n' > "$CLM/rec.sh"; chmod +x "$CLM/rec.sh"
  # The recording arms below drive the recorder, so they name the off-Linux
  # opt-in: off Linux the default is now the skip its own arms pin, and CI
  # runs this self-test on Linux. See the platform arms after them.
  closures_at() { (cd "$CLM/r" && git checkout -q "$1" && got=$(PREPR_RECORD_CLOSURES=1 PREPR_RECORD="$CLM/rec.sh" FIXTURE_REC="$CLM/$2" closures_line fork); echo "$?:${got%%:*}"); }
  got=$(closures_at cl ok); st "$got" '0:scoped recordings are covered' "6b passes a scoped script its committed closure covers (null control)"
  got=$(closures_at cl under); st "$got" '1:UNDER-SCOPED' "6b refuses a scoped script that reads an unlisted file as UNDER-SCOPED"
  got=$(closures_at cl dead); st "$got" '1:failed while being recorded' "6b refuses a recording that exited non-zero as failed, not UNDER-SCOPED"
  # P849: closures_verdict delegates to ci_predict.py --closure-remedy so a
  # script above gate_lock.LEASE_SECONDS names closures-autofix instead of --single.
  cp "$CLM/r/tools/pr/ci_predict.py" "$CLM/ci_predict.bak"
  cp tools/pr/ci_predict.py "$CLM/r/tools/pr/ci_predict.py"
  got=$(cd "$CLM/r" && closures_verdict "$CLM/over" 2>&1); r=$?
  st "$r" 1 "6b verdict refuses an oversized UNDER-SCOPED recording (tests/entities.py)"
  case "$got" in *closures-autofix*) r=0 ;; *) r=1 ;; esac
  case "$got" in *--single*|*derive_closures.sh*) r=1 ;; esac
  st "$r" 0 "6b verdict directs tests/entities.py (> LEASE_SECONDS) to closures-autofix only, never --single ($got)"
  got=$(cd "$CLM/r" && closures_verdict "$CLM/fast" 2>&1); r=$?
  st "$r" 1 "6b verdict refuses a fast UNDER-SCOPED recording (tests/golden.py)"
  case "$got" in *'derive_closures.sh --single tests/golden.py'*) r=0 ;; *) r=1 ;; esac
  case "$got" in *'wait for CI'*) r=1 ;; esac
  st "$r" 0 "6b verdict keeps --single for tests/golden.py (<= LEASE_SECONDS, null control) ($got)"
  got=$(cd "$CLM/r" && closures_verdict "$CLM/mixed" 2>&1); r=$?
  case "$got" in *'derive_closures.sh --single tests/golden.py'*'closures-autofix'*) r=0 ;; *) r=1 ;; esac
  case "$got" in *'--single tests/entities.py'*) r=1 ;; esac
  st "$r" 0 "6b verdict splits mixed fast+oversized scripts ($got)"
  mv "$CLM/ci_predict.bak" "$CLM/r/tools/pr/ci_predict.py"
  # `sk`, not `rec`: the inert_reads rule (#2109's fix) makes a NEW file
  # under docs/ reach tests/doc_claims.py's recorded read (docs/site/ is one
  # level below its parent), so `rec` -- a delivery row under docs/, kept for
  # the claims arms above -- now derives scoped. The skip arm needs a diff
  # genuinely outside every recorded reach; dev/governance/ is one at both
  # ends (pinned in tests/entities.py beside the rule itself).
  got=$(closures_at sk under); st "${got%%:*}" 3 "6b skips a diff that reaches no selectable script, recording nothing"
  # The platform decision (tvofi, 2026-10-20): off Linux the scoped recordings
  # are CI's -- its required `closures` context records them and
  # `closures-autofix` commits the recording -- unless PREPR_RECORD_CLOSURES
  # names a lane that needs a first-green head. The predicate reads `uname`,
  # so a shell function of that name inside the arm's own subshell stands for
  # the host and these arms run the same on a Darwin seat and a Linux runner.
  # The bad override proves the skip still owes no recorder interpreter.
  CL_TXT=$( ( cd "$CLM/r" && git checkout -q cl && uname() { printf 'Darwin\n'; } \
    && HPO_RECORDER_PYTHON=/bin/false PREPR_RECORD="$CLM/rec.sh" FIXTURE_REC="$CLM/ok" closures_line fork ) ); CL_RC=$?
  st "$CL_RC" 3 "6b leaves a scoped diff's recordings to CI off Linux by default, owing no recorder interpreter"
  grep -q '`closures` context' <<<"$CL_TXT" && grep -q '`closures-autofix`' <<<"$CL_TXT"
  st $? 0 "and the skip line names the CI context and the autofix job that own them"
  grep -q 'PREPR_RECORD_CLOSURES=1' <<<"$CL_TXT"
  st $? 0 "and names the opt-in that records locally instead"
  closures_run() { # branch fixture linux|darwin [opt-in]; sets CL_RC and CL_TXT
    CL_TXT=$( ( cd "$CLM/r" && git checkout -q "$1" \
      && if [ "${3:-linux}" = darwin ]; then uname() { printf 'Darwin\n'; }; else uname() { printf 'Linux\n'; }; fi \
      && PREPR_RECORD_CLOSURES="${4:-}" PREPR_RECORD="$CLM/rec.sh" FIXTURE_REC="$CLM/$2" closures_line fork ) )
    CL_RC=$?
  }
  closures_run cl ok darwin 1
  st "$CL_RC" 0 "6b's opt-in records off Linux for a lane that needs a first-green head"
  closures_run cl under darwin 1
  st "$CL_RC" 1 "and the opt-in still refuses a closure its recording does not cover (null control)"
  closures_run cl ok darwin 0
  st "$CL_RC" 3 "and PREPR_RECORD_CLOSURES=0 is no opt-in: the recordings stay CI's"
  closures_run cl under linux ""
  st "$CL_RC" 1 "6b on Linux still records and still refuses an uncovered closure (null control)"
  closures_run fl under linux ""
  st "$CL_RC" 3 "6b skips a diff it cannot scope (full), recording nothing"
  [ "$CL_TXT" = "the diff cannot be scoped, so CI re-records every closure; a full derive here is forbidden" ]
  st $? 0 "and the full case's line is byte-identical to the one it printed before the platform decision"
  closures_run sk under linux ""
  st "$CL_RC" 3 "and a skip-case diff still skips"
  [ "$CL_TXT" = "the diff reaches no selectable script's closure" ]
  st $? 0 "and the skip case's line is byte-identical too"
  # THE RECORDER DIES WITH THE PREPR (tvofi, 2026-10-20). A stopped prepr left
  # derive_closures.sh reparented to launchd and running to completion -- two
  # such orphans ran 20 and 38 minutes, and they fed the box's load. The
  # driver is the prepr as step 6b runs it: a bash of its own, so its `$$` is
  # the pid the watchdog polls, with the prepr's signal traps installed and
  # step 6b's own statement, copied out of this file at its `6b.` marker into
  # the driver's text, so a change to that call site is what the arms run. It
  # is copied, never `eval`ed: bash runs a trap at once inside an `eval`ed
  # command substitution, which would hide the deferral. It leads its own process
  # group, so the group arm signals the prepr's group and nothing of this
  # self-test. The sleeper stands for the recorder, and forks one lane as
  # derive_closures.sh forks its recording lanes, so an arm sees a reap of
  # the recorder's pid that orphans its group. A process counts as alive by
  # its `ps` state, not `kill -0`: a container's PID 1 may leave a zombie
  # unreaped, and `kill -0` reads a zombie as alive.
  PREPR_ABS=$(cd "$(dirname "$PREPR_PATH")" && pwd)/$(basename "$PREPR_PATH")
  SP="$CLM/sleeper.pid"
  cat > "$CLM/sleeper.sh" <<EOF
#!/bin/bash
( sleep 300 ) & echo "\$!" > "$SP.lane"
echo "\$\$" > "$SP"
wait
EOF
  chmod +x "$CLM/sleeper.sh"
  cat > "$CLM/drv.sh" <<EOF
#!/bin/bash
cd "$CLM/r" || exit 9
eval "\$(awk '/^rc=0\$/{exit} {print}' '$PREPR_ABS')"
exit_on_signals
say() { :; }; step() { :; }
unset PREPR_SKIP_CLOSURES; BASE=fork
export PREPR_RECORD="$CLM/sleeper.sh" PREPR_RECORD_CLOSURES=1
EOF
  awk '/^# --- 6b\./{f=1} f&&/^if /{p=1} p{print} p&&/^fi$/{exit}' "$PREPR_ABS" >> "$CLM/drv.sh"
  chmod +x "$CLM/drv.sh"
  ( cd "$CLM/r" && git checkout -q cl ) >/dev/null 2>&1
  alive() { local s; s=$(ps -o stat= -p "$1" 2>/dev/null) && [ -n "$s" ] && [ "${s#Z}" = "$s" ]; }
  reap_arm() { # signal, prepr|group; sets REAP to "<prepr>:<recorder>:<lane>" alive 5 s after the signal
    local dpid spid lpid i
    : > "$SP"; : > "$SP.lane"
    ( set -m; bash "$CLM/drv.sh" </dev/null >/dev/null 2>&1 & echo "$!" > "$CLM/drv.pid" )
    dpid=$(cat "$CLM/drv.pid")
    for i in $(seq 1 1200); do [ -s "$SP" ] && break; sleep 0.1; done
    spid=$(cat "$SP" 2>/dev/null); lpid=$(cat "$SP.lane" 2>/dev/null)
    if [ -z "$spid" ] || [ -z "$lpid" ]; then REAP=unstarted; kill -KILL -- -"$dpid" 2>/dev/null; return; fi
    if [ "$2" = group ]; then kill -"$1" -- -"$dpid"; else kill -"$1" "$dpid"; fi
    for i in $(seq 1 50); do
      alive "$dpid" || alive "$spid" || alive "$lpid" || break; sleep 0.1
    done
    REAP=""
    for i in "$dpid" "$spid" "$lpid"; do REAP="$REAP$(alive "$i" && echo alive || echo gone):"; done
    REAP=${REAP%:}
    kill -KILL -- -"$spid" "$spid" "$lpid" -"$dpid" "$dpid" 2>/dev/null
  }
  reap_arm KILL prepr
  st "$REAP" gone:gone:gone "a KILL to the prepr leaves no recorder or recorder lane running behind it (the orphan the watchdog closes)"
  reap_arm TERM prepr
  st "$REAP" gone:gone:gone "a TERM to the prepr alone ends it, its recorder and the recorder's lane at once, not when the recording finishes"
  reap_arm TERM group
  st "$REAP" gone:gone:gone "a TERM to the prepr's process group ends it, its recorder and the recorder's lane"
  # R1 (the round-9 merge-path pre-study): the whole recordable scoped set
  # reaches the recorder as ONE --scripts-from lane run -- a serial --single
  # per script pays the SUM of the recordings where the lane run pays a lane
  # MAX. The stub logs every call it receives; at the merge base this arm
  # failed with the log holding --single. `cl` is again the scoped branch.
  : > "$CLM/calls"
  full=$(cd "$CLM/r" && git checkout -q cl \
    && PREPR_RECORD_CLOSURES=1 PREPR_RECORD="$CLM/rec.sh" FIXTURE_REC="$CLM/ok" CALLLOG="$CLM/calls" \
       closures_line fork 2>&1); rc=$?
  st "$rc" 0 "6b drives the scoped set through the --scripts-from lane runner"
  [ "$(sort -u "$CLM/calls" | tr -d '\n')" = "--scripts-from" ]
  st $? 0 "and makes no serial --single call beside it (the merge-base arm's failure)"
  # R9-FR-5 through the step itself: the resolved interpreter reaches the
  # recorder as $PYTHON, and a resolution that refuses stops the step before
  # anything records. `cl` is the branch whose diff makes 6b scoped; the stub
  # recorder logs the PYTHON it received, since the out-dir it writes is
  # removed with the verdict. Inlined rather than through `closures_at`,
  # whose echo truncates at the first colon -- and the remedy text names
  # "seat venv: tools/audit/seat/seat_venv.sh".
  # A seat shim named python3 execs `$HPO_STATE_DIR/venv-ci/bin/python3`
  # (`seat_venv.sh --install-shims`). This arm points that variable at a stub,
  # so the shim turns `python3 tests/closure.py affected` into the stub and
  # the arm reports "derived no case" -- a red that is the shim, not the
  # recorder. Resolve an interpreter with the variable unset and put its
  # directory first on this one call. The stub stays the absolute path
  # `recorder_python` selects.
  realpy=$(env -u HPO_STATE_DIR python3 -c 'import sys; print(sys.executable)' 2>/dev/null) || realpy=""
  pybin=$PATH
  [ -n "$realpy" ] && pybin="$(dirname "$realpy"):$PATH"
  : > "$CLM/pylog"
  full=$(cd "$CLM/r" && git checkout -q cl \
    && PREPR_RECORD_CLOSURES=1 PREPR_RECORD="$CLM/rec.sh" FIXTURE_REC="$CLM/ok" PYLOG="$CLM/pylog" \
       HPO_STATE_DIR="$FB/state" PATH="$pybin" \
       closures_line fork 2>&1); rc=$?
  st "$rc" 0 "6b records under the interpreter the resolution chose (the R9-FR-3/R9-WEB-5 arm)"
  [ "$(tail -1 "$CLM/pylog")" = "$FB/state/venv-ci/bin/python3" ]
  st $? 0 "and the recorder received that interpreter as \$PYTHON"
  : > "$CLM/pylog"
  full=$(cd "$CLM/r" && git checkout -q cl \
    && PREPR_RECORD_CLOSURES=1 PREPR_RECORD="$CLM/rec.sh" FIXTURE_REC="$CLM/ok" PYLOG="$CLM/pylog" \
       HPO_RECORDER_PYTHON=/bin/false closures_line fork 2>&1); rc=$?
  st "$rc" 1 "6b refuses an override that cannot parse the tree instead of recording under it"
  grep -q 'seat_venv.sh' <<<"$full"
  st $? 0 "and the step's refusal names the venv build command"
  [ ! -s "$CLM/pylog" ]
  st $? 0 "and nothing recorded under the refused interpreter"
  # Step 6d over a throwaway clone, through `predict_line`: a null branch (a
  # comment in a selectable script) must stay quiet, and each red the
  # predictor names is planted alone on its own branch and must trip it with
  # its own PREDICT line -- R9-RO-11's perturbation, one arm per class.
  # The fixture's origin/main re-records tests/structure_budgets.json at its own
  # tree: body_push's review packet runs tests/structure.py on each zz-lint head
  # merged with it, so a host checkout over a budget (a PR's merge ref) refused
  # every body push the block expects to land (r11-hotfix-prepr-selftest-zzlint).
  # The table is breached first (class_excess_loc 0), so every host takes the
  # over-budget path and the re-record is exercised wherever this runs.
  PDX=$(mktemp -d)
  (throwaway_git_clone -q --shared . "$PDX/r" && cd "$PDX/r" \
    && $G checkout -q --detach && $G checkout -q -b pfork \
    && git update-ref refs/remotes/origin/main pfork \
    && cp "$OLDPWD/tools/pr/ci_predict.py" tools/pr/ci_predict.py \
    && python3 -c "import json,pathlib as P;p=P.Path('tests/structure_budgets.json');t=json.loads(p.read_text());t['class_excess_loc']=0;s=json.dumps(t);p.write_text(s);P.Path('$PDX/breached.json').write_text(s)" \
    && python3 tests/structure.py --record --allow-regression="prepr self-test fixture: the host tree's ratchet verdict is not under test" \
    && $G add -A && $G commit -qm predictor --allow-empty \
    && git update-ref refs/remotes/origin/main HEAD \
    && $G checkout -q -b pnull && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam pnull \
    && $G checkout -q -b porphan origin/main && echo "X = 1" > custom_components/heatpump_optimizer/zz_planted.py \
    && $G add -A && $G commit -qm porphan \
    && $G checkout -q -b pimport origin/main && echo "X = 1" > custom_components/heatpump_optimizer/zz_planted.py \
    && echo "from . import zz_planted  # planted" >> custom_components/heatpump_optimizer/away.py \
    && $G add -A && $G commit -qm pimport \
    && $G checkout -q -b pfunc origin/main && echo "X = 1" > custom_components/heatpump_optimizer/zz_planted.py \
    && printf '\n\ndef _zz_planted():\n    from . import zz_planted\n    return zz_planted.X\n' >> custom_components/heatpump_optimizer/away.py \
    && $G add -A && $G commit -qm pfunc \
    && $G checkout -q -b pinert origin/main && echo "# planted" > dev/audit/harnesses/zz_planted.mjs \
    && $G add -A && $G commit -qm pinert \
    && $G checkout -q -b pexsib origin/main && echo "# planted" >> tools/audit/seat/ci_critpath.py \
    && PYTHONPATH=tests/hastub python3 -c "import sys,json;sys.path[:0]=['tests'];import closure as c;p=json.loads(c.CLOSURES.read_text());p['inert_reads']['tests/zz_reader.py']=['tools/audit/seat/'+n+'.py' for n in ('record_row','roster_lib','tmp_paths')];c.write_closures(c.CLOSURES,p)" \
    && $G commit -qam pexsib \
    && $G checkout -q -b pglobsib pexsib \
    && PYTHONPATH=tests/hastub python3 -c "import sys,json;sys.path[:0]=['tests'];import closure as c;p=json.loads(c.CLOSURES.read_text());p['inert_reads']['tests/zz_reader.py']=['tools/audit/seat/'+n+'.py' for n in ('plan_audit','pulse','sweep_render')];c.write_closures(c.CLOSURES,p)" \
    && $G commit -qam pglobsib \
    && $G checkout -q -b pleft origin/main \
    && PYTHONPATH=tests/hastub python3 -c "import sys,json,pathlib as P;sys.path[:0]=['tests'];import closure as c;t=json.loads(c.CLOSURES.read_text());h='tests/harness_headers.py';f=next(x for x in t['inert_reads'][h] if x.startswith('dev/audit/harnesses/') and x not in t['closures'][h] and c.is_inert(x));p=P.Path('tests/closure.py');s=p.read_text();p.write_text(s.replace('INERT_EXCEPT = (\\n','INERT_EXCEPT = (\\n    \\'%s\\',\\n'%f,1));P.Path('$PDX/left').write_text(f)" \
    && $G commit -qam pleft \
    && $G checkout -q -b pleftrec pleft \
    && PYTHONPATH=tests/hastub python3 -c "import sys,json,pathlib as P;sys.path[:0]=['tests'];import closure as c;p=json.loads(c.CLOSURES.read_text());f=P.Path('$PDX/left').read_text();[p['closures'].__setitem__(k,sorted(set(p['closures'][k])|{f})) for k,v in p['inert_reads'].items() if f in v];c.write_closures(c.CLOSURES,p)" \
    && $G commit -qam pleftrec \
    && $G checkout -q -b pedge origin/main && echo "import tools.audit.seat.moved_paths  # planted" >> tests/wood_advisor.py \
    && $G commit -qam pedge \
    && $G checkout -q -b plane origin/main && echo "# planted" > tests/zz_planted_check.py \
    && $G add -A && $G commit -qm plane \
    && $G checkout -q -b pmainred origin/main && echo "# planted on main" > tests/zz_main_unrecorded_check.py \
    && $G add -A && $G commit -qm pmainred \
    && $G checkout -q -b pinh pmainred && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam pinh \
    && $G checkout -q -b planes pmainred && echo "# a comment" >> tests/derive_closures.sh && $G commit -qam planes \
    && $G checkout -q -b pmut origin/main \
    && printf '\n\ndef _zz_planted(x):\n    if 0 < x < 3:\n        return 1\n    return 0\n' >> custom_components/heatpump_optimizer/away.py \
    && $G commit -qam pmut \
    && $G checkout -q -b pstale origin/main \
    && python3 -c "import pathlib as P;p=P.Path('custom_components/heatpump_optimizer/away.py');t=p.read_text();o='    return stored_instant(value, dt_util.DEFAULT_TIME_ZONE)\\n';assert o in t;p.write_text(t.replace(o,o[:-1]+' or None\\n'))" \
    && $G commit -qam pstale \
    && $G checkout -q -b pstaleun pstale && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam pstaleun) >/dev/null 2>&1
  python3 -I -c "import json,sys;sys.exit(json.load(open(sys.argv[1]))['class_excess_loc'] != 0)" "$PDX/breached.json" 2>/dev/null
  st $? 0 "the fixture's origin/main is cut from a breached budget table, so its re-record runs on every host (the body_push block's precondition)"
  predict_at() { (cd "$PDX/r" && git checkout -q "$1" && predict_line origin/main 2>&1 >/dev/null; echo "rc=$?"); }
  got=$(predict_at pnull); st "$(tail -1 <<<"$got")" rc=0 "6d stays quiet on a comment in a selectable script (null control)"
  got=$(predict_at porphan); grep -q 'PREDICT tests / fast (3.14) .*UNCLASSIFIED custom_components/heatpump_optimizer/zz_planted.py' <<<"$got"
  st $? 0 "6d predicts entities' refusal of a new file in no closure and not on INERT"
  got=$(predict_at pimport); grep -q 'PREDICT tests / closures .*UNDER-SCOPED custom_components/heatpump_optimizer/zz_planted.py: read by .*a new import from custom_components/heatpump_optimizer/away.py' <<<"$got"
  st $? 0 "6d predicts UNDER-SCOPED for a new import from a file a closure lists"
  got=$(predict_at pfunc); grep -q 'PREDICT tests / closures .*UNDER-SCOPED' <<<"$got"
  st $? 1 "6d predicts no UNDER-SCOPED for an import inside a function, which runs only when called (null control)"
  got=$(predict_at pinert); grep -q 'PREDICT tests / closures .*INERT READS tests/harness_headers.py: dev/audit/harnesses/zz_planted.mjs' <<<"$got"
  st $? 0 "6d predicts INERT READS for a new harness beside the ones a glob-reading script lists"
  got=$(cd "$PDX/r" && git checkout -q pinert \
    && PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --apply-inert 2>&1; echo "rc=$?")
  grep -q '^APPLIED inert_reads tests/harness_headers.py: dev/audit/harnesses/zz_planted.mjs$' <<<"$got" \
    && grep -q '^rc=0$' <<<"$got"
  st $? 0 "--apply-inert writes the predicted entry, and the prediction then clears"
  (cd "$PDX/r" && PYTHONPATH=tests/hastub python3 -c "import sys,json;sys.path[:0]=['tests'];import closure;p=closure.CLOSURES;sys.exit(len(closure.layout_errors(json.loads(p.read_text()),p.read_text())))")
  st $? 0 "and it writes the table in the layout closure.layout_errors accepts"
  got=$(cd "$PDX/r" && git checkout -q -f pnull && PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --apply-inert >/dev/null 2>&1; git status --porcelain -- tests/closures.json)
  st "$got" "" "--apply-inert leaves the table byte-identical where nothing is predicted (null control)"
  got=$(cd "$PDX/r" && git checkout -q pinert && predict_line origin/main 2>/dev/null)
  grep -q 'repair before the handoff; `--apply-inert` repairs them$' <<<"$got" && ! grep -q "ci-autofix.md's" <<<"$got"
  st $? 0 "and 6d's step line names --apply-inert, not ci-autofix.md's wait, when every red is an INERT READS"
  got=$(predict_at pexsib); grep -q 'INERT READS tests/zz_reader.py' <<<"$got"
  st $? 1 "6d reads no glob from three listed siblings that left INERT, which a glob never files there (R10-CI-LAYOUT-P1)"
  got=$(predict_at pglobsib); grep -q 'PREDICT tests / closures .*INERT READS tests/zz_reader.py: tools/audit/seat/ci_critpath.py' <<<"$got"
  st $? 0 "and predicts it from three listed INERT siblings, the same plant otherwise (null control)"
  LEFT=$(cat "$PDX/left" 2>/dev/null)
  got=$(predict_at pleft); [ -n "$LEFT" ] && grep -qF "PREDICT tests / closures UNDER-SCOPED tests/harness_headers.py: $LEFT leaves INERT" <<<"$got" && grep -q '^rc=1$' <<<"$got"
  st $? 0 "6d predicts UNDER-SCOPED for a file an INERT edit takes out while the table lists it under inert_reads alone (r10-rca-inert-closure-recording)"
  got=$(predict_at pleftrec); grep -q 'leaves INERT' <<<"$got"
  st $? 1 "and is quiet once the closure lists it, the INERT edit otherwise the same (null control)"
  got=$(predict_at pedge); grep -q 'PREDICT tests / closures .*UNDER-SCOPED INERT tools/audit/seat/moved_paths.py: read by .*a new import from tests/wood_advisor.py' <<<"$got" \
    && ! grep -q 'INERT READS tools/audit/seat/moved_paths.py' <<<"$got" && grep -q '^rc=1$' <<<"$got"
  st $? 0 "6d refuses an UNDER-SCOPED INERT a new top-level import adds: the module runs in the recording's process (the import-edge arm, #3345)"
  got=$(cd "$PDX/r" && git checkout -q pedge \
    && PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --apply-inert 2>&1; echo "rc=$?")
  ! grep -q '^APPLIED inert_reads tests/wood_advisor.py: tools/audit/seat/moved_paths.py$' <<<"$got" \
    && grep -q 'UNDER-SCOPED INERT module is one a closure.s process imports.*INERT_EXCEPT' <<<"$got" && grep -q '^rc=1$' <<<"$got"
  st $? 0 "--apply-inert writes no entry for the import-edge arm's INERT module, which it cannot clear: the prediction stands, its INERT_EXCEPT repair named"
  (cd "$PDX/r" && git checkout -q -f pnull)
  # R10-HANDOFF-PREPR-BOUNCE M3: each refusing arm prints its own repair, since
  # before a PR exists no bot runs to wait for.
  pfull() { (cd "$PDX/r" && git checkout -q -f "$1" && PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main 2>&1); }
  got=$(pfull pimport)
  grep -q '^CI PREDICT: an UNDER-SCOPED closure is re-recorded in the diff, one script at a time: tests/derive_closures.sh --single tests/' <<<"$got" \
    && ! grep -q "ci-autofix.md's" <<<"$got"
  st $? 0 "an UNDER-SCOPED prediction names --single for its scripts, not ci-autofix.md's wait (M3)"
  got=$(pfull porphan); grep -q '^CI PREDICT: an UNCLASSIFIED file is classified in the diff' <<<"$got"
  st $? 0 "an UNCLASSIFIED prediction names the classification, a closure or INERT (M3)"
  got=$(pfull pnull); grep -q 'is re-recorded in the diff\|is classified in the diff' <<<"$got"
  st $? 1 "and a quiet diff prints no repair (null control)"
  # M2: body_push.sh runs the predictor over the code head before it pushes
  # the body, so the handoff itself refuses what open_pr.sh's prepr would.
  # Pushed to a throwaway bare repository, never to the clone's origin.
  BPO=$(cd "$PDX/r" && git remote get-url origin); throwaway_git_init "$PDX/bodies.git" -q --bare
  (cd "$PDX/r" && git remote set-url origin "$PDX/bodies.git")
  # --body-check's carry step fetches the round's roster branch from this
  # origin, so it carries one: main's own roster, as the branch is cut from it.
  (cd "$PDX/r" && rb=$(python3 -I -c 'import sys; sys.path.insert(0, "tools/audit/seat"); import roster_lib as r; print(r.round_ref(r.git_in(".")) or "")') \
    && git push -q origin "refs/remotes/origin/main:refs/heads/${rb#origin/}") >/dev/null 2>&1
  printf 'body\n' > "$PDX/BODY.md"
  bpush() { (cd "$PDX/r" && git checkout -q -f "$1" && bash "$OLDPWD/tools/audit/seat/body_push.sh" "zz-$1" "$PDX/BODY.md" 2>&1; echo "rc=$?"; git --git-dir="$PDX/bodies.git" for-each-ref --format='ref %(refname)' "refs/heads/handoff-body/zz-$1"); }
  got=$(bpush pinert)
  grep -q 'PREDICT tests / closures .*INERT READS tests/harness_headers.py: dev/audit/harnesses/zz_planted.mjs' <<<"$got" && grep -q '^rc=1$' <<<"$got" && ! grep -q '^ref ' <<<"$got"
  st $? 0 "body_push refuses the probe head (a new harness, no inert_reads line) and pushes no body (M2)"
  (cd "$PDX/r" && PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --apply-inert >/dev/null 2>&1 && git commit -qam 'closures: the probe harness (inert read)')
  got=$(cd "$PDX/r" && bash "$OLDPWD/tools/audit/seat/body_push.sh" zz-pinert "$PDX/BODY.md" 2>&1; echo "rc=$?")
  grep -q '^rc=0$' <<<"$got" && git --git-dir="$PDX/bodies.git" rev-parse -q --verify refs/heads/handoff-body/zz-pinert >/dev/null
  st $? 0 "and pushes it once --apply-inert's entry is committed"
  got=$(bpush pnull); grep -q '^rc=0$' <<<"$got" && grep -q '^ref refs/heads/handoff-body/zz-pnull$' <<<"$got"
  st $? 0 "body_push pushes a head the predictor is quiet on (null control)"
  got=$(cd "$PDX/r" && git checkout -q -f pnull && mv tools/pr/ci_predict.py "$PDX/ci_predict.away" \
    && bash "$OLDPWD/tools/audit/seat/body_push.sh" zz-skip "$PDX/BODY.md" 2>&1; echo "rc=$?"; mv "$PDX/ci_predict.away" tools/pr/ci_predict.py)
  grep -q 'carries no tools/pr/ci_predict.py' <<<"$got" && grep -q '^rc=1$' <<<"$got"
  st $? 0 "and refuses a checkout with no predictor rather than passing it silently"
  grep -q 'a result body' <<<"$(bpush pnull)"
  st $? 0 "a topic with no handoff/<topic> is a result body, and the pr-body lint is not run on it (null control)"
  # R10-RCA-BODY-LINT: a topic whose code is at handoff/<topic> is a PR body,
  # and body_push runs prepr step 7 on it (`--body-check`) before the push.
  (cd "$PDX/r" && git checkout -q -f pnull && git push -q origin HEAD:refs/heads/handoff/zz-lint)
  bbody() { # forward-carry text, friction text -> $PDX/lint.md, at pnull's head
    printf '## Head\n\n`%s`\n\n## Mutation proof\n\nnone\n\n## Null control\n\nnone\n\n## Figures\n\nnone\n\n## Red checks\n\nnone\n\n## Forward-carry\n\n%s\n\n## Friction\n\n%s\n\n## Contribution licence\n\n- [x] I certify the three points of the contributing guide'"'"'s licence section.\nThird-party: none\n' \
      "$(cd "$PDX/r" && git rev-parse HEAD)" "$1" "$2" > "$PDX/lint.md"; }
  lpush() { (cd "$PDX/r" && bash "$OLDPWD/tools/audit/seat/body_push.sh" zz-lint "$PDX/lint.md" 2>&1; echo "rc=$?"; git --git-dir="$PDX/bodies.git" for-each-ref --format='ref %(refname)' refs/heads/handoff-body/zz-lint); }
  bbody '- the SIGKILL clause is owed. Carry: R10-UPDATE-PR-SIGNALS' '- a seat line that names no rule'; got=$(lpush)
  grep -q 'ERROR .*names no destination file' <<<"$got" && grep -q 'ERROR .*line does not parse' <<<"$got" \
    && grep -q '^rc=1$' <<<"$got" && ! grep -q '^ref ' <<<"$got"
  st $? 0 "body_push refuses a PR body whose Forward-carry names no file and whose Friction does not parse, printing each ERROR, and pushes nothing (#2524)"
  bbody none 'none

https://claude.ai/code/session_011aqzm4YL9jLhU4jLvbkLYE'; got=$(lpush)
  grep -q "ERROR .*carries a tool's attribution (session-link)" <<<"$got" && ! grep -q 'does not parse' <<<"$got" \
    && grep -q '^rc=1$' <<<"$got" && ! grep -q '^ref ' <<<"$got"
  st $? 0 "and refuses the cloud harness's session-link line under Friction by the attribution arm alone, pushing nothing (R10-FLY-NO-FOOTERS)"
  # Step 7e at body_push (R10-RCA-BODY-CHECK-PARITY's instance shape, #2658):
  # `none` and then prose under Forward-carry passes policy_lint and is an
  # unrouted item to carry_audit, which pr-contract runs after the open.
  bbody '`none`. The re-run is owed by the next pass.' none; got=$(lpush)
  grep -q '^REFUSE carry: UNROUTED' <<<"$got" && grep -q '^pr-body ok' <<<"$got" \
    && grep -q '^rc=1$' <<<"$got" && ! grep -q '^ref ' <<<"$got"
  st $? 0 "and refuses a body whose Forward-carry the lint passes and carry_audit reads as unrouted, pushing nothing"
  bbody none none; got=$(lpush)
  grep -q '^rc=0$' <<<"$got" && grep -q '^ref refs/heads/handoff-body/zz-lint$' <<<"$got"
  st $? 0 "and pushes a body the lint passes (null control: the same body without the session link)"
  git --git-dir="$PDX/bodies.git" log -1 --format=%B refs/heads/handoff-body/zz-lint | grep -qx "Code: $(cd "$PDX/r" && git rev-parse HEAD)"
  st $? 0 "and that body's commit names the handoff head it describes in a Code: trailer (V147)"
  git --git-dir="$PDX/bodies.git" log -1 --format=%B refs/heads/handoff-body/zz-pnull | grep -q '^Code:'
  st $? 1 "a result body, with no handoff/<topic>, names no Code: (null control)"
  # P256: body_push runs the review packet's handoff refusals after the lint;
  # a refusal (rc 1) pushes nothing, a seat that cannot run them (rc 3) pushes.
  printf '#!/bin/bash\necho "review_packet: REFUSE brief-carries: carry 6 is not named in the body" >&2; exit %s\n' 1 > "$PDX/pk1"
  printf '#!/bin/bash\necho "review_packet: UNAVAILABLE: no roster" >&2; exit %s\n' 3 > "$PDX/pk3"
  was=$(git --git-dir="$PDX/bodies.git" rev-parse refs/heads/handoff-body/zz-lint)
  got=$(HPO_HANDOFF_PACKER="bash $PDX/pk1" lpush)
  grep -q 'REFUSE brief-carries: carry 6' <<<"$got" && grep -q '^rc=1$' <<<"$got" \
    && [ "$(git --git-dir="$PDX/bodies.git" rev-parse refs/heads/handoff-body/zz-lint)" = "$was" ]
  st $? 0 "and refuses a body the review packet's handoff refusals refuse, naming the signal and pushing nothing (P256)"
  got=$(HPO_HANDOFF_PACKER="bash $PDX/pk3" lpush)
  grep -q 'were not run (rc 3' <<<"$got" && grep -q '^rc=0$' <<<"$got" \
    && [ "$(git --git-dir="$PDX/bodies.git" rev-parse refs/heads/handoff-body/zz-lint)" != "$was" ]
  st $? 0 "and pushes, saying so, when the handoff refusals cannot be run (rc 3 is never a refusal)"
  # CARRY 11: body_push runs carry_audit.py landed after the packet; rc 1 pushes nothing and body_push exits 4 (CARRY-LANDED alone, the relay folds it), rc 3 pushes.
  printf '#!/bin/bash\necho "CARRY-MISSING R10-X body item 0123abcd: not in its brief or carries"; exit %s\n' 1 > "$PDX/ld1"
  printf '#!/bin/bash\necho "carry_audit: UNREAD the roster"; exit %s\n' 3 > "$PDX/ld3"
  was=$(git --git-dir="$PDX/bodies.git" rev-parse refs/heads/handoff-body/zz-lint)
  got=$(HPO_HANDOFF_LANDED="bash $PDX/ld1" lpush)
  grep -q '^CARRY-MISSING R10-X body item 0123abcd' <<<"$got" && grep -q '^rc=4$' <<<"$got" \
    && [ "$(git --git-dir="$PDX/bodies.git" rev-parse refs/heads/handoff-body/zz-lint)" = "$was" ]
  st $? 0 "and refuses a body whose carry its group does not hold, naming it and pushing nothing (CARRY 11)"
  got=$(HPO_HANDOFF_LANDED="bash $PDX/ld3" lpush)
  grep -q 'carry landing was not checked (rc 3' <<<"$got" && grep -q '^rc=0$' <<<"$got" \
    && [ "$(git --git-dir="$PDX/bodies.git" rev-parse refs/heads/handoff-body/zz-lint)" != "$was" ]
  st $? 0 "and pushes, saying so, when the roster cannot be read (rc 3 is never a refusal)"
  (cd "$PDX/r" && git push -q -f origin pinert:refs/heads/handoff/zz-lint); got=$(lpush)
  grep -q 'push the code, then the body' <<<"$got" && grep -q '^rc=1$' <<<"$got"
  st $? 0 "and refuses a body pushed from a checkout that is not the head at handoff/<topic>"
  (cd "$PDX/r" && git remote set-url origin "$BPO" && git checkout -q -f pnull)
  # Round-9 C1: the full arm derives its recording set from the tree
  # (`lane-plan --all-scripts`), so a new selectable script owes no lane
  # edit and no lane edit can drop a recording -- the NO RECORDING class is
  # no longer expressible, and both of its old perturbations are null
  # controls now. `planes` below keeps the lane-file-edit arm quiet for the
  # same reason.
  got=$(predict_at plane); grep -q 'NO RECORDING' <<<"$got"
  st $? 1 "6d stays quiet on a new selectable script: the derive plans its recording by construction (C1)"
  got=$(predict_at pmut); grep -q 'PREDICT tests / mutation .*ADDED UNPINNED custom_components/heatpump_optimizer/away.py' <<<"$got"
  st $? 0 "6d predicts ADDED UNPINNED for a guard the diff adds with no pin"
  grep -q '^rc=0$' <<<"$got"
  st $? 0 "and an unpinned site warns, never refuses: mutation-autofix may pin it after the push"
  got=$(predict_at pstale); grep -q 'PREDICT ledger .*STALE PIN custom_components/heatpump_optimizer/away.py:_*parse_return_time' <<<"$got"
  st $? 0 "6d predicts STALE PIN for a pinned line the diff edits, and refuses on it (rc=1)"
  grep -q '^rc=1$' <<<"$got"
  st $? 0 "a stale pin refuses, unlike an unpinned site: mutation-autofix never drops a pin"
  got=$(cd "$PDX/r" && git checkout -q pstaleun && predict_line pstale 2>&1 >/dev/null; echo "rc=$?")
  grep -q 'PREDICT tests / mutation .*STALE PIN ON MAIN' <<<"$got" && grep -q '^rc=0$' <<<"$got"
  st $? 0 "a stale pin main already carries warns and names main, never refuses an unrelated branch (null control)"
  got=$(cd "$PDX/r" && git checkout -q pinh && predict_line pmainred 2>&1 >/dev/null; echo "rc=$?")
  grep -q 'NO RECORDING' <<<"$got"
  st $? 1 "6d charges no branch with an unrecorded script main already carries (null control)"
  st "$(tail -1 <<<"$got")" rc=0 "and so the unrelated branch passes 6d"
  # pr-contract's carry check, predicted from the body (ci_predict.py --body): a finding
  # carried to a group the roster lacks is the plant; a body with nothing to carry, the null.
  printf '## Forward-carry\n\n- a finding the plant routes nowhere\n\n  Carry: R10-NO-SUCH-GROUP\n' >"$PDX/carry-plant.md"
  printf '## Forward-carry\n\nnone\n' >"$PDX/carry-null.md"
  got=$(cd "$PDX/r" && git checkout -q pnull && predict_line origin/main "" "$PDX/carry-plant.md" 2>&1 >/dev/null; echo "rc=$?")
  grep -q 'PREDICT pr-contract / pr-contract CARRY BAD' <<<"$got" && grep -q '^rc=1$' <<<"$got"
  st $? 0 "6d predicts pr-contract's carry refusal for a destination the roster lacks, and refuses (rc=1)"
  got=$(cd "$PDX/r" && git checkout -q pnull && predict_line origin/main "" "$PDX/carry-null.md" 2>&1 >/dev/null; echo "rc=$?")
  st "$(tail -1 <<<"$got")" rc=0 "6d stays quiet on a body with no finding to carry (null control)"
  got=$(cd "$PDX/r" && git checkout -q planes && predict_line pmainred 2>&1 >/dev/null; echo "rc=$?")
  grep -q 'NO RECORDING' <<<"$got"
  st $? 1 "6d charges no branch that only edits the derive script with a script main already left unrecorded (C1: a lane edit can drop nothing)"
  (cd "$PDX/r" && git checkout -q pmut && predict_line origin/main "$PDX/sites" >/dev/null 2>&1)
  st "$(grep -c . "$PDX/sites")" 3 "6d writes the three planted site keys for step 7d"
  grep -q ' CMP_BOUND\*2$' "$PDX/sites"
  st $? 0 "and a line holding two comparison mutants is one key carrying its multiplicity"
  printf 'Why.\n\n## Head\n\nx\n' > "$PDX/b0.md"
  unpinned_line "$PDX/b0.md" "$PDX/sites" >/dev/null; st $? 1 "7d refuses a body with no ## Unpinned sites when sites are owed"
  { cat "$PDX/b0.md"; printf '\n## Unpinned sites\n\n- %s: pinned by mutation-autofix\n' "$(head -1 "$PDX/sites")"; } > "$PDX/b1.md"
  got=$(unpinned_line "$PDX/b1.md" "$PDX/sites"); r=$?
  st "$r" 1 "7d refuses a section that omits a listed site"
  grep -qF "$(sed -n 2p "$PDX/sites")" <<<"$got"; st $? 0 "and names the omitted site"
  { cat "$PDX/b0.md"; printf '\n## Unpinned sites\n\n'; sed 's/$/: pinned by mutation-autofix/; s/^/- /' "$PDX/sites"; printf '\n## Figures\n\nnone\n'; } > "$PDX/b2.md"
  unpinned_line "$PDX/b2.md" "$PDX/sites" >/dev/null; st $? 0 "7d passes a section naming every listed site (null control)"
  { cat "$PDX/b0.md"; printf '\n## Figures\n\n'; sed 's/^/- /' "$PDX/sites"; } > "$PDX/b3.md"
  unpinned_line "$PDX/b3.md" "$PDX/sites" >/dev/null; st $? 1 "7d reads the keys under ## Unpinned sites only, not anywhere in the body"
  { cat "$PDX/b0.md"; printf '\n## Unpinned sites (3)\n\n'; sed 's/$/: pinned by mutation-autofix/; s/^/- /' "$PDX/sites"; } > "$PDX/b4.md"
  got=$(unpinned_line "$PDX/b4.md" "$PDX/sites"); r=$?
  st "$r" 1 "7d refuses a section whose heading is not exactly ## Unpinned sites"
  grep -qF '`## Unpinned sites (3)`' <<<"$got" && grep -qF 'exactly `## Unpinned sites`' <<<"$got"
  st $? 0 "and its refusal names the heading it found and the one it expects"
  { cat "$PDX/b0.md"; printf '\n## Unpinned sites\n\n'; sed 's/^/- `/; s/$/`: pinned/' "$PDX/sites"; } > "$PDX/b5.md"
  unpinned_line "$PDX/b5.md" "$PDX/sites" >/dev/null; st $? 0 "7d passes keys written in backticks (null control)"
  printf 'p/a.py:12 CONST\n' > "$PDX/k12"
  { cat "$PDX/b0.md"; printf '\n## Unpinned sites\n\n- p/a.py:12 CONST_X: pinned\n- xp/a.py:12 CONST: pinned\n'; } > "$PDX/b6.md"
  unpinned_line "$PDX/b6.md" "$PDX/k12" >/dev/null; st $? 1 "7d matches a key whole, never inside a longer key"
  { cat "$PDX/b0.md"; printf '\n## Unpinned sites\n\n- p/a.py:12 CONST: pinned\n'; } > "$PDX/b7.md"
  unpinned_line "$PDX/b7.md" "$PDX/k12" >/dev/null; st $? 0 "and passes the same key named whole (null control)"
  # P-R11-MUTATION-VACUOUS rules A (a "deleted" sentence for a file still drawn) and B (the one site of a function the body calls equivalent).
  printf 'def _boost_ceiling_c(x):\n    y = x\n    return y\ndef other(z):\n    return z\n' > "$PDX/m.py"
  printf '%s/m.py:2 GUARD_OFF\n' "$PDX" > "$PDX/ka"
  printf '%s/m.py:2 GUARD_OFF\n%s/m.py:3 GUARD_OFF\n' "$PDX" "$PDX" > "$PDX/kb"
  { printf 'Why.\n\nThe guard in `m.py` was deleted.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by mutation-autofix\n' "$PDX"; } > "$PDX/ba1.md"
  got=$(unpinned_line "$PDX/ba1.md" "$PDX/ka"); r=$?
  st "$r" 1 "7d rule A refuses a 'deleted' sentence for a file the head still draws a site in"
  grep -qF 'rule A' <<<"$got" && grep -qF "$PDX/m.py:2 GUARD_OFF" <<<"$got"; st $? 0 "and names rule A and the key"
  sed 's/The guard in `m.py` was deleted./The check in `Long.Name.Here` and the guard in `m.py` were deleted./' "$PDX/ba1.md" > "$PDX/ba2.md"
  got=$(unpinned_line "$PDX/ba2.md" "$PDX/ka"); grep -qF 'site in `m.py`' <<<"$got"; st $? 0 "7d rule A reads the second backticked file on a line at its own offset"
  sed 's/`m.py`/`other.py`/' "$PDX/ba1.md" > "$PDX/ba0.md"
  unpinned_line "$PDX/ba0.md" "$PDX/ka" >/dev/null; st $? 0 "7d rule A passes a 'deleted' sentence for a file with no drawn site (null control)"
  sed 's/The guard in `m.py` was deleted./The cap guard in `_boost_ceiling_c` was deleted; the mutant site no longer exists./' "$PDX/ba1.md" > "$PDX/ba3.md"
  got=$(unpinned_line "$PDX/ba3.md" "$PDX/ka"); r=$?
  st "$r" 1 "7d rule A refuses a 'deleted' sentence naming the function that holds a drawn site (RCA 6.1)"
  grep -qF 'site in `_boost_ceiling_c`' <<<"$got" && grep -qF "$PDX/m.py:2 GUARD_OFF" <<<"$got"; st $? 0 "and names the function and the key"
  sed 's/`_boost_ceiling_c`/`other`/' "$PDX/ba3.md" > "$PDX/ba4.md"
  unpinned_line "$PDX/ba4.md" "$PDX/ka" >/dev/null; st $? 0 "7d rule A passes a 'deleted' sentence naming a function that holds no drawn site (null control)"
  { printf 'Why.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by mutation-autofix\n\n## Figures\n\n`_boost_ceiling_c` holds an equivalent mutant\n' "$PDX"; } > "$PDX/bb1.md"
  got=$(unpinned_line "$PDX/bb1.md" "$PDX/ka"); r=$?
  st "$r" 1 "7d rule B refuses 'pinned by mutation-autofix' for the one site of an equivalent-mutant function"
  grep -qF 'rule B' <<<"$got" && grep -qF '_boost_ceiling_c' <<<"$got"; st $? 0 "and names rule B and the function"
  sed 's/pinned by mutation-autofix/pinned by a value check in tests\/x.py/' "$PDX/bb1.md" > "$PDX/bb0.md"
  unpinned_line "$PDX/bb0.md" "$PDX/ka" >/dev/null; st $? 0 "7d rule B passes a site disposed by a value check (null control)"
  { printf 'Why.\n\n## Unpinned sites\n\n- %s/m.py:2 GUARD_OFF: pinned by mutation-autofix\n- %s/m.py:3 GUARD_OFF: pinned by mutation-autofix\n\n## Figures\n\n`_boost_ceiling_c` holds an equivalent mutant\n' "$PDX" "$PDX"; } > "$PDX/bb2.md"
  unpinned_line "$PDX/bb2.md" "$PDX/kb" >/dev/null; st $? 0 "7d rule B passes two drawn sites in one function (not the one drawn site; null control)"
  : > "$PDX/none"
  unpinned_line "$PDX/b0.md" "$PDX/none" >/dev/null; st $? 3 "7d owes nothing when the diff adds no site"
  # --fill-red (P67): the `mutation` red step 6d's sites make, written into
  # `## Red checks`, judged by policy_lint's own red arm before and after.
  plred() { if test -f .claude/workflows/policy_lint.mjs; then node .claude/workflows/policy_lint.mjs --pr-body "$1" --head "$ZERO" --red mutation >/dev/null 2>&1; else node tools/policy/policy_lint.mjs --pr-body "$1" --head "$ZERO" --red mutation >/dev/null 2>&1; fi; }
  cp "$D/good-none.md" "$PDX/gn.md"; cp "$D/good-none.md" "$PDX/gn0.md"
  fill_red "$PDX/gn.md" "$PDX/none" "$ZERO" >/dev/null; st $? 3 "fill_red writes nothing when step 6d listed no site (null control)"
  cmp -s "$PDX/gn.md" "$PDX/gn0.md"; st $? 0 "and leaves the body byte-identical"
  plred "$PDX/gn.md"; st $? 1 "and a body not naming the mutation red stays refused (null control)"
  fill_red "$PDX/gn.md" "$PDX/sites" "$ZERO" >/dev/null; st $? 0 "fill_red writes the mutation line when step 6d listed sites"
  plred "$PDX/gn.md"; st $? 0 "and policy_lint's red arm then passes the body"
  awk '/^## /{on=($0 ~ /^## Red checks/); next} on && /^none$/' "$PDX/gn.md" | grep -c . >"$PDX/n" ; st "$(cat "$PDX/n")" 0 "and the line replaces the section's \`none\`"
  cp "$PDX/gn.md" "$PDX/gn1.md"; fill_red "$PDX/gn.md" "$PDX/sites" "$ZERO" >/dev/null
  st $? 3 "a body already naming mutation is left alone"; cmp -s "$PDX/gn.md" "$PDX/gn1.md"; st $? 0 "byte-identical"
  printf '## Red checks\n\n- `fast (3.14)`: answered.\n\n## Friction\n\nnone\n' > "$PDX/fr.md"
  fill_red "$PDX/fr.md" "$PDX/sites" "$ZERO" >/dev/null
  awk '/^## Red checks/{f=1} f && n++ < 5' "$PDX/fr.md" | grep -c -e 'fast (3.14)' -e '^- `tests / mutation` at 000000000000: red by construction on the 3 site' >"$PDX/n"
  st "$(cat "$PDX/n")" 2 "a section with an answer keeps it and gains the line below it, naming the check \`tests / mutation\` as pr-contract does"
  printf '## Red checks\n\n- `mutation` at 000000000000: answered.\n\n## Friction\n\nnone\n' > "$PDX/fm.md"
  fill_red "$PDX/fm.md" "$PDX/sites" "$ZERO" >/dev/null; st $? 0 "a section naming only the job \`mutation\` gains the full-name line: pr-contract refuses the short name"
  grep -c '^- `tests / mutation` at 000000000000' "$PDX/fm.md" >"$PDX/n"; st "$(cat "$PDX/n")" 1 "and writes it once"
  printf '## Red checks\n\nnone\n' > "$PDX/fr0.md"
  got=$(cd "$PDX/r" && git checkout -q -f pmut && bash "$OLDPWD/tools/pr/prepr.sh" --fill-red "$PDX/fr0.md"; grep -c 'mutation' "$PDX/fr0.md")
  st "$(tail -1 <<<"$got")" 1 "--fill-red at the pmut head predicts its sites and writes the line"
  case "$(cat tools/audit/seat/body_push.sh)" in *'--fill-red "$ABS"'*'--body-check "$ABS"'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "body_push runs --fill-red on the body before the --body-check lint"
  # One arm, not every arm: `--fill-red` writes only the `mutation` red, and
  # the other arms cost 4 s of the 5 s an added check may take. A `--only` value
  # ci_predict does not name makes argparse exit 2, so the arm is always run.
  case "$(sed -n '/^if \[ "${1:-}" = "--fill-red" \]/,/^fi$/p' "$PREPR_PATH")" in
    *'predict_line origin/main "$S" "" mutation'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--fill-red asks the predictor one arm, the only one whose sites it writes"
  got=$(python3 -I -c "import sys; sys.path.insert(0, 'tools/pr'); import ci_predict as c; print(' '.join(c.ARMS))" 2>&1); r=$?
  case "$got" in *' mutation'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and ci_predict names that arm, so --only cannot select none"
  # SELF-TEST READS is opt-in, so 6d's wiring is the countermeasure
  # (dev/audit/rca/R10-RCA-CLOSURE-ARGV.md): dropping either line disconnects it silently.
  case "$(grep -F 'PREDICT_LINE=$(predict_line origin/main' "$PREPR_PATH")" in
    *'"${1:-}" "" record)'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "6d asks the predictor to record each changed file's own self-test (SELF-TEST READS)"
  case "$(sed -n '/^predict_line() {/,/^}/p' "$PREPR_PATH")" in
    *'[ -n "${5:-}" ] && rec="--record-self-tests"'*'$only $rec 2>&1'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and predict_line turns its fifth argument into --record-self-tests on the predictor's command line"
  # Step 3f7 (P78): a host path in a line the diff adds is refused, named by
  # file and line; the same line made home-relative passes. Built, never spelled.
  hp=$(printf '%s/%s/%s/proj' '' Users alice)
  (cd "$PDX/r" && $G checkout -q -f -b pleak origin/main && mkdir -p docs && printf 'x\nsee %s\n' "$hp" > docs/zz_leak.md \
    && $G add -A && $G commit -qm pleak && $G checkout -q -b phome origin/main && printf 'x\nsee ~/proj\n' > docs/zz_leak.md \
    && $G add -A && $G commit -qm phome) >/dev/null 2>&1
  got=$(cd "$PDX/r" && git checkout -q pleak && privacy_line); r=$?
  st "$r" 1 "privacy_line refuses a host path in an added line"
  case "$got" in *'docs/zz_leak.md:2: host-path'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and names the file and line"
  (cd "$PDX/r" && git checkout -q phome && privacy_line >/dev/null); st $? 0 "the same line made home-relative passes (null control)"
  # Step 3f8: an early-exit reader on a pipe under pipefail, and a raw wc string compare, in lines
  # the diff adds to a tools/**/*.sh are refused, named by file, line and rule; the here-string and
  # the stripped count pass. The instances are 09b7856fc0's carry-tip read and #3455's compare.
  (cd "$PDX/r" && $G checkout -q -f -b hzbad origin/main && mkdir -p tools/q && printf '#!/bin/bash\nset -uo pipefail\nprintf x | %s x\nst "$(a | wc -l)" 0 m\n' 'grep -q' > tools/q/z.sh \
    && $G add -A && $G commit -qm hzbad && $G checkout -q -b hzok origin/main && mkdir -p tools/q && printf '#!/bin/bash\nset -uo pipefail\ngrep -q x <<<x\nst "$(a | wc -l | tr -d " ")" 0 m\n' > tools/q/z.sh \
    && $G add -A && $G commit -qm hzok) >/dev/null 2>&1
  got=$(cd "$PDX/r" && git checkout -q hzbad && hazard_line); r=$?
  st "$r" 1 "hazard_line refuses an early-exit pipe and a raw wc compare in added lines"
  case "$got" in *'tools/q/z.sh:3: early-pipe'*'tools/q/z.sh:4: wc-compare'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and names each file, line and rule"
  (cd "$PDX/r" && git checkout -q hzok && hazard_line >/dev/null); st $? 0 "the here-string and the stripped count pass (null control)"
  # Tracked but in no commit's diff: only `--check --all` can name it.
  got=$(cd "$PDX/r" && mkdir -p tools/q && printf 'sed -i s/a/b/ f\n' > tools/q/old.sh && git add tools/q/old.sh && hazard_line); r=$?
  case "$r $got" in '1 '*'tools/q/old.sh:1: sed-inplace'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "hazard_line refuses a host hazard on a line the diff does not add"
  (cd "$PDX/r" && git rm -q -f tools/q/old.sh)
  case "$(sed -n '/^# --- 3f8\./,/^step "shell hazard"/p' "$PREPR_PATH")" in *'HAZARD_LINE=$(hazard_line)'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 3f8 calls hazard_line, the function the rows above drive"
  # Step 3f9: the scan over a scratch tree holding the canonical helpers, `inline_scan`'s own
  # corpus (one python, javascript and shell copy, judge_batch.py), so a copy that drifts is
  # one planted line; the real tree is its own null control (the step).
  IW=$(mktemp -d); mkdir -p "$IW/tests" "$IW/tools/audit" "$IW/dev/audit/harnesses"
  cp tests/harness_headers.py "$IW/tests/"; cp tools/audit/repo_root.py tools/audit/repo_root.mjs tools/audit/repo_root.sh tools/audit/judge_batch.py "$IW/tools/audit/"
  cp dev/audit/harnesses/d907_kernel_band.py dev/audit/harnesses/r10_product_page.mjs dev/audit/harnesses/git_auto_maintenance_race.sh "$IW/dev/audit/harnesses/"
  (inline_walk_line "$IW" >/dev/null); st $? 0 "inline_walk_line passes over a tree whose copies match the helper (null control)"
  sed 's/^    here = Path(start).resolve()$/    here = Path(start)/' "$IW/dev/audit/harnesses/d907_kernel_band.py" > "$IW/x.py" && mv "$IW/x.py" "$IW/dev/audit/harnesses/d907_kernel_band.py"
  got=$(inline_walk_line "$IW"); r=$?
  st "$r" 1 "inline_walk_line refuses a harness whose inlined repo_root differs from the helper"
  case "$got" in *'FAIL python'*d907_kernel_band*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and names the drifted file"
  rm -rf "$IW"
  case "$(sed -n '/^# --- 3f9\./,/^step "inline walks"/p' "$PREPR_PATH")" in *'WALK_LINE=$(inline_walk_line)'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 3f9 calls inline_walk_line, the function the rows above drive"
  rm -rf "$PDX"
  rm -rf "$CLM"
  rm -rf "$FB"

  # Steps 3e-3g, driven through the functions the steps call: the reader and
  # the verdict on this repository's own workflows, on a PR-only pin it must
  # not count, and on the one-job perturbations of governance.yml the #1637
  # review found passing silently; the local-run finder on copies of this
  # script with step 3e's call deleted, commented out, or moved above rc=0;
  # and the pin matcher behind 3f and step 4.
  WF=$(mktemp -d); mkdir "$WF/wf" "$WF/empty"
  OWN=dev/audit/rounds/round6/D11/fix/codeowners_gap.py; OWN_OLD=tools/audit/round6/D11/fix/codeowners_gap.py
  BOTH=$(printf '%s\n' "$OWN" "$OWN_OLD")  # the grader at both homes, in sort order
  grep -qx "$OWN" <<<"$(pinned_graders .github/workflows/*.yml)"
  st $? 0 "the pin reader finds codeowners_gap.py in a pinned job that grades main"
  pinned_verdict "$PREPR_PATH" .github/workflows/*.yml >/dev/null
  st $? 0 "this script and these workflows pass the verdict (null control)"
  printf 'jobs:\n  only-pr:\n    steps:\n      - env:\n          PINNED: ${{ github.event.pull_request.base.sha }}\n        run: |\n          git checkout "$PINNED" -- \\\n            %s\n      - run: node .claude/workflows/pr_only.mjs\n' "'x.mjs'" > "$WF/pr.yml"
  [ -z "$(pinned_graders "$WF/pr.yml")$(pinned_paths "$WF/pr.yml")$(pin_read problems "$WF/pr.yml")" ]
  st $? 0 "a pin that never grades main is not counted, and is not a problem (null control)"
  # R10-CI-LAYOUT P2b: pr-contract.yml as a workflow_call callee of ci.yml (U6)
  # pins `... || format('origin/{0}', inputs.base)`, the PR's base on a
  # `workflow_dispatch -f pr= -f base=`. It still never grades main, so it is
  # the PR-only class; any other fallback stays unclassified.
  printf 'jobs:\n  callee:\n    steps:\n      - env:\n          PINNED: ${{ github.event.pull_request.base.sha || github.event.merge_group.base_sha || format(%s, inputs.base) }}\n        run: |\n          git checkout "$PINNED" -- \\\n            %s\n      - run: node .claude/workflows/pr_only.mjs\n' "'origin/{0}'" "'x.mjs'" > "$WF/callee.yml"
  [ -z "$(pinned_graders "$WF/callee.yml")$(pinned_paths "$WF/callee.yml")$(pin_read problems "$WF/callee.yml")" ]
  st $? 0 "a callee pin falling back to the dispatched PR's base is the PR-only class, not counted and not a problem"
  sed 's/PINNED: \${{ /&inputs.restore_source || /' "$WF/callee.yml" > "$WF/callee-source.yml"
  [ -z "$(pinned_graders "$WF/callee-source.yml")$(pinned_paths "$WF/callee-source.yml")$(pin_read problems "$WF/callee-source.yml")" ]
  st $? 0 "and led by the restore source ci.yml's prelude resolves, it is still that class (R10-HOTFIX-RESTORE-BASE-SKEW)"
  sed 's/PINNED: \${{ /&inputs.head || /' "$WF/callee.yml" > "$WF/callee-foreign.yml"
  [ -n "$(pin_read problems "$WF/callee-foreign.yml")" ]
  st $? 0 "and led by any other input, it stays unclassified (null control)"
  sed 's/format(.origin\/{0}., inputs.base)/inputs.base/' "$WF/callee.yml" > "$WF/callee-bare.yml"
  [ -n "$(pin_read problems "$WF/callee-bare.yml")" ]
  st $? 0 "and a bare \`inputs.base\` fallback, a branch name no checkout resolves, stays unclassified (null control)"
  # R11-CARRY-PREDICT carry 8: a base blob written into the checkout by `git show` is a restore
  printf 'jobs:\n  pins:\n    steps:\n      - env:\n          PR_BASE: ${{ github.event.pull_request.base.sha }}\n        run: |\n          git show "$PR_BASE":tests/m.py > tests/_m_base.py\n          python3 tests/_m_base.py\n' > "$WF/show.yml"
  grep -q "^unclassified $WF/show.yml:pins " <<<"$(pin_read problems "$WF/show.yml")"
  st $? 0 "a job writing the event base's blob into the checkout under another name than PINNED is unclassified"
  sed 's/PR_BASE/PINNED/g' "$WF/show.yml" > "$WF/show-pinned.yml"
  [ -z "$(pinned_graders "$WF/show-pinned.yml")$(pin_read problems "$WF/show-pinned.yml")" ]
  st $? 0 "the same restore from a classified PINNED is the PR-only class, not a problem (null control)"
  sed 's/github.event.pull_request.base.sha/inputs.head/' "$WF/show-pinned.yml" > "$WF/show-foreign.yml"
  [ -n "$(pin_read problems "$WF/show-foreign.yml")" ]
  st $? 0 "and from a PINNED of any other source, it stays unclassified (null control)"
  sed 's/ > tests\/_m_base.py//' "$WF/show.yml" > "$WF/show-read.yml"
  [ -z "$(pin_read problems "$WF/show-read.yml")" ]
  st $? 0 "a \`git show\` to stdout, writing no file, restores nothing (null control)"
  # The run's own commit is the tree under test, not a pin (release.yml, #4058).
  sed 's/"\$PR_BASE":\([^ ]*\)/"${GITHUB_SHA}:\1"/' "$WF/show.yml" > "$WF/show-own.yml"
  sed 's/"\$PR_BASE"/"$GITHUB_SHA"/' "$WF/show.yml" > "$WF/show-own2.yml"
  [ -z "$(pin_read problems "$WF/show-own.yml" "$WF/show-own2.yml")" ]
  st $? 0 "a \`git show\` of the run's own \`\${GITHUB_SHA}\` writes the tree under test, no pin"
  sed 's/"\$PR_BASE":\([^ ]*\)/"${GITHUB_SHA_BASE}:\1"/' "$WF/show.yml" > "$WF/show-near.yml"
  [ -n "$(pin_read problems "$WF/show-near.yml")" ]
  st $? 0 "and a ref merely prefixed GITHUB_SHA stays unclassified (null control)"
  touch "$WF/empty/none.yml"
  pinned_verdict "$PREPR_PATH" "$WF/empty/none.yml" >/dev/null
  st $? 1 "a reader that finds no pinned grader at all is refused"
  grep -v 'prepr-owners.\$\$ python3 -I ' "$PREPR_PATH" > "$WF/deleted.sh"
  [ "$(pinned_unrun "$WF/deleted.sh" .github/workflows/*.yml)" = "$BOTH" ]
  st $? 0 "a pinned grader with its local run deleted is named"
  sed 's|^if test -f .*prepr-owners.*codeowners_gap\.py --check.*|# &|' "$PREPR_PATH" > "$WF/commented.sh"
  [ "$(pinned_unrun "$WF/commented.sh" .github/workflows/*.yml)" = "$BOTH" ]
  st $? 0 "a pinned grader whose local run is commented out is named"
  awk -v c="python3 -I $OWN --check" '/^rc=0$/ { print c } { print }' "$WF/deleted.sh" > "$WF/above.sh"
  [ "$(pinned_unrun "$WF/above.sh" .github/workflows/*.yml)" = "$BOTH" ]
  st $? 0 "a pinned grader called only above rc=0 is named"
  for pert in unquoted braced no-pinned-line env-indirect x-flag bare-python uv-run continuation indent4 renamed queue-base restore-input restore-prelude restore-gate restore-step foreign-source; do
    rm -f "${WF:?}/wf/"*.yml; cp .github/workflows/*.yml "$WF/wf/"
    PERT=$pert python3 - "$WF/wf/governance.yml" <<'PY' || { st 1 0 "governance.yml perturbation ($pert) changes the file"; continue; }
import os, sys
p = sys.argv[1]; s = open(p).read(); k = os.environ["PERT"]
cur = "PINNED: ${{ github.event.pull_request.base.sha || github.event.merge_group.base_sha || (inputs.base && format('origin/{0}', inputs.base)) || github.sha }}"
own = "python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check"
full = "if test -f tools/audit/round6/D11/fix/codeowners_gap.py; then python3 -I tools/audit/round6/D11/fix/codeowners_gap.py --check; else " + own + "; fi"
if k == "unquoted": t = s.replace('git checkout "$PINNED" --', 'git checkout $PINNED --', 1)
elif k == "braced": t = s.replace('git checkout "$PINNED" --', 'git checkout "${PINNED}" --', 1)
elif k == "no-pinned-line": t = s.replace(cur + "\n", "", 1)
elif k == "env-indirect": t = s.replace(cur, "PINNED: ${{ env.PIN_SHA }}", 1)
elif k == "x-flag": t = s.replace(own, own.replace("-I ", "-I -X utf8 "), 1)
elif k == "bare-python": t = s.replace(own, own.replace("python3 ", "python "), 1)
elif k == "uv-run": t = s.replace(own, "uv run " + own.replace("python3 ", "python "), 1)
elif k == "indent4":  # YAML-equal: every line under `jobs:` two spaces deeper
    head, _, body = s.partition("\njobs:\n")
    t = head + "\njobs:\n" + "".join("  " + l if l.strip() else l for l in body.splitlines(True))
elif k == "renamed": t = s.replace("PINNED", "PIN")
elif k == "queue-base": t = s.replace(cur, "PINNED: ${{ github.event.pull_request.base.sha || github.sha }}")
elif k.startswith("restore-"):  # each source ci.yml's prelude resolves, as its readers name it
    src = {"input": "inputs.restore_source", "prelude": "needs.prelude.outputs.restore_source",
           "gate": "needs.gate.outputs.restore_source", "step": "steps.source.outputs.sha"}[k[8:]]
    t = s.replace(cur, cur.replace("${{ ", "${{ " + src + " || "))
elif k == "foreign-source": t = s.replace(cur, cur.replace("${{ ", "${{ inputs.head || "))
else: t = s.replace("run: " + full, "run: |\n          if test -f tools/audit/round6/D11/fix/codeowners_gap.py; then python3 -I tools/audit/round6/D11/fix/codeowners_gap.py --check; else python3 -I \\\n            dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check; fi", 1)
assert t != s, k
open(p, "w").write(t)
PY
    pinned_verdict "$WF/deleted.sh" "$WF/wf/"*.yml >/dev/null
    st $? 1 "governance.yml perturbed ($pert), with step 3e's run deleted, is refused"
    # The reader reads a shape it knows rather than refusing it: with 3e's run
    # present, each of these passes (null control).
    case $pert in x-flag|bare-python|uv-run|continuation|indent4|queue-base|restore-*)
      pinned_verdict "$PREPR_PATH" "$WF/wf/"*.yml >/dev/null
      st $? 0 "governance.yml perturbed ($pert), with step 3e's run present, passes (null control)" ;;
    foreign-source)  # R10-HOTFIX-RESTORE-BASE-SKEW: only the resolver's source may lead
      pinned_verdict "$PREPR_PATH" "$WF/wf/"*.yml >/dev/null
      st $? 1 "governance.yml perturbed ($pert), with step 3e's run present, is still refused" ;;
    esac
  done
  # The last job of a file is flushed when the next file starts: its problem
  # must name its own file. A pin named outside every job is refused too.
  printf 'jobs:\n  last:\n    steps:\n      - run: git checkout "$PIN" -- %s\n' "'x.mjs'" > "$WF/a.yml"
  printf 'jobs:\n  other:\n    steps: []\n' > "$WF/b.yml"
  grep -q "^unclassified $WF/a.yml:last " <<<"$(pin_read problems "$WF/a.yml" "$WF/b.yml")"
  st $? 0 "a problem names the file its job is in, not the file read next"
  printf 'env:\n  PINNED: ${{ github.sha }}\njobs:\n  a:\n    steps: []\n' > "$WF/c.yml"
  grep -q "^unclassified $WF/c.yml: outside any job" <<<"$(pin_read problems "$WF/c.yml")"
  st $? 0 "a pin named outside every job is refused"
  printf '%s\n' .claude/workflows/check-wave-script.mjs > "$WF/changed"
  pinned_touched "$WF/changed" "$(pinned_paths .github/workflows/*.yml)"
  st $? 0 "a change to a pinned .mjs touches a pin"
  printf '%s\n' tools/audit/record-predicate/x.py > "$WF/changed"
  pinned_touched "$WF/changed" "$(pinned_paths .github/workflows/*.yml)"
  st $? 0 "a change under a pinned directory touches a pin"
  printf '%s\n' README.md docs/HANDOVER.md > "$WF/changed"
  pinned_touched "$WF/changed" "$(pinned_paths .github/workflows/*.yml)"
  st $? 1 "a change to no pinned path touches none (null control)"
  printf '%s\n' dev/governance/roles/fixer.md > "$WF/changed"
  pinned_touched "$WF/changed" "$WAVE_INPUTS"; st $? 0 "a diff touching one role contract runs step 4's wave-script (P75)"
  printf '%s\n' dev/governance/dimensions/D3.md > "$WF/changed"
  pinned_touched "$WF/changed" "$WAVE_INPUTS"; st $? 0 "and one touching a dimension brief"
  printf '%s\n' README.md > "$WF/changed"
  pinned_touched "$WF/changed" "$WAVE_INPUTS"; st $? 1 "a diff touching only README.md still skips it (null control)"
  # Step 6g, over a stub generator in the real one's place: the comparison is
  # what is under test, and the real register needs the whole tree.
  CG=$(mktemp -d); mkdir -p "$CG/$(dirname "$CLAIMS_GEN")"; cg=$CG/$(dirname "$CLAIMS_GEN")
  printf '"""\n    RESULT links=1\n"""\nimport pathlib\nn = pathlib.Path("README.md").read_text().count("](")\nd = pathlib.Path("%s")\n(d / "claims.json").write_text(f"{n}\\n")\n(d / "claims.md").write_text(f"| C108 | {n} |\\n")\nprint(f"RESULT links={n} links")\n' \
    "$(dirname "$CLAIMS_GEN")" > "$CG/$CLAIMS_GEN"
  printf '[a](b)\n' > "$CG/README.md"; printf '1\n' > "$cg/claims.json"; printf '| C108 | 1 |\n' > "$cg/claims.md"
  printf '%s\n' tools/x.py > "$WF/changed"
  claims_reg_line "$WF/changed" "$CG" >/dev/null; st $? 3 "6g skips a diff touching nothing the generator reads"
  # Carry 7: a diff to a file the generator reads (not README.md or docs/*.md) runs the step.
  printf '%s\n' custom_components/heatpump_optimizer/strings.json > "$WF/changed"
  claims_reg_line "$WF/changed" "$CG" >/dev/null; r=$?; [ "$r" -ne 3 ]; st $? 0 "6g runs on a diff naming only strings.json (not skipped, rc $r)"
  printf '%s\n' tests/features.py > "$WF/changed"
  claims_reg_line "$WF/changed" "$CG" >/dev/null; st $? 3 "and a diff touching only tests/features.py, outside the read set, still skips (null control)"
  printf '%s\n' docs/x.md > "$WF/changed"
  claims_reg_line "$WF/changed" "$CG" >/dev/null; st $? 0 "6g passes a docs diff whose register the generator rewrites byte-identical (null control)"
  printf '[a](b) [c](d)\n' > "$CG/README.md"; printf '%s\n' README.md > "$WF/changed"
  # Every refusal arm keys on the refusal's own text as well as its rc: the
  # header comparison failing to import also returns 1, and on the governance
  # job's python3 (no voluptuous) it once passed this arm for that reason.
  got=$(claims_reg_line "$WF/changed" "$CG"); r=$?
  case "$got" in *'re-run it and commit') ;; *) r="$r ($got)" ;; esac
  st "$r" 1 "6g refuses a README link added without re-recording (#2609)"
  case "$got" in *'claims.json claims.md'*'links=2 (header 1)'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and names the stale files and the moved header RESULT"
  printf 'raise SystemExit(4)\n' > "$CG/$CLAIMS_GEN"
  got=$(claims_reg_line "$WF/changed" "$CG"); r=$?
  case "$got" in *"exited 4"*) ;; *) r="$r ($got)" ;; esac
  st "$r" 1 "6g refuses when the generator fails, never passes it"
  # The comparison imports tests/harness_headers.py's parsers on whatever
  # python3 runs prepr. Pinned with the Home Assistant stack blocked, so a
  # seat whose venv has voluptuous still sees an import that needs it.
  python3 -I -c 'import contextlib, io, sys
class Block:
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in ("voluptuous", "homeassistant"): raise ModuleNotFoundError(name)
sys.meta_path.insert(0, Block()); sys.path[:0] = ["tests", "tests/hastub"]
with contextlib.redirect_stdout(io.StringIO()): import harness_headers as h
h.expected_from, h.printed_from' >/dev/null 2>&1
  st $? 0 "6g's header parsers import without voluptuous or homeassistant (the governance job's python3)"
  # 6g copies only what the generator reads, so a renamed input must refuse the
  # copy instead of grading a short one: `git archive` fails the whole
  # pathspec on a path it cannot match, which is the arm just above's message.
  # shellcheck disable=SC2086 # CLAIMS_INPUTS is one path per line
  git ls-tree -r --name-only HEAD -- $CLAIMS_INPUTS "$CLAIMS_GEN" > "$WF/arch" 2>/dev/null
  miss=""
  for p in $CLAIMS_INPUTS "$CLAIMS_GEN"; do
    grep -q -e "^$p\$" -e "^$p/" "$WF/arch" || miss="$miss $p"
  done
  st "$miss" "" "6g's copy pathspec names only paths HEAD holds (a rename refuses the copy, never grades short)"
  # THE CLASS #2853's REVIEW FOUND: a documentation link to an in-tree file the
  # enumeration does not name. The copy below is narrow (the generator and the
  # doc, no tools/), the target is tracked in the repository, and the register
  # is the one a whole-tree run records (one link, none broken). claims_reg_line
  # must take the target from the generator's own --print-link-targets and
  # reproduce that register; prepr-13 drops the loop and this arm reds.
  QT=$(mktemp -d); QC=$(mktemp -d)
  throwaway_git_init "$QT" -q -b main
  mkdir -p "$QT/dev/audit/rounds/round4/D6" "$QT/docs" "$QT/tools/x"
  cat >"$QT/dev/audit/rounds/round4/D6/claims.py" <<'STUB'
"""Fixture for step 6g's link targets: C108 resolves each relative link.
    RESULT links=1
    RESULT broken=0
"""
import pathlib, re, sys
root = pathlib.Path(".")
def links():
    out = []
    for f in ["README.md"] + [str(p) for p in sorted(root.glob("docs/*.md"))]:
        if not (root / f).is_file():
            continue
        for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", (root / f).read_text()):
            t = m.group(1)
            if t.startswith("http") or t.startswith("#"):
                continue
            b = t.split("#")[0]
            if b:
                out.append((f, pathlib.Path(f).parent / b))
    return out
if "--print-link-targets" in sys.argv:
    for _f, _p in links():
        print(_p)
    raise SystemExit(0)
_ls = links()
_broken = [str(p) for _f, p in _ls if not p.exists()]
_d = pathlib.Path("dev/audit/rounds/round4/D6")
(_d / "claims.json").write_text(f"{len(_ls)} {len(_broken)}\n")
(_d / "claims.md").write_text(f"| C108 | {len(_ls)} {_broken} |\n")
print(f"RESULT links={len(_ls)}")
print(f"RESULT broken={len(_broken)}")
STUB
  printf '[i](../tools/x/UNLISTED.md)\n' >"$QT/docs/x.md"
  printf 'the target the enumeration never named\n' >"$QT/tools/x/UNLISTED.md"
  ( cd "$QT" && throwaway_git_env && git add -A && git commit -qm fixture ) >/dev/null 2>&1
  mkdir -p "$QC/dev/audit/rounds/round4/D6" "$QC/docs"
  cp "$QT/dev/audit/rounds/round4/D6/claims.py" "$QC/dev/audit/rounds/round4/D6/"
  cp "$QT/docs/x.md" "$QC/docs/"
  printf '1 0\n' >"$QC/dev/audit/rounds/round4/D6/claims.json"
  printf '| C108 | 1 [] |\n' >"$QC/dev/audit/rounds/round4/D6/claims.md"
  # The header comparison imports the real parsers from `tests/` under the
  # caller's cwd; the throwaway repository borrows them read-only.
  ln -s "$PWD/tests" "$QT/tests"
  printf '%s\n' docs/x.md >"$WF/changed"
  ( cd "$QT" && claims_reg_line "$WF/changed" "$QC" ) >/dev/null 2>&1
  st $? 0 "6g copies a link target the enumeration does not name, so an unlisted link passes (#2853)"
  printf '[i](../tools/x/GONE.md)\n' >"$QC/docs/x.md"
  ( cd "$QT" && claims_reg_line "$WF/changed" "$QC" ) >/dev/null 2>&1
  st $? 1 "and a target the repository lacks is not copied, so the register is refused (null control)"
  rm -rf "$QT" "$QC"
  # THE COST OF 6g'S TARGET COPY IS PINNED (carry 24). The loop is shell-only so
  # the check stays under the owner's 5 s cap; a per-target interpreter put it
  # over (2.84-3.12 s across 84 targets, #2853). The pin is the count of
  # interpreter spawns, which must not grow with the number of targets: 40 and
  # 4 targets spawn the same number.
  CQ=$(mktemp -d); mkdir -p "$CQ/$(dirname "$CLAIMS_GEN")"
  printf '# --print-link-targets\n' >"$CQ/$CLAIMS_GEN"
  printf '1 0\n' >"$CQ/$(dirname "$CLAIMS_GEN")/claims.json"; printf 'x\n' >"$CQ/$(dirname "$CLAIMS_GEN")/claims.md"
  printf '%s\n' README.md >"$WF/changed" 2>/dev/null || { WF=$(mktemp -d); printf '%s\n' README.md >"$WF/changed"; }
  claims_spawns() { # target count -> interpreter spawns
    : >"$CQ/spawns"
    ( N=$1; python3() { echo x >>"$CQ/spawns"; case "$*" in *--print-link-targets*) seq 1 "$N" | sed 's|^|docs/t|';; esac; return 0; }
      claims_reg_line "$WF/changed" "$CQ" ) >/dev/null 2>&1
    wc -l <"$CQ/spawns" | tr -d ' '
  }
  n40=$(claims_spawns 40); n4=$(claims_spawns 4)
  st "$([ "$n40" = "$n4" ] && [ "$n4" -ge 2 ] && [ "$n4" -le 3 ] && echo flat)" flat "6g spawns the same few interpreters for 40 link targets as for 4 (${n4}/${n40}): no per-target interpreter"
  rm -rf "$CQ"
  rm -rf "$CG"
  rm -rf "${WF:?}"

  printf 'Closes #999\n' | if test -f tools/audit/preflight.sh; then bash tools/audit/preflight.sh >/dev/null 2>&1; else bash tools/pr/preflight.sh >/dev/null 2>&1; fi
  st $? 1 "preflight refuses an unintended closing keyword"
  printf 'Closes #999\n' | if test -f tools/audit/preflight.sh; then bash tools/audit/preflight.sh 999 >/dev/null 2>&1; else bash tools/pr/preflight.sh 999 >/dev/null 2>&1; fi
  st $? 0 "preflight accepts an intended one (null control)"
  # Step 7's list is pr-contract's, derived from a fixture roster: #100 is in
  # two groups' issues and no fixes (never), #101 is fixed, #555 is unrostered.
  PF=$(mktemp -d)
  printf '{"groups": [{"group": "A", "issues": [100, 101], "fixes": [101]}, {"group": "B", "issues": [100]}]}\n' > "$PF/wave-r10-groups.json"
  printf 'Closes #100\n' > "$PF/never.md"; printf 'Closes #101\n' > "$PF/fixed.md"; printf 'Closes #555\n' > "$PF/adhoc.md"
  got=$(preflight_body "$PF/never.md" "$PF" 100); r=$?
  st "$r" 1 "step 7 refuses Closes on a roster never-issue though the caller forwards it (#2838's Closes #2428)"
  case "$got" in *'forwarded issue number(s) 100 ignored'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and names the forwarded number it ignored"
  preflight_body "$PF/fixed.md" "$PF" >/dev/null 2>&1
  st $? 0 "and passes Closes on an issue a group fixes (null control)"
  preflight_body "$PF/adhoc.md" "$PF" >/dev/null 2>&1
  st $? 0 "and on an unrostered issue, as pr-contract treats it (null control)"
  rm -rf "${PF:?}"
  st "$(grep -cF -- "'$INTENDED_JQ'" .github/workflows/pr-contract.yml)" 1 "INTENDED_JQ is pr-contract's own derivation, byte for byte"

  # transport_in_ancestry, on a throwaway repository: one null control per arm
  # that must pass, and each refused shape built the way a seat produced it.
  TR=$(mktemp -d)
  (
    set -e; throwaway_git_env; cd "$TR"; throwaway_git_init . -q -b main
    git config user.name st; git config user.email st@st
    mkdir -p tools/audit/handoff/old; echo x > tools/audit/handoff/old/BODY.md
    echo a > code; git add -A; git commit -qm base
    git checkout -q -b clean; echo b > code; git commit -qam code
    git checkout -q -b above clean; mkdir -p tools/audit/handoff/t
    echo b > tools/audit/handoff/t/BODY.md; git add -A; git commit -qm transport
    echo c > code; git commit -qam "code above the transport"
    git checkout -q -b cancelled above; git rm -q tools/audit/handoff/t/BODY.md
    git commit -qm "strip the transport"
    git checkout -q -b side clean; git checkout -q -b note clean; mkdir -p handoff/r
    echo n > handoff/r/RESUME.md; git add -A; git commit -qm note
    git rm -q handoff/r/RESUME.md; git commit -qm "drop the note"
    git checkout -q side; git merge -q --no-ff --no-edit note
    git checkout -q -b tidy clean; git rm -q tools/audit/handoff/old/BODY.md
    git commit -qm "delete a transport file main carries"
    git checkout -q -b main2 main; mkdir -p tools/audit/handoff/m
    echo m > tools/audit/handoff/m/BODY.md; git add -A; git commit -qm "main moves"
    git checkout -q -b merged clean; git merge -q --no-edit main2
    git checkout -q -b resolved clean; git merge -q --no-commit main2
    echo r > tools/audit/handoff/t.md; git add -A; git commit -qm "merge main"
  ) >/dev/null 2>&1
  for c in "clean 0 a code head over a base that carries a transport file passes (null control)" \
           "above 1 a code commit above a body transport commit is refused" \
           "cancelled 1 a body added and deleted again is still refused" \
           "side 1 a resume note hidden behind a tree-identical merge is refused" \
           "tidy 0 deleting a transport file main carries passes (null control)"; do
    set -- $c; br=$1; want=$2; shift 2
    (cd "$TR" && transport_in_ancestry main "$br" >/dev/null 2>&1); st $? "$want" "transport: $*"
  done
  (cd "$TR" && transport_in_ancestry main2 merged >/dev/null 2>&1); st $? 0 "transport: merging a main that carries a transport file passes (null control)"
  (cd "$TR" && transport_in_ancestry main2 resolved >/dev/null 2>&1); st $? 1 "transport: a body written in a merge's own resolution is refused"
  (cd "$TR" && transport_in_ancestry main no-such-ref >/dev/null 2>&1); st $? 2 "transport: an unreadable range is refused, never passed"
  rm -rf "${TR:?}"

  # selftest_owed: the trigger for step 3h.
  SO=$(mktemp)
  printf '%s\n' "$PREPR_PATH" > "$SO"; selftest_owed "$SO"; st $? 0 "a change to prepr.sh owes the self-test"
  printf '%s\n' tools/policy/policy_lint.mjs > "$SO"; selftest_owed "$SO"; st $? 0 "a change to a program a step runs owes the self-test"
  printf '%s\n' tools/policy/fixtures/policy-rot/prepr/good.md > "$SO"; selftest_owed "$SO"; st $? 0 "a change to a fixture owes the self-test"
  printf '%s\n' README.md docs/HANDOVER.md > "$SO"; selftest_owed "$SO"; st $? 1 "a change to none of them owes nothing (null control)"
  selftest_inputs > "$SO.in"
  for p in tools/pr/preflight.sh tools/policy/figure_lint.mjs tests/env_drift.py \
           tools/policy/counts.mjs tools/policy/render_md.mjs; do
    grep -qxF "$p" "$SO.in"; st $? 0 "the derived inputs name $p"
  done
  rm -f "$SO.in"
  # The same rule through its mode, app_push.sh --recarry's reader.
  so() { got=$(bash "$PREPR_PATH" --selftest-owed "$1" 2>/dev/null); echo "$?:$got"; }
  printf '%s\n' "$PREPR_PATH" > "$SO"; st "$(so "$SO")" '0:selftest-owed: yes' "--selftest-owed answers owed, rc 0"
  printf '%s\n' README.md > "$SO"; st "$(so "$SO")" '1:selftest-owed: no' "--selftest-owed answers not owed, rc 1 (null control)"
  st "$(so "$SO.absent")" '2:' "--selftest-owed over an unreadable file is rc 2, never not-owed"
  rm -f "$SO"

  # THE SELF-TEST'S OWN ENVIRONMENT (R9-RCA-prepr-tmp). Three ways a busy,
  # full box turned this self-test red on trees that were healthy: 14 of 212
  # rows refused with `No space left on device` (a clone of about 109 MB per
  # run, left behind by every run that was killed), and single rows that
  # flipped under load. Each arm below is the deterministic form of one.
  #
  # (1) An early match in a large input is still a match. `printf | grep -q`
  # under `pipefail` lets grep exit on its first line and SIGPIPE the writer,
  # and the pipeline then reads 141 -- no match -- the hazard the note above
  # `pinned_unrun` names. 2 MB after the match makes the race certain.
  FILL=$(head -c 2000000 /dev/zero | tr '\0' 'x' | fold -w 100)
  got=$(stamp_paths "" "$(printf '+  "version": "9.9.9",\n%s' "$FILL")" "")
  case "$got" in *'manifest.json(version)'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "stamp_paths names a manifest version line followed by 2 MB of diff"
  got=$(stamp_paths "" "" "$(printf '+## v9.9.9\n%s' "$FILL")")
  case "$got" in *'RELEASE_NOTES.md(heading)'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "stamp_paths names a notes heading followed by 2 MB of diff"
  got=$(stamp_paths "" "$FILL" "$FILL")
  st "${#got}" 0 "and names nothing in 2 MB with no version line or heading (null control)"
  unset FILL
  # (2) Every temporary path the self-test makes lives under one root that is
  # removed on any exit the shell can see -- normal, error, TERM, INT, HUP.
  got=$(bash -c "$(declare -f selftest_tmp_root); selftest_tmp_root || exit 9
    d=\$(mktemp -d); f=\$(mktemp)
    case \$d in \"\$ST_ROOT\"/*) case \$f in \"\$ST_ROOT\"/*) echo in ;; esac ;; esac
    echo \"\$ST_ROOT\"" 2>/dev/null)
  case "$got" in in*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "a mktemp file or directory inside the self-test lands under its root"
  root=$(printf '%s\n' "$got" | tail -1)
  [ -n "$root" ] && [ ! -e "$root" ]; st $? 0 "and the root is gone after a normal exit"
  root=$(bash -c "$(declare -f selftest_tmp_root); selftest_tmp_root || exit 9
    mkdir \"\$ST_ROOT/clone\"; echo \"\$ST_ROOT\"; kill -TERM \$\$; sleep 5" 2>/dev/null)
  [ -n "$root" ] && [ ! -e "$root" ]; st $? 0 "and after the run is killed with TERM"
  # (3) Too little room is an environment refusal, never a list of failures.
  out=$(tmp_floor_check "$PWD" 999999999999); r=$?
  st "$r" 3 "a temp dir under the floor refuses with rc 3"
  case "$out" in ENVIRONMENT:*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and says ENVIRONMENT, not a test failure"
  tmp_floor_check "$PWD" 1 >/dev/null; st $? 0 "a temp dir with room passes the floor (null control)"
  tmp_floor_check /no/such/dir 1 >/dev/null; st $? 0 "an unmeasurable temp dir runs anyway, never refuses"
  # (4) The class, over every script whose sites were drained (above
  # `pipe_grep_q_sites`), and a planted site the search must find.
  out=$(pipe_grep_q_sites "${PIPE_GREP_Q_FILES[@]}"); r=$?  # never-empty: PIPE_GREP_Q_FILES is a literal list
  st "$r" 0 "no early-exit grep reads a pipe under pipefail in the drained scripts"
  [ "$r" -eq 0 ] || printf '%s\n' "$out" | sed 's/^/       | /' | head -8
  printf '#!/bin/bash\nset -uo pipefail\nprintf x | grep %s y\n' "-q" > "$ST_ROOT/planted.sh"
  pipe_grep_q_sites "$ST_ROOT/planted.sh" >/dev/null; st $? 1 "and a planted early-exit grep site is found (null control)"
  # (5) The hooks step names the hook that failed, not only the count.
  case "$flow" in *'step "hooks" $? "$(grep -E '"'"'^  (SELF-TEST FAILED|MISSING'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "the hooks step prints the failing hook's row, not only the count"
  # (6) The main flow takes a heavy slot before the heavy steps, and frees it on
  # any exit a refusal also runs (R10-PREPR-CAP, #2267). The pool's own capacity
  # is `take_slot`'s and is driven in tests/entities.py; these rows pin the
  # WIRING the finding is about -- that a run takes one at all, where, and that
  # the release rides an EXIT trap rather than a last line a mid-run refusal
  # skips. Two traps carry an EXIT cleanup now: the success arm frees the slot,
  # the failed-take arm clears its unleased marker, and both keep the run's rc.
  # A herestring, not `printf | grep -q`: an early-exit grep reading a pipe is
  # the drained-scripts defect the row above this block refuses (row 4).
  st "$(grep -cF 'slot-take --label "$SLOT_LABEL"' <<<"$flow")" 1 "the main flow takes a heavy slot"
  st "$(grep -cF "slot-release --label '\$SLOT_LABEL'" <<<"$flow")" 1 "and frees it on the way out, a mid-run refusal included"
  st "$(grep -cF 'exit \$rc" EXIT' <<<"$flow")" 2 "and both EXIT traps -- release on the success arm, unleased-marker clear on the failure arm -- preserve the run's own exit status"
  st "$(grep -cF 'export HPO_SLOT_LABEL="$SLOT_LABEL"' <<<"$flow")" 1 "and exports its label, so a nested heavy step joins this slot"
  st "$(grep -cF '${HPO_SLOT_LABEL:-}' <<<"$flow")" 1 "and joins a slot it was already inside instead of taking a second"
  st "$(grep -cF 'slot-unleased --label "$SLOT_LABEL"' <<<"$flow")" 1 "a run that cannot take a slot counts itself in slot-status"
  st "$(grep -cF "slot-leased --label '\$SLOT_LABEL'" <<<"$flow")" 1 "and clears the count on the way out"
  # LAZY (carries 25 and 26): the take is a function the heavy steps call, never
  # an unconditional line before the light ones. Every call precedes the heavy
  # command it guards, and the idempotence and the join are DRIVEN below.
  st "$(grep -cE '^ *take_slot( |$)|&& take_slot$' <<<"$flow")" 5 "the main flow calls take_slot at the mutants, field coverage, self-test, closures and diff-mutants steps (and defines it once; 3f5 is light and stays unleased)"
  slot_order=$(awk '/^take_slot\(\)/{d=1} /step "policy_lint"/{seen=1} /^ *take_slot$/{ if(d && seen){print "ok"} exit }' <<<"$flow")
  st "$slot_order" ok "and the first call sits after the light policy_lint step: a run that skips every heavy step never takes one"
  st "$(awk '/^take_slot$/{c=1} /policy_lint_mutants.mjs; then heavy_run/{ if(c){print "ok"} exit }' <<<"$flow")" ok "the mutants drive runs inside the slot (take_slot precedes its heavy_run)"
  st "$(awk '/^  take_slot$/{c=1} /prepr.sh --self-test; else heavy_run/{ if(c){print "ok"} exit }' <<<"$flow")" ok "the self-test runs inside the slot"
  # Step 3f3 (field coverage, ~234 s idle) is heavy_skip-gated like 3a but is not
  # the mutants drive's read-set: a workflow-only diff skips the mutants and runs
  # field coverage. DRIVEN: the production 3a and 3f3 blocks, with heavy_skip
  # answering "mutants skip, field coverage runs" (the plant is a one-line change
  # to .github/workflows/arch-score.yml); the log must read skip, take, run.
  blk3=$(sed -n '/^HV=\$(heavy_skip "mutants"/,/^# --- 3b\./p' "$PREPR_PATH" | sed '$d'; sed -n '/^HV=\$(heavy_skip "field coverage"/,/^# --- 3f4\./p' "$PREPR_PATH" | sed '$d')
  slot_log() { # mutants verdict, field-coverage verdict (0 skip, 1 run) -> event log
    ( L=$(mktemp); MS=$1; FS=$2
      heavy_skip() { case "$1" in mutants) return "$MS" ;; *) return "$FS" ;; esac; }
      say() { echo "skip $2" >> "$L"; }; take_slot() { echo take >> "$L"; }
      heavy_run() { echo "run ${*: -1}" >> "$L"; }; step() { :; }
      HEAVY_PLAN_FILE=x; eval "$blk3" >/dev/null 2>&1
      tr '\n' ' ' < "$L"; rm -f "$L" )
  }
  got=$(slot_log 0 1)
  case "$got" in "skip mutants take run "*"field_coverage.mjs ") r=0 ;; *) r=1 ;; esac
  st "$r" 0 "a plan where the mutants skip and field coverage runs takes the slot before 3f3's recorder ($got)"
  got=$(slot_log 0 0)
  case "$got" in "skip mutants skip field coverage ") r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and a plan skipping both takes no slot (null control)"
  # `closures_owes_slot` alone decides whether the scoped recorder runs inside a
  # slot. DRIVEN like the 6b rows drive `closures_line`: a throwaway repository
  # whose tests/closure.py stub writes the `affected` case and scripts it is told.
  OWQ=$(mktemp -d)
  ( set -e; throwaway_git_env; cd "$OWQ"; throwaway_git_init . -q -b main; git config user.email t@t; git config user.name t \
    && mkdir tests && printf 'import os, sys\nw = sys.argv[sys.argv.index("--workdir") + 1]\nos.makedirs(w, exist_ok=True)\nopen(w + "/affected.case", "w").write(os.environ["OWE_CASE"])\nopen(w + "/affected.scripts", "w").write(os.environ.get("OWE_SCRIPTS", ""))\n' > tests/closure.py \
    && echo a > f && git add . && git commit -qm base && git branch -q base && echo b >> f && git commit -qam change )
  owes() { # case, scripts, records_here rc -> rc of closures_owes_slot
    ( cd "$OWQ"; export OWE_CASE=$1 OWE_SCRIPTS=$2; RH=$3
      closures_records_here() { return "$RH"; }
      closures_owes_slot base >/dev/null 2>&1 ); echo $?
  }
  st "$(owes scoped 'a.py' 0)" 0 "closures_owes_slot: a scoped diff with scripts, on a machine that records, owes the slot"
  st "$(owes skip 'a.py' 0)" 1 "and a skip diff owes none"
  st "$(owes full 'a.py' 0)" 1 "and a full diff owes none (CI re-records every closure)"
  st "$(owes scoped 'a.py' 1)" 1 "and a machine that leaves recording to CI owes none"
  st "$(owes scoped '' 0)" 1 "and a scoped diff whose affected.scripts is empty owes none (null control)"
  rm -rf "$OWQ"
  TSL=$(mktemp -d); : > "$TSL/log"
  ( SLOT_LABEL=prepr-test; SLOT_TAKEN=""; unset HPO_SLOT_LABEL
    say() { :; }; exit_on_signals() { :; }
    python3() { echo "$*" >> "$TSL/log"; return 0; }
    eval "$(sed -n '/^take_slot()/,/^}/p' "$PREPR_PATH")"
    take_slot; take_slot )
  st "$(grep -c slot-take "$TSL/log")" 1 "take_slot called twice takes exactly one slot (idempotent)"
  : > "$TSL/log"
  ( SLOT_LABEL=prepr-test; SLOT_TAKEN=""; unset HPO_SLOT_LABEL
    say() { :; }; exit_on_signals() { :; }
    python3() { echo "$*" >> "$TSL/log"; case "$*" in *slot-take*) return 1 ;; esac; return 0; }
    eval "$(sed -n '/^take_slot()/,/^}/p' "$PREPR_PATH")"
    take_slot; take_slot )
  st "$(grep -c slot-take "$TSL/log")" 1 "a failing slot-take is attempted once across two take_slot calls (no re-queue on the WARN path)"
  st "$(grep -c slot-unleased "$TSL/log")" 1 "and the unleased marker is written once"
  : > "$TSL/log"
  ( SLOT_LABEL=prepr-test; SLOT_TAKEN=""; export HPO_SLOT_LABEL=outer
    say() { :; }; exit_on_signals() { :; }
    python3() { echo "$*" >> "$TSL/log"; return 0; }
    eval "$(sed -n '/^take_slot()/,/^}/p' "$PREPR_PATH")"
    take_slot )
  st "$(grep -c slot-take "$TSL/log")" 0 "a take_slot inside an inherited slot takes none (null control: a nested heavy step joins)"
  rm -rf "$TSL"
  # (7) The priority the slot-take reads is derived from the branch's group and
  # exported BEFORE the take, so the lease's ticket carries it (tvofi,
  # 2026-10-20). The derivation's own four arms are gate_priority.py's
  # --self-test; these rows pin the WIRING -- that the main flow asks for it at
  # all, and that the answer reaches the slot-take that queues on it.
  st "$(grep -cF 'gate_priority.py --branch' <<<"$flow")" 1 "the main flow derives the branch's gate priority"
  st "$(grep -cF 'export HPO_GATE_PRIORITY' <<<"$flow")" 1 "and exports it for the slot-take and every nested leased step"
  prio_order=$(awk '/slot-take --label/{exit} /gate_priority.py --branch/{print "ok"}' <<<"$flow")
  st "$prio_order" ok "and derives it before the heavy slot is taken"
  # (8) The derived default is gate_priority.py's own: a listed group gets
  # priority with no env and no marker, an unlisted or unresolvable branch
  # stays FIFO, and every unreadable input is 0. Its self-test is hermetic --
  # a throwaway roster and critical-path set -- so republishing the live set
  # cannot redden this row. This is the copy that answers on every pull
  # request: `tools/pr/` is INERT, so the suite never selects it.
  out=$(python3 tools/pr/gate_priority.py --self-test 2>&1); r=$?
  st "$r" 0 "gate_priority.py's derived-default self-test passes"
  [ "$r" -eq 0 ] || printf '%s\n' "$out" | sed 's/^/       | /' | head -8
  # The entry wires both before the first fixture is built: driving the two
  # helpers pins nothing if the self-test stops calling them (#1591's shape).
  entry=$(awk '/^if \[ "\$\{1:-\}" = "--self-test" \]; then$/{f=1} f&&/^  D=tools\/policy/{exit} f' "$PREPR_PATH")
  case "$entry" in *'tmp_floor_check '*'selftest_tmp_root'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "the self-test checks the floor, then takes its temp root, before any fixture"

  # (9) A heavy step dies with the prepr (`heavy_run`; R10-PREPR-CAP, carried
  # from #2528). The driver is a bash of its own with the prepr's functions and
  # signal traps, running one heavy command through heavy_run; the sleeper
  # stands for the 3h self-test and forks one lane, as a nested prepr does.
  # The `fg` driver runs the same command in the foreground, as steps 3 to 3h
  # did: its KILL and TERM arms are the null controls, reading the orphan and
  # the deferred trap the helper closes. `alive` is the 6b reap arms' own.
  HR=$(mktemp -d)
  cat > "$HR/sleeper.sh" <<EOF
#!/bin/bash
( sleep 300 ) & echo "\$!" > "$HR/pid.lane"
echo "\$\$" > "$HR/pid"
wait
EOF
  for v in heavy fg; do
    printf '#!/bin/bash\neval "$(awk '"'"'/^rc=0$/{exit} {print}'"'"' '"'"'%s'"'"')"\nexit_on_signals\n' "$PREPR_ABS" > "$HR/$v.sh"
  done
  printf 'heavy_run "%s/log" bash "%s/sleeper.sh"\n' "$HR" "$HR" >> "$HR/heavy.sh"
  printf 'bash "%s/sleeper.sh" >>"%s/log" 2>&1\n' "$HR" "$HR" >> "$HR/fg.sh"
  hr_arm() { # driver, signal, prepr|group; sets HRA to "<prepr>:<step>:<lane>" alive 5 s after the signal
    local dpid spid lpid i
    : > "$HR/pid"; : > "$HR/pid.lane"
    ( set -m; bash "$HR/$1.sh" </dev/null >/dev/null 2>&1 & echo "$!" > "$HR/drv.pid" )
    dpid=$(cat "$HR/drv.pid")
    for i in $(seq 1 1200); do [ -s "$HR/pid" ] && [ -s "$HR/pid.lane" ] && break; sleep 0.1; done
    spid=$(cat "$HR/pid" 2>/dev/null); lpid=$(cat "$HR/pid.lane" 2>/dev/null)
    if [ -z "$spid" ] || [ -z "$lpid" ]; then HRA=unstarted; kill -KILL -- -"$dpid" 2>/dev/null; return; fi
    if [ "$3" = group ]; then kill -"$2" -- -"$dpid"; else kill -"$2" "$dpid"; fi
    for i in $(seq 1 50); do alive "$dpid" || alive "$spid" || alive "$lpid" || break; sleep 0.1; done
    HRA=""
    for i in "$dpid" "$spid" "$lpid"; do HRA="$HRA$(alive "$i" && echo alive || echo gone):"; done
    HRA=${HRA%:}
    kill -KILL -- -"$spid" "$spid" "$lpid" -"$dpid" "$dpid" 2>/dev/null
  }
  hr_arm heavy KILL prepr
  st "$HRA" gone:gone:gone "a KILL to the prepr during a heavy step leaves no step or step lane running behind it"
  hr_arm heavy TERM prepr
  st "$HRA" gone:gone:gone "a TERM to the prepr alone during a heavy step ends it, the step and the step's lane at once"
  hr_arm heavy TERM group
  st "$HRA" gone:gone:gone "a TERM to the prepr's process group during a heavy step ends all three"
  hr_arm fg KILL prepr
  case "$HRA" in gone:alive:alive) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "the same step in the foreground outlives a KILL to the prepr (null control: the orphan)"
  hr_arm fg TERM prepr
  case "$HRA" in alive:alive:alive) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and a TERM to the prepr waits behind it (null control: the deferred trap)"
  rm -rf "${HR:?}"
  # The call sites: no step from 3 to 3h runs a program in the foreground. The
  # section is the main flow's text between the two step markers.
  s3=$(awk '/^# --- 3\. /{f=1} /^# --- 4\. /{exit} f' <<<"$flow")
  st "$(grep -cE '^[^#]*(node|python3|bash) [^|]*>>? *[^ |]*prepr-[a-z]+\.[$][$]' <<<"$s3")" 0 "no step from 3 to 3h runs a program in the foreground"
  case "$s3" in *'heavy_run /tmp/prepr-stlog.$$ bash tools/pr/prepr.sh --self-test'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and 3h's self-test, the heaviest, runs through heavy_run"
  case "$(declare -f closures_line)" in *'heavy_run "$cw/derive.out"'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and 6b's recorder runs through the same helper"

  # (10) Step 7e, `carry_line`, over a throwaway origin and a clone of it
  # carrying THIS tree's carry_audit.py and roster_lib.py (carry_audit reads
  # the checkout it sits in). The origin's round branch holds R10-ROUND; the
  # clone's mirror of it is rewound to before that group, and its worktree
  # roster alone holds R10-LOCAL. Each refusal's null control is beside it.
  CA=$(mktemp -d)
  RP=dev/programme/rosters/wave-r10-groups.json
  TOP=$PWD
  (
    set -e; throwaway_git_env; throwaway_git_init "$CA/o" -q -b main; cd "$CA/o"
    mkdir -p dev/programme/rosters
    printf '{"groups": [{"group": "R10-MAINLINE", "resume": {"stage": "in-progress"}}]}\n' > "$RP"
    git add -A; git -c commit.gpgsign=false commit -qm roster
    git checkout -q -b handoff/audit-r10-roster
    printf '{"groups": [{"group": "R10-MAINLINE", "resume": {"stage": "in-progress"}}, {"group": "R10-ROUND", "resume": {"stage": "in-progress"}}]}\n' > "$RP"
    git -c commit.gpgsign=false commit -qam round
    git checkout -q main
    throwaway_git_clone -q --no-local "$CA/o" "$CA/c"
    cd "$CA/c"; git update-ref refs/remotes/origin/handoff/audit-r10-roster main
    mkdir -p tools/audit/seat
    cp "$TOP/tools/audit/carry_audit.py" tools/audit/; cp "$TOP/tools/audit/seat/roster_lib.py" "$TOP/tools/audit/seat/topic_grammar.py" tools/audit/seat/
    printf '{"groups": [{"group": "R10-MAINLINE", "resume": {"stage": "in-progress"}}, {"group": "R10-LOCAL", "resume": {"stage": "in-progress"}}]}\n' > "$RP"
  ) >/dev/null 2>&1
  printf '## Forward-carry\n\n- The widget leaks on restart. Carry: %s\n' R10-ROUND > "$CA/routed.md"
  printf '## Forward-carry\n\n- The widget leaks on restart. Carry: %s\n' R10-LOCAL > "$CA/local.md"
  printf '## Forward-carry\n\n- The widget leaks on restart.\n' > "$CA/unrouted.md"
  ca() { ( cd "$CA/c" && throwaway_git_env && carry_line "$1" ); }
  cad() { ( cd "$CA/c" && throwaway_git_env && python3 -I tools/audit/carry_audit.py "$@" >/dev/null 2>&1 ); }
  cad --roster-ref origin/handoff/audit-r10-roster check --body "$CA/routed.md"
  st $? 1 "a carry to a group the stale round-branch mirror lacks is refused there (the fetch's null control)"
  got=$(ca "$CA/routed.md"); r=$?
  st "$r" 0 "the same carry passes once carry_line fetches the round branch"
  case "$got" in *'1 routed'*'origin/handoff/audit-r10-roster'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and the ok line names the count and the ref it read"
  cad check --body "$CA/local.md"
  st $? 0 "a carry to a group only the worktree's roster holds passes the offline read (the defect's null control)"
  got=$(ca "$CA/local.md"); r=$?
  st "$r" 1 "and carry_line refuses it: the round branch, where fix-review step 10 looks, lacks the group"
  case "$got" in 'BAD-DEST'*'R10-LOCAL'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and the refusal is carry_audit's own BAD-DEST line, naming the group"
  got=$(ca "$CA/unrouted.md"); r=$?
  st "$r" 1 "an unrouted ## Forward-carry item is refused"
  case "$got" in 'UNROUTED'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and the refusal is carry_audit's own UNROUTED line"
  ( cd "$CA/c" && throwaway_git_env && git remote set-url origin "$CA/no-such-origin" ) >/dev/null 2>&1
  got=$(ca "$CA/routed.md"); r=$?
  st "$r" 1 "a round branch that cannot be fetched refuses, never reads the stale mirror"
  case "$got" in *'could not be fetched'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and the refusal says why"
  # One string with its newline: a line between the two (#2838's mutant X2)
  # breaks the adjacency, which a `*` glob between them admitted.
  case "$flow" in *'CARRY_LINE=$(carry_line "$BODY"); CARRY_RC=$?
  step "carry" "$CARRY_RC" "$CARRY_LINE"'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "the body step runs carry_line on the body and refuses on its rc"
  case "$flow" in *'preflight_body "$BODY" dev/programme/rosters "$@"
  step "preflight" $?'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 7's preflight derives the intended list and refuses on its rc"
  bc=$(sed -n '/^if \[ "${1:-}" = "--body-check" \]/,/^fi$/p' "$PREPR_PATH")
  # The ORDER is the finding: the read sits before the slot is taken, and the
  # `--body-check` entry point takes the same option.
  arm_order=$(awk '/slot-take --label/{exit} /reds_arm "\$1" "\$BASE"/{print "ok"}' <<<"$flow")
  st "$arm_order" ok "the main flow runs the red-check arm before the heavy slot is taken (P351)"
  st "$(grep -cF 'reds_arm "$1" "$BASE"' <<<"$flow")" 1 "and reads the check runs once: step 7c reuses the early answer"
  case "$bc" in *'--pr-branch'*'reds_arm'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--body-check --pr-branch runs the same arm and refuses on its rc"
  case "$(cat tools/audit/seat/body_push.sh)" in *'refs/heads/fix/$TOPIC'*'--pr-branch fix/$TOPIC'*'--body-check "$ABS" $PRB'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "body_push passes --pr-branch when origin holds fix/<topic>"
  # The wiring that ACTS on the arm's rc, driven rather than grepped (the round-1
  # survivors: `EARLY_REDS_RC=0` in step 1a2, and `if false` for the --pr-branch
  # guard). The arm is a stub returning a chosen rc; the blocks are the
  # production text, extracted and evaluated.
  blk1a2=$(sed -n '/^# --- 1a2\./,/^# --- 1a3\./p' "$PREPR_PATH" | sed '$d')
  bcg=$(sed -n '/^if \[ "${1:-}" = "--body-check" \]/,/^  P=\$(mktemp)/p' "$PREPR_PATH" | sed '$d'; echo fi)
  # The body FILE lives under $WB (a mktemp dir inside ST_ROOT, which the EXIT trap removes),
  # never in the tracked fixture directory: a stray file there dirties the
  # worktree and app_push refuses. Only the file moves; the check runs from here.
  WIRE_PORC=$(git status --porcelain)
  WB=$(mktemp -d)   # under ST_ROOT; the EXIT trap removes it (RA is gone by here)
  : >"$WB/wiring-body.md"
  early() { # stub rc -> "<exit rc>:<output>"
    local o r
    o=$( STUBRC=$1; rc=0; BASE=x
      reds_arm() { echo "stub-line"; return "$STUBRC"; }
      step() { echo "STEP $1 $2 $3"; [ "$2" -eq 0 ] || rc=1; }
      summary_end() { :; }
      set -- "$WB/wiring-body.md"
      eval "$blk1a2"; echo FELL-THROUGH ); r=$?
    echo "$r:$o"
  }
  got=$(early 1)
  st "${got%%:*}" 1 "step 1a2 exits nonzero when the arm concluded a red (rc 1) -- before the heavy slot"
  case "$got" in *'STEP ancestry reds 1 '*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and prints the ancestry reds step line"
  case "$got" in *FELL-THROUGH*) r=1 ;; *) r=0 ;; esac
  st "$r" 0 "and does not fall through to the heavy steps"
  for sr in 0 3; do
    got=$(early $sr)
    case "$got" in 0:*FELL-THROUGH*) r=0 ;; *) r=1 ;; esac
    st "$r" 0 "step 1a2 does not refuse when the arm returns rc $sr (null control)"
  done
  # Step 1a3 (P208) driven the same way: the arm is a stub with a chosen rc.
  blk1a3=$(sed -n '/^# --- 1a3\./,/^# --- 1b0\./p' "$PREPR_PATH" | sed '$d')
  early_head() { # stub rc -> "<exit rc>:<output>"
    local o r
    o=$( STUBRC=$1; rc=0; BASE=x
      head_arm() { echo "stub-head-line"; return "$STUBRC"; }
      step() { echo "STEP $1 $2 $3"; [ "$2" -eq 0 ] || rc=1; }
      summary_end() { :; }
      set -- "$WB/wiring-body.md"
      eval "$blk1a3"; echo FELL-THROUGH ); r=$?
    echo "$r:$o"
  }
  got=$(early_head 1)
  case "$got" in 1:*'STEP pr-body 1 stub-head-line'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 1a3 exits nonzero on a head_arm refusal, naming it, before any heavy step"
  case "$got" in *FELL-THROUGH*) r=1 ;; *) r=0 ;; esac
  st "$r" 0 "and does not fall through to the heavy steps"
  got=$(early_head 0)
  case "$got" in 0:*FELL-THROUGH*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 1a3 lets a body naming this head run every step as today (null control)"
  bcchk() { # stub rc -> output ending REDSRC=<BODY_CHECK_REDS_RC>
    ( STUBRC=$1; BASE=x
      reds_arm() { echo "stub-line"; return "$STUBRC"; }
      set -- --body-check "$WB/wiring-body.md" --pr-branch fix/topic
      eval "$bcg"; echo "REDSRC=${BODY_CHECK_REDS_RC:-0}" )
  }
  got=$(bcchk 1)
  case "$got" in *'REFUSE ancestry reds: stub-line'*'REDSRC=1') r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--body-check --pr-branch refuses (line and flag) when the arm concluded a red"
  got=$(bcchk 0)
  case "$got" in *'ancestry reds ok: stub-line'*'REDSRC=0') r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--body-check --pr-branch passes when the arm returns rc 0 (null control)"
  case "$bc" in
    *'pout=$(preflight_body "$2" dev/programme/rosters); pr=$?'*'[ "$r" -ne 0 ] || r=$pr'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and --body-check runs the same preflight and refuses on its rc"
  # The red-check-arm rows leave the worktree as they found it (r2 left a file in
  # the tracked fixture dir). Null control: a row that does write one is seen.
  st "$(git status --porcelain)" "$WIRE_PORC" "the red-check-arm rows leave git status --porcelain unchanged"
  : >"$DABS/wiring-null.md"
  [ "$(git status --porcelain)" = "$WIRE_PORC" ] && r=1 || r=0
  rm -f "$DABS/wiring-null.md"
  st "$r" 0 "and a row that writes into the tracked fixture dir changes it (null control)"
  case "$bc" in *'fout=$(figures_check "$2" 2>&1); fr=$?'*'[ "$r" -ne 0 ] || r=$fr'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--body-check runs step 7a's figure lint and refuses on its rc (carry 8)"
  case "$bc" in *'gout=$(figure_block_check "$2" 2>&1); gr=$?'*'[ "$r" -ne 0 ] || r=$gr'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--body-check runs figure_block_check and refuses on its rc (card 7)"
  st "$(declare -f figure_block_check | grep -c 'figure_block.py verify')" 1 "figure_block_check calls figure_block.py verify"
  case "$bc" in *'vline=$(privacy_line); vr=$?'*'[ "$r" -ne 0 ] || r=$vr'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--body-check runs privacy_line and refuses on its rc (P78)"
  case "$bc" in *'bline=$(body_privacy_line "$2"); br=$?'*'[ "$r" -ne 0 ] || r=$br'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "--body-check applies body_privacy_line and folds its rc (P317)"
  # Driven: the planted home is built and handed to the Identity through HOME/USER.
  pfh="/$(echo Users)/exampleuser"
  printf 'evidence: %s/proj/log\n' "$pfh" >"$WB/priv-bad.md"
  printf 'evidence: dev/audit/x.md and ~/proj/log\n' >"$WB/priv-ok.md"
  # python3 may be a seat shim that resolves its venv under $HOME (macOS), so
  # under the planted HOME it exits 127; the real interpreter's dir goes first.
  pfp=$(dirname "$(python3 -I -c 'import sys; print(sys.executable)')"):$PATH
  got=$(HOME=$pfh USER=exampleuser PATH=$pfp body_privacy_line "$WB/priv-bad.md"); r=$?
  st "$r" 1 "a body naming the host home directory is refused by body_privacy_line"
  st "$(printf 'REFUSE ref_privacy (body): %s' "$got" | cut -c1-26)" "REFUSE ref_privacy (body):" "and the line reads REFUSE ref_privacy (body)"
  HOME=$pfh USER=exampleuser PATH=$pfp body_privacy_line "$WB/priv-ok.md" >/dev/null
  st $? 0 "a body naming only repository-relative paths and ~/ text passes (null control)"
  case "$flow" in *'PRIVACY_LINE=$(privacy_line)
step "ref privacy" $? "$PRIVACY_LINE"'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 3f7 runs privacy_line and refuses on its rc"
  case "$flow" in *'|| pinned_touched /tmp/prepr-wv.$$ "$WAVE_INPUTS"; then'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 4 keys its wave-script run on WAVE_INPUTS"
  case "$flow" in *'CLAIMS_REG=$(claims_reg_line "$CR.paths" "$CR")'*'*) step "claims register" 1 "$CLAIMS_REG" ;;'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "step 6g runs claims_reg_line and refuses on its rc"

  # (11) Step 7c reads the pull request's head ref fetched now (`reds_head_sha`),
  # not 7b's unfetched mirror. The clone has no mirror of `fix`, which the
  # origin carries: the fetch finds it; a branch the origin lacks is rc 3.
  ( throwaway_git_env && git -C "$CA/c" remote set-url origin "$CA/o" && git -C "$CA/o" branch -q fix main ) >/dev/null 2>&1
  (cd "$CA/c" && throwaway_git_env && git rev-parse --verify --quiet refs/remotes/origin/fix >/dev/null)
  st $? 1 "the clone's mirror lacks the pushed head (the gate's null control: 7b's read)"
  got=$(cd "$CA/c" && throwaway_git_env && reds_head_sha origin/fix); r=$?
  st "$r" 0 "reds_head_sha finds a pushed head the mirror lacked"
  st "$got" "$(throwaway_git_env; git -C "$CA/o" rev-parse fix)" "and returns the origin's sha for it"
  (cd "$CA/c" && throwaway_git_env && reds_head_sha origin/never-pushed >/dev/null)
  st $? 3 "a head the origin does not carry is a skip"
  case "$(sed -n '/^reds_arm() {/,/^}/p' "$PREPR_PATH")" in *'reds_head_sha "$upref" >/dev/null'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and the red-check arm (reds_arm, run by step 1a2) gates on it, not on 7b's UPSHA"
  rm -rf "${CA:?}"

  # (12) Summary-only stdout (R10-FLY-PREPR-SUMMARY): the main flow's own
  # say/step/summary functions, driven over a passing step with per-test
  # chatter and a refusing one. Stdout carries the verdicts, the refusal's
  # reason and its failing lines, and the result line naming the log; the
  # chatter reaches the log alone. PREPR_VERBOSE=1 is today's stdout.
  SM="$ST_ROOT/summary"; mkdir -p "$SM"
  sfn=$(for f in say refusal_lines step summary_start summary_end; do sed -n "/^$f() {/,/^}/p" <<<"$flow"; done)
  sdrv() { TMPDIR="$SM" PREPR_VERBOSE="${1:-}" bash -c "$sfn"'
    rc=0 digest="" ORDER="" PREPR_LOG="" LOG_MARK=0; summary_start
    echo "tests/chatter.py::test_one PASSED"; step "quiet" 0 "held"
    echo "tests/chatter.py::test_two PASSED"; echo "AssertionError: the failing line"
    step "loud" 1 "the refusal reason"; summary_end deadbeef; exit $rc'; }
  out=$(sdrv); st $? 1 "the summary run keeps the refusal's rc"
  case "$out" in *test_one*) r=1 ;; *) r=0 ;; esac
  st "$r" 0 "summary stdout carries no passing step's per-test chatter"
  case "$out" in *'REFUSE   loud'*'the refusal reason'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and carries the REFUSE line with its reason (null control: the refusal stays visible)"
  case "$out" in *'| AssertionError: the failing line'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and the refusal's failing lines"
  lg=$(sed -n '$s/.*full log: \([^ ]*\) .*/\1/p' <<<"$out")
  case "$(tail -1 <<<"$out")" in 'PRE-PR: deadbeef 01 rc=1 elapsed='[0-9]*'s; full log: '"$SM"/prepr-log.*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "the last line is the result with rc, naming a unique log under TMPDIR"
  [ -f "$lg" ] && [ -n "$(sed -n '/test_one PASSED/p' "$lg")" ]; st $? 0 "and that log holds the full output"
  out=$(sdrv 1); case "$out" in *'test_one PASSED'*'REFUSE   loud'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "PREPR_VERBOSE=1 prints the full output on stdout"
  # C3 (dev/audit/rca/R10-RCA-OPEN-PREPR-SLOW.md): each step line leads its
  # detail with the step's elapsed seconds, measured from the verdict line
  # before it, and the result line carries the run's.
  out=$(TMPDIR="$SM" bash -c "$sfn"'
    rc=0 digest="" ORDER="" PREPR_LOG="" LOG_MARK=0 STEP_MARK=$SECONDS; summary_start
    sleep 2; step "slow" 0 "slept"; step "noop" 0 "did nothing"; SECONDS=1000; summary_end deadbeef; printf "AFTER=%s\n" "$SECONDS" >&3')
  t=$(sed -nE 's/^  ok +slow +\[([0-9]+)s\] slept$/\1/p' <<<"$out")
  [ "${t:-0}" -ge 2 ]; st $? 0 "a step stubbed to sleep 2 s prints an elapsed of at least 2 (C3)"
  t=$(sed -nE 's/^  ok +noop +\[([0-9]+)s\] did nothing$/\1/p' <<<"$out")
  case "$t" in 0|1) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and a no-op step after it prints 0 or 1, so the field times the step, not the run (C3's null control)"
  t=$(sed -nE 's/^PRE-PR: deadbeef 00 rc=0 elapsed=([0-9]+)s; .*/\1/p' <<<"$out")
  after=$(sed -nE 's/^AFTER=([0-9]+)$/\1/p' <<<"$out")
  if [ -n "$t" ] && [ -n "$after" ] && [ "$t" -ge 1000 ] && [ "$t" -le "$after" ]; then r=0; else r=1; fi
  st "$r" 0 "and the result line carries the run's elapsed read from the clock: SECONDS set to 1000 before summary_end prints between 1000 and SECONDS after it, so a constant fails"
  # The main flow's own stdout result line, run with the clock driven and git
  # stubbed: its elapsed is the clock read, neither a constant nor absent.
  pl=$(sed -n '/^echo "PRE-PR: /p' <<<"$flow")
  out=$(bash -c 'git() { echo cafe; }; digest=07; SECONDS=730; '"$pl")
  case "$out" in 'PRE-PR: cafe 07 elapsed='73[01]s) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "the main flow's stdout PRE-PR line carries the run's elapsed from the clock (SECONDS=730 prints 730 or 731)"
  out=$(bash -c 'git() { echo cafe; }; digest=07; SECONDS=40; '"$pl")
  case "$out" in 'PRE-PR: cafe 07 elapsed='4[01]s) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "and a different clock (SECONDS=40) prints 40 or 41, so the field tracks the clock"
  case "$flow" in *'step "merge-base" 0 "$BASE"
summary_start'*'summary_end "$(git rev-parse HEAD)"
exit $rc'*) r=0 ;; *) r=1 ;; esac
  st "$r" 0 "the main flow starts the summary after step 1 and ends on its result line"
  rm -rf "${SM:?}"

  # --- P386: the receipt, body_push.sh's Prepr: trailer, and the merged-tree steps.
  # A throwaway origin whose main gains BAD (tests/structure.py fails on it) or
  # RED (the stub predictor refuses it) after the fix branch was cut, so each
  # red exists only on HEAD merged with main: fixture arms (d) and (e).
  RQ=$(mktemp -d)
  rq() { git -C "$RQ/wt" "$@" >/dev/null 2>&1; }
  throwaway_git_init "$RQ/o.git" -q --bare -b main && throwaway_git_clone -q "$RQ/o.git" "$RQ/wt" >/dev/null 2>&1 \
    && mkdir -p "$RQ/wt/tests" && printf 'import os, sys\nprint("structure: BAD" if os.path.exists("BAD") else "structure: ok")\nsys.exit(os.path.exists("BAD"))\n' > "$RQ/wt/tests/structure.py" \
    && rq add tests && rq commit -qm base && rq push -q origin HEAD:main && rq checkout -q -b fix/t && printf 'f\n' > "$RQ/wt/f" && rq add f && rq commit -qm fix
  rsay() { printf '%s %s\n' "$1" "$2"; }
  rstep() { printf '%s %s rc=%s\n' "$([ "$2" -eq 0 ] && echo ok || echo REFUSE)" "$1" "$2"; }
  # shellcheck disable=SC2329 # called by merged_steps under PREPR_SKIP_CODE
  rpredict() { if [ -f RED ]; then echo "PREDICT red"; return 1; fi; echo "no red"; }
  msteps() { (cd "$RQ/wt" && git fetch -q origin && say() { rsay "$@"; } && step() { rstep "$@"; } && predict_line() { rpredict "$@"; } && merged_steps "" /dev/null) 2>/dev/null; }
  st "$(msteps | grep -c '^ok merged structure rc=0')" 1 "merged_steps: tests/structure.py passes on HEAD merged with a clean main (the (d) arm's null control)"
  (cd "$RQ/wt" && git checkout -q main && : > BAD && git add BAD && git commit -qm bad && git push -q origin main && git checkout -q fix/t) >/dev/null 2>&1
  st "$(msteps | grep -c '^REFUSE merged structure rc=1')$([ -f "$RQ/wt/BAD" ] && echo onhead)" 1 "(d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes"
  (cd "$RQ/wt" && git checkout -q main && git rm -q BAD && : > RED && git add RED && git commit -qm red && git push -q origin main && git checkout -q fix/t) >/dev/null 2>&1
  st "$(msteps | grep -c 'ci predict')" 0 "a full run's merged_steps leaves ci predict to step 6d"
  st "$(PREPR_SKIP_CODE=x msteps | grep -c '^REFUSE ci predict rc=1')" 1 "(e) under PREPR_SKIP_CODE a ci predict red on the merged main is refused"
  (cd "$RQ/wt" && git checkout -q main && git rm -q RED && git commit -qm green && git push -q origin main && git checkout -q fix/t) >/dev/null 2>&1
  st "$(PREPR_SKIP_CODE=x msteps | grep -c '^ok ci predict rc=0')" 1 "and passes once main is green again (the (e) arm's null control)"
  (cd "$RQ/wt" && git checkout -q main && printf 'm\n' > f && git add f && git commit -qm conflicting && git push -q origin main && git checkout -q fix/t) >/dev/null 2>&1
  st "$(msteps | grep -c '^REFUSE merged tree rc=1')" 1 "a head that does not merge cleanly with main is refused, never measured on HEAD alone"
  # The receipt: a passing full run with a body over a clean tree, and nothing else.
  rw() { (cd "$RQ/wt" && rm -f "$(receipt_file)" && say() { rsay "$@"; } && receipt_write "$1" "$2" "${3-$RH}" >/dev/null && cat "$(receipt_file)" 2>/dev/null); }
  RH="$(git -C "$RQ/wt" rev-parse HEAD) $(git -C "$RQ/wt" rev-parse 'HEAD^{tree}')"
  st "$(rw 0 body.md)" "$RH" "receipt: a passing run with a body writes <HEAD sha> <tree sha> in the git dir"
  st "$(PREPR_SKIP_CLOSURES=1 rw 0 body.md)" "$RH" "receipt: PREPR_SKIP_CLOSURES alone still writes one"
  st "$(rw 1 body.md)" "" "receipt: a refused run writes none"
  st "$(rw 0 '')" "" "receipt: a run with no body writes none"
  st "$(PREPR_SKIP_CODE=x rw 0 body.md)" "" "receipt: a PREPR_SKIP_CODE run (app_push --reuse) writes none"
  st "$(PREPR_SKIP_ANY=1 rw 0 body.md)" "" "receipt: any other PREPR_SKIP_* writes none"
  (printf 'dirty\n' >> "$RQ/wt/f")
  st "$(rw 0 body.md)" "" "receipt: a dirty tree writes none"
  (cd "$RQ/wt" && git checkout -q f)
  # The HEAD the run started on (the reviewer's ev/midrun.sh, function-level): a
  # commit landing while the steps ran is refused, never receipted; the first
  # receipt row, its start unmoved, is the null control.
  rwm() { (cd "$RQ/wt" && rm -f "$(receipt_file)" && printf 'mid\n' > mid && git add mid && git commit -qm mid \
    && say() { rsay "$@"; } && step() { rstep "$@"; } \
    && printf '%s|%s' "$(receipt_write 0 body.md "$RH" | grep -c '^REFUSE receipt rc=1$')" "$(cat "$(receipt_file)" 2>/dev/null)"; git reset -q --hard HEAD~1); }
  st "$(rwm)" "1|" "receipt: HEAD moved past the run's start (a commit landing mid-run) is refused and writes none"
  st "$(rw 0 body.md '')" "" "receipt: a run whose start HEAD was not read writes none"
  (cd "$RQ/wt" && rm -f "$(receipt_file)" && bash "$OLDPWD/tools/pr/prepr.sh" --body-check "$RQ/none.md" >/dev/null 2>&1)
  st "$([ -f "$(git -C "$RQ/wt" rev-parse --absolute-git-dir)/hpo-prepr-receipt" ] && echo written)" "" "receipt: --body-check writes none"
  # body_push.sh's trailer, extracted from it: a receipt at an ancestor of the code head (the head
  # included) with that sha's tree, else Prepr-absent naming the failed condition (its own self-test
  # drives the parent-tip arm).
  eval "$(sed -n '/^receipt_fault() {/,/^}/p;/^prepr_trailer() {/,/^}/p' tools/audit/seat/body_push.sh)"
  (cd "$RQ/wt" && say() { :; } && receipt_write 0 body.md "$RH")
  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "Prepr: $RH" "body_push: the receipt at the code head becomes the Prepr: trailer"
  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD~1)")" "Prepr-absent: local=not-ancestor:${RH:0:12} parent=no-parent" "body_push: a receipt at a sha not in the code head gives none, and names it"
  printf '%s %s\n' "$(git -C "$RQ/wt" rev-parse HEAD)" "$(git -C "$RQ/wt" rev-parse 'HEAD~1^{tree}')" > "$(git -C "$RQ/wt" rev-parse --absolute-git-dir)/hpo-prepr-receipt"
  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "Prepr-absent: local=tree-mismatch:${RH:0:12} parent=no-parent" "body_push: a receipt whose tree is not the head's gives none, and names it"
  printf '%s %s\n' "$(git -C "$RQ/wt" rev-parse HEAD~1)" "$(git -C "$RQ/wt" rev-parse 'HEAD^{tree}')" > "$(git -C "$RQ/wt" rev-parse --absolute-git-dir)/hpo-prepr-receipt"
  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "Prepr-absent: local=tree-mismatch:$(git -C "$RQ/wt" rev-parse --short=12 HEAD~1) parent=no-parent" "body_push: a receipt whose tree is the head's but whose sha (an ancestor) is not gives none"
  # (a): a PREPR_SKIP_CODE run takes no heavy slot and runs no code-keyed step, but
  # runs the merged-tree steps through the main flow's own call; and, given a body,
  # it removes an earlier receipt first, so a run that writes none leaves none.
  RA=$(cd "$RQ/wt" && git reset -q --hard origin/main~1 && printf 'stale\n' > "$(receipt_file)" \
    && printf '## Head\n\n`%s`\n' "$(git rev-parse HEAD)" > "$RQ/a.md" \
    && PREPR_SKIP_CODE=0123456789abcdef0123456789abcdef01234567 PREPR_VERBOSE=1 timeout 300 bash "$OLDPWD/tools/pr/prepr.sh" "$RQ/a.md" 2>&1)
  st "$(printf '%s\n' "$RA" | grep -cE '^  [a-zA-Z]+ +(heavy slot|policy_lint|self-test|agreement lane|gate priority) ')$(printf '%s\n' "$RA" | grep -c '^  ok  *code steps  ')" 01 "(a) a PREPR_SKIP_CODE run takes no heavy slot and drops the code-keyed steps"
  st "$(printf '%s\n' "$RA" | grep -cE '^  [a-zA-Z]+ +merged structure ')$(printf '%s\n' "$RA" | grep -cE '^  [a-zA-Z]+ +ci predict ')" 11 "(a) and runs tests/structure.py and ci predict on HEAD merged with main, once each"
  st "$([ -f "$(git -C "$RQ/wt" rev-parse --absolute-git-dir)/hpo-prepr-receipt" ] && echo left)" "" "(a) a run with a body removes an earlier receipt first, so one that writes none leaves none"
  # (a, receipt): the same run with no caller skip, a receipt ref at HEAD's tree in the clone's
  # ref store: the main flow's own `receipt_cover` covers the code lane, as PREPR_SKIP_CODE did.
  RC=$(cd "$RQ/wt" && python3 -I "$OLDPWD/tools/pr/prepr_receipt.py" write --tree "$(git rev-parse 'HEAD^{tree}')" --lanes code >/dev/null \
    && PREPR_VERBOSE=1 timeout 300 bash "$OLDPWD/tools/pr/prepr.sh" "$RQ/a.md" 2>&1)
  st "$(grep -c 'receipt .*RECEIPT: covered by' <<<"$RC")$(grep -cE '^  [a-zA-Z]+ +(heavy slot|policy_lint|self-test|agreement lane|gate priority) ' <<<"$RC")$(grep -c '^  ok  *code steps  ' <<<"$RC")" 101 "(a, receipt) a receipt ref at HEAD's tree covers the code lane: no heavy slot, the code-keyed steps dropped"
  (cd "$RQ/wt" && git for-each-ref --format='delete %(refname)' refs/prepr-receipts/ | git update-ref --stdin)
  st "$(cd "$RQ/wt" && o=$(PREPR_PATH="$OLDPWD/tools/pr/prepr.sh" receipt_cover /dev/null); echo "$o rc=$?")" "RECEIPT: none: no-receipt rc=2" "(a, receipt) null control: with the ref deleted nothing covers it"
  st "$(grep -cE '^if \[ "\$RECEIPT_RC" = 1 \]; then cp "\$RECEIPT_U" [^ ]*prepr-st' "$PREPR_PATH")" 1 "(a, receipt) an uncovered receipt hands step 3h's trigger the paths it did not measure"
  # (a, hotfix): the main flow itself on a roster-classed hotfix branch, with the
  # classifier stubbed at the path hotfix_class runs (an excluded fixture file in the
  # throwaway checkout): its code-steps line is the hotfix line, never a receipt claim
  # at "hotfix" -- the row hs above cannot see, since hs re-enacts the flow's sequence.
  # Null control: the same hotfix branch with the caller's receipt and closure skips
  # set prints no scope line and the receipt line (a classed-0 run would be a full one).
  rhot() { # classifier answer, then the caller's VAR=value assignments -> the flow's scope and code-steps lines
    local cls=$1; shift
    (cd "$RQ/wt" && mkdir -p tools/pr && printf 'print(%s)\n' "$cls" > tools/pr/gate_priority.py \
      && printf 'tools/\n' >> "$(git rev-parse --absolute-git-dir)/info/exclude" \
      && git checkout -q -B fix/r10-hotfix-st \
      && (unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES; env "$@" PREPR_VERBOSE=1 timeout 300 bash "$OLDPWD/tools/pr/prepr.sh" "$RQ/a.md" 2>&1) \
      | grep -E '^  [a-zA-Z]+ +(hotfix scope|code steps) ' | sed -E 's/^  ([a-zA-Z]+) +(hotfix scope|code steps) +([^:]*).*/\1 \2: \3;/' | tr -d '\n'
     rm -rf tools; git checkout -q --detach)
  }
  st "$(rhot 1)" "ok hotfix scope: fix/r10-hotfix-st is a hotfix group's branch;ok code steps: hotfix scope;" "(a, hotfix) the main flow on a hotfix branch prints the scope line and the hotfix code-steps line, not a receipt reuse"
  st "$(rhot 1 PREPR_SKIP_CODE=0123456789abcdef0123456789abcdef01234567 PREPR_SKIP_CLOSURES=1)" "ok code steps: reused from the receipt at 0123456789ab;" "(a, hotfix) null control: the caller's skips set, the same branch prints no scope line and the receipt line"
  # Carry 21: a hotfix group's branch defaults to the scoped run, decided once from the
  # roster's class (`hotfix_class`, gate_priority.py --hotfix), never from the branch name.
  # hs: the main flow's own sequence (hotfix_scope, then REUSE and code_steps_line) under a
  # stubbed classifier. Each say prints "<label>=<message up to its first colon>;"; then the
  # two skips as this shell holds them, and as a child process sees them (never exported).
  hs() { # classifier answer -> "<say lines>|<CODE>|<CLOSURES>|<child CODE>,<child CLOSURES>"
    local cls=$1
    ( hotfix_class() { printf '%s' "$cls"; }
      say() { printf '%s=%s;' "$2" "${3%%:*}"; }
      HOTFIX_SCOPED=""
      hotfix_scope fix/any
      code_steps_line "${PREPR_SKIP_CODE:-}"
      printf '|%s|%s|%s' "${PREPR_SKIP_CODE-unset}" "${PREPR_SKIP_CLOSURES-unset}" \
        "$(bash -c 'printf "%s,%s" "${PREPR_SKIP_CODE-unset}" "${PREPR_SKIP_CLOSURES-unset}"')" )
  }
  HSL="hotfix scope=fix/any is a hotfix group's branch;"
  st "$( (unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES; hs 1) )" "${HSL}code steps=hotfix scope;|hotfix|1|unset,unset" "(hotfix) a roster-classed hotfix branch prints the scope line and the hotfix code-steps line (never a receipt claim), and defaults both skips on in this shell only"
  st "$( (unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES; hs 0) )" "|unset|unset|unset,unset" "(hotfix) null control: a non-hotfix branch prints nothing and sets neither skip"
  st "$( (unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES; PREPR_SKIP_CODE=; hs 1) )" "${HSL}||1|unset,unset" "(hotfix) an explicit empty PREPR_SKIP_CODE (a full code run) wins; the closures default stays"
  st "$( (unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES; PREPR_SKIP_CLOSURES=; hs 1) )" "${HSL}code steps=hotfix scope;|hotfix||unset,unset" "(hotfix) an explicit empty PREPR_SKIP_CLOSURES wins; the code default stays"
  st "$( (export PREPR_SKIP_CODE=abc PREPR_SKIP_CLOSURES=x; hs 1) )" "code steps=reused from the receipt at abc;|abc|x|abc,x" "(hotfix) explicit values pass through unchanged and, both set, no scope line; a caller's own value is still a receipt reuse"
  st "$( (export PREPR_SKIP_CODE=hotfix PREPR_SKIP_CLOSURES=x; hs 1) )" "code steps=reused from the receipt at hotfix;|hotfix|x|hotfix,x" "(hotfix) the hotfix code-steps line is keyed to the roster's scoping, not to the value: a caller's literal PREPR_SKIP_CODE=hotfix is a receipt reuse"
  # End to end, the seam the stub above skips: hotfix_class runs the real
  # gate_priority.py --hotfix against a fixture roster published as a local origin, so
  # the CLI's answer and the flag prepr passes are both under test. Only the hotfix
  # group's branch answers 1; an outside, a critical-path, a plain and an unmapped
  # branch answer 0 (gate priority would give the first two 1 and the hotfix 2).
  HC=$(mktemp -d)
  ( set -e; throwaway_git_env; cd "$HC"; throwaway_git_init . -q -b main
    export GIT_AUTHOR_NAME=st GIT_AUTHOR_EMAIL=st@st GIT_COMMITTER_NAME=st GIT_COMMITTER_EMAIL=st@st
    mkdir -p dev/programme/rosters
    printf '%s\n' '{"groups": [{"group": "R10-HOT", "hotfix": true, "resume": {"branch": "handoff/r10-hot"}},
      {"group": "R10-OUT", "source": "outside", "resume": {"branch": "handoff/r10-out"}},
      {"group": "R10-CRIT", "resume": {"branch": "handoff/r10-crit"}},
      {"group": "R10-OTHER", "resume": {"branch": "handoff/r10-other"}}]}' > dev/programme/rosters/wave-r10-groups.json
    printf '%s\n' '{"at": "2026-10-20T00:00:00Z", "critical": ["R10-CRIT"]}' > dev/programme/rosters/critical-path.json
    git add -A; git commit -q -m roster
    git branch handoff/audit-r10-roster
    git remote add origin "$HC"; git fetch -q origin ) >/dev/null 2>&1
  ln -s "$PWD/tools" "$HC/tools"
  hcl() { (cd "$HC" && for b in handoff/r10-hot handoff/r10-out handoff/r10-crit handoff/r10-other fix/none; do printf '%s ' "$(hotfix_class "$b")"; done); }
  st "$(hcl)" "1 0 0 0 0 " "(hotfix) end to end: hotfix_class answers 1 for the roster's hotfix group only, through gate_priority.py --hotfix"
  st "$(cd "$HC" && unset HPO_GATE_PRIORITY && python3 tools/pr/gate_priority.py --branch handoff/r10-hot; python3 tools/pr/gate_priority.py --branch handoff/r10-out)" "$(printf '2\n1')" "(hotfix) null control: the same fixture's lease priority is 2 and 1, so the 1 / 0 above is the class, not the priority"
  rm -rf "$HC"
  st "$(awk '/^hotfix_scope "\$\(git rev-parse --abbrev-ref HEAD/{a=NR} /^REUSE=/{b=NR} END{print (a>0 && b>a) ? "ok" : "late"}' "$PREPR_PATH")" ok "(hotfix) the main flow decides the scope once, before REUSE is read from PREPR_SKIP_CODE"
  rm -rf "$RQ"

  # R12-INSTR-PREPR-SIMPLIFY: P806 (full_optin_check, code_steps_line, scopes_ledger_line),
  # P841 (tools/pr/hunks.py, tools/pr/lang_subsets.py, lang_subsets_line), P839 (line_revert_advisory).
  st "$( (unset PREPR_FULL PREPR_SKIP_CODE PREPR_SKIP_CLOSURES PREPR_CALLER; PREPR_CALLER=app_push:reuse; say() { :; }; full_optin_check; printf '%s|%s|%s' "${PREPR_SKIP_CODE-u}" "${PREPR_SKIP_CLOSURES-u}" "${SCOPED_DEFAULT-u}") )" "1|1|1" "(P806) app_push:* caller defaults to PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1"
  st "$( (unset PREPR_FULL PREPR_SKIP_CODE PREPR_SKIP_CLOSURES PREPR_CALLER; say() { :; }; full_optin_check; printf '%s|%s|%s' "${PREPR_SKIP_CODE-u}" "${PREPR_SKIP_CLOSURES-u}" "${SCOPED_DEFAULT-u}") )" "u|u|u" "(P806) null control: non-app_push caller leaves skips unset"
  st "$( (PREPR_CALLER=app_push:reuse; PREPR_FULL='audit'; say() { printf '%s:%s;' "$2" "$3"; }; full_optin_check; hotfix_class() { echo 1; }; hotfix_scope fix/x; printf '|%s|%s' "${PREPR_SKIP_CODE-u}" "${PREPR_SKIP_CLOSURES-u}") )" "full opt-in:audit;|u|u" "(P806) PREPR_FULL='<reason>' skips both app_push and hotfix scoping"
  st "$( (export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 PREPR_CALLER=app_push:reuse PREPR_FULL='release check'; say() { printf '%s:%s;' "$2" "$3"; }; full_optin_check; hotfix_class() { echo 1; }; hotfix_scope fix/x; printf '|%s|%s|%s' "${PREPR_SKIP_CODE-u}" "${PREPR_SKIP_CLOSURES-u}" "$(bash -c 'printf "%s,%s" "${PREPR_SKIP_CODE-u}" "${PREPR_SKIP_CLOSURES-u}"')") )" "full opt-in:release check;|u|u|u,u" "(P806) PREPR_FULL clears inherited PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES"
  st "$(awk '/^if \[ -z "\$\{PREPR_SKIP_CODE\+x\}" \]/{print; exit}' "$PREPR_PATH" | grep -c 'PREPR_FULL+x')" "1" "(P806) receipt_cover is skipped when PREPR_FULL is set"
  st "$( (PREPR_FULL='  '; say() { :; }; full_optin_check) >/dev/null 2>&1; echo $? )" "2" "(P806) blank PREPR_FULL refuses (exit 2)"
  st "$( (say() { printf '%s:%s' "$2" "${3%%:*}"; }; SCOPED_DEFAULT=1 code_steps_line 1) )" "code steps:scoped default (PREPR_SKIP_CODE=1)" "(P806) code_steps_line names scoped default rather than a receipt"
  R12_PREPR_ABS=$(cd "$(dirname -- "$PREPR_PATH")" && pwd)/$(basename -- "$PREPR_PATH")
  # scopes_ledger_line (P806): throwaway repo with a D5 ledger cap of 2 comment units.
  SL=$(mktemp -d)
  ( set -e; throwaway_git_env; cd "$SL"; throwaway_git_init . -q -b main
    export GIT_AUTHOR_NAME=st GIT_AUTHOR_EMAIL=st@st GIT_COMMITTER_NAME=st GIT_COMMITTER_EMAIL=st@st
    mkdir -p dev/audit/config tests
    printf '{"D5":{"mode":"cells","universe":["tests/*.py"],"steps":["M4"],"ledger":{"step":"M4","max_units":2},"classify":["**.py"],"static":{},"seats":{"s1":[{"files":["tests/a.py"],"steps":["M4"]}],"s2":[{"files":["tests/b.py"],"steps":["M4"]}]}}}\n' > dev/audit/config/scopes.json
    printf '# one\nx = 1\n' > tests/a.py
    printf '# two\ny = 2\n' > tests/b.py
    printf 'ok\n' > unrelated.txt
    git add -A; git commit -qm base
    git checkout -q -b over; printf '# one\nx = 1\n# two\ny = 2\n# three\nz = 3\n' > tests/a.py; git add tests/a.py; git commit -qm over
    git checkout -q -b fixed over
    printf '{"D5":{"mode":"cells","universe":["tests/*.py"],"steps":["M4"],"ledger":{"step":"M4","max_units":2},"classify":["**.py"],"static":{},"seats":{"s1":[{"files":["tests/a.py"],"steps":["M4"]}],"s2":[{"files":["tests/b.py"],"steps":["M4"]}]}}}\n' | sed 's/"max_units":2/"max_units":3/' > dev/audit/config/scopes.json
    git add dev/audit/config/scopes.json; git commit -qm recut
    git checkout -q -b lowered main
    sed 's/"max_units":2/"max_units":0/' dev/audit/config/scopes.json > dev/audit/config/scopes.json.tmp && mv dev/audit/config/scopes.json.tmp dev/audit/config/scopes.json
    git add dev/audit/config/scopes.json; git commit -qm lower
    git checkout -q -b unrel main; printf 'changed\n' > unrelated.txt; git add unrelated.txt; git commit -qm unrel
  ) >/dev/null 2>&1
  got=$(cd "$SL" && PREPR_PATH="$R12_PREPR_ABS" scopes_ledger_line main over); r=$?
  st "$r|$(grep -c 'D5 s1 holds 3 units (max 2)' <<<"$got")" "1|1" "(P806) scopes_ledger_line refuses a D5 ledger seat over max_units"
  got=$(cd "$SL" && PREPR_PATH="$R12_PREPR_ABS" scopes_ledger_line main lowered); r=$?
  st "$r|$(grep -c 'D5 s1 holds 1 units (max 0); D5 s2 holds 1 units (max 0)' <<<"$got")" "1|1" "(P806) scopes_ledger_line checks all seats of a dim when ledger.max_units changes"
  got=$(cd "$SL" && PREPR_PATH="$R12_PREPR_ABS" scopes_ledger_line main fixed); r=$?
  st "$r|$(grep -c 'within max_units' <<<"$got")" "0|1" "(P806) scopes_ledger_line passes once scopes.json raises/recuts the seat (null control)"
  got=$(cd "$SL" && PREPR_PATH="$R12_PREPR_ABS" scopes_ledger_line main unrel); r=$?
  st "$r" "3" "(P806) scopes_ledger_line skips when no D5/D6 ledger file changed"
  rm -rf "$SL"
  # lang_subsets.py + hunks.py + lang_subsets_line (P841): advisory, never gates.
  python3 -I tools/pr/hunks.py >/dev/null 2>&1; st $? 0 "(P841) tools/pr/hunks.py self-test passes"
  LS=$(mktemp -d)
  ( set -e; throwaway_git_env; cd "$LS"; throwaway_git_init . -q -b main
    export GIT_AUTHOR_NAME=st GIT_AUTHOR_EMAIL=st@st GIT_COMMITTER_NAME=st GIT_COMMITTER_EMAIL=st@st
    mkdir -p custom_components/heatpump_optimizer/translations tests
    for l in en sv de; do printf '{}\n' > "custom_components/heatpump_optimizer/translations/$l.json"; done
    printf 'X = 1\n' > tests/f.py
    git add -A; git commit -qm base
    git checkout -q -b sub; printf 'L = ("sv.json", "de.json")\n' >> tests/f.py; git add tests/f.py; git commit -qm sub
    git checkout -q -b ok main; printf 'OK = [x for x in items if x != "en.json"]\n' >> tests/f.py; git add tests/f.py; git commit -qm ok
  ) >/dev/null 2>&1
  got=$(cd "$LS" && PREPR_PATH="$R12_PREPR_ABS" lang_subsets_line main sub 2>&1); r=$?
  st "$r|$(grep -c 'SUBSET tests/f.py:2 missing=en' <<<"$got")" "2|1" "(P841) lang_subsets_line prints advisory SUBSET line for strict language subset"
  got=$(cd "$LS" && PREPR_PATH="$R12_PREPR_ABS" lang_subsets_line main ok 2>&1); r=$?
  st "$r" "0" "(P841) lang_subsets_line stays silent when no subset literal is added (null control)"
  rm -rf "$LS"
  # line_revert_advisory (P839 rule C): advisory, never gates.
  LR=$(mktemp -d)
  ( set -e; throwaway_git_env; cd "$LR"; throwaway_git_init . -q -b main
    export GIT_AUTHOR_NAME=st GIT_AUTHOR_EMAIL=st@st GIT_COMMITTER_NAME=st GIT_COMMITTER_EMAIL=st@st
    printf 'def f(x):\n    return x > 0\n' > m.py
    printf 'base\n' > n.txt
    git add -A; git commit -qm base
    git checkout -q -b mod; printf 'def f(x):\n    return x >= 0\n' > m.py; git add m.py; git commit -qm mod
    git checkout -q -b clean main; printf 'ok\n' > n.txt; git add n.txt; git commit -qm clean
    printf '## Summary\n\nNo proof.\n' > b_miss.md
    printf '## Summary\n\nChanged m.py:2 to use >=.\n' > b_prose.md
    printf '## Summary\n\nNo proof for m.py:2 yet.\n' > b_noproof.md
    printf '## Summary\n\nPENDING m.py:2 LINE_REVERT\n' > b_pending.md
    printf '## Mutation proof\n\nPROOF m.py:2 LINE_REVERT\n' > b_ok.md
  ) >/dev/null 2>&1
  got=$(cd "$LR" && PREPR_PATH="$R12_PREPR_ABS" line_revert_advisory b_miss.md main mod 2>&1); r=$?
  st "$r|$(grep -c 'ADVISORY rule C: m.py:2 LINE_REVERT' <<<"$got")" "2|1" "(P839) rule C advises when body omits a drawn LINE_REVERT site"
  got=$(cd "$LR" && PREPR_PATH="$R12_PREPR_ABS" line_revert_advisory b_prose.md main mod 2>&1); r=$?
  st "$r|$(grep -c 'ADVISORY rule C: m.py:2 LINE_REVERT' <<<"$got")" "2|1" "(P839) rule C still advises when body names the line with no outcome word"
  got=$(cd "$LR" && PREPR_PATH="$R12_PREPR_ABS" line_revert_advisory b_noproof.md main mod 2>&1); r=$?
  st "$r|$(grep -c 'ADVISORY rule C: m.py:2 LINE_REVERT' <<<"$got")" "2|1" "(P839) rule C still advises on 'No proof for m.py:2 yet.'"
  got=$(cd "$LR" && PREPR_PATH="$R12_PREPR_ABS" line_revert_advisory b_pending.md main mod 2>&1); r=$?
  st "$r|$(grep -c 'ADVISORY rule C: m.py:2 LINE_REVERT' <<<"$got")" "2|1" "(P839) rule C still advises on 'PENDING m.py:2 LINE_REVERT'"
  got=$(cd "$LR" && PREPR_PATH="$R12_PREPR_ABS" line_revert_advisory b_ok.md main mod 2>&1); r=$?
  st "$r" "0" "(P839) rule C is silent when body names PROOF for the LINE_REVERT site (null control)"
  got=$(cd "$LR" && PREPR_PATH="$R12_PREPR_ABS" line_revert_advisory b_miss.md main clean 2>&1); r=$?
  st "$r" "3" "(P839) rule C skips when no LINE_REVERT is drawn (null control)"
  rm -rf "$LR"

  printf '\n%s passed, %s failed\n' "$st_pass" "$st_fail"
  [ "$st_fail" -eq 0 ] || exit 2
  exit 0
fi

VA=(); for a in "$@"; do if [ "$a" = --verbose ]; then PREPR_VERBOSE=1; else VA+=("$a"); fi; done
set -- ${VA[@]+"${VA[@]}"}
rc=0
digest=""
ORDER=""
# Summary-only stdout (R10-FLY-PREPR-SUMMARY, tvofi 2026-10-28): a seat keeps
# every tool output in context for each later turn, and the per-test chatter of
# the steps below cost one day 27.6M cached-read tokens. Once step 1 holds,
# stdout and stderr go to $PREPR_LOG and fd 3 keeps the real stdout: each
# verdict line, each refusal's own log lines (`refusal_lines`), and the result
# line naming the log. `PREPR_VERBOSE=1` or `--verbose` keeps today's stdout.
# Both pushers that run this mode read its rc alone, never its stdout.
# STEP_MARK is bash's $SECONDS at the last verdict line, so a step line's
# elapsed field (`step`) is the time since the line before it, read with no
# spawn: the step's own cost, not the run's (R10-RCA-OPEN-PREPR-SLOW, C3).
PREPR_LOG="" LOG_MARK=0 STEP_MARK=$SECONDS
say() {
  local l; l=$(printf '  %-8s %-22s %s' "$1" "$2" "${3:-}")
  printf '%s\n' "$l"; [ -z "$PREPR_LOG" ] || printf '%s\n' "$l" >&3
  [ -z "$PREPR_LOG" ] || LOG_MARK=$(wc -l <"$PREPR_LOG")
  STEP_MARK=$SECONDS
}
refusal_lines() { # -> fd 3: the last 40 log lines since the previous verdict
  [ -n "$PREPR_LOG" ] || return 0
  tail -n +"$((LOG_MARK + 1))" "$PREPR_LOG" | tail -40 | sed 's/^/    | /' >&3
}
step() { # name, rc, detail; the detail is led by the step's elapsed seconds
  local t="[$((SECONDS - ${STEP_MARK:-0}))s]"
  digest="${digest}$2"
  if [ "$2" -eq 0 ]; then say ok "$1" "$t ${3:-}"; else refusal_lines; say REFUSE "$1" "$t ${3:-}"; rc=1; fi
}
summary_start() { # -> stdout and stderr to $PREPR_LOG, fd 3 the real stdout; none under PREPR_VERBOSE=1
  [ "${PREPR_VERBOSE:-}" != 1 ] || return 0
  PREPR_LOG=$(command mktemp "${TMPDIR:-/tmp}/prepr-log.XXXXXXXX") || { PREPR_LOG=""; return 0; }
  exec 3>&1 >"$PREPR_LOG" 2>&1
}
summary_end() { # head sha -> the result line on fd 3, naming the log
  [ -n "$PREPR_LOG" ] || return 0
  [ -z "$ORDER" ] || printf '  !!! %s: the push must follow at once (the full warning is in the log)\n' "$ORDER" >&3
  echo "PRE-PR: $1 $digest rc=$rc elapsed=${SECONDS}s; full log: $PREPR_LOG (PREPR_VERBOSE=1 prints it on stdout)" >&3
}

# --- 0. the body is not in a root other seats write to (`shared_root` above).
# First, and fatal: every later step would read a file another seat may rewrite.
if [ -n "${1:-}" ]; then
  if shared_root "$1"; then
    say REFUSE "body path" "$1 sits directly in a root other seats write to -- move it to your own subdirectory, e.g. <abs-scratch>/<seat>/"
    exit 2
  fi
  say ok "body path" "not directly in a shared root"
  [ -z "${PREPR_BODY_PATH_ONLY:-}" ] || exit 0
  # An earlier run's receipt goes first, so a run that fails leaves none (`receipt_write`).
  rm -f "$(receipt_file)" 2>/dev/null
fi
RUN_START=$(receipt_line)  # the HEAD every step below measures; `receipt_write` refuses any other

# --- 1. the merge base resolves.
# A shallow clone answers "no common ancestor" and every scoped command below
# then measures against nothing. HANDOVER trap 11: the fiction is silent.
BASE=$(git merge-base origin/main HEAD 2>/dev/null)
if [ -z "$BASE" ]; then
  say REFUSE "merge-base" "no common ancestor with origin/main -- git fetch --unshallow origin"
  exit 2
fi
step "merge-base" 0 "$BASE"
summary_start
# PREPR_SKIP_CODE=<tree> is set here when `receipt_cover` finds a receipt covering
# every path of HEAD main did not bring (P386, R11-INSTR-prepr-once): the steps keyed
# to the code alone are dropped and no heavy slot is taken; the steps keyed to main,
# the body or the merge still run (`merged_steps`). A caller's value wins.
HOTFIX_SCOPED=""
SCOPED_DEFAULT=""
full_optin_check
hotfix_scope "$(git rev-parse --abbrev-ref HEAD 2>/dev/null)"
RECEIPT_U=/tmp/prepr-u.$$; : > "$RECEIPT_U"; RECEIPT_RC=2
if [ -z "${PREPR_SKIP_CODE+x}" ] && [ -z "${PREPR_FULL+x}" ]; then  # a caller's, full opt-in's, or the roster's scope wins over a receipt
  RECEIPT_LINE=$(receipt_cover "$RECEIPT_U"); RECEIPT_RC=$?
  say ok "receipt" "$RECEIPT_LINE"
  [ "$RECEIPT_RC" != 0 ] || PREPR_SKIP_CODE=$(awk '{print $4}' <<<"$RECEIPT_LINE")  # mut:covered
fi
REUSE=${PREPR_SKIP_CODE:-}
code_steps_line "$REUSE"

# --- 1a. no transport file in any commit the branch adds (`transport_in_ancestry`).
TRANSPORT=$(transport_in_ancestry "$BASE" HEAD)
case $? in
  0) step "transport" 0 "no commit since the merge base writes under ${TRANSPORT_ROOTS[*]}" ;;
  1) step "transport" 1 "$(echo $TRANSPORT) -- transport is in the code head's ancestry; the body goes on the orphan ref handoff-body/<topic> (fixer.md step 6), and the code head is re-cut without these commits" ;;
  *) step "transport" 1 "$BASE..HEAD could not be read, so nothing was compared" ;;
esac

# --- 1a2. the ancestry red-check arm, BEFORE any slot is taken (P351; `reds_arm`).
# An unanswered red is a fact about the body and the pushed commits' check runs,
# so it is refused here, not after the minutes the heavy steps cost. The skip
# answer (rc 3) stays a skip line, printed at step 7c, which reuses this result
# rather than reading the check runs a second time.
EARLY_REDS_RC="" EARLY_REDS_LINE=""
if [ -n "${1:-}" ] && [ "${1:-}" != "--self-test" ] && [ -f "$1" ]; then
  EARLY_REDS_LINE=$(reds_arm "$1" "$BASE"); EARLY_REDS_RC=$?
  if [ "$EARLY_REDS_RC" -ne 0 ] && [ "$EARLY_REDS_RC" -ne 3 ]; then
    step "ancestry reds" 1 "$EARLY_REDS_LINE -- refused before the heavy slot was taken (P351)"
    summary_end "$(git rev-parse HEAD)"
    exit $rc
  fi
fi

# --- 1a3. the body's `## Head` names this head, BEFORE the heavy steps (P208).
# Step 7 stays: the head can move during the run (`update_pr.sh`/`open_pr.sh`
# merge main before pushing). The arm is `head_arm`, the existing body check.
if [ -n "${1:-}" ] && [ "${1:-}" != "--self-test" ] && [ -f "$1" ]; then
  EARLY_HEAD_LINE=$(head_arm "$1" "$BASE"); EARLY_HEAD_RC=$?
  if [ "$EARLY_HEAD_RC" -ne 0 ]; then
    step "pr-body" 1 "$EARLY_HEAD_LINE -- refused before any heavy step (P208)"
    summary_end "$(git rev-parse HEAD)"
    exit $rc
  fi
fi

# One interpreter resolution per run, shared by steps 6a and 6c (`recorder_python`).
PREPR_RECORDER_CACHE=/tmp/prepr-recpy.$$; : > "$PREPR_RECORDER_CACHE"  # not exported: the nested --self-test must resolve afresh

if [ -n "$REUSE" ]; then
  say skip "code-keyed steps" "PREPR_SKIP_CODE: heavy slot, gate mode, policy_lint, mutants, rules_sync, fragments, hooks, codeowners_gap, machinery ratchet, brief_lint, field coverage, agreement lane, register check"
else
# --- 1b0. the gate-lease priority of this branch's group (tvofi, 2026-10-20).
# The lease is generic: it orders waiters by an integer and never decides who
# deserves one. This step supplies the integer from tools/pr/gate_priority.py,
# whose precedence is (1) $HPO_GATE_PRIORITY, (2) .gate-priority in the
# worktree, (3) the default DERIVED from this branch's group in the round
# roster and the critical-path set the orchestrator publishes at the roster
# ref. Every unreadable answer is 0 -- FIFO -- never a crash and never a stuck
# queue. It is exported before the slot-take so that take and every nested
# leased step (run.sh, derive_closures.sh) carry the same priority.
HPO_GATE_PRIORITY=$(python3 tools/pr/gate_priority.py --branch "$(git rev-parse --abbrev-ref HEAD 2>/dev/null)" 2>/dev/null)
[ "$?" -eq 0 ] && [ -n "$HPO_GATE_PRIORITY" ] || HPO_GATE_PRIORITY=0
export HPO_GATE_PRIORITY
say ok "gate priority" "$HPO_GATE_PRIORITY (env, .gate-priority, then the critical-path default)"

# --- 1b. the heavy-slot lease (R10-PREPR-CAP, #2267).
# WHY THIS EXISTS. This run is the heavy thing a seat starts most often, and its
# steps -- the `--self-test` in 3h, the mutants drive, the closure recordings --
# are minutes of CPU each. The orchestrator's cap of four was advisory: the tick
# counted and flagged it and nothing blocked a fifth, so on 2026-10-14 ten ran
# at once and load1 reached 168 on 8 cores. `tests/gate_lock.py`'s pool is that
# cap made mechanical (four slots, FIFO, expiry and orphan-steal shared with
# stress.py's exclusive lease), and this takes one for the WHOLE run and exports
# HPO_SLOT_LABEL so a nested heavy step inherits it and joins this slot rather
# than taking a second (`gate_lock.py holding_slot`). Released on any exit the
# shell sees; a SIGKILL leaves the slot, which the next take steals once this
# process is gone (`--owner-pid`). A run that outlives the 30-minute slot lease
# KEEPS its slot while $$ lives: the pool's lease is a liveness handle, so load
# cannot silently push this run beside an admitted fifth (R10-GATE-PRIORITY). A
# fifth prepr waits at the back of the queue.
# A FAILED take is a WARN, not a refusal -- a broken lease must not make a branch
# unrunnable, and the wait a healthy lease imposes is bounded by its own expiry.
SLOT_LABEL="prepr-$$"
# LAZY (R10-PREPR-CAP carries 25 and 26). The slot is taken by `take_slot`, just
# before the first heavy step that is not skipped -- the mutants drive, the
# self-test, the scoped closure recordings, the diff mutants -- and kept to the
# end. A run whose heavy steps are all skipped never queues: the light checks
# before it ran unleased, and a 0-script prepr waited 25 min 55 s in the FIFO
# for seconds of work. A failed plan derivation runs every heavy step, so it
# takes the slot at the first one. A nested heavy step still joins this slot
# through HPO_SLOT_LABEL.
SLOT_TAKEN=""
take_slot() { # idempotent: the first call takes (or joins) the slot, later calls are no-ops
  [ -z "$SLOT_TAKEN" ] || return 0
  SLOT_TAKEN=1
  local slot_stderr
  if [ -n "${HPO_SLOT_LABEL:-}" ]; then
    say ok "heavy slot" "joined $HPO_SLOT_LABEL: this run is already inside a slot"
    return 0
  fi
  slot_stderr=$(mktemp)
  if python3 tests/gate_lock.py slot-take --label "$SLOT_LABEL" --owner-pid $$ >"$slot_stderr" 2>&1; then
    export HPO_SLOT_LABEL="$SLOT_LABEL"
    say ok "heavy slot" "$(tail -1 "$slot_stderr")"
    # Release on the way out, and make the signals bash does not already turn
    # into an exit do so, so a seat's Ctrl-C frees its slot now, not at expiry.
    # `rc=$?` then `exit $rc` keeps the run's own status though the trap runs.
    trap "rc=\$?; python3 tests/gate_lock.py slot-release --label '$SLOT_LABEL' >/dev/null 2>&1; exit \$rc" EXIT
    exit_on_signals
  else
    say WARN "heavy slot" "$(tail -1 "$slot_stderr") -- running with the cap unenforced"
    # R10-GATE-PRIORITY: a run that proceeds unleased is COUNTED in
    # `gate_lock.py slot-status` (unleased=N), so the orchestrator sees an
    # over-subscribed pool instead of inferring it from load. Removed on exit;
    # a crashed run's marker is pruned once its pid is gone.
    python3 tests/gate_lock.py slot-unleased --label "$SLOT_LABEL" --pid $$ >/dev/null 2>&1
    trap "rc=\$?; python3 tests/gate_lock.py slot-leased --label '$SLOT_LABEL' >/dev/null 2>&1; exit \$rc" EXIT
    exit_on_signals
  fi
  rm -f "$slot_stderr"
}

# --- 2. the scoped gate's MODE line, printed rather than inferred.
# CLAUDE.md rule 1: `MODE: SCOPED -- 0 script(s) run` and `MODE: FULL` both
# print zero and mean opposite things. Printing it is the whole step; a seat
# that has not seen the line has not decided what to run.
MODE=$(python3 tests/closure.py select --diff "$BASE" 2>/dev/null | grep -oE 'MODE: [A-Z]+' | head -1)
step "gate mode" 0 "${MODE:-(no mode line)}"

# --- 3. the policy corpus.
if test -f .claude/workflows/policy_lint.mjs; then heavy_run /tmp/prepr-policy.$$ node .claude/workflows/policy_lint.mjs; else heavy_run /tmp/prepr-policy.$$ node tools/policy/policy_lint.mjs; fi
step "policy_lint" $? "$(tail -2 /tmp/prepr-policy.$$ | tr '\n' ' ')"
rm -f /tmp/prepr-policy.$$

# --- 3a. no corpus check survives its own deletion.
# 350ms, against 1.6s for the lint pass beside it: the lane runs the acceptance
# only, never the corpus. Three checks reached main measuring nothing, so the
# cheaper detector this answers to is this one.
# The heavy steps' reachability plan is derived HERE, once (`heavy_plan` and
# `heavy_skip` above): steps 3a, 3f3 and 3f5 read the same plan, and it is
# removed with 3f5 -- no cache crosses invocations. A derivation that fails
# leaves HEAVY_PLAN_FILE empty, every heavy step runs, and it says so once.
HEAVY_PLAN=/tmp/prepr-heavy.$$.json
if [ -z "${HEAVY_PLAN_FILE:-}" ]; then
  if heavy_plan "$BASE" "$HEAVY_PLAN"; then HEAVY_PLAN_FILE=$HEAVY_PLAN; else
    say WARN "heavy skips" "the reachability derivation failed, so every heavy step runs"
  fi
fi
HV=$(heavy_skip "mutants" "${HEAVY_PLAN_FILE:-}")
if [ $? -eq 0 ]; then
  say skip "mutants" "$HV"
else
take_slot
if test -f .claude/workflows/policy_lint_mutants.mjs; then heavy_run /tmp/prepr-mutants.$$ node .claude/workflows/policy_lint_mutants.mjs; else heavy_run /tmp/prepr-mutants.$$ node tools/policy/policy_lint_mutants.mjs; fi
step "mutants" $? "$(tail -1 /tmp/prepr-mutants.$$)"
rm -f /tmp/prepr-mutants.$$
fi

# --- 3b. the generated Cursor rules match their source.
if test -f .claude/workflows/rules_sync.mjs; then heavy_run /tmp/prepr-rules.$$ node .claude/workflows/rules_sync.mjs --check; else heavy_run /tmp/prepr-rules.$$ node tools/policy/rules_sync.mjs --check; fi
step "rules_sync" $? "$(tail -1 /tmp/prepr-rules.$$)"
rm -f /tmp/prepr-rules.$$

# --- 3c. the web-*.js copies of the shared prompt block are the canonical text.
if test -f .claude/workflows/fragments_sync.mjs; then heavy_run /tmp/prepr-frag.$$ node .claude/workflows/fragments_sync.mjs; else heavy_run /tmp/prepr-frag.$$ node tools/policy/fragments_sync.mjs; fi
step "fragments" $? "$(tail -1 /tmp/prepr-frag.$$)"
rm -f /tmp/prepr-frag.$$

# --- 3d. the hooks this repository wires are present and self-testing.
if test -f .claude/workflows/policy_lint.mjs; then heavy_run /tmp/prepr-hooks.$$ node .claude/workflows/policy_lint.mjs --hooks; else heavy_run /tmp/prepr-hooks.$$ node tools/policy/policy_lint.mjs --hooks; fi
step "hooks" $? "$(grep -E '^  (SELF-TEST FAILED|MISSING|NOT WIRED|UNREADABLE) ' /tmp/prepr-hooks.$$ | head -3 | tr -s ' ' | tr '\n' ';'; tail -1 /tmp/prepr-hooks.$$)"
rm -f /tmp/prepr-hooks.$$

# --- 3e. no file a workflow executes lacks an owner, on this head's copy of
# what the walk reads (`pinned_graders` above: #1633 R1a). 0.6 s, so always.
if test -f tools/audit/round6/D11/fix/codeowners_gap.py; then heavy_run /tmp/prepr-owners.$$ python3 -I tools/audit/round6/D11/fix/codeowners_gap.py --check; else heavy_run /tmp/prepr-owners.$$ python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check; fi
step "codeowners_gap" $? "$(grep -E '^REFUSED|uncovered_files=' /tmp/prepr-owners.$$ | tr '\n' ' ')"
rm -f /tmp/prepr-owners.$$

# --- 3e2. the machinery ratchet (R10-MACHINERY-RATCHETS), as policy-docs runs
# it on a pull request: this head as the candidate merge on origin/main, over
# git history only (about 14 s). No PR number exists here, so an exemption the
# head adds for itself is read by CI alone.
: > /tmp/prepr-mr.$$
if test -f tools/audit/machinery_ratchet.py; then heavy_run /tmp/prepr-mr.$$ python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD; fi
step "machinery ratchet" $? "$(grep -E '^  (ok  |FAIL) ' /tmp/prepr-mr.$$ | tr -s ' ' | tr '\n' ';')"
rm -f /tmp/prepr-mr.$$

# --- 3f. when the diff touches a pinned path, CI's pinned jobs grade this
# pull request with the base's copy of it; the graders that run below only on
# their own inputs (brief_lint here, the wave script in step 4) run on this
# head's copy instead, since a pinned path can be any grader's data (#1637).
git diff --no-renames --name-only "$BASE"...HEAD > /tmp/prepr-changed.$$
PIN_TOUCHED=1
pinned_touched /tmp/prepr-changed.$$ "$(pinned_paths .github/workflows/*.yml)" && PIN_TOUCHED=0
rm -f /tmp/prepr-changed.$$
if [ "$PIN_TOUCHED" -eq 0 ]; then
  if test -f .claude/workflows/brief_lint.mjs; then heavy_run /tmp/prepr-briefs.$$ node .claude/workflows/brief_lint.mjs; else heavy_run /tmp/prepr-briefs.$$ node tools/policy/brief_lint.mjs; fi
  step "brief_lint" $? "$(tail -1 /tmp/prepr-briefs.$$)"
  rm -f /tmp/prepr-briefs.$$
else
  say skip "brief_lint" "no pinned path changed, so CI's briefs job reads this head's copy"
fi

# --- 3f3. field coverage (I3 barrier), which `policy-docs` runs from the base
# once the base carries it. The whole program: without `gh` its ruleset arm
# prints its UNCHECKED skip, and the other arms are offline.
# Skipped on the closure derivation's proof (`heavy_skip` above): the plan was
# derived at step 3a, and a diff reaching nothing this step reads -- including
# the measured closure of the tests/structure.py run it spawns -- prints the
# skip and its disjointness.
HV=$(heavy_skip "field coverage" "${HEAVY_PLAN_FILE:-}")
if [ $? -eq 0 ]; then
  say skip "field coverage" "$HV"
else
take_slot
if test -f .claude/workflows/field_coverage.mjs; then heavy_run /tmp/prepr-fc.$$ node .claude/workflows/field_coverage.mjs; else heavy_run /tmp/prepr-fc.$$ node tools/policy/field_coverage.mjs; fi
# the refusal cause lines sit above the summary this prints, and the file is
# removed below, so they are carried beside it or not at all (#2118, #2134).
step "field coverage" $? "$(grep -E '^  (BLIND|DEAD|REFUSED) ' /tmp/prepr-fc.$$ | head -3 | tr -s ' ' | tr '\n' ';'; tail -1 /tmp/prepr-fc.$$)"
rm -f /tmp/prepr-fc.$$
fi

# --- 3f4. the agreement lane (I4 barrier), which `wave-script` runs from the
# base once the base carries it: the Python readers first, under -I, which
# refuse to answer while the job's restore list misses a file they load, then
# the lane over their answers. Needs full history for its merge-subject corpus.
# NO CLOSURE SKIP HERE, deliberately: agreement_py.py reads the branch's OWN
# merge-subject history (`git log --first-parent` since the tag through HEAD),
# so every branch that adds a commit provably reaches it and no file table can
# call that read inert (`heavy_skip`'s block above). It runs unconditionally.
if test -f .claude/workflows/agreement_py.py; then heavy_run /tmp/prepr-ag.$$ python3 -I .claude/workflows/agreement_py.py --out /tmp/prepr-ag.$$.json; else heavy_run /tmp/prepr-ag.$$ python3 -I tools/policy/agreement_py.py --out /tmp/prepr-ag.$$.json; fi \
  && if test -f .claude/workflows/agreement.mjs; then heavy_run /tmp/prepr-ag.$$ node .claude/workflows/agreement.mjs --py-json /tmp/prepr-ag.$$.json; else heavy_run /tmp/prepr-ag.$$ node tools/policy/agreement.mjs --py-json /tmp/prepr-ag.$$.json; fi
step "agreement lane" $? "$(tail -1 /tmp/prepr-ag.$$)"
rm -f /tmp/prepr-ag.$$ /tmp/prepr-ag.$$.json

# --- 3f5. the register check (class R-register), which `wave-script` runs on the
# branch's own copy of the checker, not a pinned one: this head's ledger and the
# rounds in the tree. Ownership (CODEOWNERS) is the only protection against a
# branch editing the checker. Well under a second.
# Skipped on the closure derivation's proof (`heavy_skip` above): the step's
# read-set is the dev/audit/ config, rounds and rca trees, and a diff reaching
# none of them prints the skip and its disjointness. The plan is removed here,
# with the last heavy step that reads it. UNLEASED ON PURPOSE (no `take_slot`):
# the step is light (about 0.5 s), so queueing for a slot would cost more than
# the work; 3f3 above (234 s idle) is the heavy one and takes the slot.
HV=$(heavy_skip "register check" "${HEAVY_PLAN_FILE:-}")
if [ $? -eq 0 ]; then
  say skip "register check" "$HV"
else
heavy_run /tmp/prepr-fl.$$ python3 -I tools/audit/fold_ledger.py --self-test \
  && heavy_run /tmp/prepr-fl.$$ python3 -I tools/audit/fold_ledger.py check
step "register check" $? "$(tail -1 /tmp/prepr-fl.$$)"
rm -f /tmp/prepr-fl.$$
fi
rm -f "${HEAVY_PLAN:-}"
fi  # the code-keyed steps, PREPR_SKIP_CODE's first group

# --- 3f6. no tracked script, workflow or decision record tied to a temp or
# machine path, which `instrument-self-tests` runs on the branch's own copy.
heavy_run /tmp/prepr-tp.$$ python3 -I tools/audit/seat/tmp_paths.py --self-test \
  && heavy_run /tmp/prepr-tp.$$ python3 -I tools/audit/seat/tmp_paths.py --check
step "temp paths" $? "$(tail -1 /tmp/prepr-tp.$$)"
rm -f /tmp/prepr-tp.$$

# --- 3f7. no host path in an added line, no unregistered push site: the
# `ref_privacy --check` `instrument-self-tests` runs (`privacy_line` above).
PRIVACY_LINE=$(privacy_line)
step "ref privacy" $? "$PRIVACY_LINE"

# --- 3f8. no shell hazard added to tools/**/*.sh, no host hazard anywhere in them (`hazard_line` above).
HAZARD_LINE=$(hazard_line)
step "shell hazard" $? "$HAZARD_LINE"

# --- 3f9. the inlined repo_root walks match the canonical helper (`inline_walk_line` above).
WALK_LINE=$(inline_walk_line)
step "inline walks" $? "$WALK_LINE"

# --- 3f10. D5/D6 ledger seat unit caps (P806), only when a D5/D6 ledger file changed.
SCOPES_LINE=$(scopes_ledger_line "$BASE" HEAD)
case $? in
  3) say skip "check scopes" "$SCOPES_LINE" ;;
  0) step "check scopes" 0 "$SCOPES_LINE" ;;
  *) step "check scopes" 1 "$SCOPES_LINE" ;;
esac

# --- 3f11. added language-subset literals (P841), advisory: never gates.
LANG_SUB_LINE=$(lang_subsets_line "$BASE" HEAD)
case $? in
  3) say skip "lang subsets" "$LANG_SUB_LINE" ;;
  0) say ok "lang subsets" "$LANG_SUB_LINE" ;;
  *) say WARN "lang subsets" "$LANG_SUB_LINE" ;;
esac

if [ -n "$REUSE" ]; then
  say skip "code-keyed steps" "PREPR_SKIP_CODE: pinned graders, self-test, wave-script"
else

# --- 3g. every grader a pinned job runs has a local path here, or a reason,
# and the reader understood every pinned job (`pinned_verdict` above).
VERDICT=$(pinned_verdict "$PREPR_PATH" .github/workflows/*.yml)
step "pinned graders" $? "$(echo $VERDICT)"

# --- 3h. the self-test, when this diff can move one of its rows (`selftest_owed`).
# CI's `governance` job runs it on every pull request; this is the cheaper
# detector. A diff that cannot be listed is treated as owing it.
# An uncovered receipt narrows the trigger to the paths it did not measure (`receipt_cover`).
if [ "$RECEIPT_RC" = 1 ]; then cp "$RECEIPT_U" /tmp/prepr-st.$$; ST_DIFF=0
else git diff --no-renames --name-only "$BASE"...HEAD > /tmp/prepr-st.$$ 2>/dev/null; ST_DIFF=$?; fi
if [ "$ST_DIFF" != 0 ] || selftest_owed /tmp/prepr-st.$$; then
  take_slot
  if test -f tools/audit/prepr.sh; then heavy_run /tmp/prepr-stlog.$$ bash tools/audit/prepr.sh --self-test; else heavy_run /tmp/prepr-stlog.$$ bash tools/pr/prepr.sh --self-test; fi
  step "self-test" $? "$(tail -1 /tmp/prepr-stlog.$$; grep -E '^  FAIL' /tmp/prepr-stlog.$$ | head -3 | tr '\n' ' ')"
  rm -f /tmp/prepr-stlog.$$
else
  say skip "self-test" "no change to prepr.sh, a program it names or its fixtures"
fi
rm -f /tmp/prepr-st.$$

# --- 4. the wave script's branching, when the branch touched any of its inputs.
#
# THREE THINGS DECIDE THIS CHECK'S OUTCOME and the gate watched one of them.
# It keyed on `web-fix-wave.js`, the script under test, and so skipped itself
# on a branch whose change was to `check-wave-script.mjs` -- the checker -- and
# on one that deleted rosters, which are the population it measures. Both
# happened: the archive branch dropped three of seven rosters and this file
# printed `skip wave-script -- web-fix-wave.js untouched` while the roster
# population fell 30%, and the branch that fixed the checker was skipped by the
# gate meant to cover it. That is decisions/0004's class in a shell script: an
# assertion that is correct, that did not run, and whose run looks identical to
# one where it did. CI's `wave-script` job is unconditional, so nothing shipped
# unmeasured -- but a local gate that skips exactly when the change is in scope
# teaches a seat that the check is covered when it is not.
# THE BRIEFS ARE A FOURTH INPUT, and the same shape repeated once more (#1062):
# the checker parses every backticked verdict example out of the briefs
# against VERDICT_RE, so a briefs-only branch that shortened one example was
# printed `skip` here and went red on CI's unconditional job (`WAVE_INPUTS`).
# A list that does not derive runs the step.
if [ "$PIN_TOUCHED" -eq 0 ] || ! diff_paths "$BASE" /tmp/prepr-wv.$$ \
     || pinned_touched /tmp/prepr-wv.$$ "$WAVE_INPUTS"; then
  if test -f .claude/workflows/check-wave-script.mjs; then node .claude/workflows/check-wave-script.mjs >/tmp/prepr-wave.$$ 2>&1; else node tools/policy/check-wave-script.mjs >/tmp/prepr-wave.$$ 2>&1; fi
  step "wave-script" $? "$(tail -1 /tmp/prepr-wave.$$)"
  rm -f /tmp/prepr-wave.$$
else
  say skip "wave-script" "no change to the script, the checker, the rosters, the briefs or a pinned path"
fi
rm -f /tmp/prepr-wv.$$
fi  # the code-keyed steps, PREPR_SKIP_CODE's second group

# --- 5. VERSION, the manifest and the notes heading are untouched.
# Versions are assigned after the merge by tools/release/stamp.py. A branch that
# moves one is refused by the stamp, which is a slow way to find out.
# `version_edit` is also what `pr-contract` runs, through --version-edit above,
# so this is the cheaper detector for the same refusal rather than a second one.
STAMPED=$(version_edit origin/main HEAD)
step "no version edit" $? "$STAMPED"

# --- 6. claim files byte-identical to origin/main.
# A branch that claims nothing does not touch them at all, and one that does not
# touch them cannot collide with another branch's claim (#570).
CLAIMS=$(git diff --no-renames --name-only origin/main...HEAD -- \
  tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt | tr '\n' ' ')
if [ -n "${CLAIMS// /}" ]; then
  say check "claim files" "$CLAIMS changed -- intended only if this branch claims drift"
else
  step "claim files" 0 "byte-identical to origin/main"
fi

# --- 6a. no inherited claim list: `fast`'s INHERITED CLAIMS, before CI.
# CI's own command with CI's own arguments (`claims_check` above).
CLAIMS_LINE=$(claims_line)
step "claims hygiene" $? "$CLAIMS_LINE"

# --- 6b. the closures cover what the scoped scripts read: `closures`'s
# UNDER-SCOPED, before CI. The scope is CI's own derivation (`closure.py
# affected`, three-dot), the recordings are `--record-only` so the committed
# file is compared and never rewritten, and a full re-record is never run here
# (gate-scoping.md). It runs the scoped scripts once, without the gate lease,
# so a script that needs one is left to CI (`closure_lane`). Off Linux the
# scoped recordings are left to CI's `closures` context and `closures-autofix`
# (`closures_records_here`); PREPR_RECORD_CLOSURES=1 records them here for a
# lane that needs a first-green head, and PREPR_SKIP_CLOSURES=1 skips it on a
# push that only re-bodies.
if [ -n "${PREPR_SKIP_CLOSURES:-}" ]; then
  say skip "closures" "PREPR_SKIP_CLOSURES is set -- closures-autofix is the only check left"
elif [ -n "${REUSE:-}" ]; then
  say skip "closures" "PREPR_SKIP_CODE: the receipted run covered the code; closures-autofix covers the merge"
else
  # The slot is taken only when the recorder will run: a scoped diff on a
  # machine that records here (`closures_owes_slot`); a skip or a full diff is CI's.
  closures_owes_slot "$BASE" && take_slot
  closures_step "$BASE"
  case $? in
    3) say skip "closures" "$CLOSURES_LINE" ;;
    0) step "closures" 0 "$CLOSURES_LINE"; CLOSURES_RAN=.closures ;;
    *) step "closures" 1 "$CLOSURES_LINE" ;;
  esac
fi

# --- 6d. the CI reds a static read of the diff predicts (`predict_line`), and
# the reads each changed file's own self-test makes in a gate script that runs
# it, recorded by CI's recorder (SELF-TEST READS, dev/audit/rca/R10-RCA-CLOSURE-ARGV.md):
# seconds per such file, none on a diff that changes none; the other gated
# arms' cost is `predict_line`'s comment's.
UNPINNED_SITES=/tmp/prepr-unpinned.$$
if [ -z "$REUSE" ]; then  # under PREPR_SKIP_CODE, `merged_steps` runs it on the merged tree
PREDICT_LINE=$(predict_line origin/main "$UNPINNED_SITES" "${1:-}" "" record)
case $? in
  3) say skip "ci predict" "$PREDICT_LINE" ;;
  0) step "ci predict" 0 "$PREDICT_LINE" ;;
  *) step "ci predict" 1 "$PREDICT_LINE" ;;
esac
fi
merged_steps "${1:-}" "$UNPINNED_SITES"
if [ -s "$UNPINNED_SITES" ]; then
  say WARN "unpinned sites" "$(grep -c . "$UNPINNED_SITES") site(s) the diff adds with no pin -- the body owes each a line under ## Unpinned sites (step 7d)"
fi

# --- 6d'. the diff's added lines mutated: `mutants_line` above. Survivors are a
# WARN the body answers; a run that measured nothing refuses; MUTANT_CMD unset
# skips. The cap keeps the in-tree tier fast; the heavy pass (MUTANT_MAX=0, all
# mutants) is a cloud seat's.
if [ -n "$REUSE" ]; then
  say skip "code-keyed steps" "PREPR_SKIP_CODE: diff mutants, no-copies"
else
[ -n "${MUTANT_CMD:-}" ] && take_slot
MUT_OUT=$(mutants_line "$PWD" "$BASE" "${MUTANT_CMD:-}")
case $? in
  3) say skip "diff mutants" "$MUT_OUT" ;;
  0) step "diff mutants" 0 "$MUT_OUT" ;;
  2) grep '^SURVIVED ' <<<"$MUT_OUT" | sed 's/^/           /' >&2
     say WARN "diff mutants" "$(tail -1 <<<"$MUT_OUT")" ;;
  *) step "diff mutants" 1 "$MUT_OUT" ;;
esac

# --- 6c. a test must import the production symbol: tests.yml's `no-copies`,
# before the push. `copies_line` above. The scan reads the whole tree, so it
# runs only when the diff can introduce a shared top-level name; any other
# diff skips and says so. A path list that did not derive refuses: an empty
# list would read as "no python changed", which is the fail-open.
COPY_PATHS=/tmp/prepr-copies.$$
if diff_paths "$BASE" "$COPY_PATHS"; then
  COPIES_LINE=$(copies_line "$PWD" "$COPY_PATHS")
  case $? in
    3) say skip "no-copies" "$COPIES_LINE" ;;
    0) step "no-copies" 0 "$COPIES_LINE" ;;
    *) step "no-copies" 1 "$COPIES_LINE" ;;
  esac
else
  step "no-copies" 1 "the changed-path list did not derive from $BASE...HEAD, so no-copies was not run"
fi
rm -f "$COPY_PATHS"
fi  # the code-keyed steps, PREPR_SKIP_CODE's third group
rm -f "$PREPR_RECORDER_CACHE"

# --- 6e. no moved path re-added: tests.yml's fast job runs the layout guard;
# `moved_line` above, 0.4 to 2.1 s. It reads the index against $BASE, so it needs
# no changed-path list.
MOVED_LINE=$(moved_line "$PWD" "$BASE")
case $? in
  3) say skip "layout guard" "$MOVED_LINE" ;;
  0) step "layout guard" 0 "$MOVED_LINE" ;;
  *) step "layout guard" 1 "$MOVED_LINE" ;;
esac

# --- 6f. no raw git init/clone: governance.yml's `throwaway_git.py --check`;
# `throwaway_line` above. Reads the committed tree at HEAD.
if [ -n "$REUSE" ]; then
  say skip "code-keyed steps" "PREPR_SKIP_CODE: throwaway git, claims register"
else
THROWAWAY_LINE=$(throwaway_line "$PWD")
case $? in
  3) say skip "throwaway git" "$THROWAWAY_LINE" ;;
  0) step "throwaway git" 0 "$THROWAWAY_LINE" ;;
  *) step "throwaway git" 1 "$THROWAWAY_LINE" ;;
esac

# --- 6g. the D6 claims register `fast` byte-compares, when the diff touches
# what it reads (`claims_reg_line` above), closures skipped or not. It grades
# the committed tree, on a copy.
CR=$(mktemp -d)
if ! diff_paths "$BASE" "$CR.paths"; then
  step "claims register" 1 "the changed-path list did not derive from $BASE...HEAD, so the register was not compared"
elif pinned_touched "$CR.paths" "$CLAIMS_READS" && ! { # shellcheck disable=SC2086 # CLAIMS_INPUTS is one path per line
    git archive HEAD -- $CLAIMS_INPUTS "$CLAIMS_GEN" 2>"$CR.arch" | tar -x -C "$CR"; }; then
  step "claims register" 1 "HEAD could not be copied to run $CLAIMS_GEN on, so nothing was compared: $(tail -1 "$CR.arch")"
else
  CLAIMS_REG=$(claims_reg_line "$CR.paths" "$CR")
  case $? in
    3) say skip "claims register" "$CLAIMS_REG" ;;
    0) step "claims register" 0 "$CLAIMS_REG" ;;
    *) step "claims register" 1 "$CLAIMS_REG" ;;
  esac
fi
rm -rf "$CR" "$CR.paths" "$CR.arch"
fi  # the code-keyed steps, PREPR_SKIP_CODE's fourth group

# --- 7. the body, when one was passed.
BODY="${1:-}"
if [ -n "$BODY" ] && [ "$BODY" != "--self-test" ]; then
  # THE INTENDED ISSUES ARE FORWARDED, and before they were, this step refused
  # every body that closed one. `preflight.sh` refuses a closing keyword whose
  # number is not in the list it was given, and this script gave it none -- so
  # `Closes #N`, which `dev/governance/roles/fixer.md` step 7 REQUIRES of a fix
  # body, made the pre-PR gate exit non-zero with nothing wrong. CI does not
  # catch that in either direction: `pr-contract` runs the same script as
  # `preflight.sh ... || true`, so the check binds nowhere. Found by the first
  # body in twenty merges to carry a closing keyword. The list is now derived
  # as pr-contract derives it (`preflight_body`), so a hand-passed number can
  # no longer pass here a keyword CI refuses.
  shift
  preflight_body "$BODY" dev/programme/rosters "$@"
  step "preflight" $?
  # THE PATHS ARE THE SECOND INPUT, and until #1053 this step had only the
  # first. `diff_paths` above carries why they are derived three-dot and with
  # `--no-renames`, and why a derivation that fails refuses here rather than
  # letting the check run against a list nothing wrote. `pr-contract` runs the
  # same node script with the same two inputs, so this stays the cheaper
  # detector rather than a second opinion.
  PATHS=/tmp/prepr-paths.$$
  if diff_paths "$BASE" "$PATHS"; then
    # body_line feeds `--red budget-raise-gate` when the diff raises a budget
    # leaf, then runs this same body_check. A base with no gate skips that
    # name and still runs the check.
    body_line "$BODY" "$(git rev-parse HEAD)" "$(git log -1 --format=%s)" "$PATHS" "$BASE" HEAD "$UNPINNED_SITES" \
      >/tmp/prepr-body.$$ 2>&1
    step "pr-body" $? "$(tail -1 /tmp/prepr-body.$$)"
    rm -f /tmp/prepr-body.$$
  else
    step "pr-body" 1 "the changed-path list did not derive from $BASE...HEAD, so the \`## Approval\` gate was not run -- an empty list reads as \"touches no policy file\", which is the fail-open it exists to close"
  fi

  # --- 7a. every figure's command resolves. `pr-contract` runs the same script,
  # so this is the cheaper detector rather than a second opinion: the #715
  # defect it answers cost a review round to find, and finding it here costs one
  # node spawn on a body a seat is about to open.
  figures_check "$BODY" >/tmp/prepr-fig.$$ 2>&1
  step "figures" $? "$(tail -1 /tmp/prepr-fig.$$)"
  rm -f /tmp/prepr-fig.$$

  # --- 7a2. the body stores no figure block (figure_block.py verify).
  figure_block_check "$BODY" >/tmp/prepr-fb.$$ 2>&1
  step "figure blocks" $? "$(tail -1 /tmp/prepr-fb.$$)"
  rm -f /tmp/prepr-fb.$$

  # --- 7e. every finding the body records names a destination on the round's
  # roster branch, freshly fetched (`carry_line` above): pr-contract's carry check.
  CARRY_LINE=$(carry_line "$BODY"); CARRY_RC=$?
  step "carry" "$CARRY_RC" "$CARRY_LINE"
  # Carry 4: the live consumers (the only valid `Carry:` targets) and the group's class
  # enumeration, as the fixer's brief renders them; informational, never a refusal.
  CT_REF=$(python3 -I -c 'import sys; sys.path.insert(0, "tools/audit/seat"); import roster_lib as r; print(r.round_ref(r.git_in(".")) or "")' 2>/dev/null)
  [ -z "$CT_REF" ] || while IFS= read -r l; do say info "carry targets" "$l"; done < <(python3 -I tools/audit/seat/roster_lib.py brief-lines "$CT_REF" "$(git branch --show-current 2>/dev/null)" 2>&1)

  # --- 7d. each unpinned site step 6d listed has its disposition (`unpinned_line`).
  UNPINNED_LINE=$(unpinned_line "$BODY" "$UNPINNED_SITES")
  case $? in
    3) say skip "unpinned sites" "$UNPINNED_LINE" ;;
    0) step "unpinned sites" 0 "$UNPINNED_LINE" ;;
    *) step "unpinned sites" 1 "$UNPINNED_LINE" ;;
  esac
  # Advisory rule C (P839): never gates, runs even when no unpinned site is owed.
  LR_LINE=$(line_revert_advisory "$BODY" "$BASE" HEAD)
  case $? in
    3) say skip "mutation rule C" "$LR_LINE" ;;
    0) say ok "mutation rule C" "$LR_LINE" ;;
    *) say WARN "mutation rule C" "$LR_LINE" ;;
  esac

  # --- 7b. and is the head it names one the REMOTE already has? push_order above
  # carries the reasoning; this derives the branch's OWN remote branch -- the
  # local mirror of the ref a pull request's head points at -- and prints the
  # verdict. Never `@{u}`: that names whatever the branch was cut from, which on
  # git's default `git checkout -b foo origin/main` is `origin/main`.
  BR=$(git branch --show-current 2>/dev/null)
  UPREF=$(pr_head_ref "$BR" "$(git config --get "branch.$BR.remote" 2>/dev/null)") || UPREF=""
  UPSHA=""
  [ -n "$UPREF" ] && UPSHA=$(git rev-parse --verify --quiet "refs/remotes/$UPREF")
  BEHIND=0; AHEAD=0
  if [ -n "$UPSHA" ]; then
    read -r BEHIND AHEAD < <(git rev-list --left-right --count "$UPSHA...HEAD" 2>/dev/null)
    BEHIND=${BEHIND:-0}; AHEAD=${AHEAD:-0}
  fi
  push_order "$UPSHA" "$BEHIND" "$AHEAD"
  case $? in
    0) step "push order" 0 "$UPREF is at $(git rev-parse --short HEAD) -- local mirror, unfetched" ;;
    3) if [ -z "$UPREF" ]; then
         say skip "push order" "HEAD is detached, so no branch of this repository is the pull request's head"
       else
         say skip "push order" "no $UPREF yet; the push creates it, so pass $BODY to --body-file after it"
       fi ;;
    4) ORDER="HEAD is $AHEAD commit(s) ahead of $UPREF"
       say WARN "push order" "$ORDER -- A PUSH MUST FOLLOW THIS BODY EDIT" ;;
    1) step "push order" 1 "$UPREF -- this branch's own remote branch, which is the pull request's head ref -- holds $BEHIND commit(s) HEAD does not, so no push makes \`## Head\` the pull request's head -- merge $UPREF, then rewrite it" ;;
    5) step "push order" 1 "$UPREF and HEAD have diverged, $BEHIND commit(s) there against $AHEAD here: the push is refused as a non-fast-forward and the force-push past it is forbidden -- merge $UPREF, then rewrite \`## Head\` at the merge commit" ;;
    *) step "push order" 1 "$UPREF: unknown push-order verdict" ;;
  esac

  # --- 7c. the ancestry red-check arm (`reds_line` above): the second pass of
  # pr-body, fed every red a PUSHED commit of this branch carries -- the fix
  # reviewer's root-cause trigger (defect-root-cause.md), moved to push time,
  # where repairing it is one body edit instead of a review round (#1860). It
  # runs after 7b because it reads the remote head ref 7b derives -- fetched
  # now (`reds_head_sha` above), never 7b's unfetched mirror -- and needs the
  # path list pr-body derived: without one the body check it feeds was not
  # run, and the arm says so rather than feeding it nothing.
  # The read ran at step 1a2, before the slot (P351); this prints its answer.
  case "$EARLY_REDS_RC" in
    0) step "ancestry reds" 0 "$EARLY_REDS_LINE" ;;
    3) say skip "ancestry reds" "$EARLY_REDS_LINE" ;;
    *) step "ancestry reds" 1 "$EARLY_REDS_LINE" ;;
  esac
  rm -f "$PATHS"
else
  say skip "body" "no body passed"
fi

if [ -n "$ORDER" ]; then
  printf '\n  !!! %s, so `pr-contract` -- which reads\n' "$ORDER"
  printf '  !!! the PULL REQUEST head, not this one -- refuses this body on any run that\n'
  printf '  !!! fires before the push, the `edited` run setting it fires included.\n'
  printf '  !!! steward S10 ACCEPTS that on one condition: the push follows immediately, so\n'
  printf '  !!! the refusal lands on a commit you abandon. #691 head b2cfbc9 is that pair --\n'
  printf '  !!! green 19:53:33Z, refused 54s later, and 99ee4b9 became the head.\n'
  printf '  !!! If setting the body is your LAST action, the refusal stays on your head.\n'
fi

rm -f "${UNPINNED_SITES:-}"
receipt_write "$rc" "${BODY:-}" "$RUN_START"
receipt_ref_write "$rc" "$RUN_START" "code${CLOSURES_RAN:+$CLOSURES_RAN}"
rm -f "$RECEIPT_U"
echo
echo "PRE-PR: $(git rev-parse HEAD) $digest elapsed=${SECONDS}s"
summary_end "$(git rev-parse HEAD)"
exit $rc
