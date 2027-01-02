#!/usr/bin/env bash
#
# Run the whole test suite in dependency order.
#
#   ./tests/run.sh
#
# The Home Assistant stub lives in `tests/hastub` and is version-controlled, so
# the suite is reproducible; it used to sit in /tmp and vanish on reboot.
# `plan_view.py` writes the plan payload (HPO_PLANDATA, or a per-checkout
# default both sides derive identically), which `card.mjs` then reads, so the
# order below is not arbitrary.
#
# GOLDEN_MODE picks how the characterization fixtures are checked:
#   strict (default) — exact comparison against the committed fixtures, plus
#     the five-fixture env_drift gate against GOLDEN_REF (default origin/main).
#   drift — no exact comparison at all; instead env_drift.py --all captures
#     every scenario from this tree AND from GOLDEN_REF in the same
#     environment and requires them identical. This is what CI runs: solver
#     floats are not bit-stable across BLAS builds, so comparing this
#     machine's output against fixtures recorded on another would cry wolf.
#
# The suite runs in LANES, not one long line. Every script still runs, with
# the same arguments, and every failure still counts; what changed is that
# independent lanes share the box. Three things decide the shape:
#
#   * `plan_view.py` writes the payload `card.mjs` reads, so those two stay
#     in one lane, in that order. That ordering is load-bearing.
#   * `stress.py` runs ALONE, after every other lane has finished. Its
#     solve-time guard measures this machine while it solves; sharing the
#     box with three other Python processes is exactly the noise that guard
#     exists to see through, and it should not have to see through noise
#     this suite made itself.
#   * Nothing else shares mutable state: the only files any of them write
#     are the plan payload above and per-run temporary directories. Two
#     scripts touch git, and both do the same thing with it: env_drift.py
#     and stress.py each add a detached worktree of GOLDEN_REF under a
#     mktemp directory, capture from it, and remove it again (#387 -- the
#     solver-work check compares this tree against the merge base in one
#     environment rather than against recorded numbers, for the same
#     reason env_drift does). Neither writes anything a lane could see.
#
# RUN_PART splits the suite between two CI jobs (R10-CI-LAYOUT P2b, U5b):
# `fast` skips the architecture-score pair, by name, and `arch` runs that pair
# and nothing else -- `tests / fast (3.14)` and `tests / arch-instrument` run
# the two parts side by side. Unset, or any other value, runs everything:
# what a local run, prepr.sh and coverage's script list see.
#
# GATE_JOBS controls it: unset (default) uses the smaller of `nproc` and 3
# lanes; GATE_JOBS=1 runs everything serially with live streaming output,
# which is the old behaviour and the thing to reach for when a failure needs
# watching as it happens.
#
# SCOPING. A full run is about forty minutes; a change to the card genuinely
# needs about five seconds of it. GATE_SCOPE=auto runs only the scripts the
# change can reach, decided from the MEASURED dependency closures in
# tests/closures.json (see tests/closure.py -- they are recorded by running
# the suite under instrumentation, never written by hand).
#
#   GATE_SCOPE=full   (the DEFAULT, everywhere) run every script.
#   GATE_SCOPE=auto   scope to the diff against GATE_SCOPE_BASE
#                     (default origin/main).
#
# Scoping is off unless it is asked for, and it turns itself off again --
# running everything -- whenever it cannot be sure: no closures file, a
# closure missing for some script, a changed file no recorded closure
# mentions, or any change to the gate itself. tests/env_drift.py additionally
# always runs when anything under custom_components/ changed, because it
# compares behaviour rather than imports and no file-name argument can
# justify skipping it.
#
# Every scoped-out script is printed, with its reason and the size of the
# closure it was tested against, both up front and again in a block of its
# own at the end. This suite has a history of tests that looked like they ran
# and asserted nothing; a script that quietly did not run at all would be
# worse, because it would look like a pass.
#
# The safety net that makes this acceptable: the full unscoped suite still
# runs on every push to main whose range touches production, and on every
# release (.github/workflows/tests.yml runs GATE_SCOPE=full there; a light
# push, touching no production file, is scoped as a pull request is,
# tools/ci/prelude.py), so a wrong closure turns main red at the next such
# push instead of never.
#
# In lane mode each script's output is captured and replayed in full, one
# script at a time, after the lanes finish — interleaved output from four
# concurrent scripts is not something a human can read. Progress lines are
# printed live as scripts start and finish, so a long run still says what it
# is doing, and every script's wall-clock time is reported at the end.
set -u

cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-}"
# CI-cost metrics (tests/ci_ratchet.py): the file is this shell's alone. Read
# once and unset, so no script this one runs inherits it -- a selftest that
# drives this instrument under a stub, or a nested gate, would append its
# fixture rows to the run's real count (push run 38639862216).
_hpo_ci_metrics="${HPO_CI_METRICS:-}"
unset HPO_CI_METRICS
if [ -z "$PYTHON" ]; then
  if [ -x .venv/bin/python ]; then PYTHON=.venv/bin/python; else PYTHON=python3; fi
fi
export PYTHONPATH="$PWD/tests:$PWD/tests/hastub:${PYTHONPATH:-}"

GOLDEN_MODE="${GOLDEN_MODE:-strict}"
GOLDEN_REF="${GOLDEN_REF:-origin/main}"
# EXPORTED, not merely set (#341). tests/golden.py now reads both variables
# itself, and defaults to drift when nobody has decided -- because run
# directly it used to always strict-compare and report a fixed 34 of 55
# changed on a clean tree. Left unexported, the defaults resolved on the two
# lines above would stay inside this shell: a plain `./tests/run.sh` would
# choose strict here and hand golden.py an environment in which nobody had
# chosen anything, and the strict lane would silently run a drift comparison.
# The export is what makes the suite's decision the one that arrives.
export GOLDEN_MODE GOLDEN_REF

# GNU `nproc` answers OMP_NUM_THREADS (and OMP_THREAD_LIMIT) when either is set,
# not the core count. The CI `fast` step pins OMP_NUM_THREADS=1 for the solver's
# CPU-time guards, so `nproc` there said 1 and every sampled `fast` log ended
# "TOTAL (1 lane(s))": the lanes below never ran in parallel in CI (R9-F10.15).
# The lane count asks the machine, so it asks with those pins removed; the pins
# still reach every script, exported as they were.
JOBS="${GATE_JOBS:-}"
if [ -z "$JOBS" ]; then
  if command -v nproc >/dev/null 2>&1; then
    JOBS=$(env -u OMP_NUM_THREADS -u OMP_THREAD_LIMIT nproc)
    echo "lane count: nproc=$(nproc) as the environment answers it, nproc=$JOBS with OMP_NUM_THREADS and OMP_THREAD_LIMIT unset (OMP_NUM_THREADS='${OMP_NUM_THREADS:-}'); lanes = min(that, 3)"
  else JOBS=1; fi
  [ "$JOBS" -gt 3 ] && JOBS=3
