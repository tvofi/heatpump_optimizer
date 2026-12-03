# Review packet #4025
head: fc11b95d8a4e010807256094a7d34e50d3fb2ed2
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143913250089 success
arch-score / arch-score id=143909626430 success
budget-raise-gate / budget-raise-gate id=143909626341 success
cancel-superseded id=143900167308 success
codeql id=143909625829 skipped
codeql / Analyze (actions) id=143903164811 success
codeql / Analyze (javascript-typescript) id=143903164873 success
codeql / Analyze (python) id=143903164855 success
gate id=143913473806 failure
governance id=143909625613 skipped
governance / env-matrix id=143903164742 success
governance / instrument-self-tests id=143903164744 success
governance / policy-docs id=143903164725 success
governance / record id=143903166454 skipped
governance / wave-script id=143903164859 success
hassfest id=143909625724 skipped
hassfest / hassfest id=143903164824 success
kernel-points id=143909626977 skipped
pr-contract id=143913475084 skipped
prelude id=143900167628 success
sweep-self id=143917179852 skipped
tests id=143909625664 skipped
tests / arch-instrument id=143910550576 success
tests / briefs id=143903164785 success
tests / browser id=143910550511 success
tests / claims-autofix id=143941274493 skipped
tests / closure-scope id=143903164782 success
tests / closures id=143910550569 in_progress
tests / coverage id=143910550584 success
tests / coverage-ratchet id=143923269960 success
tests / fast (3.14, 1/4) id=143910550591 success
tests / fast (3.14, 2/4) id=143910550479 success
tests / fast (3.14, 3/4) id=143910550547 success
tests / fast (3.14, 4/4) id=143910550545 success
tests / graders-head-copy id=143923269847 success
tests / lane-proofs id=143941272174 queued
tests / mutation id=143903164849 success
tests / mutation-autofix id=143909552528 skipped
tests / mutation-pins id=143909552618 skipped
tests / nightly-ha id=143910553504 skipped
tests / nightly-status id=143903164584 failure
tests / replay id=143910553525 skipped
tests / typing id=143910550602 success
validate id=143909625647 skipped
validate / validate-hacs id=143903164723 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at fc11b95d8a4e010807256094a7d34e50d3fb2ed2 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item 750896be: R11-CARRY-PREDICT: R11-CARRY-PREDICT resolved on origin/handoff/audit-r11-roster
NOTE body item 8b580da4: R11-CARRY-PREDICT: R11-CARRY-PREDICT resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified node
             node with no script argument
  ok         PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --self-test
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tests/closure.py select --diff 95e30c6d40
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD
             `tools/audit/machinery_ratchet.py` is in the tree at this head
  ok         tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head

