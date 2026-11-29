# Review packet #3972
head: 7a073f7ecac8cd1dec6686ff4eba42e3db08febf
base: 7a381f1bd1bb75b4d4c12fb477bf39d007fc3b62

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141510315227 success
arch-score / arch-score id=141510135301 success
arm id=141509808613 skipped
budget-raise-gate / budget-raise-gate id=141510135309 success
cancel-superseded id=141509815504 success
codeql id=141510136977 skipped
codeql / Analyze (actions) id=141510089930 success
codeql / Analyze (javascript-typescript) id=141510089881 success
codeql / Analyze (python) id=141510089904 success
gate id=141510676411 failure
governance id=141510137042 skipped
governance / env-matrix id=141510089899 in_progress
governance / instrument-self-tests id=141510089897 in_progress
governance / policy-docs id=141510089892 in_progress
governance / record id=141510091587 skipped
governance / wave-script id=141510089891 success
hassfest id=141510136310 skipped
hassfest / hassfest id=141510089894 success
kernel-points id=141510136951 skipped
pr-contract id=141510677723 skipped
prelude id=141509815822 success
sweep-self id=141511008280 skipped
tests id=141510137045 skipped
tests / arch-instrument id=141510324497 in_progress
tests / briefs id=141510089980 success
tests / browser id=141510324390 in_progress
tests / closure-scope id=141510089922 success
tests / closures id=141510324382 in_progress
tests / coverage id=141510324384 in_progress
tests / fast (3.14, 1/4) id=141510324418 success
tests / fast (3.14, 2/4) id=141510324435 in_progress
tests / fast (3.14, 3/4) id=141510324399 in_progress
tests / fast (3.14, 4/4) id=141510324417 in_progress
tests / mutation id=141510089931 success
tests / mutation-autofix id=141510422108 skipped
tests / mutation-pins id=141510422496 skipped
tests / nightly-ha id=141510325938 skipped
tests / nightly-status id=141510089928 failure
tests / replay id=141510326073 skipped
tests / typing id=141510324400 success
validate id=141510136441 skipped
validate / validate-hacs id=141510089839 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141510089897: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded
required-wait: required context `gate` reads concluded failure at 7a073f7ecac8cd1dec6686ff4eba42e3db08febf in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/audit/seat/selftest_absorb.py --self-test
             `tools/audit/seat/selftest_absorb.py` is in the tree at this head
  ok         python3 tools/audit/seat/beat_jobs.py --self-test
             `tools/audit/seat/beat_jobs.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         ./tests/derive_closures.sh --single tests/entities.py
             `tests/derive_closures.sh` is in the tree at this head
  ok         tests/entities.py 615 files
             `tests/entities.py` is in the tree at this head
  ok         python3 tools/ci/selftest_scope.py record --step selftest-absorb
             `tools/ci/selftest_scope.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff b34a7a2386fc
             `tests/closure.py` is in the tree at this head
  ok         tools/ci/selftest_scope.py changes the gate itself
             `tools/ci/selftest_scope.py` is in the tree at this head

FIGURES: 8 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.github/CODEOWNERS b/.github/CODEOWNERS
index 587f5e4a21..14e602917f 100644
--- a/.github/CODEOWNERS
+++ b/.github/CODEOWNERS
@@ -125,6 +125,12 @@
 # programs that decide the one required check `gate`. Inert until P2b gave
 # them callers; codeowners_gap.py then read them uncovered (5 files).
 /tools/ci/                                @tvofi
+# The self-test scope table alone is measured data, not a program, and is
+# outside code ownership (tvofi, 2026-11-29, R11-SELFTEST-SCOPE-P3 D1): a
+# pattern with no owner, after the directory's, owns nothing. The
+# selftest-absorb job's table-only pull request merges on its own guard and
+# review (.github/workflows/selftest-absorb.yml, D2).
+/tools/ci/selftest_closures.json
 # The composite actions those workflows call (R10-CI-LAYOUT PR 1): a step
 # moved into one runs inside the calling job, so it is the same surface.
 /.github/actions/                         @tvofi
diff --git a/.github/workflows/governance.yml b/.github/workflows/governance.yml
index 3b8fc4de50..ab5644b16d 100644
--- a/.github/workflows/governance.yml
+++ b/.github/workflows/governance.yml
@@ -1725,14 +1725,13 @@ jobs:
       # pull request's selection and hid other steps' reds. Red on any refusal
       # the absorbed table still makes (an UNMEASURED or EXTRA step, a STALE one
       # with no new read), which only `record` repairs. This job holds the
-      # workflow's read-only floor and no secret, so it commits nothing (the
-      # owner's ruling of 2026-11-18 on design decisions D1/D2, option (b):
-      # `record-autofix` stages delivery rows only, pinned by
-      # tests/entities.py): the
-      # selftest-absorb beat row (tools/audit/seat/selftest_absorb.py) absorbs
-      # main's red runs at main's tip and pushes the one standing ref
-      # handoff/selftest-absorb. A green push with nothing to absorb writes
-      # no absorbed table.
+      # workflow's read-only floor and no secret, so it commits nothing
+      # (`record-autofix` stages delivery rows only, pinned by
+      # tests/entities.py): .github/workflows/selftest-absorb.yml
+      # (tools/audit/seat/selftest_absorb.py `land`; owner ruling 2026-11-29)
+      # absorbs main's red runs at main's tip, pushes the one standing ref
+      # handoff/selftest-absorb and merges its table-only pull request. A
+      # green push with nothing to absorb writes no absorbed table.
       - name: Refuse a self-test read set the committed table misses
         id: drift
         if: ${{ !cancelled() && env.SELFTEST_TRACE != '' }}
diff --git a/.github/workflows/selftest-absorb.yml b/.github/workflows/selftest-absorb.yml
new file mode 100644
index 0000000000..54bb82d14a
--- /dev/null
+++ b/.github/workflows/selftest-absorb.yml
@@ -0,0 +1,130 @@
+# The selftest-absorb job (R11-SELFTEST-SCOPE-P3, carry 8689c635; owner ruling
+# 2026-11-29, option 1). Main's push run measures every self-test step's reads,
+# and its drift step keeps the repaired table as artifacts when
+# tools/ci/selftest_closures.json misses one (governance.yml, `drift`). This
+# job commits that repair: `tools/audit/seat/selftest_absorb.py land` absorbs
+# the `selftest-closures` artifacts of main's red or owed push runs at main's
+# tip, force-pushes the one standing ref handoff/selftest-absorb through
+# tools/pr/app_push.sh --branch-only, and opens the pull request into main as
+# the hpo-author App. D1: that table alone is outside code ownership
+# (.github/CODEOWNERS). D2: a pull request whose diff is that table alone,
+# from that ref, by that App, merges on this job's word -- its own guard
+# (`automerge_refusals`) and the mechanical review (`verify`: the head
+# regenerates byte-identical at its parent and drops no read) -- approved by
+# the hpo-approver App at the head and merged by the author App pinned to it.
+# It is not record-autofix (nightly.yml), whose write set stays delivery rows
+# (tests/entities.py, `_raf_job_ok`).
+#
+# TRIGGERS. A CI run completing on main (a push: the measurement) or on the
+# standing ref (the table pull request's own checks: the merge), and a
+# dispatch. `workflow_run` runs main's copy of this file at main's commit, so
+# no pull-request code or string reaches the job; the program reads live API
+# state on every pass, never the trigger's payload. One pass at a time, none
+# cancelled: a pass replaced in the queue is subsumed by the next, which reads
+# the same live state.
+#
+# IDENTITY AND SECRETS. The App credentials of the main-only `record-writer`
+# environment, the ones record-autofix mints from: HPO_RECORD_PEM/APPID (the
+# hpo-author App) and HPO_APPROVER_PEM/APPID. They are written into one
+# mode-700 directory as tools/pr/app_mint.sh's identity files, so the one mint
+# signs, holds and revokes every token: two here (the author's for the pull
+# request and the merge, the approver's for the review, each a mode-600
+# header file the program hands curl) and app_push.sh's own for the push.
+# GITHUB_TOKEN reads alone (runs, jobs, artifacts, pull requests). No author
+# identity: nothing is written and the job is red; no approver identity: the
+# pull request keeps the manual review (`review-manual`), as record-autofix's.
+
+name: Selftest absorb
+
+on:
+  workflow_run:
+    workflows: ["CI"]
+    types: [completed]
+    branches: [main, handoff/selftest-absorb]
+  workflow_dispatch:
+
+permissions: {}
+
+concurrency:
+  group: selftest-absorb
+  cancel-in-progress: false
+
+jobs:
+  selftest-absorb:
+    if: >-
+      github.ref == 'refs/heads/main'
+      && (github.event_name == 'workflow_dispatch'
+          || github.event.workflow_run.event == 'push'
+          || github.event.workflow_run.event == 'pull_request')
+    environment: record-writer
+    runs-on: ubuntu-latest
+    timeout-minutes: 30
+    permissions:
+      actions: read
+      contents: read
+      pull-requests: read
+    steps:
+      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
+        with:
+          ref: main
+          fetch-depth: 0
+          persist-credentials: false
+
+      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
+        with:
+          python-version: "3.13"
+
+      # The program's last line is `SELFTEST-ABSORB LAND <word>` and its exit
+      # the job's: 0 merged, pending, review-manual, opened, updated or clean;
+      # 1 a refused write; 2 unreadable; 4 record-owed (a refusal absorb cannot
+      # repair: `selftest_scope.py record` on Linux).
+      - name: Absorb main's measured self-test reads and land the table pull request
+        env:
+          REPO: ${{ github.repository }}
+          GH_TOKEN: ${{ github.token }}
+          AUTHOR_PEM: ${{ secrets.HPO_RECORD_PEM }}
+          AUTHOR_APPID: ${{ secrets.HPO_RECORD_APPID }}
+          APPROVER_PEM: ${{ secrets.HPO_APPROVER_PEM }}
+          APPROVER_APPID: ${{ secrets.HPO_APPROVER_APPID }}
+        run: |
+          { set +x; } 2>/dev/null  # the PEMs, JWTs and tokens are never traced
+          set -uo pipefail
+          umask 077
+          API=https://api.github.com
+          ACCEPT='Accept: application/vnd.github+json'
+          die() { echo "::error::selftest-absorb: $*"; exit 1; }
+          [ -n "$AUTHOR_PEM" ] && [ -n "$AUTHOR_APPID" ] \
+            || die "HPO_RECORD_PEM or HPO_RECORD_APPID is not set in the record-writer environment; nothing can land"
+          export HPO_IDENTITY_DIR="$RUNNER_TEMP/identity"
+          mkdir -m 700 "$HPO_IDENTITY_DIR"
+          printf '%s\n' "$AUTHOR_PEM" > "$HPO_IDENTITY_DIR/hpo-author.pem"
+          printf '%s\n' "$AUTHOR_APPID" > "$HPO_IDENTITY_DIR/hpo-author.appid.txt"
+          A="" B=""
+          cleanup() {
+            for d in "$A" "$B"; do [ -z "$d" ] || PRIV=$d mint_cleanup; done
+            rm -rf "$HPO_IDENTITY_DIR"
+          }
+          MINT_NAME=selftest-absorb MINT_TRAP=caller
+          . tools/pr/app_mint.sh
+          trap cleanup EXIT
+          trap 'exit 130' INT TERM HUP
+          mint_identity
+          mint_token "$REPO"
+          A=$PRIV
+          approver=()
+          if [ -n "$APPROVER_PEM" ] && [ -n "$APPROVER_APPID" ]; then
+            printf '%s\n' "$APPROVER_PEM" > "$HPO_IDENTITY_DIR/hpo-approver.pem"
+            printf '%s\n' "$APPROVER_APPID" > "$HPO_IDENTITY_DIR/hpo-approver.appid.txt"
+            MINT_ID=hpo-approver mint_identity
+            mint_token "$REPO"
+            B=$PRIV
+            approver=(--approver-header "$B/token.h")
+          fi
+          git config --global user.name "hpo-author[bot]"
+          git config --global user.email "331381602+hpo-author[bot]@users.noreply.github.com"
+          rc=0
+          python3 -I tools/audit/seat/selftest_absorb.py land --repo "$REPO" --repo-dir . \
+            --work "$RUNNER_TEMP/selftest-absorb" --author-header "$A/token.h" "${approver[@]}" \
+            | tee "$RUNNER_TEMP/land.txt" || rc=$?
+          { echo '### selftest-absorb'; echo '```'; tail -n 5 "$RUNNER_TEMP/land.txt"; echo '```'; } >> "$GITHUB_STEP_SUMMARY"
+          exit "$rc"
diff --git a/dev/audit/config/bugclasses.json b/dev/audit/config/bugclasses.json
index e9bab05b01..f139a157ca 100644
--- a/dev/audit/config/bugclasses.json
+++ b/dev/audit/config/bugclasses.json
@@ -6756,7 +6756,7 @@
     "max_per_round": 0,
     "detector": "python3 -I tools/ci/selftest_scope.py check, main's drift step on every push: an UNDER-SCOPED step line for each read the committed table misses",
     "detector_idea": null,
