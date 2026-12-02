# Review packet #4033
head: 5f2474009c5437e6df31a231650f2b907e5aafa6
base: b622014654b3fb6772feae63a7d012666e6b9af1

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143802652683 success
arch-score / arch-score id=143802757817 cancelled
arm id=143799760585 skipped
budget-raise-gate / budget-raise-gate id=143802757731 failure
cancel-superseded id=143799798465 success
codeql id=143802761585 skipped
codeql / Analyze (actions) id=143802378899 success
codeql / Analyze (javascript-typescript) id=143802379161 success
codeql / Analyze (python) id=143802378913 success
gate id=143804596219 cancelled
governance id=143802760172 skipped
governance / env-matrix id=143802379407 cancelled
governance / instrument-self-tests id=143802379142 cancelled
governance / policy-docs id=143802379014 cancelled
governance / record id=143802382057 skipped
governance / wave-script id=143802379006 success
hassfest id=143802760499 skipped
hassfest / hassfest id=143802379072 success
kernel-points id=143802760087 skipped
pr-contract id=143804596348 skipped
prelude id=143799798101 success
sweep-self id=143804597262 cancelled
tests id=143802760410 skipped
tests / arch-instrument id=143804372422 cancelled
tests / briefs id=143802378983 cancelled
tests / browser id=143804373803 cancelled
tests / ci-ratchet id=143804375677 cancelled
tests / claims-autofix id=143804375528 cancelled
tests / closure-scope id=143802379132 cancelled
tests / closures id=143804373375 cancelled
tests / closures-autofix id=143804375124 cancelled
tests / coverage id=143804372960 cancelled
tests / coverage-ratchet id=143804375174 cancelled
tests / fast (${{ matrix.python-version }}${{ ((matrix.shard && format(', {0}', matrix.shard)) || '') }}) id=143804372548 cancelled
tests / graders-head-copy id=143804374607 cancelled
tests / lane-proofs id=143804375591 cancelled
tests / mutation id=143802379249 cancelled
tests / mutation-autofix id=143804410308 cancelled
tests / mutation-pins id=143804410088 cancelled
tests / nightly-ha id=143804372337 cancelled
tests / nightly-status id=143802379025 failure
tests / replay id=143804373223 cancelled
tests / typing id=143804373602 cancelled
validate id=143802760628 skipped
validate / validate-hacs id=143802378792 success

## Refusals
moved-head: the pull request's head is 758f0f0704a775dbd556d2a3ed145ef6097ba212, not the dispatched 5f2474009c5437e6df31a231650f2b907e5aafa6
red-unanswered: concluded red check `arch-score / arch-score` is not named in ## Red checks
red-unanswered: concluded red check `budget-raise-gate / budget-raise-gate` is not named in ## Red checks
red-unanswered: concluded red check `governance / env-matrix` is not named in ## Red checks
red-unanswered: concluded red check `governance / policy-docs` is not named in ## Red checks
red-unanswered: concluded red check `tests / arch-instrument` is not named in ## Red checks
red-unanswered: concluded red check `tests / briefs` is not named in ## Red checks
red-unanswered: concluded red check `tests / browser` is not named in ## Red checks
red-unanswered: concluded red check `tests / closure-scope` is not named in ## Red checks
red-unanswered: concluded red check `tests / closures` is not named in ## Red checks
red-unanswered: concluded red check `tests / coverage` is not named in ## Red checks
red-unanswered: concluded red check `tests / coverage-ratchet` is not named in ## Red checks
red-unanswered: concluded red check `tests / mutation` is not named in ## Red checks
red-unanswered: concluded red check `tests / typing` is not named in ## Red checks
required-red: required context `gate` concluded failure at 5f2474009c5437e6df31a231650f2b907e5aafa6 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE selftests: the head's governance / instrument-self-tests job 143802379142 concluded cancelled, which reads no step: re-run it: an introduced red cannot be ruled out (fail closed))
introduced-red: unreadable: the head's governance / instrument-self-tests job 143802379142 concluded cancelled, which reads no step: re-run it: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         node tools/policy/policy_lint.mjs --budgets
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc HEAD
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 2 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/governance/config/policy_budgets.json b/dev/governance/config/policy_budgets.json
index 6054ffb4c6..42a69cd301 100644
--- a/dev/governance/config/policy_budgets.json
+++ b/dev/governance/config/policy_budgets.json
@@ -20,13 +20,12 @@
       "opens": [
         "dev/programme/plan-2026-09-open-issues.md",
         "dev/programme/HANDOVER.md",
-        ".claude/workflows/wave-4-groups.json"
+        "dev/programme/rosters/wave-r11-groups.json"
       ],
       "cap": 7405
     },
     "policy": {
       "opens": [
-        "tools/audit/briefs/fixer.md",
         "dev/governance/roles/fixer.md",
         ".github/workflows/tests.yml"
       ],
diff --git a/tools/policy/policy_lint.mjs b/tools/policy/policy_lint.mjs
index c2b8f8baf1..0a255ffabd 100644
--- a/tools/policy/policy_lint.mjs
+++ b/tools/policy/policy_lint.mjs
@@ -1732,6 +1732,14 @@ function checkBudgets(files, budget) {
   }
   for (const [role, spec] of Object.entries(b.roles || {})) {
     if (refused(`(role ${role})`, `roles.${role}.cap`, spec && spec.cap)) continue
+    // `roleTokens` matches globs against the spelling, not where `locate`
+    // resolves it, so a sample path the tree no longer has keeps charging the
+    // rules of its old home and none of the file that replaced it; a move must
+    // re-point the sample, and `read` would follow the move and pass it.
+    const gone = (spec.opens || []).filter((o) => locate(o) !== o || !fs.existsSync(path.join(ROOT, o)))
+    if (gone.length) {
+      out.push({ severity: 'error', check: 'budgets', where: `(role ${role})`, message: `opens ${gone.map((o) => (locate(o) !== o ? `${o} (moved to ${locate(o)})` : o)).join(', ')}, absent from the tree: re-point each to the file that now serves that surface, or drop it.` })
+    }
     const t = roleTokens(rows, spec.opens)
     if (t > ceiling(spec.cap)) {
       out.push({
@@ -5299,6 +5307,12 @@ function assertAcceptance(derived) {
     console.log(`\nFIXTURE VACUOUS: the '${cls}' budget comparison produced nothing against a zero budget, so deleting it would change no output. Every cap is false on a healthy corpus and therefore has no witness unless one is driven.`)
     return 1
   }
+  pins += 1
+  const goneHits = checkBudgets(policyFiles(), { ...hugeBudget, roles: { probe: { opens: ['CLAUDE.md', 'dev/no-such-dir/moved.md'], cap: 1e9 } } })
+  if (!goneHits.some((f) => f.where === '(role probe)' && f.message.includes('dev/no-such-dir/moved.md') && !f.message.includes('CLAUDE.md'))) {
+    console.log(`\nFIXTURE VACUOUS: a role sample naming a path absent from the tree produced no finding naming that path alone, so a moved file leaves its role cap measuring a surface no seat opens.`)
+    return 1
+  }
   const hugeHits = checkBudgets(policyFiles(), hugeBudget)
   if (hugeHits.length) {
     console.log(`\nFIXTURE OVER-FIRES: the budget check produced ${hugeHits.length} finding(s) against a budget nothing can exceed, e.g. ${JSON.stringify(hugeHits[0].message.slice(0, 120))}`)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