FIGURES: 9 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/archive/carries/carry-1644.json b/dev/archive/carries/carry-1644.json
index aec9e84e4c..b6318ba5dc 100644
--- a/dev/archive/carries/carry-1644.json
+++ b/dev/archive/carries/carry-1644.json
@@ -28,7 +28,7 @@
     {
       "from": "the pull request that fixes R9 D12-s2-01 by giving the plan's running rule and the meter's threshold separate owners in thermal_model.py -- MIN_RUNNING_DRAW_KW with planned_draws_run and planned_draw_runs for a plan, on_threshold_kw for a measured draw -- and routing optimizer.py's two seams and pump_arbiter.py's two through them",
       "effect": "narrows",
-      "control": "Established by measurement with its null control. At the head that created the owner, thermal_model.on_threshold_kw on a plant whose min_electrical_power is 0.4 returns 0.2 while MIN_RUNNING_DRAW_KW is 0.1, so a 0.15 kW step is a run to the plan (planned_draw_runs(0.15) is True) and is not one to the meter (0.15 >= 0.2 is False); tests/features.py's R9-F2.4 block pins exactly that disagreement as its null arm. The RCA prototype's owners_lint.py (handoff/r9-rca-p2 at 3938c8ea) counts the formula's copies: at the merge base its on_threshold_kw entry reads hits=4 stray=4 owner_missing=1, the strays being optimizer.py's _power_to_heat_pump_schedule and get_current_action, pump_arbiter.py's _on_kw and coordinator.py's _observe_compressor_start; at that head it reads hits=2 stray=1 owner_missing=0, the one stray being coordinator.py:10010. Null control: at the merge base the docstring above that stray was TRUE, because one formula answered both questions, so the sentence 'the counter and the plan agree about what running means' described the code. The perturbation that would void this carry is routing the call and leaving the sentence: owners_lint then reads stray=0 and the prose still claims an agreement the code no longer has, and no static lint reads prose -- which is the shape the D6 claim register exists for, and it caught the same falsification in docs/ecl110.md inside the producing pull request.",
+      "control": "Established by measurement with its null control. At the head that created the owner, thermal_model.on_threshold_kw on a plant whose min_electrical_power is 0.4 returns 0.2 while MIN_RUNNING_DRAW_KW is 0.1, so a 0.15 kW step is a run to the plan (planned_draw_runs(0.15) is True) and is not one to the meter (0.15 >= 0.2 is False); tests/features.py's R9-F2.4 block pins exactly that disagreement as its null arm. The RCA prototype's owners_lint.py (handoff/r9-rca-p2 at 3938c8ea) counts the formula's copies: at the merge base its on_threshold_kw entry reads hits=4 stray=4 owner_missing=1, the strays being optimizer.py's _power_to_heat_pump_schedule and get_current_action, pump_arbiter.py's _on_kw and coordinator.py's _observe_compressor_start; at that head it reads hits=2 stray=1 owner_missing=0, the one stray being the coordinator.py call site (line 10010 at that head). Null control: at the merge base the docstring above that stray was TRUE, because one formula answered both questions, so the sentence 'the counter and the plan agree about what running means' described the code. The perturbation that would void this carry is routing the call and leaving the sentence: owners_lint then reads stray=0 and the prose still claims an agreement the code no longer has, and no static lint reads prose -- which is the shape the D6 claim register exists for, and it caught the same falsification in docs/ecl110.md inside the producing pull request.",
       "remeasure": "Do not trust the counts or the line numbers: they are measured at that pull request's head and a later stage is judged against its own merge base. Re-run owners_lint.py from an export of 3938c8ea with the cwd at the tree under measurement (it reads custom_components/heatpump_optimizer relative to the cwd) and read its on_threshold_kw line: expect owner_missing=0 and one stray, in coordinator.py, until the route lands, and stray=0 after. Then grep coordinator.py for 'on/off convention' and read the sentence beside _observe_compressor_start, and confirm the two thresholds still differ by calling thermal_model.on_threshold_kw and reading thermal_model.MIN_RUNNING_DRAW_KW on a plant whose floor is above 0.2 kW.",
       "brief": "Routing coordinator.py's _observe_compressor_start through thermal_model.on_threshold_kw is not only a call edit: the docstring above it says 'The threshold is the optimizer's own on/off convention (half the pump's minimum electrical power), so the counter and the plan agree about what running means', and since the owner split that is false in its second clause -- the counter's convention is on_threshold_kw (half the modulation floor) and the plan's is MIN_RUNNING_DRAW_KW (0.1 kW), and they differ on purpose, which is the fix. The route must restate the sentence to say what the threshold is for (deciding whether a MEASURED draw means the compressor ran) and drop the claim of agreement with the plan. A route that leaves it publishes a claim the code contradicts, in the file class I5 audits and in the shape the D6 claim register verifies for docs. F1.11's registry entry needs no change: the prototype at 3938c8ea already names thermal_model.py::on_threshold_kw, which is the module and name that exist, and owners_lint reads owner_missing=0."
     },