-    "barrier": "tools/audit/seat/selftest_absorb.py as the beatd row selftest-absorb: the selftest-closures artifacts of main's red or owed runs absorbed at main's tip and force-pushed as the one standing ref handoff/selftest-absorb, reviewed by its `verify` (dev/governance/roles/fix-review.md); main's drift step (`check --absorb-out`) makes a red the absorbed table repairs a note, and tools/audit/seat/orchestrator_tick.py routes the drift step's red to the row, never a fixer",
+    "barrier": "tools/audit/seat/selftest_absorb.py `land`, run by .github/workflows/selftest-absorb.yml on every CI completion on main: the selftest-closures artifacts of main's red or owed runs absorbed at main's tip and force-pushed as the one standing ref handoff/selftest-absorb, its table-only pull request merged once its automerge guard and `verify` (dev/governance/roles/fix-review.md) pass at the head (owner ruling 2026-11-29, R11-SELFTEST-SCOPE-P3); main's drift step (`check --absorb-out`) makes a red the absorbed table repairs a note, and tools/audit/seat/orchestrator_tick.py routes the drift step's red to the row, never a fixer",
     "status": "barriered",
     "nearest_existing": "R10-SELFTEST-TABLE-SHRINK",
     "mechanism_difference": "R10-SELFTEST-TABLE-SHRINK is a re-record that drops reads the table held; here no read is dropped: the table lags reads a merge adds, and the measured repair waits on an actor",
diff --git a/dev/programme/delivery/3972.md b/dev/programme/delivery/3972.md
new file mode 100644
index 0000000000..33f8c198f7
--- /dev/null
+++ b/dev/programme/delivery/3972.md
@@ -0,0 +1 @@
+- [#3972](https://github.com/tvofi/heatpump_optimizer/pull/3972) — **open**, selftest_closures: re-record the selftest-absorb step's read set (R11-SELFTEST-SCOPE-P3)
diff --git a/tests/closures.json b/tests/closures.json
index 2c2b4e1a22..d3b3019237 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -1849,6 +1849,7 @@
    ".github/workflows/pages.yml",
    ".github/workflows/pr-contract.yml",
    ".github/workflows/release.yml",
+   ".github/workflows/selftest-absorb.yml",
    ".github/workflows/tests.yml",
    ".github/workflows/validate.yml",
    "AGENTS.md",
@@ -3600,6 +3601,7 @@
    ".github/workflows/pages.yml",
    ".github/workflows/pr-contract.yml",
    ".github/workflows/release.yml",
+   ".github/workflows/selftest-absorb.yml",
    ".github/workflows/tests.yml",
    ".github/workflows/validate.yml",
    "DISCLAIMER.md",
@@ -6709,7 +6711,7 @@
   },
   "tests/features_plan.py": {
    "rc": 0,
-   "seconds": 3.7
+   "seconds": 1.6
   },
   "tests/features_surface.py": {
    "rc": 0,
@@ -6729,7 +6731,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 20.9
+   "seconds": 7.7
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -6761,7 +6763,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 1.7
+   "seconds": 0.8
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -6777,7 +6779,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.9
+   "seconds": 0.3
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tools/audit/seat/INSTRUMENTS.md b/tools/audit/seat/INSTRUMENTS.md
index 453468554a..9e11b40038 100644
--- a/tools/audit/seat/INSTRUMENTS.md
+++ b/tools/audit/seat/INSTRUMENTS.md
@@ -125,7 +125,7 @@ standing-seat liveness step keep the seats alive.
 - [`state_docs.py`](instruments/state_docs.py.md) — one call regenerates the four state docs (`plan_table.py`, `merge_throughput.py flow`, `resume_doc.py`, `handover_prompt.py`), commits exactly their outputs to the orphan ref `handoff/audit-r<N>-plan` at `handoff/round<N>/state/`, N the roster's round
 - [`plan_public.py`](instruments/plan_public.py.md) — stages the ongoing round's plan page from the newest state ref for the public site, refusing a page that would publish a host path or a tool's attribution
 - [`bottleneck_check.py`](instruments/bottleneck_check.py.md) — prints one `BOTTLENECK:` line per flow metric past the owner's threshold, with a suggested action the orchestrator decides on, and nothing when none is
-- [`selftest_absorb.py`](instruments/selftest_absorb.py.md) — the actor half of main's self-test table repair: absorbs the `selftest-closures` artifacts of main's red or owed push runs at main's tip and force-pushes the one standing ref `handoff/selftest-absorb` (beatd row `selftest-absorb`); `verify` is that pull request's mechanical review
+- [`selftest_absorb.py`](instruments/selftest_absorb.py.md) — the actor half of main's self-test table repair: absorbs the `selftest-closures` artifacts of main's red or owed push runs at main's tip and force-pushes the one standing ref `handoff/selftest-absorb`; `land` (`.github/workflows/selftest-absorb.yml`) opens and merges that table-only pull request behind its guard and `verify`, its mechanical review; the beatd row `selftest-absorb` monitors without pushing
 - [`scorecard.py`](instruments/scorecard.py.md) — report-only convergence lines (gate and run health, first-verdict yield, machinery blocks, train skips, hotfix share, size, escapes, detection delay, seat cost, and round_metrics.py's reads over the open round), each but the hotfix naming measure held to a null control, written daily to `S/beatd/scorecard.txt`
 - [`round_metrics.py`](instruments/round_metrics.py.md) — decision 0018's flow reads per round and per week (merges by class, lead_time from the roster-entry commit per class, product_green with the gate's check count, restore, runner seconds and tokens per merge), unread on no input, and the producer of the scorecard's inputs
 - [`token_ledger.py`](instruments/token_ledger.py.md) — decision 0018's token ledger: usage per seat from the Claude transcripts, every field apart, keyed by the seat key each dispatch writes, into the `tokens.tsv` round_metrics.py reads; the cloud class unread until its usage leaves the container
diff --git a/tools/audit/seat/beat_jobs.py b/tools/audit/seat/beat_jobs.py
index 8f0b15a332..024c3f8cea 100644
--- a/tools/audit/seat/beat_jobs.py
+++ b/tools/audit/seat/beat_jobs.py
@@ -171,14 +171,16 @@ ROWS (the job table's `interval_s` in brackets):
                      re-attempted that often (R10-RCA-SWEEP-SETTLE-LOOP countermeasure
                      B: 1089 bot re-attempts on 11-08 were seen about 16 h late); a
                      run below it is silent; `ci-attempt: UNREADABLE gh rc=<n>`.
-  selftest-absorb [1800] selftest_absorb.py `beat --push` over main's push runs, absorbed at
-                     origin/main's tip in its own scratch clone under `state/` and force-pushed
-                     as the one standing ref handoff/selftest-absorb (P-R11-SELFTEST-ABSORB):
+  selftest-absorb [1800] selftest_absorb.py `beat` over main's push runs, absorbed at
+                     origin/main's tip in its own scratch clone under `state/`, pushing nothing:
+                     .github/workflows/selftest-absorb.yml is the one actor that pushes the
+                     standing ref handoff/selftest-absorb and lands it (R11-SELFTEST-SCOPE-P3),
+                     and a second pusher would re-cut its held head on every main merge:
                      `OWED selftest-absorb <n> read(s) <m> step(s) on handoff/selftest-absorb`
                      while main's measured reads wait on that ref (no tip in the line, so a
                      merge that adds none is no new line), `RECORD-OWED: selftest-absorb ...`
-                     when the drift step refuses what absorb cannot repair, `selftest-absorb:
-                     PUSH-REFUSED ...` or `UNREADABLE ...`; nothing when main is clean.
+                     when the drift step refuses what absorb cannot repair, or `selftest-absorb:
+                     UNREADABLE ...`; nothing when main is clean.
 No row runs `git checkout`, `reset`, `pull` or `merge` in the checkout it is handed (selftest-absorb
 moves only its own scratch clone); main is read as
 `git -C <repo> cat-file -e origin/main:<path>`. No row touches a seat's alive
@@ -920,20 +922,18 @@ ABSORB_OWED = re.compile(r"^SELFTEST-ABSORB OWED (\d+) read\(s\), (\d+) step\(s\
 
 
 def selftest_absorb(ctx: Ctx) -> None:
-    """selftest_absorb.py beat --push: main's measured self-test reads, committed to one standing ref."""
+    """selftest_absorb.py beat: main's measured self-test reads owed to the standing ref the workflow lands."""
     got = ctx.need("selftest-absorb", "repo")
     if got is None:
         return
     rc, out, err = ctx.py("tools/audit/seat/selftest_absorb.py", "beat", "--repo-dir", str(ctx.repo), "--repo", got[0],
-                          "--work", str(ctx.digest / "state" / "selftest-absorb"), "--push")
+                          "--work", str(ctx.digest / "state" / "selftest-absorb"))
     m = ABSORB_OWED.search(out)
     if rc == 0:
         return write_job(ctx, "selftest-absorb", [])
     if rc == 1 and m:
-        lines = [f"OWED selftest-absorb {m[1]} read(s) {m[2]} step(s) on handoff/selftest-absorb"]
-        lines += [f"selftest-absorb: {ln.split(' ', 1)[1]}" for ln in out.splitlines()
-                  if ln.startswith("SELFTEST-ABSORB PUSH-REFUSED ")]
-        return write_job(ctx, "selftest-absorb", lines)
+        return write_job(ctx, "selftest-absorb",
+                         [f"OWED selftest-absorb {m[1]} read(s) {m[2]} step(s) on handoff/selftest-absorb"])
     if rc == 4:
         return write_job(ctx, "selftest-absorb", [
             "RECORD-OWED: selftest-absorb main's drift step refuses what absorb cannot repair; re-record the step "
diff --git a/tools/audit/seat/beat_jobs_selftest.py b/tools/audit/seat/beat_jobs_selftest.py
index c49816bbdb..ff1a31c477 100644
--- a/tools/audit/seat/beat_jobs_selftest.py
+++ b/tools/audit/seat/beat_jobs_selftest.py
@@ -657,8 +657,7 @@ def cases(bj) -> dict[str, bool]:
         digest(c) == "ci-attempt: UNREADABLE overlay lacks repo\n" and not f.calls)
 
     # selftest-absorb: the RCA's runs (P-R11-SELFTEST-ABSORB) as the instrument prints them
-    owed_out = ("SELFTEST-ABSORB OWED 738 read(s), 7 step(s) at a8efe1d1c2aa from run(s) 44922703115; table /w/t.json\n"
-                "SELFTEST-ABSORB pushed 25238b470aaa handoff/selftest-absorb\n")
+    owed_out = "SELFTEST-ABSORB OWED 738 read(s), 7 step(s) at a8efe1d1c2aa from run(s) 44922703115; table /w/t.json\n"
     c, f = fresh(answers={"selftest_absorb.py": (1, owed_out, "")})
     absent = not digest(c)
     bj.selftest_absorb(c)
@@ -666,21 +665,16 @@ def cases(bj) -> dict[str, bool]:
     res["selftest-absorb: the defect run is one OWED line naming the reads, steps and standing ref, no tip"] = (
         absent and digest(c) == "OWED selftest-absorb 738 read(s) 7 step(s) on handoff/selftest-absorb\n"
         and bj.read(c.digest / "new.txt") == digest(c))
-    res["selftest-absorb: the instrument is handed beat --push, the checkout, the overlay's repo and a state work dir"] = (
+    res["selftest-absorb: the instrument is handed beat, never --push (the workflow is the one pusher), the "
+        "checkout, the overlay's repo and a state work dir"] = (
         sa[3:] == ["beat", "--repo-dir", str(c.repo), "--repo", "o/r", "--work",
-                   str(c.digest / "state" / "selftest-absorb"), "--push"])
+                   str(c.digest / "state" / "selftest-absorb")])
     s1 = files(c)
     bj.selftest_absorb(c)
     res["selftest-absorb: the same owed reads at a newer tip are no new byte"] = files(c) == s1
     c, f = fresh(answers={"selftest_absorb.py": (0, "SELFTEST-ABSORB CLEAN at 107988b792aa (run 44379511133): x\n", "")})
     bj.selftest_absorb(c)
     res["selftest-absorb null: a clean main (green run 44379511133) writes no byte"] = not files(c)
-    c, f = fresh(answers={"selftest_absorb.py": (1, owed_out.splitlines()[0] + "\nSELFTEST-ABSORB PUSH-REFUSED app_push "
-                                                    "rc=1: no key handoff/selftest-absorb\n", "")})
-    bj.selftest_absorb(c)
-    res["selftest-absorb: a refused push is its own line beside the OWED one"] = digest(c) == (
-        "OWED selftest-absorb 738 read(s) 7 step(s) on handoff/selftest-absorb\n"
-        "selftest-absorb: PUSH-REFUSED app_push rc=1: no key handoff/selftest-absorb\n")
     c, f = fresh(answers={"selftest_absorb.py": (4, "SELFTEST-ABSORB RECORD-OWED drift red in run(s) 1 and absorb at "
                                                     "aaaaaaaaaaaa adds no read (2 refusal(s) remain): x\n", "")})
     bj.selftest_absorb(c)
@@ -699,9 +693,9 @@ def cases(bj) -> dict[str, bool]:
     res["selftest-absorb: an overlay without repo is UNREADABLE and runs nothing"] = (
         digest(c) == "selftest-absorb: UNREADABLE overlay lacks repo\n" and f.ran("selftest_absorb.py") == 0)
     row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "selftest-absorb"]
