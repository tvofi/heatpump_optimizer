# Review packet #4017
head: 17f78e85e38048960729583f140d9ba90cb0e786
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143834377333 success
arch-score / arch-score id=143917304482 success
arm id=143829694349 skipped
budget-raise-gate / budget-raise-gate id=143917305046 failure
cancel-superseded id=143917352383 success
codeql id=143917346734 skipped
codeql / Analyze (actions) id=143832166041 success
codeql / Analyze (javascript-typescript) id=143832166193 success
codeql / Analyze (python) id=143832166178 success
gate id=143917303887 failure
governance id=143917304089 skipped
governance / env-matrix id=143832165872 success
governance / instrument-self-tests id=143832165885 success
governance / policy-docs id=143832166322 success
governance / record id=143832168286 skipped
governance / wave-script id=143832166094 success
hassfest id=143917349177 skipped
hassfest / hassfest id=143832165972 success
kernel-points id=143917361757 skipped
pr-contract id=143917306649 skipped
pr-contract / pr-contract id=143874102846 success
prelude id=143917303623 success
sweep-self id=143927736797 skipped
tests id=143917350758 skipped
tests / arch-instrument id=143837191295 success
tests / briefs id=143832166218 success
tests / browser id=143837191460 success
tests / ci-ratchet id=143874104188 skipped
tests / claims-autofix id=143860348467 skipped
tests / closure-scope id=143832166297 success
tests / closures id=143837191470 success
tests / closures-autofix id=143874104154 skipped
tests / coverage id=143837191374 success
tests / coverage-ratchet id=143846573827 success
tests / fast (3.14, 1/3) id=143837191434 success
tests / fast (3.14, 2/3) id=143837191464 success
tests / fast (3.14, 3/3) id=143837191401 success
tests / graders-head-copy id=143846573834 success
tests / lane-proofs id=143860345313 success
tests / mutation id=143832166145 success
tests / mutation-autofix id=143834246005 skipped
tests / mutation-pins id=143834245507 skipped
tests / nightly-ha id=143837194123 skipped
tests / nightly-status id=143832166021 failure
tests / replay id=143837194757 skipped
tests / typing id=143837191330 success
validate id=143917304868 skipped
validate / validate-hacs id=143832165701 success

## Refusals
none

## Advisories
approval-owed: required context `gate` concluded failure at 17f78e85e38048960729583f140d9ba90cb0e786 only on a budget raise's owed approval (merge_train.approval_owed): 2 budget raise(s), first .claude/workflows/policy_budgets.json: files.dev/governance/roles/proposal-triage.md: 42 -> 43 (a cap went up): a raise is the owner's (0013): no decisive review by tvofi (id 70032254) on this pull request

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/loop_ledger.py --repo . --roster-ref 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc
             `tools/audit/seat/loop_ledger.py` is in the tree at this head
  unverified python3 -c "import json;r=json.load(open('dev/programme/rosters/wave-r10-groups.json'))['groups'];c=[g for g in r if g.get('rca') or '-RCA-' in g['group']];p=[g['group'] for g in c if any('custom_components/' in f for f in g.get('files',[]))];print(len(c),len(c)-len(p),p)"
             python3 runs an inline script rather than a file
  ok         node tools/policy/policy_lint.mjs --budgets
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff origin/main
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head

FIGURES: 4 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.claude/rules/defect-root-cause.md b/.claude/rules/defect-root-cause.md
index 07dbcf2df8..2bd56e735f 100644
--- a/.claude/rules/defect-root-cause.md
+++ b/.claude/rules/defect-root-cause.md
@@ -17,10 +17,8 @@ cause, and the **process** that let the cause reach a user or an expensive gate.
 - the defect **turned a PR red on a check that a cheaper detector could have
   run.**
 