diff --git a/dev/programme/delivery/4025.md b/dev/programme/delivery/4025.md
new file mode 100644
index 0000000000..11b403900e
--- /dev/null
+++ b/dev/programme/delivery/4025.md
@@ -0,0 +1 @@
+- [#4025](https://github.com/tvofi/heatpump_optimizer/pull/4025) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 8a8874118c..2fb8c9e717 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -10569,6 +10569,7 @@
     "tools/policy/fixtures/required-contexts.json",
     "tools/policy/fragments_sync.mjs",
     "tools/policy/friction_issues.mjs",
+    "tools/policy/inherited_reds.json",
     "tools/policy/legacy_control_files.json",
     "tools/policy/policy_lint.mjs",
     "tools/policy/policy_lint_envmatrix.mjs",
diff --git a/tools/ci/shards.py b/tools/ci/shards.py
index 96fc71aed1..82a526528e 100644
--- a/tools/ci/shards.py
+++ b/tools/ci/shards.py
@@ -124,6 +124,7 @@ READERS = {
     "tools/policy/fixtures/red-ancestry/red/12f5d8775e1ebff95b15e4f8ac34a3df86c984fb.json": "fixture",
     "tools/policy/fixtures/red-ancestry/red/d01ba036aa210b8c6f2660c8e2985f65c764a779.json": "fixture",
     "tools/policy/fixtures/required-contexts.json": "fixture",
+    "tools/policy/inherited_reds.json": "generic",
     "tools/policy/policy_lint.mjs": "generic",
     "tools/pr/ci_predict.py": "label",
     "tools/pr/merge_main_bot.py": "fixture",
diff --git a/tools/policy/brief_lint.mjs b/tools/policy/brief_lint.mjs
index 07bcc415d9..088e0905a6 100644
--- a/tools/policy/brief_lint.mjs
+++ b/tools/policy/brief_lint.mjs
@@ -1558,6 +1558,12 @@ export function staleLegacyMembers(labels, files) {
     if (!f) { problems.push(`${label} is in LEGACY_CONTROL_FILES and in no carry directory: remove it`); continue }
     const errs = lintCarryFile(f, { roster: new Map(), legacy: new Set() }).filter((x) => x.severity === 'error' && / control/.test(x.group))
     if (!errs.length) problems.push(`${label}: its controls lint clean without the exemption: remove it from LEGACY_CONTROL_FILES`)
+    // Drift-exposed: a member held only by stale path:line citations lints clean the day an unrelated
+    // line holding the anchor drifts into the window, and the line above then turns an unrelated
+    // diff's `tests / briefs` red (carry-1412.json, anchor `p_max`). Such a member is repaired now.
+    else if (errs.every((x) => x.kind === 'path:line')) {
+      problems.push(`${label}: its only control errors are stale path:line citations, which an unrelated edit can clear: re-cite them without a line number, then remove it from LEGACY_CONTROL_FILES`)
+    }
   }
   return problems
 }
@@ -1601,13 +1607,21 @@ function assertLegacyListedClean() {
   const bad = path.join(tmp, 'carry-990001.json')
   const model = JSON.parse(fs.readFileSync(clean, 'utf8'))
   fs.writeFileSync(bad, JSON.stringify({ ...model, carries: model.carries.map((c) => ({ ...c, control: 'a plain sentence that names no path at all' })) }))
+  // Held only by a stale path:line citation: the drift-exposed shape (carry-1412.json, carry-1644.json).
+  const driftDir = fs.mkdtempSync(path.join(os.tmpdir(), 'legacydrift-'))
+  const drift = path.join(driftDir, 'carry-990001.json')
+  fs.writeFileSync(drift, JSON.stringify({ ...model, carries: model.carries.map((c) => ({ ...c, control: 'Re-measured by tests/doc_claims.py:1 "no such anchor phrase here", which prints the count.' })) }))
   const staleOf = (check, f) => check([path.posix.basename(f)], new Map([[path.posix.basename(f), f]]))
   const mutant = () => []
   const hit = (check) => staleOf(check, clean).length
   if (!hit(staleLegacyMembers)) problems.push('a listed carry whose controls lint clean is not refused')
   try {
     if (staleOf(staleLegacyMembers, bad).length) problems.push('a listed carry that still needs the exemption is refused (null control)')
+    const kinds = lintCarryFile(drift, { roster: new Map(), legacy: new Set() }).filter((x) => x.severity === 'error').map((x) => x.kind)
+    if (!kinds.length || kinds.some((k) => k !== 'path:line')) problems.push(`the drift fixture's errors are not all path:line (${kinds.join(', ') || 'none'}): the arm's precondition`)
+    else if (!staleOf(staleLegacyMembers, drift).some((m) => m.includes('stale path:line'))) problems.push('a listed carry held only by a stale path:line citation is not refused')
   } finally {
+    fs.rmSync(driftDir, { recursive: true, force: true })
     fs.rmSync(tmp, { recursive: true, force: true })
   }
   if (hit(mutant)) problems.push('the vacuous check is not told apart from the real one')
@@ -1616,7 +1630,7 @@ function assertLegacyListedClean() {
     for (const m of problems) console.log(`  ${m}`)
     return 1
   }
-  console.log('\nLEGACY-LISTED-CLEAN ok: a listed carry that lints clean is refused, one that needs the exemption is not, and the vacuous check is told apart')
+  console.log('\nLEGACY-LISTED-CLEAN ok: a listed carry that lints clean is refused, so is one held only by a stale path:line citation, one that needs the exemption otherwise is not, and the vacuous check is told apart')
   return 0
 }
 
diff --git a/tools/policy/inherited_reds.json b/tools/policy/inherited_reds.json
new file mode 100644
index 0000000000..94ebe505cd
--- /dev/null
+++ b/tools/policy/inherited_reds.json
@@ -0,0 +1,10 @@
+{
+  "_comment": "A check main itself turned red, read by tools/policy/policy_lint.mjs (inheritedReds): a red on a branch commit that predates `fixed_by` (main's fixing merge), on a head that contains it and is not red on that check, is answered by `rca` and owed no `## Red checks` line. One entry per main-side defect, added with its fix.",
+  "entries": [
+    {
+      "check": "tests / fast (3.14)",
+      "fixed_by": "c987209cc7a891e0e4066d4ad8dc5cf55357c5ae",
+      "rca": "dev/audit/rca/R10-RCA-FEATURES-WEEKEND-CLOCK.md"
+    }
+  ]
+}
diff --git a/tools/policy/legacy_control_files.json b/tools/policy/legacy_control_files.json
index 8eee167982..496f2a8ff4 100644
--- a/tools/policy/legacy_control_files.json
+++ b/tools/policy/legacy_control_files.json
@@ -7,7 +7,6 @@
     "carry-1454.json",
     "carry-1459.json",
     "carry-1463.json",
-    "carry-1644.json",
     "carry-1645.json",
     "carry-1659.json",
     "carry-1660.json",
diff --git a/tools/policy/policy_lint.mjs b/tools/policy/policy_lint.mjs
index c2b8f8baf1..629ac4d429 100644
--- a/tools/policy/policy_lint.mjs
+++ b/tools/policy/policy_lint.mjs
@@ -4544,6 +4544,35 @@ function assertAcceptance(derived) {
     console.log('\nFIXTURE VACUOUS: beside a deferred gate, a unit red at the same head is not on the red history, so the exclusion swallowed a name it does not own')
     rc = 1
   }
+  // AN INHERITED RED (PC-1113-20): main's fix F, a branch commit b1 before it red
+  // on the registered check, a merge m of F, a green head h. Answered there; owed
+  // when the red sits on a commit carrying F, at the head, on an unregistered
+  // check, or on a head without F (each the null of one clause); the registry
+  // file itself reads, and an unreadable one answers nothing.
+  pins += 1
+  const INH = { check: 'tests / fast (3.14)', fixed_by: 'f'.repeat(40), rca: 'dev/audit/rca/X.md' }
+  const anc = { b1: [], m: ['f'.repeat(40), 'b1'], h: ['f'.repeat(40), 'b1', 'm'], h0: ['b1'] }
+  const isAnc = (a, b) => a === b || (anc[b] ?? []).includes(a)
+  const red1 = (at) => new Map(Object.entries({ b1: [], m: [], h: [], ...at }))
+  const inh = (at, head = 'h', entries = [INH]) => [...inheritedReds(red1(at), head, entries, isAnc).keys()].join(',')
+  const inhProblems = []
+  if (inh({ b1: [INH.check] }) !== INH.check) inhProblems.push('a red only before the fix, on a head carrying it, is not answered')
+  if (inh({ b1: [INH.check], m: [INH.check] })) inhProblems.push('a red on a commit carrying the fix is answered (it is the branch\'s own)')
+  if (inh({ b1: [INH.check], h: [INH.check] })) inhProblems.push('a red at the head is answered')
+  if (inh({ b1: ['typing'] })) inhProblems.push('an unregistered check is answered')
+  if (inh({ b1: [INH.check], h0: [] }, 'h0')) inhProblems.push('a head without the fix is answered')
+  if (!readInheritedReds().some((e) => e.check && e.rca)) inhProblems.push('inherited_reds.json reads no entry, so the arm drives nothing the lane reads')
+  if (readInheritedReds(path.join(ROOT, 'no-such-inherited-reds.json')).length) inhProblems.push('an unreadable registry answers a red (it must fail closed)')
+  const inhSrc = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').filter((l) => !l.includes('inhSrc'))
+  if (inhSrc.filter((l) => l.includes('inheritedReds(hist.byCommit, head') && l.includes('// mut:inherited')).length !== 1 ||
+      inhSrc.filter((l) => l.includes('redAll = redAll.filter((name) => !inherited.has(name))')).length !== 1) {
+    inhProblems.push('cmdPrBody does not hand the red history to inheritedReds (`// mut:inherited`) and drop what it answers from the reds')
+  }
+  if (inhProblems.length) {
+    console.log('\nFIXTURE VACUOUS: inherited reds:')
+    for (const m of inhProblems) console.log(`  ${m}`)
+    rc = 1
+  }
   // The enforcement, driven on the DERIVED names rather than on a hand-written
   // list: `unnamed-red.md`'s `## Red checks` says `none`, so the red a later
   // commit cleared has to reach the same refusal the head's own red does.
@@ -7046,12 +7075,50 @@ function failingCheckNames(runs) {
 // would report a clean history it did not establish.
 function redsOverCommits(commits, fetchRuns) {
   const reds = new Set()
+  const byCommit = new Map()
   for (const sha of commits) {
     const got = fetchRuns(sha)
     if (!got.ok) return { ok: false, why: `check-runs at ${String(sha).slice(0, 7)}: ${got.why}` }
-    for (const name of failingCheckNames(got.runs)) reds.add(name)
+    const names = failingCheckNames(got.runs)
+    byCommit.set(sha, names)
+    for (const name of names) reds.add(name)
+  }
+  return { ok: true, reds: [...reds].sort(), commits: commits.length, byCommit }
+}
+
+// A RED MAIN GAVE THE BRANCH (PC-1113-20). A main-side defect (the weekend clock,
+// PR 3444, fixed by PR 3578) turns a required lane red on every branch commit
+// that ran in its window, and the history walk above keeps that red owed on each
+// open head after the fix is merged in and the lane is green. A check registered
+// in inherited_reds.json is answered by its RCA instead, and only when this
+// head's own history shows it: not red at `head`, red only on commits that do
+// not contain `fixed_by`, and `head` contains it. Anything else stays owed: a
+// red on a commit carrying the fix is the branch's own. Pure: `isAncestor(a, b)`
+// is handed in, so the acceptance drives it without a clone.
+function inheritedReds(byCommit, head, entries, isAncestor) {
+  const out = new Map()
+  for (const e of entries) {
+    if (out.has(e.check) || (byCommit.get(head) ?? []).includes(e.check) || !isAncestor(e.fixed_by, head)) continue
+    const on = [...byCommit].filter(([, names]) => names.includes(e.check)).map(([sha]) => sha)
+    if (on.length && on.every((sha) => !isAncestor(e.fixed_by, sha))) out.set(e.check, { ...e, commits: on.length })
   }
-  return { ok: true, reds: [...reds].sort(), commits: commits.length }
+  return out
+}
+
+const INHERITED_REDS_DATA = path.join(HERE, 'inherited_reds.json')
+// Fail-closed: an unreadable or malformed registry answers nothing, so every red stays owed.
+function readInheritedReds(file = INHERITED_REDS_DATA) {
+  try {
+    const d = JSON.parse(fs.readFileSync(file, 'utf8'))
+    return (Array.isArray(d.entries) ? d.entries : []).filter((e) =>
+      typeof e?.check === 'string' && /^[0-9a-f]{40}$/.test(e?.fixed_by ?? '') && typeof e?.rca === 'string')
+  } catch {
+    return []
+  }
+}
+
+function inheritedRedLine(name, e) {
+  return `  answered inherited-red         \`${name}\` is red on ${e.commits} commit(s) before ${e.fixed_by.slice(0, 10)}, main's fix this head contains, and not at this head: answered by ${e.rca}`
 }
 
 // The credential. `ghGet` reads `GITHUB_TOKEN` by default, and a seat's own runs
@@ -7111,7 +7178,7 @@ function redHistoryForHead(head, slug) {
     return { ok: false, why: got.why }
   })
   if (!union.ok) return { ok: false, why: union.why }
-  return { ok: true, commits: union.commits, reds: union.reds }
+  return { ok: true, commits: union.commits, reds: union.reds, byCommit: union.byCommit }
 }
 
 // The two lines this derivation prints, pinned on SHAPE in the acceptance for