-    res["selftest-absorb: the table row runs every 1800 s with the App's identity dir passed and no class lock"] = (
+    res["selftest-absorb: the table row runs every 1800 s with no App identity (it pushes nothing) and no class lock"] = (
         len(row) == 1 and row[0]["interval_s"] == 1800 and row[0]["class"] is None
-        and "HPO_IDENTITY_DIR" in row[0]["env_pass"] and row[0]["argv"][3] == "selftest-absorb")
+        and row[0]["env_pass"] == ["GH_TOKEN"] and row[0]["argv"][3] == "selftest-absorb")
 
     # toolchain-promote
     moved = "PROMOTE 2026-11-15T10:00:00Z aaaaaaaaaaaa -> bbbbbbbbbbbb run=7\n"
@@ -1427,13 +1421,12 @@ MUTANTS = {
                             "selftest-absorb: the defect run is one OWED line naming the reads, steps and standing ref, no tip"),
     "absorb_owed_any_rc1": ('    m = ABSORB_OWED.search(out)\n', '    m = ABSORB_OWED.search(out) or ABSORB_OWED.search("SELFTEST-ABSORB OWED 0 read(s), 0 step(s)")\n',
                             "selftest-absorb: a crash (rc 1, no OWED line) is UNREADABLE, never an OWED line"),
-    "absorb_push_refusal_dropped": ('if ln.startswith("SELFTEST-ABSORB PUSH-REFUSED ")]', 'if False]',
-                                    "selftest-absorb: a refused push is its own line beside the OWED one"),
     "absorb_record_owed_silent": ("    if rc == 4:\n", "    if rc == 44:\n",
                                   "selftest-absorb: a refusal absorb cannot repair is RECORD-OWED, in the board family"),
