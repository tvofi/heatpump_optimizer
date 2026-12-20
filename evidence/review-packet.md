# Review packet #4775
head: 341252a478a1eb46daeecc3949f86c8e763d0965
base: b29766d502e072e96fafb72f09778f3cc04d7bbe

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=156221627137 success
arch-score / arch-score id=156239219237 success
budget-raise-gate / budget-raise-gate id=156239237335 success
cancel-superseded id=156239253736 success
codeql id=156239218449 skipped
codeql / Analyze (actions) id=156221521630 success
codeql / Analyze (javascript-typescript) id=156221521665 success
codeql / Analyze (python) id=156221521715 success
gate id=156239218396 success
governance id=156239267758 skipped
governance / env-matrix id=156221521842 success
governance / instrument-self-tests id=156221521871 success
governance / policy-docs id=156221521850 success
governance / record id=156221523318 skipped
governance / wave-script id=156221521806 success
hassfest id=156239246117 skipped
hassfest / hassfest id=156221521565 success
kernel-points id=156239259425 skipped
pr-contract id=156239219277 skipped
pr-contract / pr-contract id=156238001434 success
prelude id=156239218021 success
sweep-self id=156239678812 skipped
tests id=156239238551 skipped
tests / arch-instrument id=156221954880 success
tests / briefs id=156221521776 success
tests / browser id=156221954818 success
tests / ci-ratchet id=156238002021 skipped
tests / claims-autofix id=156227227499 skipped
tests / closure-scope id=156221521670 success
tests / closures id=156221954869 success
tests / closures-autofix id=156238002865 skipped
tests / coverage id=156221954865 success
tests / coverage-ratchet id=156222305648 success
tests / fast (3.14, 1/3) id=156221954995 success
tests / fast (3.14, 2/3) id=156221954828 success
tests / fast (3.14, 3/3) id=156221954842 success
tests / graders-head-copy id=156222305585 success
tests / lane-proofs id=156227225603 success
tests / mutation id=156221521684 success
tests / mutation-autofix id=156222128665 skipped
tests / mutation-pins id=156222128002 skipped
tests / nightly-ha id=156221956962 skipped
tests / nightly-status id=156221521734 failure
tests / replay id=156221957734 skipped
tests / typing id=156221954899 success
validate id=156239218911 skipped
validate / validate-hacs id=156221521518 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4775's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item c9edbb61: dismissed:recorded in the term's `builder` field of the record, which the round-12 evaluator reads
NOTE body item 0756b15d: dismissed:the seat terms and the rule agree that an unowed red is not answered; the brief's request is recorded here for the orchestrator
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/check_scopes.py --self-test --repo .
             `tools/audit/check_scopes.py` is in the tree at this head
  ok         python3 -I tools/ci/selftest_scope.py select --base $(git merge-base origin/main HEAD) --head HEAD
             `tools/ci/selftest_scope.py` is in the tree at this head
  ok         python3 tools/audit/regret_oracle.py grid --repo . --jobs 2
             `tools/audit/regret_oracle.py` is in the tree at this head
  ok         python3 tools/audit/product_reads.py generality --ledger dev/audit/rounds/round11/product-reads/generality.tsv --repo . --jobs 1
             `tools/audit/product_reads.py` is in the tree at this head
  ok         python3 tools/audit/check_scopes.py --repo . --ref b29766d502 --population
             `tools/audit/check_scopes.py` is in the tree at this head
  ok         python3 tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 1
             `tools/audit/product_reads.py` is in the tree at this head
  ok         python3 tools/audit/seat/flow_metrics.py --repo . --window 2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json --prefix R11-
             `tools/audit/seat/flow_metrics.py` is in the tree at this head
  ok         python3 tools/audit/seat/review_strength.py --repo . --window r11=2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json
             `tools/audit/seat/review_strength.py` is in the tree at this head
  ok         python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 11
             `tools/audit/seat/round_metrics.py` is in the tree at this head
  ok         python3 tools/audit/machinery_ratchet.py --measure --repo . --head b29766d502 --window 633
             `tools/audit/machinery_ratchet.py` is in the tree at this head
  unverified git rev-list --first-parent --merges --count v10.0.0..b29766d502
             `git rev-list` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git tag --contains v10.0.0 --merged b29766d502 -l 'v*' | grep -vx v10.0.0 | wc -l
             `git tag` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git show b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json
             `git show` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 10 resolved, 3 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/yardstick/round11/OBJECTIVE.json b/dev/audit/yardstick/round11/OBJECTIVE.json