fi
case "$JOBS" in (*[!0-9]*|"") JOBS=1 ;; esac
[ "$JOBS" -lt 1 ] && JOBS=1

WORKDIR=$(mktemp -d "${TMPDIR:-/tmp}/hpo-gate-XXXXXX")
trap 'rm -rf "$WORKDIR"' EXIT

# --- environment: whose floats is this suite comparing? (#1725) -----------
# The solver's floats move with the BLAS's runtime kernel selection -- OpenBLAS
# DYNAMIC_ARCH picks a kernel class from the host CPU at load -- and a gate
# check's VERDICT moved with it (#1725: the same tree and wheels read -0.32%
# on the Nehalem kernel and +3.47% on Sandybridge against a 0.1% bound). A red
# that coincides with a runner-pool change is attributable in minutes only if
# the run says which kernel class selected it, so this prints first, on every
# run of this script, fail-soft: an unreadable field prints unknown and a
# broken report prints its unavailability, never a red gate.
env_report=$("$PYTHON" - <<'PY' 2>/dev/null
import os, platform, subprocess, sys


def line(key, value):
    print(f"  {key:<8} {value}")


line("python", f"{platform.python_version()} ({sys.platform})")
cpu = "unknown"
try:
    if sys.platform == "darwin":
        cpu = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"],
                             capture_output=True, text=True,
                             timeout=10).stdout.strip() or cpu
    else:
        with open("/proc/cpuinfo") as fh:
            for rec in fh:
                if rec.startswith(("model name", "Hardware")):
                    cpu = rec.split(":", 1)[1].strip()
                    break
except OSError:
    pass
line("cpu", cpu)
core = "unknown"
try:
    probe = subprocess.run(
        [sys.executable, "-c", "import numpy"],
        env=dict(os.environ, OPENBLAS_VERBOSE="2"),
        capture_output=True, text=True, timeout=120)
    for rec in probe.stderr.splitlines():
        if "Core:" in rec:
            core = rec.split("Core:", 1)[1].strip()
            break
except Exception:
    pass
try:
    # No Core: line means no OpenBLAS (Apple Accelerate, MKL, ...): name the
    # library numpy's own config names, so the line never reads "unknown"
    # on a stack the report could have identified.
    import numpy
    name = (numpy.__config__.CONFIG or {}).get(
        "Build Dependencies", {}).get("blas", {}).get("name", "unknown")
    if core == "unknown":
        core = f"{name} (no OpenBLAS kernel class)"
except Exception:
    pass
line("blas", core)
try:
    import numpy
    import scipy
    line("stack", f"numpy {numpy.__version__}, scipy {scipy.__version__}")
except Exception:
    line("stack", "unknown")
PY
)
echo
echo "########## environment ##########"
if [ -n "$env_report" ]; then
  printf '%s\n' "$env_report"
else
  echo "  (architecture report unavailable)"
fi

# Which part of the suite this run is (the header's RUN_PART): anything but
# the two names is the whole suite.
case "${RUN_PART:-}" in (fast|arch) ;; (*) RUN_PART=all ;; esac

# --- scoping ---------------------------------------------------------------
# Default full. The scoped path has to be asked for by name, and any doubt
# inside tests/closure.py comes back as a full run.
GATE_SCOPE="${GATE_SCOPE:-full}"
GATE_SCOPE_BASE="${GATE_SCOPE_BASE:-origin/main}"
SCOPE_RUN=""            # empty => no scoping, run everything
{
if [ "$GATE_SCOPE" = "auto" ]; then
  if "$PYTHON" tests/closure.py select --diff "$GATE_SCOPE_BASE" \
       --workdir "$WORKDIR" > "$WORKDIR/scope.stdout" 2>&1; then
    cat "$WORKDIR/scope.txt"
    if [ -s "$WORKDIR/scope.run" ]; then SCOPE_RUN="$WORKDIR/scope.run"; fi
  else
    echo
    echo "########## scoped gate ##########"
    echo "  MODE: FULL -- tests/closure.py could not produce a plan, so"
    echo "  nothing is scoped out. Its output:"
    sed 's/^/    /' "$WORKDIR/scope.stdout"
  fi
elif [ "$GATE_SCOPE" != "full" ]; then
  echo
  echo "########## scoped gate ##########"
  echo "  MODE: FULL -- GATE_SCOPE=$GATE_SCOPE is not a mode I know"
  echo "  (expected 'full' or 'auto'), so every script runs."
fi
} > "$WORKDIR/scope.print"

cat "$WORKDIR/scope.print"
# The arch part answers for the pair alone (RUN_PART above): the rest of the
# plan's skips are `fast`'s to report, so its NOT RUN block names only these.
if [ "$RUN_PART" = arch ] && [ -f "$WORKDIR/scope.skip" ]; then
  grep -E '^tests/arch_score(_head)?\.py	' "$WORKDIR/scope.skip" > "$WORKDIR/scope.skip.arch" || true
  mv "$WORKDIR/scope.skip.arch" "$WORKDIR/scope.skip"
fi

# CI-cost metrics (tests/ci_ratchet.py): the gate's own scope decision, one
# line -- class (full or scoped), how many scripts the scoped plan RUNS and
# how many it scoped out. The fast job sets HPO_CI_METRICS; a local run
# without it emits nothing.
if [ -n "$_hpo_ci_metrics" ]; then
  _cls=full; _nrun=0; _nskip=0
  if [ -n "$SCOPE_RUN" ]; then
    _cls=scoped
    _nrun=$(grep -c . "$SCOPE_RUN" 2>/dev/null || echo 0)
    if [ -f "$WORKDIR/scope.skip" ]; then
      _nskip=$(grep -c . "$WORKDIR/scope.skip" 2>/dev/null || echo 0)
    fi
  fi
  printf 'fast\tmode\t%s\t%s\t%s\t%s\t%s\n' "$_cls" "$_nrun" "$_nskip" \
    "${GITHUB_EVENT_NAME:-local}" "${GITHUB_RUN_ID:-local}" >> "$_hpo_ci_metrics"
  unset _cls _nrun _nskip
fi