-    "absorb_unpushed": ('"--work", str(ctx.digest / "state" / "selftest-absorb"), "--push")',
-                        '"--work", str(ctx.digest / "state" / "selftest-absorb"))',
-                        "selftest-absorb: the instrument is handed beat --push, the checkout, the overlay's repo and a state work dir"),
+    "absorb_pushes": ('"--work", str(ctx.digest / "state" / "selftest-absorb"))',
+                      '"--work", str(ctx.digest / "state" / "selftest-absorb"), "--push")',
+                      "selftest-absorb: the instrument is handed beat, never --push (the workflow is the one pusher), "
+                      "the checkout, the overlay's repo and a state work dir"),
     "ci_attempt_cmp": ("int(m[2]) >= CI_ATTEMPT_ALARM", "int(m[2]) > CI_ATTEMPT_ALARM",
                        "ci-attempt: attempt 20 exactly fires; a run with no pull request says so"),
     "ci_attempt_off": ("if m and int(m[2])", "if m and 0 * int(m[2])",
diff --git a/tools/audit/seat/beatd.jobs.json b/tools/audit/seat/beatd.jobs.json
index 899b58852e..5a2f10c545 100644
--- a/tools/audit/seat/beatd.jobs.json
+++ b/tools/audit/seat/beatd.jobs.json
@@ -411,8 +411,7 @@
       "timeout_s": 900,
       "heartbeat_s": null,
       "env_pass": [
-        "GH_TOKEN",
-        "HPO_IDENTITY_DIR"
+        "GH_TOKEN"
       ],
       "class": null,
       "kind": "periodic"
diff --git a/tools/audit/seat/instruments/selftest_absorb.py.md b/tools/audit/seat/instruments/selftest_absorb.py.md
index c8bbd0d1ce..ac3313c39f 100644
--- a/tools/audit/seat/instruments/selftest_absorb.py.md
+++ b/tools/audit/seat/instruments/selftest_absorb.py.md
@@ -2,8 +2,10 @@
 
 - `selftest_absorb.py` — the consumer of main's `selftest-closures` artifacts
   (P-R11-SELFTEST-ABSORB; dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md). When:
-  run by the beatd row `selftest-absorb` every 1800 s; by hand only to
-  regenerate or review. `beat` reads main's newest ci.yml push runs, classes
+  `land` by `.github/workflows/selftest-absorb.yml` on every CI completion on
+  main or `handoff/selftest-absorb`, the one pass that pushes; `beat` without
+  `--push` by the beatd row `selftest-absorb` every 1800 s, a monitor; by hand
+  only to regenerate or review. `beat` reads main's newest ci.yml push runs, classes
   each by its `governance / instrument-self-tests` drift step (`red` on
   failure, `owed` on success with a `selftest-absorbed` artifact, which is the
   drift step's `ABSORB OWED` note, `clean` otherwise), and absorbs the
@@ -19,6 +21,16 @@
   (`dev/governance/roles/fix-review.md`): the head changes the table alone, a
   re-run at the head's parent over its commit message's `--run` ids is
   byte-identical, and the parent's `selftest_scope.py grows` finds no read
-  dropped. A TERM or HUP TERMs the tool it is running (`pr_args.sh`'s pusher
+  dropped. `land --author-header F [--approver-header F]` (owner ruling
+  2026-11-29: the table alone is outside code ownership, and its table-only
+  pull request merges on this job's word) holds an open pull request on the
+  standing ref that `automerge_refusals` and `verify` pass at its head: the
+  approver App reviews it once per head and the author App merges it pinned to
+  that head (`pending` while the ruleset refuses); one another author opened
+  is refused (`foreign`, rc 1) before any write or push; one either refuses has the
+  approver's approvals dismissed and is re-cut and re-bodied (`pr_body`); none
+  open, an owed table is pushed and the pull request opened. Last line
+  `SELFTEST-ABSORB LAND <word>`; rc 0 merged, pending, review-manual, opened,
+  updated or clean, 1 a refused write, 2 unreadable, 4 record-owed. A TERM or HUP TERMs the tool it is running (`pr_args.sh`'s pusher
   census, `runner-py`). `--self-test`: the root cause's runs (defect, fixed,
   null) over a faked GitHub and git, one mutant per branch, and the stop.
diff --git a/tools/audit/seat/orchestrator_tick.py b/tools/audit/seat/orchestrator_tick.py
index aaf782ae2d..94cdbacdf1 100644
--- a/tools/audit/seat/orchestrator_tick.py
+++ b/tools/audit/seat/orchestrator_tick.py
@@ -207,9 +207,10 @@ NIGHTLY_CLASS = re.compile(r"autofix|record|nightly|closures", re.I)
 #: orchestrator's remaining duty is routing, not diagnosing.
 BRIEF_CAP = 5
 #: P-R11-SELFTEST-ABSORB rung 4: a red on instrument-self-tests' drift step
-#: ALONE is the selftest-absorb beat row's (tools/audit/seat/selftest_absorb.py),
-#: never a fixer's: its digest line names the action (OWED: land the standing
-#: pull request on SELFTEST_ABSORB_REF; RECORD-OWED: a Linux re-record). A hand
+#: ALONE is selftest-absorb's (tools/audit/seat/selftest_absorb.py), never a
+#: fixer's: .github/workflows/selftest-absorb.yml lands the standing pull
+#: request on SELFTEST_ABSORB_REF, and the beat row's digest line names what is
+#: left (OWED: that pull request still open; RECORD-OWED: a Linux re-record). A hand
 #: hotfix measured at one sha is outrun by the merges that add reads, and three
 #: were once in flight for one red. Literals are governance.yml's (self-test).
 SELFTEST_JOB = "instrument-self-tests"
diff --git a/tools/audit/seat/selftest_absorb.py b/tools/audit/seat/selftest_absorb.py
index 8e61235a8b..09cbc402c7 100644
--- a/tools/audit/seat/selftest_absorb.py
+++ b/tools/audit/seat/selftest_absorb.py
@@ -4,14 +4,17 @@
     python3 -I tools/audit/seat/selftest_absorb.py beat --repo-dir DIR [--repo OWNER/NAME]
         [--work DIR] [--max-runs N] [--run ID]... [--at SHA] [--push]
     python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir DIR --head SHA [--repo OWNER/NAME] [--work DIR]
+    python3 -I tools/audit/seat/selftest_absorb.py land --repo-dir DIR --author-header FILE
+        [--approver-header FILE] [--repo OWNER/NAME] [--work DIR] [--max-runs N]
     python3 tools/audit/seat/selftest_absorb.py --self-test
 
 WHY (P-R11-SELFTEST-ABSORB; dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md
 section 7). Main's push run measures every self-test step's reads and, where
 tools/ci/selftest_closures.json misses one, computes the repaired table -- and
 nothing committed it: each red became a hand hotfix measured at one sha and
-outrun by the merges that added reads. This is the actor half, run by the
-beatd row `selftest-absorb` (tools/audit/seat/beat_jobs.py).
+outrun by the merges that added reads. This is the actor half, run by
+.github/workflows/selftest-absorb.yml (`land`, below) and, as a monitor that
+pushes nothing, by the beatd row `selftest-absorb` (tools/audit/seat/beat_jobs.py).
 
 ONE PASS:
   1. Reads main's newest ci.yml push runs (or the --run ids) and, per run, the
@@ -54,6 +57,23 @@ re-run there over the message's `--run` ids writes a table byte-identical to
 the head's (`cmp`); and the parent's own `selftest_scope.py grows` finds no
 read of the parent's table the head's drops. `SELFTEST-ABSORB VERIFIED`, rc 0;
 else `SELFTEST-ABSORB VERIFY-REFUSED <why>`, rc 1; rc 2 unreadable.
+
+THE LAND (R11-SELFTEST-SCOPE-P3, carry 8689c635; owner ruling 2026-11-29,
+option 1) is .github/workflows/selftest-absorb.yml's pass, and the only pass
+that pushes: the table alone is outside code ownership (D1), and a pull
+request whose diff is that table alone, from this job, merges on its word
+(D2). `land` holds an open pull request on STANDING that `automerge_refusals`
+(the author App by id, STANDING -> main in one repository, open, not
+conflicting, TABLE alone modified in place) and `verify` both pass at its live
+head: the approver App reviews that head once, the author App merges it with
+`sha` pinned to it, and a merge the ruleset refuses for now (405, 409) is
+`pending` for a later pass (each CI completion on main or STANDING). One
+another author opened on STANDING is refused before any write or push. One
+either refuses has the approver App's approvals dismissed and is re-cut by
+`beat --push` and re-bodied (`pr_body`); with none open, an owed table is
+pushed and the pull request opened. The tokens are header files minted by
+tools/pr/app_mint.sh (`write`). The beatd row runs `beat` without `--push`,
+a monitor: a second pusher would re-cut the held head on every main merge.
 """
 from __future__ import annotations
 
@@ -286,14 +306,195 @@ def verify(p: Pass, head: str) -> tuple[int, list[str]]:
                f"{','.join(runs)}, and it drops no read of its parent's table"]
 
 
+# ------------------------------------------------------------------ the land
+
+#: The author App, by login, type and id (tools/audit/seat/record_row.py's RECORD_AUTHOR and RECORD_AUTHOR_ID,
+#: read off `GET /users/hpo-author%5Bbot%5D`), and the approver App whose review the ruleset counts.
+AUTHOR, AUTHOR_ID, APPROVER = "hpo-author[bot]", 331381602, "hpo-approver[bot]"
+TITLE = "ci: absorb main's measured self-test reads"
+OPEN = f"pulls?head={{owner}}%3A{STANDING.replace('/', '%2F')}&state=open"
+API = "https://api.github.com/repos"
+
+
+def automerge_refusals(pr: dict, files: list[dict], repo: str) -> list[str]:
+    """Every reason the table pull request `pr` may NOT merge on the job's word (owner ruling 2026-11-29, D2).
+
+    Empty means it passes: open, authored by the author App by login, type and id, from STANDING of `repo` into
+    main, not conflicting, and its `/pulls/{n}/files` diff is TABLE alone, modified in place. Its content is
+    `verify`'s, which `land` runs only on a head this passes."""
+    why = []
+    user = pr.get("user") or {}
+    if (user.get("login"), user.get("type"), user.get("id")) != (AUTHOR, "Bot", AUTHOR_ID):
+        why.append(f"author is {user.get('login')!r} (id {user.get('id')}), not {AUTHOR} (id {AUTHOR_ID})")
+    head, base = pr.get("head") or {}, pr.get("base") or {}
+    if (head.get("ref"), base.get("ref"), (head.get("repo") or {}).get("full_name"),
+            (base.get("repo") or {}).get("full_name")) != (STANDING, "main", repo, repo):
+        why.append(f"not {STANDING} -> main within {repo}")
+    if pr.get("state") != "open":
+        why.append(f"state {pr.get('state')!r}")
+    if pr.get("mergeable") is False:
+        why.append("conflicts with main")
+    if [(f.get("filename"), f.get("status"), f.get("previous_filename")) for f in files] != \
+            [(TABLE, "modified", None)]:
+        why.append(f"the diff is not {TABLE} alone, modified in place: "
+                   f"{[(f.get('filename'), f.get('status')) for f in files]}")
+    return why
+
+
+def pr_body(head: str, n: int, m: int, ids: str) -> str:
+    """The table pull request's body, in the shape `pr-contract` grades; `## Head` names `head`."""
+    return "\n".join([
+        "The selftest-absorb job (`.github/workflows/selftest-absorb.yml`): main's push runs measured self-test "
+        f"reads `{TABLE}` misses, and this pull request commits them -- {n} read(s) added to {m} step(s), "
+        f"absorbed from run(s) {ids} by the parent's own `selftest_scope.py absorb`. The diff is that table alone, "
+        "which is outside code ownership (`.github/CODEOWNERS`, owner ruling 2026-11-29 D1); the job merges it "
+        "once `selftest_absorb.py`'s automerge guard and `verify` pass at the head (D2).",
+        "",
+        "## Head",
+        "",
+        f"`{head}` (the standing ref's commit on main's tip; its message names the `--at` and `--run` ids the "
+        "review regenerates)",
+        "",
+        "## Mutation proof",
+        "",
+        f"n/a: generated data only -- the one file is `{TABLE}`, written by `selftest_scope.py absorb`; there is "
+        "no code here to mutate.",
+        "",
+        "## Null control",
+        "",
+        "n/a: no quantified claim beyond the review below, whose control is the regeneration it runs.",
+        "",
+        "## Figures",
+        "",
+        f"- the review, re-run at the head: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . "
+        f"--head {head}` -- the head changes the table alone, a regeneration at its parent over its runs is "
+        "byte-identical, and `selftest_scope.py grows` finds no read of the parent's table dropped.",
+        "",
+        "## Red checks",
+        "",
+        "none",
+        "",
+        "## Forward-carry",
+        "",
+        "none",
+        "",
+        "## Friction",
+        "",
+        "none",
+        "",
+    ])
+
+
+def write(p: Pass, header: Path, method: str, path: str, payload: dict) -> tuple[int, dict]:
+    """One API write as the App whose token header file `header` is (tools/pr/app_mint.sh's token.h): the
+    token rides curl's `-H @file`, never argv or the environment. (HTTP code, response; 0 on no answer)."""
+    d = Path(tempfile.mkdtemp())
+    try:
+        (d / "in.json").write_text(json.dumps(payload))
+        rc, code, _ = p.run(["curl", "-sS", "-o", str(d / "out.json"), "-w", "%{http_code}", "-X", method,
+                             "-H", f"@{header}", "-H", "Accept: application/vnd.github+json",
+                             "--data-binary", f"@{d / 'in.json'}", f"{API}/{p.repo}/{path}"])
+        try:
+            got = json.loads((d / "out.json").read_text())
+        except (OSError, ValueError):
+            got = {}
+        return (int(code) if rc == 0 and code.strip().isdigit() else 0), got if isinstance(got, dict) else {}
+    finally:
+        shutil.rmtree(d, ignore_errors=True)
+
+
+def approvals(p: Pass, num: int) -> list[dict]:
+    return [r for r in p.gh(f"pulls/{num}/reviews?per_page=100")
+            if r.get("state") == "APPROVED" and (r.get("user") or {}).get("login") == APPROVER]
+
+
+def merge_open(p: Pass, author: Path, approver: Path | None, num: int, head: str) -> tuple[int, str]:
+    """A head the guard and verify passed: one approving review at it, then the merge pinned to it."""
+    if approver is None:
+        return 0, f"review-manual #{num} at {head[:12]}: no approver token"
+    if not any(r.get("commit_id") == head for r in approvals(p, num)):
+        code, _ = write(p, approver, "POST", f"pulls/{num}/reviews", {
+            "commit_id": head, "event": "APPROVE",
+            "body": f"Automerge guard: table-only selftest-absorb pull request at {head}; "
+                    "tools/audit/seat/selftest_absorb.py's automerge guard and verify passed (tvofi, 2026-11-29)."})
+        if not 200 <= code < 300:
+            return 1, f"review-refused #{num} at {head[:12]}: HTTP {code}"
+    code, got = write(p, author, "PUT", f"pulls/{num}/merge", {"sha": head, "merge_method": "merge"})
+    if code == 200:
+        return 0, f"merged #{num} at {head[:12]}"
+    if code in (405, 409):  # the ruleset's required checks or review not yet met, or the head moved: a later pass
+        return 0, f"pending #{num} at {head[:12]}: merge HTTP {code}"
+    return 1, f"merge-refused #{num} at {head[:12]}: HTTP {code} {str(got.get('message', ''))[:120]}"
+
+
+def land(p: Pass, author: Path, approver: Path | None, max_runs: int = 12) -> tuple[int, list[str]]:
+    """The job's pass: the open table pull request merged when it passes, else main's reads absorbed and opened.
+
+    THE HOLD (record-autofix's, tvofi 2026-10-07): an open pull request the guard and `verify` pass at its live
+    head is not rebuilt, since a rebuild on every main merge restarts its checks and stales its review; it is
+    approved and merged. One another author opened is refused first, before any dismissal or push. One either
+    refuses has the approver App's approvals dismissed and is re-cut by `beat
+    --push` at main's tip and re-bodied. Last line `SELFTEST-ABSORB LAND <word>`; rc 0 merged, pending,
+    review-manual, opened, updated or clean; 1 a refused write; 2 unreadable; 4 record-owed."""
+    lines: list[str] = []
+    try:
+        listing = p.gh(OPEN.format(owner=p.repo.split("/")[0]))
+        num = int(listing[0]["number"]) if listing else 0
+        pr = p.gh(f"pulls/{num}") if num else {}
+        if num and (pr.get("user") or {}).get("id") != AUTHOR_ID:  # not this job's: no write, no push to its branch
+            return 1, [f"SELFTEST-ABSORB LAND foreign #{num}: authored by {(pr.get('user') or {}).get('login')!r}, "
+                       "not dismissed, pushed or re-bodied"]
+        if num:
+            head = str((pr.get("head") or {}).get("sha") or "")
+            why = automerge_refusals(pr, p.gh(f"pulls/{num}/files?per_page=100"), p.repo)
+            if not why:
+                p.git("-C", str(p.repo_dir), "fetch", "-q", "origin", f"+refs/heads/{STANDING}:refs/remotes/origin/{STANDING}")
+                vrc, vlines = verify(p, head)
+                lines += vlines
+                if vrc:
+                    why = [vlines[0]]
+            if not why:
+                rc, word = merge_open(p, author, approver, num, head)
+                return rc, lines + [f"SELFTEST-ABSORB LAND {word}"]
+            lines.append(f"SELFTEST-ABSORB REFUSED #{num} at {head[:12]}: {'; '.join(why)}")
+            for r in approvals(p, num):
+                write(p, author, "PUT", f"pulls/{num}/reviews/{r['id']}/dismissals",
+                      {"message": "The selftest-absorb guard refused this head; its review is manual.",
+                       "event": "DISMISS"})
+    except (Unreadable, KeyError, ValueError, TypeError) as e:
+        return 2, lines + [f"SELFTEST-ABSORB UNREADABLE {e}", "SELFTEST-ABSORB LAND unreadable"]
+    brc, blines = beat(p, [], max_runs, None, True)
+    lines += blines
+    if brc != 1:
+        return brc, lines + [f"SELFTEST-ABSORB LAND {({0: 'clean', 4: 'record-owed'}).get(brc, 'unreadable')}"]
+    if not any(re.match(r"SELFTEST-ABSORB (pushed|unchanged) ", ln) for ln in blines):
+        return 1, lines + ["SELFTEST-ABSORB LAND push-refused"]
+    owed = re.match(r"SELFTEST-ABSORB OWED (\d+) read\(s\), (\d+) step\(s\) at \S+ from run\(s\) ([\d,]+);", blines[0])
+    rc_, have, _ = p.git("-C", str(p.repo_dir), "ls-remote", "origin", f"refs/heads/{STANDING}")
+    head = have.split()[0] if rc_ == 0 and have.strip() else ""
+    if not owed or not re.fullmatch(r"[0-9a-f]{40}", head):
+        return 2, lines + [f"SELFTEST-ABSORB UNREADABLE the standing ref's head after the push: rc={rc_}",
+                           "SELFTEST-ABSORB LAND unreadable"]
+    body = {"title": TITLE, "body": pr_body(head, int(owed[1]), int(owed[2]), owed[3])}
+    if num:
+        code, _ = write(p, author, "PATCH", f"pulls/{num}", body)
+        word = f"updated #{num}"
+    else:
+        code, got = write(p, author, "POST", "pulls", {**body, "head": STANDING, "base": "main"})
+        word = f"opened #{got.get('number')}"
+    if not 200 <= code < 300:
+        return 1, lines + [f"SELFTEST-ABSORB LAND open-refused at {head[:12]}: HTTP {code}"]
+    return 0, lines + [f"SELFTEST-ABSORB LAND {word} at {head[:12]}"]
+
+
 def main(argv: list[str]) -> int:
     if argv[:1] == ["--self-test"]:
         return self_test()
-    if argv[:1] not in (["beat"], ["verify"]):
+    if argv[:1] not in (["beat"], ["verify"], ["land"]):
         print(__doc__.split("\n\n")[0], file=sys.stderr)
         return 2
     opt = {"--repo": "tvofi/heatpump_optimizer", "--repo-dir": None, "--work": None, "--max-runs": "12", "--at": None,
-           "--head": None}
+           "--head": None, "--author-header": None, "--approver-header": None}
     runs, i, args = [], 0, argv[1:]
     while i < len(args):
         if args[i] == "--push":
@@ -314,6 +515,14 @@ def main(argv: list[str]) -> int:
     stop_on_signal()
     repo_dir = Path(opt["--repo-dir"]).resolve()
     work = Path(opt["--work"] or repo_dir.parent / "selftest-absorb-work").resolve()
+    if argv[0] == "land":
+        if not opt["--author-header"]:
+            print("selftest_absorb: land needs --author-header", file=sys.stderr)
+            return 2
+        rc, lines = land(Pass(opt["--repo"], repo_dir, work), Path(opt["--author-header"]),
+                         Path(opt["--approver-header"]) if opt["--approver-header"] else None, int(opt["--max-runs"]))
+        print("\n".join(lines))
+        return rc
     if argv[0] == "verify":
         if not opt["--head"]:
             print("selftest_absorb: verify needs --head", file=sys.stderr)
@@ -410,6 +619,289 @@ class Fake:
         return sum(word in " ".join(c) for c in self.calls)
 
 
+class LandFake(Fake):
+    """Fake's world plus the standing pull request: `pr` is its API object (None: none open), `writes`
+    {(METHOD, path suffix): HTTP code}; every curl write is recorded as (method, path, payload)."""
+
+    def __init__(self, *a, pr=None, files=None, reviews=(), writes=None, standing="9" * 40, **kw):
+        super().__init__(*a, **kw)
+        self.pr, self.files, self.reviews = pr, files, list(reviews)
+        self.codes, self.writes, self.standing = dict(writes or {}), [], standing
+
+    def __call__(self, argv, cwd=None):
+        a = " ".join(argv)
+        if argv[:2] == ["gh", "api"] and "/pulls" in a:
+            self.calls.append(list(argv))
+            if self.gh_rc:
+                return self.gh_rc, "", "HTTP 502"
+            if "pulls?head=" in a:
+                return 0, json.dumps([self.pr] if self.pr else []), ""
+            if a.endswith("/files?per_page=100"):
+                return 0, json.dumps(self.files if self.files is not None else
+                                     [{"filename": TABLE, "status": "modified"}]), ""
+            if "/reviews" in a:
+                return 0, json.dumps(self.reviews), ""
+            return 0, json.dumps(self.pr), ""
+        if argv[0] == "curl":
+            self.calls.append(list(argv))
+            method, url = argv[argv.index("-X") + 1], argv[-1]
+            data = json.loads(Path(argv[argv.index("--data-binary") + 1][1:]).read_text())
+            self.writes.append((method, url.split("/repos/o/r/", 1)[1], data))
+            code = next((c for (m, suffix), c in self.codes.items() if m == method and url.endswith(suffix)),
+                        201 if method == "POST" else 200)
+            out = {"number": 77} if method == "POST" and url.endswith("/pulls") else {"message": "x"}
+            Path(argv[argv.index("-o") + 1]).write_text(json.dumps(out))
+            return 0, str(code), ""
+        if argv[0] == "git" and "ls-remote" in argv and self.standing and argv[2].endswith("repo"):
+            self.calls.append(list(argv))
+            return 0, f"{self.standing}\trefs/heads/{STANDING}\n", ""
+        return super().__call__(argv, cwd)
+
+
+def land_cases(mod, tmp: Path) -> dict[str, bool]:
+    """The table pull request's job: guard, mechanical review, approval, pinned merge, and the open."""
+    res = {}
+    defect = {DEFECT[0]: ("failure", False), GREEN[0]: ("success", False)}
+    head = "9" * 40
+    msg = (f"selftest-absorb: x\n\nRegenerate: python3 -I tools/audit/seat/selftest_absorb.py beat --repo-dir . "
+           f"--at {NEWER} --run {DEFECT[0]}\n")
+    author_h, approver_h = tmp / "author.h", tmp / "approver.h"
+
+    def pr(**kw):
+        base = {"number": 5, "state": "open", "mergeable": True,
+                "user": {"login": "hpo-author[bot]", "type": "Bot", "id": 331381602},
+                "head": {"ref": STANDING, "sha": head, "repo": {"full_name": "o/r"}},
+                "base": {"ref": "main", "repo": {"full_name": "o/r"}}}
+        base.update(kw)
+        return base
+
+    def go(f, approver=True):
+        return mod.land(mod.Pass("o/r", tmp / "repo", tmp / "work", f), author_h, approver_h if approver else None)
+
+    one = [{"filename": TABLE, "status": "modified"}]
+    good = pr()
+    res["the guard: the job's own pull request, from the standing ref, changing the table alone, passes"] = (
+        mod.automerge_refusals(good, one, "o/r") == [])
+    for name, p_, files in (
+            ("another author (a bot of another id)",
+             pr(user={"login": "hpo-author[bot]", "type": "Bot", "id": 1}), one),
+            ("another head branch", pr(head={"ref": "fix/x", "sha": head, "repo": {"full_name": "o/r"}}), one),
+            ("a fork's branch of the same name",
+             pr(head={"ref": STANDING, "sha": head, "repo": {"full_name": "fork/r"}}), one),
+            ("another base", pr(base={"ref": "dev", "repo": {"full_name": "o/r"}}), one),
+            ("a conflict with main", pr(mergeable=False), one),
+            ("a closed pull request", pr(state="closed"), one),
+            ("a second file beside the table", good, one + [{"filename": "tools/ci/gate.py", "status": "modified"}]),
+            ("a rename onto the table", good, [{"filename": TABLE, "status": "renamed",
+                                                "previous_filename": "tools/ci/x.json"}]),
+            ("the table deleted", good, [{"filename": TABLE, "status": "removed"}]),
+            ("an empty diff", good, [])):
+        res[f"the guard refuses {name}"] = bool(mod.automerge_refusals(p_, files, "o/r"))
+
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good)
+    rc, out = go(f)
+    review = [w for w in f.writes if w[1] == "pulls/5/reviews"]
+    merge = [w for w in f.writes if w[1] == "pulls/5/merge"]
+    curls = [c for c in f.calls if c[0] == "curl"]
+    res["land: an open table pull request the guard and verify pass is approved by the approver App at its head and "
+        "merged by the author App pinned to it; nothing is re-absorbed or pushed"] = (
+        rc == 0 and out[-1] == f"SELFTEST-ABSORB LAND merged #5 at {head[:12]}"
+        and len(review) == 1 and review[0][2]["commit_id"] == head and review[0][2]["event"] == "APPROVE"
+        and merge == [("PUT", "pulls/5/merge", {"sha": head, "merge_method": "merge"})]
+        and all(f"@{approver_h}" in c for c in curls if c[-1].endswith("/reviews"))
+        and all(f"@{author_h}" in c for c in curls if c[-1].endswith("/merge"))
+        and f.ran("app_push") == 0 and f.ran("ci.yml/runs") == 0)
+    payloads = [Path(c[c.index("--data-binary") + 1][1:]) for c in curls]
+    res["land: each write's payload directory is removed once the write returns"] = (
+        len(payloads) == 2 and not any(d.parent.exists() for d in payloads))
+    fetch = ["git", "-C", str(tmp / "repo"), "fetch", "-q", "origin", f"+refs/heads/{STANDING}:refs/remotes/origin/{STANDING}"]
+    grows = [i for i, c in enumerate(f.calls) if " grows " in f" {' '.join(c)} "]
+    res["land: the standing ref is fetched before verify reads the head (else verify cannot resolve it)"] = (
+        fetch in f.calls and bool(grows) and f.calls.index(fetch) < grows[0])
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, reviews=[
+        {"id": 8, "state": "APPROVED", "commit_id": "0" * 40, "user": {"login": "hpo-approver[bot]"}}])
+    rc, out = go(f)
+    review = [w for w in f.writes if w[1] == "pulls/5/reviews"]
+    res["land: an approval at an older head is not one at this head: the approver App reviews the live head, "
+        "then the merge"] = (
+        rc == 0 and len(review) == 1 and review[0][0] == "POST" and review[0][2]["commit_id"] == head
+        and [w[1] for w in f.writes] == ["pulls/5/reviews", "pulls/5/merge"]
+        and out[-1] == f"SELFTEST-ABSORB LAND merged #5 at {head[:12]}")
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, reviews=[
+        {"id": 1, "state": "APPROVED", "commit_id": head, "user": {"login": "hpo-approver[bot]"}}])
+    rc, out = go(f)
+    res["land: one approving review per head: a head the approver App already approved is not reviewed again"] = (
+        rc == 0 and not [w for w in f.writes if w[1] == "pulls/5/reviews"]
+        and out[-1].startswith("SELFTEST-ABSORB LAND merged"))
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, writes={("PUT", "/merge"): 405})
+    rc, out = go(f)
+    res["land: a merge the ruleset refuses (required checks still running) is PENDING, green, and the head held"] = (
+        rc == 0 and out[-1] == f"SELFTEST-ABSORB LAND pending #5 at {head[:12]}: merge HTTP 405"
+        and f.ran("app_push") == 0)
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, writes={("PUT", "/merge"): 500})
+    rc, out = go(f)
+    res["land: any other merge refusal is red"] = rc == 1 and out[-1].startswith("SELFTEST-ABSORB LAND merge-refused #5")
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, writes={("POST", "/reviews"): 422})
+    rc, out = go(f)
+    res["land: a refused review is red and nothing is merged"] = (
+        rc == 1 and not [w for w in f.writes if w[1].endswith("/merge")]
+        and out[-1].startswith("SELFTEST-ABSORB LAND review-refused #5"))
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good)
+    rc, out = go(f, approver=False)
+    res["land: no approver identity: no review, no merge attempt, the pull request keeps the manual review"] = (
+        rc == 0 and not f.writes
+        and out[-1] == f"SELFTEST-ABSORB LAND review-manual #5 at {head[:12]}: no approver token")
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, head_table='{"steps": {"x": {}, "y": {}}}',
+                 reviews=[{"id": 8, "state": "APPROVED", "commit_id": "0" * 40,
+                           "user": {"login": "hpo-approver[bot]"}}])
+    rc, out = go(f)
+    dismissed = [w for w in f.writes if w[1] == "pulls/5/reviews/8/dismissals"]
+    res["land: a head verify refuses is never approved or merged: the approver App's approvals are dismissed, the "
+        "table re-absorbed and pushed, the pull request re-bodied at the new head"] = (
+        rc == 0 and any("VERIFY-REFUSED" in ln for ln in out) and len(dismissed) == 1 and dismissed[0][0] == "PUT"
+        and not [w for w in f.writes if w[1].endswith("/merge") or w[1] == "pulls/5/reviews"]
+        and f.ran("app_push") == 1 and [w[0] for w in f.writes if w[1] == "pulls/5"] == ["PATCH"]
+        and out[-1] == f"SELFTEST-ABSORB LAND updated #5 at {'9' * 12}")
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, files=one + [{"filename": "x.py", "status": "added"}])
+    rc, out = go(f)
+    res["land: a head the guard refuses is not verified, approved or merged"] = (
+        any(ln.startswith("SELFTEST-ABSORB REFUSED #5 ") for ln in out) and f.ran(" grows ") == 0
+        and not [w for w in f.writes if w[1].endswith("/merge") or w[1] == "pulls/5/reviews"])
+    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=pr(user={"login": "someone", "type": "User", "id": 3}),
+                 reviews=[{"id": 8, "state": "APPROVED", "commit_id": head, "user": {"login": "hpo-approver[bot]"}}])
+    rc, out = go(f)
+    res["land: a pull request on the standing ref by another author is refused before any write: no dismissal, "
+        "no re-absorb, no push to its branch, no re-body, no merge (red)"] = (
+        rc == 1 and not f.writes and f.ran("app_push") == 0 and f.ran("ci.yml/runs") == 0
+        and out == [f"SELFTEST-ABSORB LAND foreign #5: authored by 'someone', not dismissed, pushed or re-bodied"])
+    f = LandFake(defect, [DEFECT, GREEN], pr=None)
+    rc, out = go(f)
+    create = [w for w in f.writes if w[1] == "pulls"]
+    res["land: no open pull request and a red run: the table pushed as the standing ref and the pull request opened "
+        "from it into main as the author App, its body naming the pushed head"] = (
+        rc == 0 and f.ran("app_push") == 1 and len(create) == 1 and create[0][0] == "POST"
+        and create[0][2]["head"] == STANDING and create[0][2]["base"] == "main"
+        and f"`{'9' * 40}`" in create[0][2]["body"]
+        and all(f"@{author_h}" in c for c in f.calls if c[0] == "curl")
+        and out[-1] == f"SELFTEST-ABSORB LAND opened #77 at {'9' * 12}")
+    f = LandFake({GREEN[0]: ("success", False), DEFECT[0]: ("failure", False)}, [GREEN, DEFECT], pr=None)
+    rc, out = go(f)
+    res["land null (green run 44379511133): nothing open, nothing owed: no push, no write, clean, rc 0"] = (
+        rc == 0 and not f.writes and f.ran("app_push") == 0 and out[-1] == "SELFTEST-ABSORB LAND clean")
+    f = LandFake(defect, [DEFECT, GREEN], pr=None, added=(0, 0), remain=2)
+    rc, out = go(f)
+    res["land: a refusal absorb cannot repair is RECORD-OWED, rc 4, and opens nothing"] = (
+        rc == 4 and not f.writes and out[-1] == "SELFTEST-ABSORB LAND record-owed")
+    f = LandFake(defect, [DEFECT, GREEN], pr=None, push_rc=1)
+    rc, out = go(f)
+    res["land: a refused push opens nothing and is red"] = (
+        rc == 1 and not f.writes and out[-1] == "SELFTEST-ABSORB LAND push-refused")
+    f = LandFake(defect, [DEFECT, GREEN], pr=None, gh_rc=1)
+    rc, out = go(f)
+    res["land: an unreadable API is UNREADABLE, rc 2, and writes nothing"] = rc == 2 and not f.writes
+    body = mod.pr_body(head, 738, 7, DEFECT[0])
+    res["the body names the head, the runs and the review's command, and closes nothing"] = (
+        f"`{head}`" in body and DEFECT[0] in body and f"selftest_absorb.py verify --repo-dir . --head {head}" in body
+        and not re.search(r"(?i)\b(close[sd]?|fix(e[sd])?|resolve[sd]?)\s+#\d", body))
+    return res
+
+
+def code_owners(text: str, path: str) -> list[str]:
+    """The owners GitHub's last-matching CODEOWNERS line gives `path` (tools/pr/app_approve.sh's matcher, for
+    the anchored directory and file patterns that file uses; a wildcard is matched with fnmatch)."""
+    import fnmatch
+    got: list[str] = []
+    for line in text.splitlines():
+        words = line.split("#", 1)[0].split()
+        if not words:
+            continue
+        pat, p_ = words[0], words[0].strip("/")
+        if any(ch in p_ for ch in "*?["):
+            hit = fnmatch.fnmatch(path, p_) or fnmatch.fnmatch(path, p_ + "/*")
+        elif pat.startswith("/") or "/" in p_:
+            hit = path == p_ or path.startswith(p_ + "/")
+        else:
+            hit = p_ in path.split("/")
+        if hit:
+            got = words[1:]
+    return got
+
+
+LAND_WORKFLOW = ".github/workflows/selftest-absorb.yml"
+LAND_ON = ('on:\n  workflow_run:\n    workflows: ["CI"]\n    types: [completed]\n'
+           f'    branches: [main, {STANDING}]\n  workflow_dispatch:\n\npermissions: {{}}\n')
+LAND_PERMS = "    permissions:\n      actions: read\n      contents: read\n      pull-requests: read\n    steps:\n"
+LAND_CALL = ('python3 -I tools/audit/seat/selftest_absorb.py land --repo "$REPO" --repo-dir . \\\n'
+             '            --work "$RUNNER_TEMP/selftest-absorb" --author-header "$A/token.h" "${approver[@]}" \\\n'
+             '            | tee "$RUNNER_TEMP/land.txt" || rc=$?\n')
+LAND_SECRETS = {"HPO_RECORD_PEM", "HPO_RECORD_APPID", "HPO_APPROVER_PEM", "HPO_APPROVER_APPID"}
+
+
+def workflow_defects(text: str) -> list[str]:
+    """What the job's wiring misses: main's copy on CI's completion, the record-writer environment, a read-only
+    GITHUB_TOKEN, app_mint.sh's one mint for both Apps, this program's land call, and its exit as the job's."""
+    jobs = text.split("\njobs:", 1)[-1]
+    out = [why for why, ok in (
+        ("triggers or top-level permissions", LAND_ON in text),
+        ("main's ref guard", "      github.ref == 'refs/heads/main'\n" in jobs),
+        ("the record-writer environment", "    environment: record-writer\n" in jobs),
+        ("the read-only job permissions", jobs.count("    permissions:\n") == 1 and LAND_PERMS in jobs),
+        ("main's checkout, no credential left", "          ref: main\n" in jobs
+         and "          persist-credentials: false\n" in jobs and "ref: ${{" not in jobs),
+        ("app_mint.sh's mint, caller-trapped, for both Apps", ". tools/pr/app_mint.sh\n" in jobs
+         and "MINT_TRAP=caller" in jobs and "trap cleanup EXIT\n" in jobs
+         and "MINT_ID=hpo-approver mint_identity\n" in jobs and "PRIV=$d mint_cleanup" in jobs),
+        ("the land call", LAND_CALL in jobs),
+        ("the program's exit as the step's", jobs.rstrip().endswith('exit "$rc"')),
+        ("a trigger payload field but the event's name reaches the job",
+         not re.search(r"github\.event\.(?!workflow_run\.event\b|name\b)", jobs.replace("github.event_name", ""))),
+        ("the secrets read", set(re.findall(r"secrets\.([A-Z_]+)", text)) == LAND_SECRETS)) if not ok]
+    return out
+
+
+def workflow_cases(path: Path) -> dict[str, bool]:
+    text = path.read_text() if path.is_file() else ""
+    plants = {
+        "a pull request's head checked out": text.replace("          ref: main\n",
+                                                          "          ref: ${{ github.event.workflow_run.head_sha }}\n", 1),
+        "a write grant": text.replace("      contents: read\n", "      contents: write\n", 1),
+        "no ref guard": text.replace("      github.ref == 'refs/heads/main'\n      && ", "      ", 1),
+        "a second mint routine": text.replace(". tools/pr/app_mint.sh\n", ". ./my_mint.sh\n", 1),
+        "the exit swallowed": text.replace('          exit "$rc"\n', "          exit 0\n", 1),
+        "the approver unminted": text.replace("MINT_ID=hpo-approver mint_identity", "mint_identity", 1),
+        "a push event": text.replace("  workflow_dispatch:\n", "  workflow_dispatch:\n  push:\n", 1),
+        "a payload field in a step": text.replace("          REPO: ${{ github.repository }}\n",
+                                                  "          REPO: ${{ github.repository }}\n"
+                                                  "          BR: ${{ github.event.workflow_run.head_branch }}\n", 1),
+    }
+    missed = sorted(k for k, t in plants.items() if t == text or not workflow_defects(t))
+    if workflow_defects(text) or missed:
+        print(f"    {LAND_WORKFLOW}: defects {workflow_defects(text)}, plants read clean {missed}")
+    return {f"{LAND_WORKFLOW}: main's copy on CI's completion, record-writer's Apps through app_mint.sh, a read-only "
+            "GITHUB_TOKEN, the land call's exit the job's; each plant reads as a defect":
+            bool(text) and not workflow_defects(text) and not missed}
+
+
+def body_contract(body: str, head: str) -> int | None:
+    """`policy_lint.mjs --pr-body` over `body`, the table the diff's one path (None: no node to run it)."""
+    import os
+    root = Path(__file__).resolve().parents[3]
+    if not shutil.which("node"):
+        return None
+    d = Path(tempfile.mkdtemp())
+    (d / "body.md").write_text(body)
+    (d / "paths.txt").write_text(TABLE + "\n")
+    env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_TOKEN", "GH_TOKEN")}
+    r = subprocess.run(["node", str(root / "tools/policy/policy_lint.mjs"), "--pr-body", str(d / "body.md"),
+                        "--head", head, "--title", TITLE, "--paths-file", str(d / "paths.txt"),
+                        "--existing-file", str(d / "paths.txt"), "--author", "hpo-author[bot]",
+                        "--required-file", os.devnull], capture_output=True, text=True, env=env, cwd=root)
+    shutil.rmtree(d, ignore_errors=True)
+    if r.returncode:
+        print(r.stdout[-3000:] + r.stderr[-2000:], file=sys.stderr)
+    return r.returncode
+
+
 def cases(mod) -> dict[str, bool]:
     res = {}
     tmp = Path(tempfile.mkdtemp())