@@ -7452,6 +7519,10 @@ function cmdPrBody(args) {
     else {
       notes.push(redHistoryRecordLine(hist.commits, hist.reds))
       redAll = [...new Set([...red, ...hist.reds])]
+      const isAncestor = (a, b) => git(['merge-base', a, b], { allowFail: true }).trim() === a
+      const inherited = inheritedReds(hist.byCommit, head.toLowerCase(), readInheritedReds(), isAncestor)  // mut:inherited
+      for (const [name, e] of inherited) notes.push(inheritedRedLine(name, e))
+      redAll = redAll.filter((name) => !inherited.has(name))
     }
   }
   // `pulls/{n}/commits` as `sha<TAB>author<TAB>committer<TAB>verified` lines,
diff --git a/tools/pr/ci_predict.py b/tools/pr/ci_predict.py
index 34c1722934..1e227f9a70 100644
--- a/tools/pr/ci_predict.py
+++ b/tools/pr/ci_predict.py
@@ -1105,6 +1105,16 @@ def fetch_round_rosters(run) -> None:
         "+refs/remotes/origin/handoff/audit-r*-roster:refs/remotes/origin/handoff/audit-r*-roster")
 
 
+def main_line_tip(root: Path, tip: str) -> str:
+    """The commit `ci_tree_run`'s clone calls origin/main: `tip`'s merge base
+    with root's origin/main, which is `tip` itself for any base on main's line.
+    A stacked `--base` is a branch head: named main, it put the stack's own
+    merges on the first-parent walk agreement.mjs's merge-subject-pr guard
+    reads (`merge-base HEAD origin/main`), where CI, whose origin/main is main,
+    never walks them. `tip` when origin/main does not resolve."""
+    return (git(root, "merge-base", tip, "refs/remotes/origin/main") or "").strip() or tip
+
+
 def ci_tree_run(root: Path, tip: str, job: str, steps, workflow: str | None = None) -> tuple[str, subprocess.CompletedProcess | None]:
     """Run `steps` (each a function of the tree, its runner and a scratch
     directory) where CI's pull-request run of `job` runs them: the merge of
@@ -1126,7 +1136,7 @@ def ci_tree_run(root: Path, tip: str, job: str, steps, workflow: str | None = No
         def run(*a: str, input: str | None = None) -> subprocess.CompletedProcess:
             return subprocess.run(a, cwd=r, env=env, input=input, capture_output=True, text=True)
 
-        run("git", "update-ref", "refs/remotes/origin/main", tip)
+        run("git", "update-ref", "refs/remotes/origin/main", main_line_tip(root, tip))  # mut:stackbase
         fetch_round_rosters(run)  # mut:roundrefs
         run("git", "checkout", "-q", "--detach", tip)
         if run("git", "merge", "-q", "--no-ff", "-m", f"Merge {head} into {tip}", head).returncode:
@@ -1874,6 +1884,7 @@ def self_test() -> int:
     bad += selftest_scope_self_test()
     bad += gated_arms_self_test()
     bad += roundref_self_test(root)
+    bad += stackbase_self_test(root)
     gate = root / "tools" / "ci" / "gate.py"
     if gate.exists():
         sys.path.insert(0, str(root / "tools" / "ci"))
@@ -1916,6 +1927,57 @@ def gated_arms_self_test() -> int:
     return sum(not ok for _, ok in cases)
 
 
+def stackbase_self_test(root: Path) -> int:
+    """A stacked base's own merge is off the merge-subject walk once the clone's
+    origin/main is `main_line_tip` (fail-before: with the base itself as main
+    it is on it); a base on main's line is its own tip (null), as is any base
+    with no origin/main; and the call line in ci_tree_run is pinned."""
+    import inspect
+    import shutil
+    import tempfile
+    sys.path.insert(0, str(root / "tests"))
+    from throwaway_git import throwaway_git_init
+    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-stackbase-"))
+    bad = 0
+
+    def check(label, ok):
+        nonlocal bad
+        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
+        bad += not ok
+    try:
+        env = throwaway_git_init(tmp, "-q", "-b", "main")
+
+        def g(*a):
+            return subprocess.run(("git",) + a, cwd=tmp, env=env, capture_output=True, text=True, check=True).stdout.strip()
+        g("commit", "-q", "--allow-empty", "-m", "c0")
+        c0 = g("rev-parse", "HEAD")
+        g("checkout", "-q", "-b", "stack")
+        g("commit", "-q", "--allow-empty", "-m", "stack work")
+        g("checkout", "-q", "main")
+        g("commit", "-q", "--allow-empty", "-m", "Merge pull request #1 from o/x")
+        main = g("rev-parse", "HEAD")
+        g("checkout", "-q", "stack")
+        g("merge", "-q", "--no-ff", "-m", "Merge origin/main into stack", "main")
+        stack = g("rev-parse", "HEAD")
+        g("commit", "-q", "--allow-empty", "-m", "head work")
+
+        def walk(as_main):
+            end = g("merge-base", "HEAD", as_main)
+            return g("log", "--first-parent", "--format=%H", f"{c0}..{end}").split()
+        check("with the stacked base named main, the stack's own merge is on the walk (fail-before)", stack in walk(stack))
+        check("before origin/main resolves, the base is its own main line tip", main_line_tip(tmp, stack) == stack)
+        g("update-ref", "refs/remotes/origin/main", main)
+        check("a stacked base's main line tip is its merge base with origin/main", main_line_tip(tmp, stack) == main)
+        check("with that tip named main, the stack's own merge is off the walk", stack not in walk(main_line_tip(tmp, stack)))
+        check("a base on main's line is its own tip (null)", main_line_tip(tmp, main) == main and main_line_tip(tmp, c0) == c0)
+    finally:
+        shutil.rmtree(tmp, ignore_errors=True)
+    line = [l for l in inspect.getsource(ci_tree_run).splitlines() if "refs/remotes/origin/main" in l]
+    check("ci_tree_run names main_line_tip origin/main on one `# mut:stackbase` line",
+          len(line) == 1 and "main_line_tip(root, tip)" in line[0] and "# mut:stackbase" in line[0])
+    return bad
+
+
 def roundref_self_test(root: Path) -> int:
     """ci_tree_run's clone gets root's refs/remotes/origin round-roster refs,
     not root's stale local branch (fail-before / pass-after), a null with the

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