# --- the fast lane's shard (R11-CI-CASE-SELECT P2, #3885) -------------------
# CI's fast job runs as several shards. HPO_FAST_SHARD is this job's `K/N`, and
# HPO_FAST_PLAN the prelude's plan, which assigns every script to exactly one
# shard (tools/ci/shards.py). A script runs here only in its own shard and every
# other shard skips it by name, so the scope above still decides what runs and
# the shards only divide it. A refused plan fails the job: never a silent drop.
# Unset (a local run, an unsharded job) runs every script, as before. tools/ci/shards.py's
# self-test sources shard_setup, shard_of, run_always and skip from this file and drives them
# over fixture plans: across the shards every script runs exactly once.
FAST_SHARD="${HPO_FAST_SHARD:-}"
SHARD_TABLE=""
shard_setup() {
  [ -n "$FAST_SHARD" ] || return 0
  if "$PYTHON" tools/ci/shards.py route --shard "$FAST_SHARD" > "$WORKDIR/shard.tsv"; then
    SHARD_TABLE="$WORKDIR/shard.tsv"
    echo "  SHARD: $FAST_SHARD -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest"
  else
    echo "  SHARD: REFUSED $FAST_SHARD -- tools/ci/shards.py could not route this plan, so nothing runs"
    return 1
  fi
}
shard_setup || exit 1
# The shard a script belongs to; one the plan does not name runs in shard 1.
shard_of() {
  awk -F'\t' -v s="$1" '$1 == s { print $2; f = 1 } END { if (!f) print 1 }' "$SHARD_TABLE"
}

# The script a `run` line is actually running, for the scope lookup: the
# first argument that names a file under tests/. Not the last argument --
# env_drift.py takes a ref after its script path. tests/case_select.py is the
# span runner a sampled script runs under (cases_sampled), never the script.
scope_script() {
  local a
  for a in "$@"; do
    case "$a" in
      tests/case_select.py) ;;
      tests/*.py|tests/*.mjs) printf '%s' "$a"; return ;;
    esac
  done
}

# #3885 item 2: on a pull request under a scoped gate, the two long flat
# scripts run through tests/case_select.py's span runner. It keeps every
# span the diff reaches and a seeded 30% of the rest (HPO_CASE_SEED, the PR
# number and head tests.yml exports). Every other event and scope, and a
# local run, runs the script whole, as `python3 <script>`.
cases_sampled() {
  [ "${HPO_CI_EVENT:-}" = pull_request ] && [ "$GATE_SCOPE" = auto ] && [ "$#" -eq 2 ] || return 1
  case "$2" in tests/features.py|tests/entities.py) return 0 ;; esac
  return 1
}

# Is this script in the scoped run set? True when scoping is off.
in_scope() {
  [ -z "$SCOPE_RUN" ] && return 0
  local s
  s=$(scope_script "$@")
  [ -z "$s" ] && return 0          # not a test script line: never scope it out
  grep -Fxq "$s" "$SCOPE_RUN"
}

failed=0
LANE="${LANE:-main}"
step=0
WAIT_UNRUN=""
suite_start=$(date +%s)

# Why a given script was scoped out, in the words tests/closure.py used.
scope_reason() {
  local line
  line=$(grep -F "$1	" "$WORKDIR/scope.skip" 2>/dev/null | head -1)
  if [ -z "$line" ]; then
    echo "not in the scoped run set"
  else
    printf 'no changed file is in its measured closure of %s file(s)' \
      "$(printf '%s' "$line" | cut -f2)"
  fi
}

# A script that exits non-zero without ever printing one of the summary lines
# the suite's scripts end on (`ALL n X PASSED`, `n of m X FAILED`, `ALL n
# GOLDEN SCENARIOS UNCHANGED`, `ALL EDGE CASES PASS`, `n FAILURES`, a ratchet's
# `REFUSE`, ...) crashed rather than failed a check: a host-dependent crash
# (entities.py at its stdlib sampler on macOS hid 41% of its checks for 19
# PRs) must not read as a failed check. Reported in the lane report, where the
# log is in hand; a serial GATE_JOBS=1 run streams and keeps no log.
SUMMARY_LINE='(PASSED|FAILED|UNCHANGED|ALL EDGE CASES PASS|[0-9]+ FAILURES|REFUSE|closure: committed closures)'
ended_before_summary() {
  ! grep -Eq "$SUMMARY_LINE" "$1"
}

# One test script. In lane mode its output goes to a file and is replayed
# later, in one piece; serially it streams, exactly as it always did. Either
# way the exit status and the wall-clock time land in the lane's manifest,
# which is what the parent adds up — a lane runs in a subshell, so a counter
# incremented in there would never come back.
run() {
  local scoped_out
  if ! in_scope "$@"; then
    scoped_out=$(scope_script "$@")
    skip "$scoped_out" \
      "SKIP: $scoped_out (scoped out: $(scope_reason "$scoped_out"))"
    return 0
  fi
  if cases_sampled "$@"; then
    run_always "$1" tests/case_select.py run "$2" --sample
  else
    run_always "$@"
  fi
}

# The lease `gate_lock.py needs-lease` names decides each run: `lease` for the
# scripts that MEASURE the machine (stress.py, harness_headers.py), taken alone
# and released right after the run; `slot` for the multi-minute CPU scripts
# (>= SLOT_MIN_SECONDS in closures.json's recordings), which join the pool of
# four so several can share the box; `none` for the seconds side, which runs
# unleased. Fail closed: anything but those two words leases, a crash included.
# A seat's own HPO_GATE_LOCK_LABEL is renewed instead, re-queued when another
# label waits, and refused at once when the seat never took it (flock-wrap would
# otherwise leave it held); auto-lease and flock-wrap both hold flock for the
# run, so a crash releases at once (#404). A `slot` run already inside a slot
# ($HPO_SLOT_LABEL, exported by prepr.sh step 1b or a slot-auto-lease above it)
# joins that slot and takes nothing, so one seat's heavy tree is one slot.
leased() {
  local s one answer
  s=$(scope_script "$@")
  one="$WORKDIR/lease.$LANE.$step"
  printf '%s\n' "$s" > "$one"
  answer=none
  [ -z "$s" ] || answer=$("$PYTHON" tests/gate_lock.py needs-lease "$one" 2>&1)
  case "$answer" in
    none) "$@" ;;
    slot)
      if [ -n "${HPO_SLOT_LABEL:-}" ]; then
        "$@"
      else
        echo "  SLOT: $s joins a heavy slot as run.sh-$$"
        "$PYTHON" tests/gate_lock.py slot-auto-lease --label "run.sh-$$" --owner-pid $$ -- "$@"
      fi ;;
    *)
      # A wait that ran past its bound (P206) leaves a marker; run_always then
      # records the script as a named unrun, never as a pass.
      rm -f "$one.waited"
      if [ -n "${HPO_GATE_LOCK_LABEL:-}" ]; then
        "$PYTHON" tests/gate_lock.py flock-wrap --label "$HPO_GATE_LOCK_LABEL" \
          --script "$one" --wait-marker "$one.waited" -- "$@"
      else
        echo "  LEASE: $s runs under the gate lease as run.sh-$$"
        "$PYTHON" tests/gate_lock.py auto-lease --label "run.sh-$$" \
          --script "$one" --wait-marker "$one.waited" -- "$@"
      fi
      local rc=$?
      if [ -e "$one.waited" ]; then
        WAIT_UNRUN="$s"
        return 0
      fi
      return $rc ;;
  esac
}

# Same as run, but GATE_SCOPE cannot skip it. Inherited claims and the
# record-PR empty rule live here: #493's roster-only three-dot left claim
# files unchanged, so in_scope skipped card_drift.mjs and env_drift.py, and
# main went red after squash.
run_always() {
  if [ -n "$SHARD_TABLE" ]; then
    local mine owner
    mine=$(scope_script "$@")
    owner=$(shard_of "$mine")
    if [ -n "$mine" ] && [ "$owner" != "${FAST_SHARD%/*}" ]; then
      skip "$mine" "SKIP: $mine (fast shard $owner/${FAST_SHARD#*/} runs it)"
      return 0
    fi
  fi
  step=$((step + 1))
  local id started finished rc=0
  id=$(printf '%s-%03d' "$LANE" "$step")
  started=$(date +%s)
  if [ "$JOBS" -le 1 ]; then
    echo
    echo "########## $* ##########"
    WAIT_UNRUN=""
    leased "$@" || rc=$?
  else
    printf '  [%s] start  %s\n' "$(date +%H:%M:%S)" "$*"
    WAIT_UNRUN=""
    leased "$@" > "$WORKDIR/$id.log" 2>&1 || rc=$?
    finished=$(date +%s)
    # The word follows the marker test: a wait past its bound is no pass.
    local word=ok
    [ "$rc" -eq 0 ] || word=FAILED
    [ -z "$WAIT_UNRUN" ] || word=SKIP
    printf '  [%s] %-6s %s (%ss)\n' \
      "$(date +%H:%M:%S)" "$word" "$*" "$((finished - started))"
  fi
  finished=$(date +%s)
  if [ -n "$WAIT_UNRUN" ]; then
    # The sanctioned exit (gate-scoping.md): a named unrun left to CI, never a pass.
    local note="SKIP: $WAIT_UNRUN (waited past its bound for the gate lease; left to CI, named unrun)"
    printf '%s\n' "$note" > "$WORKDIR/$id.log"
    [ "$JOBS" -le 1 ] && { echo; echo "$note"; }
    printf '%s\t0\t%s\t#skip %s\n' "$id" "$((finished - started))" "$WAIT_UNRUN" \
      >> "$WORKDIR/$LANE.manifest"
    return 0
  fi
  printf '%s\t%s\t%s\t%s\n' "$id" "$rc" "$((finished - started))" "$*" \
    >> "$WORKDIR/$LANE.manifest"
  if [ "$rc" -ne 0 ] && [ "$JOBS" -le 1 ]; then
    echo ">>> FAILED: $*"
  fi
}