@@ -562,6 +1054,7 @@ def cases(mod) -> dict[str, bool]:
         and f"\n  {JOB.split(' / ')[1]}:\n" in wf)
     res["app_push.sh force-pushes the standing ref this file names"] = (
         f"STANDING_ABSORB={STANDING}\n" in (root / "tools/pr/app_push.sh").read_text())
+    res.update(land_cases(mod, tmp))
     shutil.rmtree(tmp, ignore_errors=True)
     return res
 
@@ -609,6 +1102,66 @@ MUTANTS = {
                                "verify: a regeneration that reads CLEAN (absorbs nothing) is VERIFY-REFUSED, naming it"),
     "clean_absorbs": ('    if newest[2] == "clean":\n', '    if newest[2] == "never":\n',
                       "null (green run 44379511133): CLEAN, rc 0; no download, clone, absorb or push"),
+    # The table pull request's job (owner ruling 2026-11-29, D2): the guard, the hold, the review, the merge.
+    "guard_any_author": ('    if (user.get("login"), user.get("type"), user.get("id")) != (AUTHOR, "Bot", AUTHOR_ID):',
+                         "    if False:", "the guard refuses another author (a bot of another id)"),
+    "guard_any_branch": ('(base.get("repo") or {}).get("full_name")) != (STANDING, "main", repo, repo):',
+                         '(base.get("repo") or {}).get("full_name")) == (STANDING, "x", repo, repo):',
+                         "the guard refuses a fork's branch of the same name"),
+    "guard_open_any": ('    if pr.get("state") != "open":', "    if False:", "the guard refuses a closed pull request"),
+    "guard_conflict_ok": ('    if pr.get("mergeable") is False:', "    if False:", "the guard refuses a conflict with main"),
+    "guard_any_files": ('f.get("previous_filename")) for f in files] != \\\n', 'f.get("previous_filename")) for f in files][:1] != \\\n',
+                        "the guard refuses a second file beside the table"),
+    "guard_any_status": ('            [(TABLE, "modified", None)]:', '            [(TABLE, f.get("status"), None) for f in files[:1]]:',
+                         "the guard refuses the table deleted"),
+    "land_unguarded": ("            why = automerge_refusals(pr, p.gh(", "            why = [] and automerge_refusals(pr, p.gh(",
+                       "land: a head the guard refuses is not verified, approved or merged"),
+    "land_unverified": ("                if vrc:\n                    why = [vlines[0]]", "                if False:\n                    why = [vlines[0]]",
+                        "land: a head verify refuses is never approved or merged: the approver App's approvals are "
+                        "dismissed, the table re-absorbed and pushed, the pull request re-bodied at the new head"),
+    "land_no_hold": ("                rc, word = merge_open(p, author, approver, num, head)\n                return rc,",
+                     "                rc, word = merge_open(p, author, approver, num, head)\n                if False: return rc,",
+                     "land: an open table pull request the guard and verify pass is approved by the approver App at "
+                     "its head and merged by the author App pinned to it; nothing is re-absorbed or pushed"),
+    "review_every_pass": ('    if not any(r.get("commit_id") == head for r in approvals(p, num)):', "    if True:",
+                          "land: one approving review per head: a head the approver App already approved is not "
+                          "reviewed again"),
+    "review_as_author": ('        code, _ = write(p, approver, "POST", f"pulls/{num}/reviews", {',
+                         '        code, _ = write(p, author, "POST", f"pulls/{num}/reviews", {',
+                         "land: an open table pull request the guard and verify pass is approved by the approver App at "
+                         "its head and merged by the author App pinned to it; nothing is re-absorbed or pushed"),
+    "review_refusal_ignored": ("        if not 200 <= code < 300:\n            return 1, f\"review-refused",
+                               "        if False:\n            return 1, f\"review-refused",
+                               "land: a refused review is red and nothing is merged"),
+    "merge_unpinned": ('{"sha": head, "merge_method": "merge"}', '{"merge_method": "merge"}',
+                       "land: an open table pull request the guard and verify pass is approved by the approver App at "
+                       "its head and merged by the author App pinned to it; nothing is re-absorbed or pushed"),
+    "pending_is_red": ("    if code in (405, 409):", "    if code in (409,):",
+                       "land: a merge the ruleset refuses (required checks still running) is PENDING, green, and the "
+                       "head held"),
+    "any_refusal_pending": ("    if code in (405, 409):", "    if code != 200:", "land: any other merge refusal is red"),
+    "no_approver_merges": ("    if approver is None:\n        return 0,", "    if approver is None and False:\n        return 0,",
+                           "land: no approver identity: no review, no merge attempt, the pull request keeps the manual "
+                           "review"),
+    "no_dismissal": ('            for r in approvals(p, num):\n                write(', '            for r in []:\n                write(',
+                     "land: a head verify refuses is never approved or merged: the approver App's approvals are "
+                     "dismissed, the table re-absorbed and pushed, the pull request re-bodied at the new head"),
+    "foreign_written": ('        if num and (pr.get("user") or {}).get("id") != AUTHOR_ID:', "        if False:",
+                        "land: a pull request on the standing ref by another author is refused before any write: no "
+                        "dismissal, no re-absorb, no push to its branch, no re-body, no merge (red)"),
+    "approve_any_head": ('any(r.get("commit_id") == head for r in approvals', 'any(True for r in approvals',
+                         "land: an approval at an older head is not one at this head: the approver App reviews the live "
+                         "head, then the merge"),
+    "write_tempdir_leaked": ("    finally:\n        shutil.rmtree(d, ignore_errors=True)\n\n\ndef approvals",
+                             "    finally:\n        pass\n\n\ndef approvals",
+                             "land: each write's payload directory is removed once the write returns"),
+    "standing_unfetched": ('                p.git("-C", str(p.repo_dir), "fetch", "-q", "origin", f"+refs/heads/{STANDING}',
+                           '                0 and p.git("-C", str(p.repo_dir), "fetch", "-q", "origin", f"+refs/heads/{STANDING}',
+                           "land: the standing ref is fetched before verify reads the head (else verify cannot resolve it)"),
+    "push_refusal_opens": ('    if not any(re.match(r"SELFTEST-ABSORB (pushed|unchanged) ", ln) for ln in blines):',
+                           "    if False:", "land: a refused push opens nothing and is red"),
+    "record_owed_opens": ("    if brc != 1:", "    if brc not in (1, 4):",
+                          "land: a refusal absorb cannot repair is RECORD-OWED, rc 4, and opens nothing"),
 }
 
 
