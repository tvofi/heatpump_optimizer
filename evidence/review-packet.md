# Review packet #4018
head: a2186126a665703ac3e366d25c5ae7d73bdd6b8e
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143837757564 success
arch-score / arch-score id=143896832334 success
arm id=143831169779 skipped
budget-raise-gate / budget-raise-gate id=143896831768 success
cancel-superseded id=143896830722 success
codeql id=143896830812 skipped
codeql / Analyze (actions) id=143834756322 success
codeql / Analyze (javascript-typescript) id=143834756416 success
codeql / Analyze (python) id=143834756268 success
gate id=143896830568 success
governance id=143896896109 skipped
governance / env-matrix id=143834756190 success
governance / instrument-self-tests id=143834756204 success
governance / policy-docs id=143834756299 success
governance / record id=143834759246 skipped
governance / wave-script id=143834756150 success
hassfest id=143896832510 skipped
hassfest / hassfest id=143834756087 success
kernel-points id=143896832476 skipped
pr-contract id=143896832189 skipped
pr-contract / pr-contract id=143871929820 success
prelude id=143896888419 success
sweep-self id=143899163584 skipped
tests id=143896832030 skipped
tests / arch-instrument id=143837154728 success
tests / briefs id=143834756230 success
tests / browser id=143837154940 success
tests / ci-ratchet id=143865493130 skipped
tests / claims-autofix id=143864310367 skipped
tests / closure-scope id=143834756221 success
tests / closures id=143837154834 success
tests / closures-autofix id=143865492654 skipped
tests / coverage id=143837154861 success
tests / coverage-ratchet id=143856141142 success
tests / fast (3.14, 1/3) id=143837155030 success
tests / fast (3.14, 2/3) id=143837155097 success
tests / fast (3.14, 3/3) id=143837155252 success
tests / graders-head-copy id=143856141229 success
tests / lane-proofs id=143864306648 success
tests / mutation id=143834756300 success
tests / mutation-autofix id=143845645546 skipped
tests / mutation-pins id=143845643829 skipped
tests / nightly-ha id=143837158488 skipped
tests / nightly-status id=143834756369 failure
tests / replay id=143837158397 skipped
tests / typing id=143837154809 success
validate id=143896891160 skipped
validate / validate-hacs id=143834756046 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item bea35e5e: R11-CARRY-LOOP-POLICY: R11-CARRY-LOOP-POLICY resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         node tools/policy/policy_lint.mjs --stats --since <tag>
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs --budgets <file>
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 3 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.claude/rules/finding-propagation.md b/.claude/rules/finding-propagation.md
index 5383c4f55b..482621ec13 100644
--- a/.claude/rules/finding-propagation.md
+++ b/.claude/rules/finding-propagation.md
@@ -27,17 +27,12 @@ that has not started:
 - **removes an option it was expected to have** — a dependency will not install,
   a budget it was to spend has been spent, an interface is not available.
 
-No "importance" threshold gates this: if it changes what a later stage must
-do, it is carried.
-
 ## A comment is not propagation
 
 **A PR comment, an issue comment, and the record are not propagation.** They
 record the finding; they do not deliver it. The test is **where the seat who
 needs this will be looking**: its own brief, the role contract under
-`dev/governance/roles/`, `CLAUDE.md`. It will not read the comments of a PR that
-merged before it started; a finding left only there is re-derived or, usually,
-not at all.
+`dev/governance/roles/`, `CLAUDE.md`.
 
 ## What to write
 
@@ -50,6 +45,9 @@ not at all.
   was refused, name the refusal and what it turned on.
 - **Give the numbers a re-measurement instruction.** Carried figures are
   snapshots; the stage is judged against its own merge-base.
+- **Ask nothing a gate refuses** (a failing test kept red): such a carry is an
+  instruction against the contract (`CLAUDE.md`); the gate binds, the body
+  reports the ask.
 
 ## Where it goes
 
@@ -57,8 +55,7 @@ not at all.
   places, and both must receive it**: a live group's `brief` string in its
   roster, the round's under `dev/programme/rosters/` or a web-fix-wave
   `groupsFile` under `.claude/workflows/`, which the next session reads; and
-  any out-of-tree brief file a running session hands its seats. Carrying to the
-  scratch copy alone leaves the tree, which survives the session, unchanged.
+  any out-of-tree brief file a running session hands its seats.
 - **Constrains every seat** → the **role contract** it belongs to under
   `dev/governance/roles/` (`fixer.md`, `fix-review.md`, `judge.md`), **once**:
   every seat of that role reads it. Copied into each brief it goes stale
@@ -68,6 +65,9 @@ not at all.
   not `carry_receivable` is none: the seam's live owner is, else the producer (tvofi 2026-11-10).
   `brief_lint.mjs` states the fields and refuses a carry at an issue a live
   group covers, so no stage has two destinations.