# A script deliberately not run this time. It names the script it stands in
# for, because the accounting check below insists every test script either
# ran or was skipped on purpose — a lane function that never gets called
# would otherwise take its scripts down with it, silently, and the
# `run ... tests/<name>` grep above cannot see that: it only proves the line
# exists, not that anything executed it.
skip() {
  local script="$1"
  shift
  step=$((step + 1))
  local id
  id=$(printf '%s-%03d' "$LANE" "$step")
  printf '%s\n' "$*" > "$WORKDIR/$id.log"
  printf '%s\t0\t0\t#skip %s\n' "$id" "$script" >> "$WORKDIR/$LANE.manifest"
  [ "$JOBS" -le 1 ] && { echo; echo "$*"; }
  return 0
}

# Every test script must be wired into this file or deliberately allow-listed;
# a script added to tests/ and forgotten here would otherwise silently never
# run — which is exactly how optimality.py sat dormant for a year.
# "Wired" means an actual invocation line — `run ... tests/<name>` — not a
# mention in a comment or prose, which is how a bare-substring grep once
# counted four suites as wired when they were merely talked about. Splitting
# the suite into lanes moved those lines inside shell functions; they are
# still `run` invocations at the start of a line, so the same pattern finds
# them, and a script wired nowhere still fails here.
for f in tests/*.py tests/*.mjs; do
  base=$(basename "$f")
  case "$base" in
    harness.py|profiles.py|worker_deadlines.py|plants.py|solve_state.py|plant_cells.py|zone_rows.py) continue ;;  # shared plumbing, not tests
    # The throwaway-repository helper (R9-RCA-stamp-race): a library; its
    # --check and --self-test run in governance's instrument-self-tests.
    throwaway_git.py) continue ;;
    comment_ratchet.py) continue ;;  # an arm of doc_claims.py, which imports and runs it
    physics_metamorphic.py) continue ;;  # run in a subprocess by features_model.py
    # The shared DOM stub (#101) and the rig around it: imported by
    # card.mjs, setup_qa_render.mjs and card_drift.mjs, never run on
    # their own. node_fs_trace.mjs is the Darwin --import recorder.
    dom_stub.mjs|card_rig.mjs|node_fs_trace.mjs) continue ;;
    # The scoping instrument, not a test: it RUNS the tests to measure what
    # they touch. Wiring it into the suite would make the suite run itself.
    closure.py) continue ;;
    # Gate-lock helper (#404): agents invoke it directly; not a suite test.
    gate_lock.py) continue ;;
    # The lane-skip decision instrument (R9-CI-SKIP): the workflow's
    # decision steps run it to decide whether fast/coverage/browser may
    # report `skipped`; running it here would make the suite decide whether
    # to run itself. tests/entities.py runs its self-test, and
    # governance.yml's instrument-self-tests runs it on every pull request.
    lane_skip.py) continue ;;
    # The #996 instance counter: the record seat runs it by hand against
    # the issue thread (or a --from fixture); it needs `gh`, which this
    # suite has no token for. tests/entities.py pins its counting rule.
    issue996_count.py) continue ;;
    # The P11 floor arm's library and record/verify tool (R9-RCA-1869):
    # recording needs `gh`, verifying needs the floor's own Home Assistant,
    # which the nightly-ha job runs it in. tests/entities.py imports it.
    ha_floor.py) continue ;;
    # The case runner and recorder (R11-CI-CASE-SELECT): a gate file;
    # entities.py runs its self-test.
    case_select.py) continue ;;
    # Run by features.py in a subprocess: HASTUB_TZ must be set before the
    # dt stub is imported, which an in-process import cannot arrange.
    dst_checks.py) continue ;;
    # The visual-QA renderer is WIRED into the card lane (v6.x, #101); no
    # exclusion here -- the UNWIRED check below must see it referenced.
    # The real-browser layout lane (issue #96): its own job in the
    # workflow installs Chromium for it, which this suite does not have.
    card_browser.mjs) continue ;;
    # The real-Home-Assistant lane (#521): its own nightly job pulls the
    # container image and runs the integration inside it. Docker is not
    # available to this suite, and it must never gate a pull request.
    nightly_ha.py) continue ;;
    # The replay lane: nightly slow job and scoped unrequired PR replay job, not run.sh.
    replay.py) continue ;;
    # The CI ratchet (round-9): the `ci-ratchet` job runs it on the push a
    # merge makes, over the ci-metrics artifacts this suite cannot see and
    # the Actions API listing it has no token for. tests/entities.py drives
    # its refusal rule and its null control instead.
    ci_ratchet.py) continue ;;
    # The runner's speed probe: a step of its own in each heavy CI job,
    # timed by the Actions API for ci_ratchet.py; tests/entities.py pins it.
    host_probe.py) continue ;;
    # The nightly's reporter (#533): the `nightly-status` job runs it on every
    # pull request. It reads the GitHub Actions API, which this suite has no
    # network and no token for, and its verdict is about CI's history rather
    # than about this tree. tests/entities.py drives its classifier instead.
    nightly_status.py) continue ;;
    # The delivery ledger (#678's CM-2, re-predicated): no workflow defines a
    # `delivery-status` job. It walks `<last tag>..origin/main`,
    # which this suite has no remote for, and its verdict is about the record
    # rather than about this tree. tests/entities.py drives its classifier
    # instead, from fixtures, on both sides of its threshold.
    delivery_status.py) continue ;;
    # The two instruments beside the gate rather than in it (#195). Each has
    # its own CI job, which is never scoped and runs on every pull request.
    # coverage_ratchet.py needs a coverage payload from
    # tools/coverage/coverage_tree.sh -- an instrumented re-run of
    # this whole suite -- and mutation_table.py re-runs suite scripts against
    # a mutated copy of the tree. Wiring either in would make the suite run
    # itself, which is the closure.py entry above.
    coverage_ratchet.py|mutation_table.py) continue ;;
    # On-demand all-pairs generality matrix runner (R12-OWNER-GENERALITY-MATRIX):
    # invoked directly for decision 0018 witness ledgers and --self-test.
    generality_matrix.py|house_devices.py|house_plant.py|setup_outcomes.py) continue ;;
  esac
  if ! grep -Eq '^[[:space:]]*run(_always)? .*tests/'"$base"'( |$)' tests/run.sh; then
    echo "UNWIRED TEST: tests/$base is not referenced by tests/run.sh"
    failed=$((failed + 1))
  fi
done

# --- the lanes -------------------------------------------------------------

# Unit-style checks: fast, and a failure here explains any end-to-end failure
# that follows. Kept together and reported first for exactly that reason.
lane_units() {
  # Not a capture. Claim files unchanged => in_scope skips env_drift.py and
  # card_drift.mjs (#493); this line cannot be scoped out.
  run_always "$PYTHON" tests/env_drift.py --claims-only "$GOLDEN_REF"
  # #527: a full merge used to shrink card_drift.mjs 66→6, and a partial
  # merge aborted every sibling at the first shrink. Cheap, no recording.
  run_always "$PYTHON" tests/closure.py selftest
  run "$PYTHON" tests/features.py
  # The plan seam's feature checks (R11-OWNER-FEATURES-SPLIT): features.py is
  # frozen, so a new span whose home is the plan seam runs in its own script.
  run "$PYTHON" tests/features_plan.py
  # The surface seam script (R11-OWNER-FEATURES-SPLIT): tests/features.py is
  # frozen, so a new surface-seam test lands here, the seam
  # dev/audit/harnesses/features_freeze.py names for it.
  run "$PYTHON" tests/features_surface.py
  # The inputs seam script (R11-SEAM-combi-split, the freeze's third): a
  # test whose home the freeze's module table names `inputs` lands here.
  run "$PYTHON" tests/features_inputs.py
  # The model seam script (R11-OUTSIDE-COP-SOURCE, #4002): the span whose
  # production modules are mostly the model seam's, by features_freeze.py.
  run "$PYTHON" tests/features_model.py
  # The actuation seam script (R11-OWNER-FEATURES-SPLIT), the seam
  # dev/audit/harnesses/features_freeze.py names for a span over the arbiter
  # and the supply gate.
  run "$PYTHON" tests/features_actuation.py
  # The cycle seam script (R11-OWNER-FEATURES-SPLIT), the seam
  # dev/audit/harnesses/features_freeze.py names for a span naming no
  # production module but const, coordinator and the package.
  run "$PYTHON" tests/features_cycle.py
  # The dhw seam script (R11-OWNER-FEATURES-SPLIT), the seam
  # dev/audit/harnesses/features_freeze.py names for a span over the
  # legionella cycle, the disinfection switch and the planner's block.
  run "$PYTHON" tests/features_dhw.py
  run "$PYTHON" tests/entities.py
  # R12-OWNER-ASSISTANT-GUIDE: the set-up check and the first set-up's answers, without a solve.
  run "$PYTHON" tests/setup_check.py
  # The block-switch mutants, without features.py's solves (R9-SW-5). A
  # selectable script left out of every lane fails the gate twice: unwired
  # at the start, and never-ran at the accounting.
  run "$PYTHON" tests/block_duty.py
  # R11-OWNER-BOOST-DURATION: a boost of the chosen length, without a solve.
  run "$PYTHON" tests/boost_duration.py
  # #1413: derive the claim set from the reader docs and the fact set from
  # code, fail-closed on a contradiction -- the stale-prose class (D5-01/D6-01/
  # D6-03). Own script so the claim shapes are scanned, not enumerated.
  run "$PYTHON" tests/doc_claims.py
  # #1674 (class N-markdown): the D5-s1 finder's GFM-table-integrity harness,
  # promoted into a permanent gate against the same markdown-it 14.1.0 already
  # vendored for render_md.mjs. Own script, not a doc_claims.py check, so a
  # misrender is a render-shape defect distinct from doc_claims.py's stale-prose
  # class above.
  run node tests/md_tables.mjs
  # #796: default-on sensors must not render Unknown. Own script so the
  # rule is not a fourteenth `_D801_IN_SCOPE` roster entry in entities.py.
  run "$PYTHON" tests/wood_advisor.py
  # The initial config flow walked end to end (#194): every step's valid
  # and invalid submissions, the duplicate abort and the reauth round
  # trip, against the real validation code over the fake Tibber session.
  run "$PYTHON" tests/config_flow_steps.py
  # AI setup assistant pure core, Design C review/save atomicity, and staging slot.
  run "$PYTHON" tests/assistant.py
  # The coordinator-cycle lane (D9-s3-02): solves, payload and retained
  # bytes, optimizer yields and loop-side calls per _async_update_data
  # cycle, against tests/cycle_budgets.json. Counts and bytes only, so it
  # runs here with the parallel lanes, not in the stress tail.
  run "$PYTHON" tests/cycle_lane.py
  # The structural ratchet of the coordinator decomposition program (#193,
  # PR-0): AST counts -- god classes, monster methods, attr bags, seam cut
  # costs -- over the whole integration, each held at or below the budget
  # table in tests/structure_budgets.json. Pure counts, no runtime, no
  # timing guard. It reads every integration module, so its measured
  # closure is the whole integration; that is correct and deliberate: any
  # structural change puts this lane in scope.
  run "$PYTHON" tests/structure.py
  # The typing ratchet (#303). The `# type: ignore` count is a source scan and
  # runs here on every pull request. The error count and its per-code split
  # need the pinned mypy/homeassistant pair, which the `typing` CI job
  # installs -- and which HPO_TYPING_PYTHON runs HERE when a seat has installed
  # it too (#1095). Unset, the script prints the uv command and what is going
  # unchecked; set to an unpinned interpreter it FAILS, because guard 2 runs
  # inside the re-exec. The pair does install off Linux, which this comment
  # used to deny: #1091 and #1099 each pushed a census regression past a green
  # local FULL gate on a box that could have caught it.
  # That is the guard `--warn-unused-ignores` does NOT provide -- a live
  # ignore is a used ignore -- so it must not be the half that goes unchecked
  # whenever a toolchain install fails.
  run "$PYTHON" tests/typing_ruler.py
  # What tests/hastub owes Home Assistant (#536). Every lane here runs against
  # the stub, so a green test proves the code works against the STUB's
  # behaviour; this is the file that says what that behaviour is supposed to
  # be, and the nightly-ha job runs the same file against the real package.
  run "$PYTHON" tests/ha_contract.py
  run "$PYTHON" tests/manual_plan.py
  run "$PYTHON" tests/open_meteo.py
  run "$PYTHON" tests/solar_alignment.py
  # #805 survivors plus pins covering optimizer.py, coordinator.py, and thermal_model.py.
  run "$PYTHON" tests/guard_pins.py
  # The debug collector's guards (#1939). Own script so the pin drive can
  # kill them without tests/features.py, whose recorded cost with the rest
  # of the package exceeds the pin step's budget.
  run "$PYTHON" tests/debug_collect.py
  # The finiteness sweep (#1408): every store is a QuarantiningStore whose load
  # scrubs non-finite numeric leaves, and this derives the boundary set from the
  # tree and drives a non-finite leaf through each one -- the property check
  # that makes the fifth-seam escape of #1296/#1345 unreachable.
  run "$PYTHON" tests/finite_boundary.py
  # The class ratchet (R11-CLASS-RATCHET): each audit class's seam count, as
  # its enumerator under tools/audit/classes/ reads the tree, held at or below
  # dev/audit/config/class_ratchet.json, with the cheap classes' null control
  # and perturbation run beside it.
  run "$PYTHON" tests/class_ratchet.py
  # R9-RO-1: the repository layout barrier, against the target tree in
  # tests/layout.json (report mode, exit 0, until R9-RO-9 enforces it). A pure
  # `git mv` is scoped only by its destination, so this cannot be scoped out.
  run_always "$PYTHON" tests/layout.py
  # The only lane that runs the shape an installation runs (#513): the tracked
  # package alone, no tests/ sibling, imported as
  # custom_components.heatpump_optimizer.*. Every other script in this
  # directory runs the checkout shape, which is how #511 -- every solve
  # failing, on every install -- shipped green. It spawns its own
  # interpreters and never imports the integration into this one.
  run "$PYTHON" tests/deployment_shape.py
}

# The characterization harness: exact behaviour, pinned. Its own lane because
# it is the longest single step in the suite — in drift mode it captures every
# scenario twice — and nothing else depends on it.
lane_golden() {
  if [ "$RUN_PART" = arch ]; then
    :   # the pair below, alone: the fixtures are `fast`'s
  elif [ "$GOLDEN_MODE" = "drift" ]; then
    # Drift mode replaces the exact comparison entirely; golden.py's
    # fixtures were recorded on another machine and comparing this one's
    # floats against them would cry wolf. Said out loud rather than left
    # as a gap: the accounting below wants every script accounted for.
    skip tests/golden.py "SKIP: tests/golden.py (GOLDEN_MODE=drift checks fixtures via env_drift.py instead)"
    run "$PYTHON" tests/env_drift.py --all "$GOLDEN_REF"
  else
    run "$PYTHON" tests/golden.py
    # The five machine-sensitive fixtures get their real check here: identical
    # to GOLDEN_REF when captured twice in THIS environment (G4b). Skipped
    # when the ref is unreachable (tarball checkouts, offline clones).
    if ! git rev-parse --verify --quiet "${GOLDEN_REF}^{commit}" >/dev/null 2>&1; then
      skip tests/env_drift.py "SKIP: tests/env_drift.py ($GOLDEN_REF is not available here)"
    elif [ "$(git rev-parse "${GOLDEN_REF}^{commit}")" = "$(git rev-parse HEAD)" ]; then
      # A checkout sitting on the comparison ref itself: comparing a tree to
      # itself proves nothing, so there is nothing to run. env_drift fails on
      # this rather than passing vacuously; here it is just where a developer
      # on an up-to-date main lands, so say so and carry on.
      skip tests/env_drift.py "SKIP: tests/env_drift.py ($GOLDEN_REF is this commit; use GOLDEN_REF=HEAD^1 to check it)"
    else
      run "$PYTHON" tests/env_drift.py "$GOLDEN_REF"
    fi
  fi
  # The architecture score's own check (R9-EG-A1): its calibration re-run, and
  # the red-team games that must stay closed. The required check `arch-score`
  # grades pull requests with the instrument (R9-EG-A4); this guards the instrument. Scoped to the
  # score's own files and structure.py; it measures a pinned tree, so the
  # integration does not select it. The second script reads today's tree.
  # In this lane, not lane_units (R10-CI-LAYOUT PR 0): lane_units ends last in
  # CI's `fast` job and this lane ends sooner, so the pair moves `fast`'s end
  # earlier at the same total work. tests/entities.py pins the placement.
  # In CI the pair is its own job beside `fast` (U5b): about 41 of fast's 58
  # minutes on a slow runner were this pair (roster carry 3). Skipped here by
  # name, so the accounting below sees both; the coverage stage's list
  # (tools/coverage/coverage_tree.sh) and the closures plan never ran them
  # through `fast`, so their script-runs rows are unchanged.
  if [ "$RUN_PART" = fast ]; then
    skip tests/arch_score.py "SKIP: tests/arch_score.py (RUN_PART=fast: CI's tests / arch-instrument job runs it)"
    skip tests/arch_score_head.py "SKIP: tests/arch_score_head.py (RUN_PART=fast: CI's tests / arch-instrument job runs it)"
  else
    run "$PYTHON" tests/arch_score.py
    run "$PYTHON" tests/arch_score_head.py
  fi
}

# End-to-end optimizer behaviour, then the plan payloads, the card that
# renders them and how it reaches the page. plan_view.py writes what card.mjs
# reads, so this lane is sequential and that pair keeps its order.
lane_e2e() {
  run "$PYTHON" tests/validate.py
  run "$PYTHON" tests/edge.py
  run "$PYTHON" tests/backtest.py
  # #1935: the boost-drift replay -- two boost days against the real
  # learners, solver and accuracy record (the R9-DIAG-1 pre-study's
  # harness, in-tree with the fix). Three ~2-minute arms plus unit checks.
  run "$PYTHON" tests/boost_drift_replay.py
  run "$PYTHON" tests/optimality.py

  # The closed-loop simulation runs hundreds of solves and takes about a
  # quarter of an hour, so it is opt-in: a test that slow would simply stop
  # being run if it sat in the default path. Run it before a release, or
  # after touching the optimizer or the learners.
  if [ "${SLOW:-0}" = "1" ]; then
    run "$PYTHON" tests/rolling.py
  else
    skip tests/rolling.py "SKIP: tests/rolling.py (set SLOW=1 to include the closed-loop simulation)"
  fi

  run "$PYTHON" tests/plan_view.py
  run "$PYTHON" tests/frontend.py
  if command -v node >/dev/null 2>&1; then
    run node tests/card.mjs
    # The visual-QA renderer rides the same lane as the card test: it reads
    # the payload plan_view.py just wrote (same ordering constraint as
    # card.mjs) and fails if any topology's setup svg comes out empty, so a
    # dormant renderer can no longer drift unnoticed (#101). Its SVGs land
    # in ../setup-qa/ for designer review.
    run node tests/setup_qa_render.mjs
    # The card's markup gate: the working tree's card and GOLDEN_REF's,
    # rendered through the same states in one process, must agree byte
    # for byte unless tests/golden/card_claimed_drift.txt claims the
    # moved states. Same three-way ref logic as lane_golden's env_drift
    # step, for the same reasons.
    if ! git rev-parse --verify --quiet "${GOLDEN_REF}^{commit}" >/dev/null 2>&1; then
      skip tests/card_drift.mjs "SKIP: tests/card_drift.mjs ($GOLDEN_REF is not available here)"
    elif [ "$(git rev-parse "${GOLDEN_REF}^{commit}")" = "$(git rev-parse HEAD)" ]; then
      skip tests/card_drift.mjs "SKIP: tests/card_drift.mjs ($GOLDEN_REF is this commit; use GOLDEN_REF=HEAD^1 to check it)"
    else
      run node tests/card_drift.mjs "$GOLDEN_REF"
    fi
  else
    skip tests/card.mjs "SKIP: node not found, skipping tests/card.mjs"
    skip tests/setup_qa_render.mjs "SKIP: node not found, skipping tests/setup_qa_render.mjs"
    skip tests/card_drift.mjs "SKIP: node not found, skipping tests/card_drift.mjs"
  fi
}

# Alone, on an idle box, after everything else: the scripts that MEASURE the
# machine. stress.py's solve-time guard calibrates against this machine while
# it runs, and the rest of the suite must not be part of what it measures.
lane_stress() {
  # #3885, P807: on a pull request under a scoped gate, skip tests/stress.py
  # unless the diff touches tests/stress.py or tests/stress_budgets.json. An
  # unreadable diff fails closed and runs it. Push and local runs run it.
  if [ "${HPO_CI_EVENT:-}" = pull_request ] && [ "$GATE_SCOPE" != full ]; then
    local _stress_base="${GATE_SCOPE_BASE:-origin/main}" _stress_diff
    if _stress_diff=$(git diff --no-renames --name-only "${_stress_base}...HEAD" 2>/dev/null) \
        && ! printf '%s\n' "$_stress_diff" | grep -Eq '^tests/(stress\.py|stress_budgets\.json)$'; then
      skip tests/stress.py "SKIP: tests/stress.py (pull_request: diff does not touch tests/stress.py or tests/stress_budgets.json, #3885/P807)"
    else
      run "$PYTHON" tests/stress.py
    fi
  else
    run "$PYTHON" tests/stress.py
  fi
  # #817: a harness header's EXPECTED RESULT lines must match what it prints.
  # Still run_always after R9-F10.3's strace saw its children (R9-F10.9b
  # re-measured, #1812): dev/audit/rounds/round4/D6/claims.py opens INERT docs
  # (audit-2026-09.md -> dev/programme/register/audit-2026-09.md; backlog.md
  # -> dev/archive/) and DISCLAIMER.md under this script; an INERT path is in
  # no closure, so a docs-only diff moving its RESULT lines selects nothing.
  # Here, after stress.py and with no lane beside it (R10-CI-LAYOUT PR 0): its
  # CPU bounds are sized from the serial cost (harness_headers.py's
  # CPU_LIMIT_S comment), and a CPU second is billed more under a co-runner.
  # In lane_units it overlapped arch_score.py in lane_golden, and
  # sysid_estimator_frontier.py read cpu=306.4s against its 240 s headroom
  # (job 118380549631; 142.5-164.0 s on the base layout's push runs).
  run_always "$PYTHON" tests/harness_headers.py
}

LANES="units golden e2e"
ALL_LANES="$LANES stress"
# The arch part: lane_golden alone, and so the pair alone; nothing to measure
# the machine against, so no stress lane.
[ "$RUN_PART" = arch ] && { LANES="golden"; ALL_LANES="golden"; }

if [ "$JOBS" -le 1 ]; then
  for lane in $ALL_LANES; do
    LANE="$lane" step=0
    "lane_$lane"
    : > "$WORKDIR/$lane.done"
  done
else
  echo
  echo "########## $JOBS lanes in parallel: $LANES ##########"
  pids=""
  for lane in $LANES; do
    # `trap - EXIT` so a finishing lane cannot delete the report
    # directory the parent is still filling. The .done marker is written
    # last: a lane killed part-way through (OOM, a signal) leaves no marker
    # and the accounting below fails the run rather than reporting the
    # scripts it did manage as the whole story.
    ( trap - EXIT; LANE="$lane"; step=0; "lane_$lane"; : > "$WORKDIR/$lane.done" ) &
    pids="$pids $!"
  done
  for pid in $pids; do wait "$pid"; done
  if [ "$RUN_PART" != arch ]; then
    echo
    echo "########## alone on the box: stress, then harness_headers ##########"
    ( trap - EXIT; LANE="stress"; step=0; lane_stress; : > "$WORKDIR/stress.done" ) &
    wait $!
  fi
fi

# --- accounting: every lane finished, every test script is accounted for ---
for lane in $ALL_LANES; do
  if [ ! -f "$WORKDIR/$lane.done" ]; then
    echo "LANE DID NOT FINISH: $lane stopped before its last script"
    failed=$((failed + 1))
  fi
done

# The grep above proves a `run` line exists; this proves it ran. A lane
# function left out of $LANES, or a script wired into a function nothing
# calls, passes the first check and fails this one.
for f in tests/*.py tests/*.mjs; do
  base=$(basename "$f")
  case "$base" in
    harness.py|profiles.py|worker_deadlines.py|plants.py|solve_state.py|plant_cells.py|zone_rows.py|throwaway_git.py|comment_ratchet.py|physics_metamorphic.py|dst_checks.py|closure.py|gate_lock.py|lane_skip.py|issue996_count.py|ha_floor.py|dom_stub.mjs|card_rig.mjs|card_browser.mjs|node_fs_trace.mjs|nightly_ha.py|replay.py|nightly_status.py|delivery_status.py|coverage_ratchet.py|mutation_table.py|ci_ratchet.py|host_probe.py|case_select.py|generality_matrix.py|house_devices.py|house_plant.py|setup_outcomes.py) continue ;;
  esac
  # The arch part owes the pair and nothing else; `fast` owes the rest, the
  # pair as its two named skips.
  if [ "$RUN_PART" = arch ]; then
    case "$base" in arch_score.py|arch_score_head.py) ;; *) continue ;; esac
  fi
  if ! cat "$WORKDIR"/*.manifest 2>/dev/null | grep -Fq "tests/$base"; then
    echo "TEST NEVER RAN: tests/$base is wired into tests/run.sh but no lane"
    echo "  executed it and no lane skipped it on purpose."
    failed=$((failed + 1))
  fi
done

# --- the report ------------------------------------------------------------

if [ "$JOBS" -gt 1 ]; then
  for lane in $ALL_LANES; do
    [ -f "$WORKDIR/$lane.manifest" ] || continue
    while IFS=$'\t' read -r id rc seconds label; do
      echo
      case "$label" in
        "#skip "*) cat "$WORKDIR/$id.log"; continue ;;
      esac
      echo "########## $label ##########"
      cat "$WORKDIR/$id.log"
      if [ "$rc" -ne 0 ]; then
        if ended_before_summary "$WORKDIR/$id.log"; then
          echo ">>> ENDED BEFORE ITS SUMMARY: $label (exit $rc; last line reached: $(grep -v '^[[:space:]]*$' "$WORKDIR/$id.log" | tail -n 1 | cut -c1-200))"
        else
          echo ">>> FAILED: $label"
        fi
      fi
    done < "$WORKDIR/$lane.manifest"
  done
fi

echo
echo "########## wall clock ##########"
ran=0
for lane in $ALL_LANES; do
  [ -f "$WORKDIR/$lane.manifest" ] || continue
  while IFS=$'\t' read -r id rc seconds label; do
    case "$label" in
      "#skip "*) continue ;;
    esac
    printf '  %6ss  %s\n' "$seconds" "$label"
    ran=$((ran + 1))
    [ "$rc" -ne 0 ] && failed=$((failed + 1))
  done < "$WORKDIR/$lane.manifest"
  # `ran` is incremented inside a `while` fed by a redirect, which bash runs
  # in this shell -- not a pipeline subshell -- so the count survives. Said
  # here because the same loop shape one line up in a pipeline would not.
done
printf '  %6ss  TOTAL (%s lane(s))\n' "$(( $(date +%s) - suite_start ))" "$JOBS"

# --- what did NOT run ------------------------------------------------------
# Said twice, on purpose. A scoped gate that is quiet about what it dropped
# is indistinguishable from a gate that passed, and this codebase already has
# six known instances of a test that looked like it ran and asserted nothing.
# `closure.py not-run` reads the manifests, not just the plan: `select` scopes
# a run_always script out like any other, and listing the plan said
# harness_headers.py and layout.py "did NOT run" on every scoped gate that ran
# them (R9-F10.9).
not_run=0
if [ -n "$SCOPE_RUN" ]; then
  echo
  echo "########## NOT RUN: scoped out of this gate ##########"
  if ! "$PYTHON" tests/closure.py not-run --workdir "$WORKDIR"; then
    # Fail closed: the plan's own list, every line counted as not run.
    sed 's/\t/  did NOT run -- /' "$WORKDIR/scope.skip"
  fi
  not_run=$(cat "$WORKDIR/not_run.count" 2>/dev/null \
    || grep -c . "$WORKDIR/scope.skip" 2>/dev/null || true)
  echo
  echo "  Each line above is a claim that no file changed by this branch is in"
  echo "  that script's MEASURED closure (tests/closures.json, recorded by"
  echo "  tests/derive_closures.sh from real instrumented runs). The claim is"
  echo "  re-checked in full: every push to main touching production runs this"
  echo "  suite unscoped, so a closure that is wrong turns main red at that push."
  echo "  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh"
fi

echo
if [ "$failed" -ne 0 ]; then
  echo "$failed TEST SCRIPT(S) FAILED"
  exit 1
fi
# A scoped run whose scope came out empty -- a documentation-only change, say
# -- is a legitimate pass, but "ALL TEST SCRIPTS PASSED" is the wrong thing to
# print when none of them ran. Say what actually happened.
if [ "$ran" -eq 0 ] && [ -n "$SHARD_TABLE" ]; then
  echo "NO TEST SCRIPT RAN IN SHARD $FAST_SHARD: its scripts were all scoped out; the other shards report theirs."
  exit 0
fi
if [ "$ran" -eq 0 ]; then
  echo "NO TEST SCRIPT RAN: every script was scoped out of this gate."
  echo "Nothing was verified here. The full suite runs unscoped on main."
  echo "To check this change against the whole suite: GATE_SCOPE=full ./tests/run.sh"
  exit 0
fi
if [ -n "$SCOPE_RUN" ]; then
  echo "$ran TEST SCRIPT(S) PASSED; ${not_run:-0} SCOPED OUT AND NOT RUN"
  echo "(see the NOT RUN block above -- this is not a full gate)"
  exit 0
fi
[ -n "$SHARD_TABLE" ] && echo "SHARD $FAST_SHARD: $ran TEST SCRIPT(S) PASSED HERE; the other shards' jobs report theirs"
echo "ALL TEST SCRIPTS PASSED"