@@ -669,6 +1222,17 @@ def self_test() -> int:
         shutil.rmtree(d, ignore_errors=True)
         return mod
     res = cases(sys.modules[__name__])
+    # Once, not per mutant: no mutant edits the body, and node takes about a second per run.
+    res["the body passes policy_lint.mjs's own body contract at its head, the table its one path"] = (
+        body_contract(pr_body("9" * 40, 738, 7, DEFECT[0]), "9" * 40) == 0)
+    root = path.parents[3]
+    owners = (root / ".github/CODEOWNERS").read_text()
+    res["CODEOWNERS (D1): the table alone is unowned, the rest of /tools/ci/ stays owned; null: without the "
+        "exemption line the table is owned"] = (
+        code_owners(owners, TABLE) == [] and code_owners(owners, "tools/ci/gate.py") == ["@tvofi"]
+        and code_owners(owners, TABLE + ".bak") == ["@tvofi"]
+        and code_owners(owners.replace(f"\n/{TABLE}\n", "\n", 1), TABLE) == ["@tvofi"])
+    res.update(workflow_cases(root / LAND_WORKFLOW))
     failed = 0
     for name, ok in res.items():
         print(f"  {'ok  ' if ok else 'FAIL'} {name}")
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 7414a24a17..07e25b485a 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -10445,19 +10445,46 @@
   "selftest-absorb": {
    "run_sha": "5da184dd54cb73a918555ff17e77f723cddb3c5332b9deea5d61fd184abf3bef",
    "files": [
+    ".github/CODEOWNERS",
     ".github/workflows/governance.yml",
+    ".github/workflows/selftest-absorb.yml",
+    ".github/workflows/tests.yml",
+    "custom_components/heatpump_optimizer/services.yaml",
+    "dev/governance/config/corpus_excluded.json",
+    "dev/governance/config/policy_budgets.json",
+    "tests/card_drift.mjs",
+    "tests/closures.json",
+    "tests/layout.json",
+    "tests/structure_budgets.json",
     "tools/audit/seat/selftest_absorb.py",
     "tools/ci/selftest_scope.py",
+    "tools/policy/brief_lint.mjs",
+    "tools/policy/counts.mjs",
+    "tools/policy/dependabot_contract.mjs",
+    "tools/policy/legacy_control_files.json",
+    "tools/policy/policy_lint.mjs",
+    "tools/policy/render_md.mjs",
+    "tools/policy/vendor/markdown-it.min.js",
     "tools/pr/app_push.sh"
    ],
    "probes": [
     ".",
+    "dev/governance/dimensions",
+    "package.json",
     "tools",
     "tools/audit",
-    "tools/audit/seat"
+    "tools/audit/seat",
+    "tools/package.json",
+    "tools/policy",
+    "tools/policy/fixtures",
+    "tools/policy/package.json",
+    "tools/policy/vendor",
+    "tools/policy/vendor/package.json"
    ],
-   "dirs": [],
-   "index": false,
+   "dirs": [
+    "dev/governance/dimensions"
+   ],
+   "index": true,
    "objects": false,
    "git": []
   },