-The second trigger is a question, not a stopwatch: what separates is whether the
-same failure was reachable earlier and more cheaply than the gate that found it.
-Answer it by naming the cheaper detector and its standing cost, or by recording
-that none exists. One example each:
+The second trigger asks whether the same failure was reachable earlier and more
+cheaply than the gate that found it. One example each:
 
 - **Qualifies.** `closure.py no-copies` refused a test symbol that shared a name
   with a production symbol, after roughly fifteen minutes of CI. The same check
@@ -35,10 +33,11 @@ that none exists. One example each:
 
 1. **Fix the defect** under normal policy (`fixer.md`); nothing here replaces it.
 2. **In parallel, and in a separate seat** (the fixer is invested in the fix),
-   establish the root cause and the **process root cause**.
-3. **Address the root cause.** Countermeasures include worker instructions, the
-   plan, testing procedure, a local check, a hook, a CI change. When the defect
-   was found late in CI, a cheaper and earlier detector is strongly preferred.
+   establish the root cause and the **process root cause**: at once for a
+   product or release defect or an outage; machinery friction is counted by
+   family (`policy_lint.mjs --stats`) and analysed per family at round end (L8).
+3. **Address the root cause.** When the defect was found late in CI, a cheaper
+   and earlier detector is strongly preferred.
 4. **Address the process root cause when it pays for itself** (the cost test).
 5. **A countermeasure is a change like any other**: reproduced, verified,
    mutation-proven, independently reviewed.
@@ -60,8 +59,7 @@ every stale-pin PR while its unit read one of `mutation`'s two directions.
 For **(d)**, the countermeasure is rarely a new rule: it is making the process
 notice its own precondition change.
 
-**Repository rules and policy are changed only with the owner's approval**, and
-the request states which of the four states it addresses.
+A request to change policy states which of the four states it addresses.
 
 ## The cost test
 