new file mode 100644
index 0000000000..ce9138cbaa
--- /dev/null
+++ b/dev/audit/yardstick/round11/OBJECTIVE.json
@@ -0,0 +1,136 @@
+{
+ "_rule": "Round 11's objective record, decision 0018 section 6: per term of dev/audit/config/objective.json either a `value` with the `enumerator`, a command on a tracked script, that printed it, or `no_read` with `would_read` and `builder`. A `by_hand` or `beside` block is no value: it is a figure 0018 sets beside a term or reads by hand, carried for the evaluator to re-read and never graded as the term. Written by a record seat (topic r11-objective-record) before round 11's closeout stamp, so the window is open at its upper end: every command was run by that seat at the shas named here, and none of round 10's figures is carried.",
+ "round": 11,
+ "window": {
+  "from": "v10.0.0",
+  "from_sha": "13cbe48de4236b7979c754640cc5b1a099ef7475",
+  "from_time": "2026-11-15T05:22:47Z",
+  "until": "origin/main",
+  "until_sha": "b29766d502e072e96fafb72f09778f3cc04d7bbe",
+  "until_time": "2026-12-20T07:36:57Z",
+  "why": "0018 section 2: the window of round N runs from the previous closeout stamp to its own (decision 0016). Round 10 closed at v10.0.0 (its stamp subject reads `v10.0.0: stamp Round 10 closeout`); round 11 has no closeout stamp at the measured tip (no tag v11.0.0), so the window ends at the origin/main commit measured, by its committer time. Counts by merge use the 633 first-parent merges of v10.0.0..b29766d502 (731 first-parent commits, 98 of them not merges); `round_metrics.py --round 11` reads its own window to the time it ran, which at an unmoved origin/main holds the same 633 merges."
+ },
+ "roster": {
+  "ref": "b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json",
+  "groups": 363,
+  "why": "the tip of handoff/audit-r11-roster when read; every roster-derived figure here was read at this sha, never at a moving ref"
+ },
+ "tree": "e02e84f7ba32d3fb26501e797cad9355e9fc1893",
+ "terms": {
+  "regret": {
+   "value": 0.0384,
+   "enumerator": "python3 tools/audit/regret_oracle.py grid --repo . --jobs 2",
+   "counts": "RESULT read=regret universe=40 examined=40 value=0.0384; MEAN regret=0.0384 2se=0.0432 floor=0.0000 gap=0.0000 over 40 cells, plant-error 1.0, 1 day(s)",
+   "note": "the grid read over the default plane (price-weather) at the defaults --plant-error 1.0 --days 1; `band` prints undecided because thresholds.band_model_gap is null. The per-install read (`regret_oracle.py installs --bundle LABEL=PATH`) needs a hpo-debug/1 bundle, and none is in the tree, so it was not run"
+  },
+  "operation": {
+   "no_read": "its enumerator refuses its own ledger: `python3 tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 1` exits 2 with `REFUSE: dev/audit/rounds/round11/product-reads/operation.tsv:3: 'write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle' is no item of this universe as printed`; the seed ledger keys a cell by file and line, and production moved those lines after the ledger was cut (a7a8412938, R11-READS-RESIDUE)",
+   "would_read": "the same command over a ledger re-cut to the items `python3 tools/audit/enumerate.py d16-writes --cells` prints at the measured tree",
+   "builder": "unassigned: no group of the roster read here owns the ledger's re-cut; the last cut was R11-READS-RESIDUE"
+  },
+  "generality": {
+   "value": {
+    "universe": 27719,
+    "examined": 3,
+    "levels": 3,
+    "pairs": 0,
+    "reached_only": 3
+   },
+   "enumerator": "python3 tools/audit/product_reads.py generality --ledger dev/audit/rounds/round11/product-reads/generality.tsv --repo . --jobs 1",
+   "counts": "RESULT read=generality universe=27719 examined=3 levels=3 pairs=0 reached-only=3",
+   "note": "the read counts a ledger row only on a witness it produced; the seed ledger is the whole examined set",
+   "beside": {
+    "denominator": {
+     "levels": 236,
+     "pairs": 27477,
+     "no_read_axes": 0
+    },
+    "command": "python3 tools/audit/check_scopes.py --repo . --ref b29766d502 --population"
+   }
+  },
+  "unowned": {
+   "no_read": "0018 section 2 names no enumerator: read off `escapes` once it records its owner, and `escapes` has no read for round 11 (below)",
+   "would_read": "the escapes record with found-by and owning dimension over round 11's window: the `none`-owner rows of a round-11 ledger read by escapes.py",
+   "builder": "unassigned: no round-11 escapes ledger exists and no group of the roster read here owns one"
+  },
+  "escapes": {
+   "no_read": "round 11 kept no escapes ledger: dev/audit/rounds/round11/ has no objective/ directory, and dev/audit/rounds/round11/evaluation/escapes_hand.tsv ledgers round 10's window over the round-10 roster (its header pins cbd6d9185166:dev/programme/rosters/wave-r10-groups.json), so it reads no figure of this window",
+   "would_read": "`python3 dev/audit/rounds/round11/evaluation/escapes.py --repo . --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json --ref b29766d502 --ledger <a round-11 ledger>`, the ledger one row per candidate that script selects, with found-by and owner",
+   "builder": "unassigned: no group of the roster read here owns a round-11 escapes ledger",
+   "beside": {
+    "releases_in_window": 54,
+    "releases_command": "git tag --contains v10.0.0 --merged b29766d502 -l 'v*' | grep -vx v10.0.0 | wc -l"
+   }
+  },
+  "injected": {
+   "no_read": "0018 section 2 names no enumerator: no cause recorded per fixing group by the root-cause seat, and no round-11 ledger names one by hand",
+   "would_read": "the cause named on each fixing group, recorded by the root-cause seat, over production merges in this window and the previous",
+   "builder": "unassigned: no group of the roster read here records a cause per fixing group",
+   "beside": {
+    "production_merges_in_window": 181,
+    "command": "python3 tools/audit/machinery_ratchet.py --measure --repo . --head b29766d502 --window 633"
+   }
+  },
+  "product_green": {
+   "no_read": "its enumerator prints `product_green unread (16 of 38 concluded runs have no job listing: a partial ledger is no read)`: `round_metrics.py produce` stops at `ghapi.ApiError: repos/tvofi/heatpump_optimizer/actions/runs/49470039378/jobs: HTTP 502 Server Error`, the same run's job listing on each of three passes, so the ledger stays partial",
+   "would_read": "`round_metrics.py report --round 11` line product_green once `produce` lists the jobs of every concluded run of the window",
+   "builder": "unassigned: `produce` aborts the whole pass on one run's failed job listing; no group of the roster read here owns that",
+   "built": "tools/audit/seat/round_metrics.py `product_green`",
+   "enumerator_run": "python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 11 (after `round_metrics.py produce --dir <produced> --repo . --gh-repo tvofi/heatpump_optimizer --roster-ref b175b825ac35ef0d0cc16c1a93a6f998ec698eff`; GitHub reads only)"
+  },
+  "coverage": {
+   "no_read": "no finder report row carries examined over universe, and no tracked command prints a step's share",
+   "would_read": "the per-step universe and examined count in each dimension's reports, each universe printed by a named command",
+   "builder": "unassigned: no group of the roster read here builds the read"
+  },
+  "unexamined": {
+   "value": {
+    "count": 175,
+    "of": 181,
+    "share": 0.97
+   },
+   "enumerator": "python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 11 (after `round_metrics.py produce --dir <produced> --repo . --gh-repo tvofi/heatpump_optimizer --roster-ref b175b825ac35ef0d0cc16c1a93a6f998ec698eff`; GitHub reads only)",
+   "counts": "unexamined 175/181 = 97% (production merges in the window no finder baseline of round 11 contains; 1 baselines; by kind architecture 1, bug 1, defect 72, feature 48, fix 3, hotfix 1, no roster group 24, production 18, refactor 2, test 3, unkinded 2)",
+   "beside": {
+    "production_merges_in_window": 181,
+    "command": "python3 tools/audit/machinery_ratchet.py --measure --repo . --head b29766d502 --window 633"
+   }
+  },
+  "first_pass": {
+   "value": {
+    "flow_metrics": 0.5155,
+    "review_strength": 0.548
+   },
+   "enumerator": "python3 tools/audit/seat/flow_metrics.py --repo . --window 2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json --prefix R11-",
+   "second_enumerator": "python3 tools/audit/seat/review_strength.py --repo . --window r11=2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json",
+   "counts": {
+    "flow_metrics": "first-pass yield 83/161 (0.52); merged with no bus verdict 420",
+    "review_strength": "first-pass 97/177; real-catch incidence 61/180 (0.34)"
+   },
+   "note": "0018 names both scripts; they count different populations (merged fix pull requests against reviewed pull requests), so both are carried and neither is chosen; the values are the printed fractions to four places. flow_metrics.py with --fetch printed the same lines"
+  },
+  "lead_time": {
+   "value": {
+    "p50_h": 69.4,
+    "p90_h": 199.9
+   },
+   "enumerator": "python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 11 (after `round_metrics.py produce --dir <produced> --repo . --gh-repo tvofi/heatpump_optimizer --roster-ref b175b825ac35ef0d0cc16c1a93a6f998ec698eff`; GitHub reads only)",
+   "counts": "lead_time production p50 69.4 h p90 199.9 h (n=136 groups; 24 production merges name no roster group; 17 groups entered after their merge)",
+   "beside": {
+    "machinery": "lead_time machinery p50 33.5 h p90 228.3 h (n=138 groups; 199 machinery merges name no roster group; 30 groups entered after their merge)"
+   }
+  },
+  "closure_slip": {
+   "value": 1.2,
+   "enumerator": "python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 11 (after `round_metrics.py produce --dir <produced> --repo . --gh-repo tvofi/heatpump_optimizer --roster-ref b175b825ac35ef0d0cc16c1a93a6f998ec698eff`; GitHub reads only)",
+   "counts": "closure_slip 1.20 days per day (37.30 days later over 31.01 days of plan history after the register, 33 daily samples of 1438 pages; net +26.07 days; 0 pages without a forecast; ceiling unset, undecided; round start to closure 37.0 days (forecast); 12 groups deferred out)",
+   "note": "thresholds.closure_slip_ceiling is null, so the comparison is undecided"
+  },
+  "tokens_per_change": {
+   "no_read": "`round_metrics.py report` prints `tokens unread (no token ledger tokens.tsv; R11-PRE-TOKEN-LEDGER builds it)`: the per-seat refs/heads/tokens/* lines (245 refs at the read) are collected into no ledger",
+   "would_read": "the ledger of every usage field of every seat, keyed by group, role and dimension, over production merges: `token_ledger.py collect` writing the tokens.tsv `round_metrics.py` reads",
+   "builder": "R11-PRE-TOKEN-LEDGER",
+   "built": "tools/audit/seat/token_ledger.py"
+  }
+ }
+}
diff --git a/dev/programme/delivery/4775.md b/dev/programme/delivery/4775.md
new file mode 100644
index 0000000000..ae1934ca01
--- /dev/null
+++ b/dev/programme/delivery/4775.md
@@ -0,0 +1 @@
+- [#4775](https://github.com/tvofi/heatpump_optimizer/pull/4775) — **open**, record: round 11 objective record under decision 0018 (R11-CLOSEOUT-CLEANUP)
diff --git a/tools/audit/check_scopes.py b/tools/audit/check_scopes.py
index 22cb242128..b54cba562e 100644
--- a/tools/audit/check_scopes.py
+++ b/tools/audit/check_scopes.py
@@ -51,7 +51,8 @@ what would read them and who builds it (a group the newest roster at --ref can s
 carry, or a card), no removal on a NO-READ in any spelling, and a card for every unset threshold, owner
 criterion and unowned item, an accepted one only once its value is set. The two records live under
 dev/audit/yardstick/, which scopes.json excludes from every universe: --self-test adds one of each
-to the tree and has coverage pass, and refuse both by name once the exclusion loses the directory.
+to the tree and has coverage pass, and refuse every record there by name once the exclusion loses
+the directory.
 --population prints the install population objective.json lists, read from the sources at --ref:
 one line per axis (levels), then LEVELS, PAIRS (level pairs from two axes) and NO-READ AXES; exit 1
 and `UNREADABLE <axis>: <why>` when a source is missing or an axis yields no level. A `name` axis is
@@ -1321,9 +1322,11 @@ def main():
         # (above) exits 0: the refusal is --round's and reaches the exit code.
         # The two records --round reads are tracked files of the round that
         # writes them: with one of each in the tree the live scopes still cover
-        # it, and an exclusion table without their directory names both. So a
-        # round that follows 0018 section 6 is not refused by coverage.
+        # it, and an exclusion table without their directory names every record
+        # under it, the ones earlier rounds wrote included. So a round that
+        # follows 0018 section 6 is not refused by coverage.
         recs = set(records(11))
+        recs |= {f for f in tree if f.startswith(YARDSTICK)}
         bare_y = copy.deepcopy(scopes)
         bare_y["_coverage_excluded"] = {next(q for q in expand_braces(g) if not q.startswith(YARDSTICK)) if any(q.startswith(YARDSTICK) for q in expand_braces(g)) else g: r
                                         for g, r in scopes.get("_coverage_excluded", {}).items()}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