diff --git a/tools/ci/selftest_scope.py b/tools/ci/selftest_scope.py
index 8094c883f3..2dbefde6ca 100644
--- a/tools/ci/selftest_scope.py
+++ b/tools/ci/selftest_scope.py
@@ -67,12 +67,15 @@ this head's, printing every read it adds and then the refusals `drift` still
 makes of the sources' own steps. A table that already holds them is left
 byte-identical. Two callers run it. Main's drift step, `check --absorb-out`:
 a refusal the absorbed table repairs is a note (`ABSORB OWED`), not a red,
-and the absorbed table is the `selftest-absorbed` artifact. The beatd row
-`selftest-absorb` (tools/audit/seat/selftest_absorb.py), the actor that
-commits it: the `selftest-closures` artifacts of main's red or owed runs,
-absorbed at main's tip, force-pushed as the one standing ref
-handoff/selftest-absorb. `grows` is that pull request's review: the new table
-covers every read of the old (dev/governance/roles/fix-review.md).
+and the absorbed table is the `selftest-absorbed` artifact. The
+selftest-absorb workflow (tools/audit/seat/selftest_absorb.py `land`,
+.github/workflows/selftest-absorb.yml), the actor that commits it: the
+`selftest-closures` artifacts of main's red or owed runs, absorbed at main's
+tip, force-pushed as the one standing ref handoff/selftest-absorb, and the
+table-only pull request merged on its guard and review (owner ruling
+2026-11-29: this table alone is outside code ownership). `grows` is that
+review: the new table covers every read of the old
+(dev/governance/roles/fix-review.md).
 THE SEAT'S HALF, `precheck`: before a handoff, the gated steps whose own
 script the diff changes are traced as `record` traces them and graded by
 `drift`, the check no pull-request run makes (tools/pr/ci_predict.py's
diff --git a/tools/pr/app_mint.sh b/tools/pr/app_mint.sh
index f7a42abee8..3f7b0ecdb1 100644
--- a/tools/pr/app_mint.sh
+++ b/tools/pr/app_mint.sh
@@ -5,8 +5,10 @@
 # no `set`, no exit of its own. The sourcing script defines `die` (a function
 # that exits) and `ACCEPT` and `API` before it calls anything here.
 #
-#   mint_identity            reads $HPO_IDENTITY_DIR/hpo-author.{appid.txt,pem}
-#                            (default directory ~/.zcode); sets MINT_APPID and
+#   mint_identity            reads $HPO_IDENTITY_DIR/$MINT_ID.{appid.txt,pem}
+#                            (default directory ~/.zcode, default MINT_ID
+#                            hpo-author; .github/workflows/selftest-absorb.yml
+#                            mints hpo-approver too); sets MINT_APPID and
 #                            MINT_KEY. Fails closed, before any call, when the id
 #                            file is not digits only or the key is missing.
 #   mint_token <owner/repo>  makes the mode-700 private directory PRIV, writes the
@@ -28,9 +30,9 @@ mint_cleanup() {
 }
 
 mint_identity() {
-  local idir="${HPO_IDENTITY_DIR:-$HOME/.zcode}"
-  local appid_f="$idir/hpo-author.appid.txt"
-  MINT_KEY="$idir/hpo-author.pem"
+  local idir="${HPO_IDENTITY_DIR:-$HOME/.zcode}" id="${MINT_ID:-hpo-author}"
+  local appid_f="$idir/$id.appid.txt"
+  MINT_KEY="$idir/$id.pem"
   [ -s "$appid_f" ] || die "App id file missing or empty: $appid_f (fail closed)"
   [ -s "$MINT_KEY" ] || die "App private key missing or empty: $MINT_KEY (fail closed)"
   MINT_APPID=$(cat "$appid_f")

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