+- **Needs what only a handed-off, unmerged predecessor holds** → that
+  predecessor's roster group, never its frozen head; the dependent stage takes
+  it as `after:` and starts from main once the predecessor merges.
 - **A sibling seam in the same stage** — an open seam the enumeration rule returns
   (`fixer.md` step 8) — goes to **a new issue filed by the same pull request**, or a
   carry file under the branch above. This rule's other destinations are stages
@@ -94,8 +94,5 @@ a finding in the orchestrator's out-of-tree ledger, which only the next session
 `tools/audit/carry_audit.py` refuses a missing marker and a destination gone or
 unreceivable (`pr-contract`; the train's pre-flight).
 
-**Name a destination that exists.** A carry to a file `git grep` cannot find is
-not a carry.
-
 **Verify the write landed.** A scripted edit matching nothing reports success; read the destination back: `brief_lint.mjs` does it for a roster and a
 carry file, and nothing for a role contract.
diff --git a/.cursor/rules/finding-propagation.mdc b/.cursor/rules/finding-propagation.mdc
index 16b9e3dd11..52b8a486f1 100644
--- a/.cursor/rules/finding-propagation.mdc
+++ b/.cursor/rules/finding-propagation.mdc
@@ -24,17 +24,12 @@ that has not started:
 - **removes an option it was expected to have** — a dependency will not install,
   a budget it was to spend has been spent, an interface is not available.
 
-No "importance" threshold gates this: if it changes what a later stage must
-do, it is carried.
-
 ## A comment is not propagation
 
 **A PR comment, an issue comment, and the record are not propagation.** They
 record the finding; they do not deliver it. The test is **where the seat who
 needs this will be looking**: its own brief, the role contract under
-`dev/governance/roles/`, `CLAUDE.md`. It will not read the comments of a PR that
-merged before it started; a finding left only there is re-derived or, usually,
-not at all.
+`dev/governance/roles/`, `CLAUDE.md`.
 
 ## What to write
 
@@ -47,6 +42,9 @@ not at all.
   was refused, name the refusal and what it turned on.
 - **Give the numbers a re-measurement instruction.** Carried figures are
   snapshots; the stage is judged against its own merge-base.
+- **Ask nothing a gate refuses** (a failing test kept red): such a carry is an
+  instruction against the contract (`CLAUDE.md`); the gate binds, the body
+  reports the ask.
 
 ## Where it goes
 
@@ -54,8 +52,7 @@ not at all.
   places, and both must receive it**: a live group's `brief` string in its
   roster, the round's under `dev/programme/rosters/` or a web-fix-wave
   `groupsFile` under `.claude/workflows/`, which the next session reads; and
-  any out-of-tree brief file a running session hands its seats. Carrying to the
-  scratch copy alone leaves the tree, which survives the session, unchanged.
+  any out-of-tree brief file a running session hands its seats.
 - **Constrains every seat** → the **role contract** it belongs to under
   `dev/governance/roles/` (`fixer.md`, `fix-review.md`, `judge.md`), **once**:
   every seat of that role reads it. Copied into each brief it goes stale
@@ -65,6 +62,9 @@ not at all.
   not `carry_receivable` is none: the seam's live owner is, else the producer (tvofi 2026-11-10).
   `brief_lint.mjs` states the fields and refuses a carry at an issue a live
   group covers, so no stage has two destinations.
+- **Needs what only a handed-off, unmerged predecessor holds** → that
+  predecessor's roster group, never its frozen head; the dependent stage takes
+  it as `after:` and starts from main once the predecessor merges.
 - **A sibling seam in the same stage** — an open seam the enumeration rule returns
   (`fixer.md` step 8) — goes to **a new issue filed by the same pull request**, or a
   carry file under the branch above. This rule's other destinations are stages
@@ -91,8 +91,5 @@ a finding in the orchestrator's out-of-tree ledger, which only the next session
 `tools/audit/carry_audit.py` refuses a missing marker and a destination gone or
 unreceivable (`pr-contract`; the train's pre-flight).
 
-**Name a destination that exists.** A carry to a file `git grep` cannot find is
-not a carry.
-
 **Verify the write landed.** A scripted edit matching nothing reports success; read the destination back: `brief_lint.mjs` does it for a roster and a
 carry file, and nothing for a role contract.
diff --git a/dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md b/dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md
new file mode 100644
index 0000000000..999e2746b5
--- /dev/null
+++ b/dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md
@@ -0,0 +1,73 @@
+# R11-CARRY-UNTAUGHT-KEYING: #3369's keying question decided -- a recorded refusal
+
+The question `R10-RCA-FRICTION-OTHER-FAMILY-P2.md` section 1 left open: should
+`statsFamilies` (`tools/policy/policy_lint.mjs`) subtract declared-family
+members from the derived `other (untaught)` family? Routed as R11-CARRY-LOOP-POLICY
+carry 6 (R11-INTAKE-R10-RESIDUE carry 71).
+
+**Merge base** `5b5d86ff383a44e8cb40b7a95c56aad619d40c66` (`origin/main`, 2026-12-02T17:30Z).
+
+## 1. The carry reproduces
+
+`node tools/policy/policy_lint.mjs --stats --since <tag>` at the base, the
+`other (untaught) (family)` row (PRs / entries):
+
+| window | row | over threshold 3 |
+|---|---|---|
+| `v10.1.10..origin/main` | 4 / 11 (of 15; ci-red, tests-red, test-red file their own) | yes |
+| `v10.1.12..origin/main` | 4 / 11 (of 10; ci-red, tests-red file their own) | yes |
+| `v10.1.14..origin/main` | 3 / 13 | yes |
+
+## 2. The keying change moves nothing: refused
+
+Rule: the untaught members are the `CENSUS\tverdict class` keys of a `--stats`
+output not in `.claude/workflows/web-fix-wave.js`'s `VERDICT_CLASSES` literal
+nor `merge`; a declared member is one in any `FRICTION_FAMILIES` `members` array.
+Enumerator, run from the checkout root with the saved `--stats` outputs:
+
+```js
+// node probe.mjs stats-<tag>.txt ...
+import fs from 'fs'
+const src = fs.readFileSync('tools/policy/policy_lint.mjs', 'utf8')
+const at = src.indexOf('const FRICTION_FAMILIES = [')
+const fam = [...src.slice(at, src.indexOf(']\n', at) + 2).matchAll(/members: \[([^\]]*)\]/g)]
+  .flatMap((m) => [...m[1].matchAll(/'([^']+)'/g)].map((x) => x[1]))
+const lit = fs.readFileSync('.claude/workflows/web-fix-wave.js', 'utf8').match(/const VERDICT_CLASSES = \[([^\]]*)\]/)[1]
+const taught = new Set([...lit.matchAll(/'([^']+)'/g)].map((x) => x[1]).concat(['merge']))
+for (const f of process.argv.slice(2)) {
+  const keys = [...fs.readFileSync(f, 'utf8').matchAll(/^CENSUS\tverdict class\t\d+\t\d+\t(.+)$/gm)].map((m) => m[1])
+  const untaught = keys.filter((k) => !taught.has(k))
+  const inDeclared = untaught.filter((k) => fam.includes(k))
+  console.log(f, 'untaught members', untaught.length, 'in a declared family', inDeclared.length, JSON.stringify(inDeclared))
+}
+```
+
+| window | untaught members | of them in a declared family |
+|---|---|---|
+| `v10.1.10` | 19 | 1 (`mutation-survivor`) |
+| `v10.1.12` | 17 | 0 |
+| `v10.1.14` | 13 | 0 |
+
+Null control: the `v10.1.10` window holds a declared member, and the probe
+prints it, so a zero is not the probe's blindness. Subtracting declared members
+removes at most that one key's pull requests from one window and none from the
+other two; the family stays over threshold where the change acts on nothing.
+The change is refused.
+
+## 3. The vocabulary ruling: refused
+
+An untaught word that recurs already files its own line, and the family leaves
+its pull requests out (#2410; `ci-red`, `tests-red`, `test-red` above). What
+remains is the spelling dispersion `R10-RCA-OTHER-UNTAUGHT.md` section 6 item 1
+refused to teach as noise; no window here adds a word over threshold that
+does not already file. Teaching words adds grammar the wave and
+`fix-review.md` must carry, against no recurrence the lane does not already
+count.
+
+## 4. Disposition
+
+#3369 stays open as the family's standing drift signal: `tools/policy/friction_issues.mjs`
+edits an open issue of the exact title in place and files a new one when the
+match is closed (`decide`, unless that window is already disposed), so closing
+it is what re-files it each tag. Cost zero; nothing is built. Under loop card L8 the family
+is read once at round end, with the rest of machinery friction.
diff --git a/dev/governance/roles/design-review.md b/dev/governance/roles/design-review.md
index 8bdd964e79..f10f253748 100644
--- a/dev/governance/roles/design-review.md
+++ b/dev/governance/roles/design-review.md
@@ -38,15 +38,14 @@ hint, a test to add or an edge case goes in the note's "Notes for the fixer"
 section as a carried observation, `Carry: <group> (item <id>)`, or
 `Carry: dismissed: <reason of two or more words> (item <id>)`, colon required
 (`carry_audit.py`'s grammar); the fixer and fix review own it from there.
-`revise` is only for a defect in the design itself: the seam, the shape, the
-sibling sites, the evidence plan or the cost (R10-SCORES: 8 → 4 → approve).
+`revise` is only for a defect steps 1-6 name (R10-SCORES: 8 → 4 → approve).
 
 **Decisions are routed, not revised.** A point only the orchestrator or owner
 can settle (scope, ordering, a product trade-off) is marked
 `decision: orchestrator` or `decision: owner`, goes to them in the first round,
-and is no revise point.
+and is no revise point. One still open at `approve` is named on the verdict,
+and no fixer is dispatched before its ruling is quoted there.
 
-**Three notes at most**, as in `fixer.md`'s "past three rounds, re-cut rather
-than repair". If the third still draws `revise`, the
+**Three notes at most** (`fixer.md`). If the third still draws `revise`, the
 designer re-cuts to the minimal shape the fixer can start from, and the
 remaining points become carries.
diff --git a/dev/governance/rules/finding-propagation.md b/dev/governance/rules/finding-propagation.md
index 5383c4f55b..482621ec13 100644
--- a/dev/governance/rules/finding-propagation.md
+++ b/dev/governance/rules/finding-propagation.md
@@ -27,17 +27,12 @@ that has not started:
 - **removes an option it was expected to have** — a dependency will not install,
   a budget it was to spend has been spent, an interface is not available.
 
-No "importance" threshold gates this: if it changes what a later stage must
-do, it is carried.
-
 ## A comment is not propagation
 
 **A PR comment, an issue comment, and the record are not propagation.** They
 record the finding; they do not deliver it. The test is **where the seat who
 needs this will be looking**: its own brief, the role contract under
-`dev/governance/roles/`, `CLAUDE.md`. It will not read the comments of a PR that
-merged before it started; a finding left only there is re-derived or, usually,
-not at all.
+`dev/governance/roles/`, `CLAUDE.md`.
 
 ## What to write
 
@@ -50,6 +45,9 @@ not at all.
   was refused, name the refusal and what it turned on.
 - **Give the numbers a re-measurement instruction.** Carried figures are
   snapshots; the stage is judged against its own merge-base.
+- **Ask nothing a gate refuses** (a failing test kept red): such a carry is an
+  instruction against the contract (`CLAUDE.md`); the gate binds, the body
+  reports the ask.
 
 ## Where it goes
 
@@ -57,8 +55,7 @@ not at all.
   places, and both must receive it**: a live group's `brief` string in its
   roster, the round's under `dev/programme/rosters/` or a web-fix-wave
   `groupsFile` under `.claude/workflows/`, which the next session reads; and
-  any out-of-tree brief file a running session hands its seats. Carrying to the
-  scratch copy alone leaves the tree, which survives the session, unchanged.
+  any out-of-tree brief file a running session hands its seats.
 - **Constrains every seat** → the **role contract** it belongs to under
   `dev/governance/roles/` (`fixer.md`, `fix-review.md`, `judge.md`), **once**:
   every seat of that role reads it. Copied into each brief it goes stale
@@ -68,6 +65,9 @@ not at all.
   not `carry_receivable` is none: the seam's live owner is, else the producer (tvofi 2026-11-10).
   `brief_lint.mjs` states the fields and refuses a carry at an issue a live
   group covers, so no stage has two destinations.
+- **Needs what only a handed-off, unmerged predecessor holds** → that
+  predecessor's roster group, never its frozen head; the dependent stage takes
+  it as `after:` and starts from main once the predecessor merges.
 - **A sibling seam in the same stage** — an open seam the enumeration rule returns
   (`fixer.md` step 8) — goes to **a new issue filed by the same pull request**, or a
   carry file under the branch above. This rule's other destinations are stages
@@ -94,8 +94,5 @@ a finding in the orchestrator's out-of-tree ledger, which only the next session
 `tools/audit/carry_audit.py` refuses a missing marker and a destination gone or
 unreceivable (`pr-contract`; the train's pre-flight).
 
-**Name a destination that exists.** A carry to a file `git grep` cannot find is
-not a carry.
-
 **Verify the write landed.** A scripted edit matching nothing reports success; read the destination back: `brief_lint.mjs` does it for a roster and a
 carry file, and nothing for a role contract.
diff --git a/dev/programme/delivery/4018.md b/dev/programme/delivery/4018.md
new file mode 100644
index 0000000000..de41ab456d
--- /dev/null
+++ b/dev/programme/delivery/4018.md
@@ -0,0 +1 @@
+- [#4018](https://github.com/tvofi/heatpump_optimizer/pull/4018) — **open**, R11-CARRY-loop-policy-p2: loop policy carries, part 2 (R11-CARRY-LOOP-POLICY)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