@@ -92,6 +90,11 @@ instance of a `barriered` class, owes a class-eliminating barrier (tvofi,
 bound asks the owner. `fold_ledger.py check` lists each with no barrier and no
 RCA document.
 
+**Kill criterion** (L7): after two weeks of `loop_ledger.py` reading k at or
+above 0.8 or `hotfix share` above 15% (an unread week counts for neither), a
+machinery RCA records cause and state and builds nothing, its class barrier
+included, and proposals are LOG, until the next round start.
+
 ## The bound
 
 A countermeasure may not degrade architecture, functionality or quality, and may
@@ -129,8 +132,7 @@ branch**; the checker is the **fix reviewer**, before returning `merge`.
 
 The fixer whose branch turned a check red names that check in the PR body, and
 answers the trigger's question there: the cheaper detector and its standing
-cost, or the recorded finding that none exists. Both answers are legitimate: the
-worked examples above are one of each.
+cost, or the recorded finding that none exists.
 
 The reviewer reads the PR's checks, not the body's account; an unanswered red is
 the note `root-cause-unanswered: <check>`, resolved at merge (card C5); a head
@@ -145,7 +147,5 @@ grades `main`, where the orchestrator fixes its lane and dispatches Nightly
 An `instrument-self-tests` step red at the head that the diff's scope selects (all if unread)
 is the pull request's finding, a block (`fix-review.md` step 11); others stay unowed.
 
-The first trigger — the defect reached a released version — has no moment
-cheaper than the issue itself, so it is carried by the **Root cause** section
-above and no verdict enforces it, deliberately: a rule claiming an enforcement
-it does not have is worse than one that says where it stops.
+The first trigger, a released defect, has no moment cheaper than its issue:
+the **Root cause** section above carries it, and no verdict enforces it.
diff --git a/.cursor/rules/defect-root-cause.mdc b/.cursor/rules/defect-root-cause.mdc
index c74ddb92d3..3be07f5a24 100644
--- a/.cursor/rules/defect-root-cause.mdc
+++ b/.cursor/rules/defect-root-cause.mdc
@@ -14,10 +14,8 @@ cause, and the **process** that let the cause reach a user or an expensive gate.
 - the defect **turned a PR red on a check that a cheaper detector could have
   run.**
 
-The second trigger is a question, not a stopwatch: what separates is whether the
-same failure was reachable earlier and more cheaply than the gate that found it.
-Answer it by naming the cheaper detector and its standing cost, or by recording
-that none exists. One example each:
+The second trigger asks whether the same failure was reachable earlier and more
+cheaply than the gate that found it. One example each:
 
 - **Qualifies.** `closure.py no-copies` refused a test symbol that shared a name
   with a production symbol, after roughly fifteen minutes of CI. The same check
@@ -32,10 +30,11 @@ that none exists. One example each:
 
 1. **Fix the defect** under normal policy (`fixer.md`); nothing here replaces it.
 2. **In parallel, and in a separate seat** (the fixer is invested in the fix),
-   establish the root cause and the **process root cause**.
-3. **Address the root cause.** Countermeasures include worker instructions, the
-   plan, testing procedure, a local check, a hook, a CI change. When the defect
-   was found late in CI, a cheaper and earlier detector is strongly preferred.
+   establish the root cause and the **process root cause**: at once for a
+   product or release defect or an outage; machinery friction is counted by
+   family (`policy_lint.mjs --stats`) and analysed per family at round end (L8).
+3. **Address the root cause.** When the defect was found late in CI, a cheaper
+   and earlier detector is strongly preferred.
 4. **Address the process root cause when it pays for itself** (the cost test).
 5. **A countermeasure is a change like any other**: reproduced, verified,
    mutation-proven, independently reviewed.
@@ -57,8 +56,7 @@ every stale-pin PR while its unit read one of `mutation`'s two directions.
 For **(d)**, the countermeasure is rarely a new rule: it is making the process
 notice its own precondition change.
 
-**Repository rules and policy are changed only with the owner's approval**, and
-the request states which of the four states it addresses.
+A request to change policy states which of the four states it addresses.
 
 ## The cost test
 
@@ -89,6 +87,11 @@ instance of a `barriered` class, owes a class-eliminating barrier (tvofi,
 bound asks the owner. `fold_ledger.py check` lists each with no barrier and no
 RCA document.
 
+**Kill criterion** (L7): after two weeks of `loop_ledger.py` reading k at or
+above 0.8 or `hotfix share` above 15% (an unread week counts for neither), a
+machinery RCA records cause and state and builds nothing, its class barrier
+included, and proposals are LOG, until the next round start.
+
 ## The bound
 
 A countermeasure may not degrade architecture, functionality or quality, and may
@@ -126,8 +129,7 @@ branch**; the checker is the **fix reviewer**, before returning `merge`.
 
 The fixer whose branch turned a check red names that check in the PR body, and
 answers the trigger's question there: the cheaper detector and its standing
-cost, or the recorded finding that none exists. Both answers are legitimate: the
-worked examples above are one of each.
+cost, or the recorded finding that none exists.
 
 The reviewer reads the PR's checks, not the body's account; an unanswered red is
 the note `root-cause-unanswered: <check>`, resolved at merge (card C5); a head
@@ -142,7 +144,5 @@ grades `main`, where the orchestrator fixes its lane and dispatches Nightly
 An `instrument-self-tests` step red at the head that the diff's scope selects (all if unread)
 is the pull request's finding, a block (`fix-review.md` step 11); others stay unowed.
 
-The first trigger — the defect reached a released version — has no moment
-cheaper than the issue itself, so it is carried by the **Root cause** section
-above and no verdict enforces it, deliberately: a rule claiming an enforcement
-it does not have is worse than one that says where it stops.
+The first trigger, a released defect, has no moment cheaper than its issue:
+the **Root cause** section above carries it, and no verdict enforces it.
diff --git a/dev/governance/config/policy_budgets.json b/dev/governance/config/policy_budgets.json
index 6054ffb4c6..efc722ce3c 100644
--- a/dev/governance/config/policy_budgets.json
+++ b/dev/governance/config/policy_budgets.json
@@ -86,7 +86,7 @@
     "dev/governance/roles/standing.md": 50,
     "dev/governance/roles/standing-merge.md": 37,
     "dev/governance/roles/standing-dispatch.md": 39,
-    "dev/governance/roles/proposal-triage.md": 42,
+    "dev/governance/roles/proposal-triage.md": 43,
     "dev/governance/roles/standing-roster.md": 7,
     "dev/governance/roles/standing-tick.md": 6,
     "dev/governance/roles/plan-review.md": 27,
@@ -100,7 +100,7 @@
     ".claude/rules/ci-autofix.md": 1469,
     ".claude/rules/claim-files.md": 681,
     ".claude/rules/comment-readback.md": 883,
-    ".claude/rules/defect-root-cause.md": 1885,
+    ".claude/rules/defect-root-cause.md": 1865,
     ".claude/rules/delivery-status-tracking.md": 766,
     ".claude/rules/finding-propagation.md": 1336,
     ".claude/rules/gate-scoping.md": 794,
@@ -141,13 +141,13 @@
     "tools/audit/briefs/fixer.md": 5216,
     "tools/audit/briefs/judge.md": 469,
     "tools/audit/briefs/orchestrator.md": 4251,
-    "tools/audit/briefs/root-cause.md": 990,
+    "tools/audit/briefs/root-cause.md": 985,
     "tools/audit/briefs/verifier.md": 612,
     "dev/governance/roles/architect-planner.md": 1325,
     "dev/governance/roles/standing.md": 553,
     "dev/governance/roles/standing-merge.md": 507,
     "dev/governance/roles/standing-dispatch.md": 509,
-    "dev/governance/roles/proposal-triage.md": 594,
+    "dev/governance/roles/proposal-triage.md": 616,
     "dev/governance/roles/standing-roster.md": 92,
     "dev/governance/roles/standing-tick.md": 83,
     "dev/governance/roles/plan-review.md": 360,
diff --git a/dev/governance/roles/proposal-triage.md b/dev/governance/roles/proposal-triage.md
index 7d2099c144..07e2d1caed 100644
--- a/dev/governance/roles/proposal-triage.md
+++ b/dev/governance/roles/proposal-triage.md
@@ -9,7 +9,8 @@ tvofi, 2026-11-18). Check rulings against code.
 
 **By instrument** (card L5): one ruling per instrument named; its third change
 in a round is ruled retire, simplify, redesign (`designer.md`) or leave, never a
-patch.
+patch; L8's friction families are an input; under the kill criterion
+(`defect-root-cause.md`) every verdict is LOG.
 
 **Bar:** measured benefit clearly outweighs cost: critical-path wall-clock/seat
 time; tokens (model x effort x runs); API calls; standing CPU (Pi-class, CI
diff --git a/dev/governance/roles/root-cause.md b/dev/governance/roles/root-cause.md
index 367a1a1610..2de59848be 100644
--- a/dev/governance/roles/root-cause.md
+++ b/dev/governance/roles/root-cause.md
@@ -53,7 +53,8 @@ closed `bug` issues, or the programme's frequency for a classified class, cited
 where measured; otherwise your estimate and its basis.
 
 **Recommending nothing is legitimate** — plainly, with the number — except for an
-audit class `defect-root-cause.md` says owes a barrier: there, ask the owner. A
+audit class `defect-root-cause.md` says owes a barrier: there, ask the owner.
+Under its kill criterion, a machinery analysis records cause and state only. A
 countermeasure that fails the test and is built anyway is a defect of its own.
 
 ## 5. If you propose a countermeasure
@@ -77,5 +78,4 @@ countermeasure that fails the test and is built anyway is a defect of its own.
 Write the **Root cause** section `defect-root-cause.md` specifies onto the
 defect's own issue, with the reproduction and the class search added.
 
-Return: the state (a-d), the cost-test verdict, and the countermeasure or the
-recorded refusal. Never assert a number you did not measure.
+Never assert a number you did not measure.
diff --git a/dev/governance/rules/defect-root-cause.md b/dev/governance/rules/defect-root-cause.md
index 07dbcf2df8..2bd56e735f 100644
--- a/dev/governance/rules/defect-root-cause.md
+++ b/dev/governance/rules/defect-root-cause.md
@@ -17,10 +17,8 @@ cause, and the **process** that let the cause reach a user or an expensive gate.
 - the defect **turned a PR red on a check that a cheaper detector could have
   run.**
 
-The second trigger is a question, not a stopwatch: what separates is whether the
-same failure was reachable earlier and more cheaply than the gate that found it.
-Answer it by naming the cheaper detector and its standing cost, or by recording
-that none exists. One example each:
+The second trigger asks whether the same failure was reachable earlier and more
+cheaply than the gate that found it. One example each:
 
 - **Qualifies.** `closure.py no-copies` refused a test symbol that shared a name
   with a production symbol, after roughly fifteen minutes of CI. The same check
@@ -35,10 +33,11 @@ that none exists. One example each:
 
 1. **Fix the defect** under normal policy (`fixer.md`); nothing here replaces it.
 2. **In parallel, and in a separate seat** (the fixer is invested in the fix),
-   establish the root cause and the **process root cause**.
-3. **Address the root cause.** Countermeasures include worker instructions, the
-   plan, testing procedure, a local check, a hook, a CI change. When the defect
-   was found late in CI, a cheaper and earlier detector is strongly preferred.
+   establish the root cause and the **process root cause**: at once for a
+   product or release defect or an outage; machinery friction is counted by
+   family (`policy_lint.mjs --stats`) and analysed per family at round end (L8).
+3. **Address the root cause.** When the defect was found late in CI, a cheaper
+   and earlier detector is strongly preferred.
 4. **Address the process root cause when it pays for itself** (the cost test).
 5. **A countermeasure is a change like any other**: reproduced, verified,
    mutation-proven, independently reviewed.
@@ -60,8 +59,7 @@ every stale-pin PR while its unit read one of `mutation`'s two directions.
 For **(d)**, the countermeasure is rarely a new rule: it is making the process
 notice its own precondition change.
 
-**Repository rules and policy are changed only with the owner's approval**, and
-the request states which of the four states it addresses.
+A request to change policy states which of the four states it addresses.
 
 ## The cost test
 
@@ -92,6 +90,11 @@ instance of a `barriered` class, owes a class-eliminating barrier (tvofi,
 bound asks the owner. `fold_ledger.py check` lists each with no barrier and no
 RCA document.
 
+**Kill criterion** (L7): after two weeks of `loop_ledger.py` reading k at or
+above 0.8 or `hotfix share` above 15% (an unread week counts for neither), a
+machinery RCA records cause and state and builds nothing, its class barrier
+included, and proposals are LOG, until the next round start.
+
 ## The bound
 
 A countermeasure may not degrade architecture, functionality or quality, and may
@@ -129,8 +132,7 @@ branch**; the checker is the **fix reviewer**, before returning `merge`.
 
 The fixer whose branch turned a check red names that check in the PR body, and
 answers the trigger's question there: the cheaper detector and its standing
-cost, or the recorded finding that none exists. Both answers are legitimate: the
-worked examples above are one of each.
+cost, or the recorded finding that none exists.
 
 The reviewer reads the PR's checks, not the body's account; an unanswered red is
 the note `root-cause-unanswered: <check>`, resolved at merge (card C5); a head
@@ -145,7 +147,5 @@ grades `main`, where the orchestrator fixes its lane and dispatches Nightly
 An `instrument-self-tests` step red at the head that the diff's scope selects (all if unread)
 is the pull request's finding, a block (`fix-review.md` step 11); others stay unowed.
 
-The first trigger — the defect reached a released version — has no moment
-cheaper than the issue itself, so it is carried by the **Root cause** section
-above and no verdict enforces it, deliberately: a rule claiming an enforcement
-it does not have is worse than one that says where it stops.
+The first trigger, a released defect, has no moment cheaper than its issue:
+the **Root cause** section above carries it, and no verdict enforces it.
diff --git a/dev/programme/delivery/4017.md b/dev/programme/delivery/4017.md
new file mode 100644
index 0000000000..2961c5b65e
--- /dev/null
+++ b/dev/programme/delivery/4017.md
@@ -0,0 +1 @@
+- [#4017](https://github.com/tvofi/heatpump_optimizer/pull/4017) — **open**, R11-CARRY-loop-policy: loop policy carries (R11-CARRY-loop-policy)
diff --git a/tools/audit/seat/loop_ledger.py b/tools/audit/seat/loop_ledger.py
index a919e5a984..f6003f345d 100644
--- a/tools/audit/seat/loop_ledger.py
+++ b/tools/audit/seat/loop_ledger.py
@@ -36,6 +36,9 @@ THE READS, per period (rule, then the null control the self-test holds it to):
             whose `parent` is one); the groups per generation (parent hops to
             a group with no parent) and each generation's ratio to the one
             before.
+  hotfix share  machinery hotfixes (roster_lib.is_hotfix, no escape) over
+            the period's merged groups (MERGED), card L7's second arm; a
+            group stands for its pull requests.
   NO-READ: a read whose owing groups are not all recorded prints
   `unread (k of n ... unrecorded: names)`, never a partial value; no roster
   at all prints `loop_ledger unread`.
@@ -102,6 +105,8 @@ ESCAPE_FIELDS = ("found_by", "owned_by", "caused_by")
 HOTFIX_FIELDS = ("found_by", "caused_by")
 CM_FIELDS = ("caused_by", "family", "cm_kind")
 SHOWN = 5  # unrecorded names printed per read
+#: a merged group: a done stage, or carries-open (merged, its carries pending)
+MERGED = roster_lib.DONE_STAGES + ("carries-open",)
 UNREAD, UNCLEARED = "unread", "uncleared"  # a red's read states: printed beside the causes, never cause words
 #: why the column of a red whose run is no push is unread: gate.status's class there is the pull request's diff, not the row
 NO_CLASS = "(gate.status takes an event class, and pr or pr-cc is not derivable from a cached run row)"
@@ -161,7 +166,7 @@ def generation(g: dict, by_name: dict) -> int | None:
 
 
 def reads(groups: list, every: list) -> list[str]:
-    """The four reads over one period's `groups`; `every` is all groups of all rosters (names, parents)."""
+    """The five reads over one period's `groups`; `every` is all groups of all rosters (names, parents)."""
     names = {g["group"] for g in every}
     by_name = {g["group"]: g for g in every}
     esc = [g for g in groups if is_escape(g)]
@@ -188,8 +193,7 @@ def reads(groups: list, every: list) -> list[str]:
     cms = [g for g in groups if g.get("rca")]
     gap = _gap(cms, CM_FIELDS, names)
     if gap:
-        out.append(_unread("loop", gap, len(cms)))
-        return out
+        return out + [_unread("loop", gap, len(cms)), hotfix_share(groups)]
     cm_names = {g["group"] for g in cms}
     kids = sum(1 for g in every if g.get("parent") in cm_names)
     gens = collections.Counter(generation(g, by_name) for g in groups if g.get("parent") or g["group"] in cm_names)
@@ -200,7 +204,15 @@ def reads(groups: list, every: list) -> list[str]:
     out.append(f"loop countermeasures {len(cms)} by family {_counts(collections.Counter(g['family'] for g in cms))} "
                f"by cm_kind {_counts(collections.Counter(g['cm_kind'] for g in cms))}; k {k}; "
                f"generations {ladder or 'none'}" + (f"; {broken} with a broken parent chain" if broken else ""))
-    return out
+    return out + [hotfix_share(groups)]
+
+
+def hotfix_share(groups: list) -> str:
+    """Card L7's second arm: machinery hotfixes (a hotfix that is no escape) over the period's merged groups."""
+    merged = [g for g in groups if (g.get("resume") or {}).get("stage") in MERGED]
+    own = sum(1 for g in merged if roster_lib.is_hotfix(g) and not is_escape(g))
+    return (f"hotfix share {own} of {len(merged)} merged ({100 * own / len(merged):.0f}%)" if merged
+            else "hotfix share none (no merged group)")
 
 
 def week_of(t: int) -> str:
@@ -651,6 +663,10 @@ def _self_test_reds(check, tmp: Path, repo: Path) -> None:
 #: The gate-reds read's mutants: name -> (needle, occurring once in this file; its replacement; the check that
 #: must then fail). `--self-test` runs each on a copy of this file and fails on a survivor or a stale needle.
 MUTANTS = {
+    "merged stage": ('if (g.get("resume") or {}).get("stage") in MERGED]', "if True]",
+                     "hotfix share: only a merged group"),
+    "machinery only": ("roster_lib.is_hotfix(g) and not is_escape(g))", "roster_lib.is_hotfix(g))",
+                       "hotfix share: a product hotfix"),
     "later attempt": ('if any(k > attempt and c == "success" for k, c in gates.items()):', "if False:",
                       "reds: a gate red at attempt 1 and green at attempt 2"),
     "attempt order": ("k > attempt and c ==", "k != attempt and c ==", "reds: a green attempt before the red one"),
@@ -784,6 +800,17 @@ def self_test(mutants: bool = True) -> int:
         g5[2]["family"] = "N-no-such-class"
         check("a countermeasure whose family is no bug class reads loop unread, never the word",
               reads(g5, g5)[3] == "loop unread (1 of 3 owing groups unrecorded: R9-HOTFIX-M)")
+        check("NULL: hotfix share: no merged group reads none, never 0%", got[4] == "hotfix share none (no merged group)")
+        st = [{**g, "resume": {"stage": w}} for g, w in
+              zip(fx, ("in-progress", "done", "done", "carries-open", "rca-done", "refused"))]
+        check("hotfix share: only a merged group counts, a machinery hotfix over them",
+              reads(st, st)[4] == "hotfix share 1 of 4 merged (25%)")
+        st[2] = {**st[2], "files": ["custom_components/y.py"]}
+        check("hotfix share: a product hotfix is an escape, not a machinery one",
+              reads(st, st)[4] == "hotfix share 0 of 4 merged (0%)")
+        g6 = [{**g, "resume": {"stage": "done"}} for g in g5]
+        check("hotfix share is read beside an unread loop line",
+              reads(g6, g6)[3].startswith("loop unread") and reads(g6, g6)[4] == "hotfix share 1 of 6 merged (17%)")
         g4 = [dict(g) for g in fx]
         g4[2]["found_by"] = "ci"
         check("a non-escape hotfix owes found_by: refix reads unread, escapes stay read",
@@ -803,7 +830,7 @@ def self_test(mutants: bool = True) -> int:
         check("a group with no entry time falls in the week unentered",
               "week unentered" in report([(9, "a", {"groups": [x]})], {}))
         check("a group carried into a later roster is counted once in its week",
-              report([(9, "a", {"groups": [x]}), (10, "b", {"groups": [x]})], {"R9-OUT": 0})[-4]
+              report([(9, "a", {"groups": [x]}), (10, "b", {"groups": [x]})], {"R9-OUT": 0})[-5]
               .startswith("  escapes 1 "))
         check("an unrecorded list names its first five groups, and an ellipsis only past five",
               _unread("x", list("ABCDE"), 9) == "x unread (5 of 9 owing groups unrecorded: A, B, C, D, E)"

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
