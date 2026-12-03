# Review packet #4053
head: 5b1b94d84cdbc42ef944cb66a53cb0fbddd94635
base: 69c36b44489d7f647ab64725fc361f0b33a6f4a2

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144340330681 success
arch-score / arch-score id=144340100453 success
budget-raise-gate / budget-raise-gate id=144340100292 success
cancel-superseded id=144337117312 success
codeql id=144340103009 skipped
codeql / Analyze (actions) id=144339763037 success
codeql / Analyze (javascript-typescript) id=144339763003 success
codeql / Analyze (python) id=144339763280 success
gate id=144342508797 queued
governance id=144340104887 skipped
governance / env-matrix id=144339762497 in_progress
governance / instrument-self-tests id=144339762734 in_progress
governance / policy-docs id=144339762689 in_progress
governance / record id=144339765199 skipped
governance / wave-script id=144339762669 success
hassfest id=144340102638 skipped
hassfest / hassfest id=144339762847 success
kernel-points id=144340102973 skipped
pr-contract id=144342512424 skipped
prelude id=144337118069 success
tests id=144340103389 skipped
tests / arch-instrument id=144341801871 in_progress
tests / briefs id=144339762999 success
tests / browser id=144341801514 success
tests / closure-scope id=144339763112 success
tests / closures id=144341801737 in_progress
tests / coverage id=144341801629 in_progress
tests / fast (3.14, 1/4) id=144341801633 in_progress
tests / fast (3.14, 2/4) id=144341802045 in_progress
tests / fast (3.14, 3/4) id=144341801684 in_progress
tests / fast (3.14, 4/4) id=144341801852 in_progress
tests / mutation id=144339763221 success
tests / mutation-autofix id=144341767904 skipped
tests / mutation-pins id=144341768160 skipped
tests / nightly-ha id=144341804748 skipped
tests / nightly-status id=144339763251 failure
tests / replay id=144341806964 skipped
tests / typing id=144341801508 success
validate id=144340103823 skipped
validate / validate-hacs id=144339762854 success

## Refusals
none

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 144339762734: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tests/ci_ratchet.py --self-test
             `tests/ci_ratchet.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/review_packet.py --self-test
             `tools/audit/seat/review_packet.py` is in the tree at this head
  ok         python3 -I dev/audit/harnesses/probe_verdict_census.py --seat-dir <DIR>/tools/audit/seat --max 20
             `dev/audit/harnesses/probe_verdict_census.py` is in the tree at this head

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
diff --git a/.claude/workflows/web-fix-wave.js b/.claude/workflows/web-fix-wave.js
index f4f45a6982..e4c093ea3a 100644
--- a/.claude/workflows/web-fix-wave.js
+++ b/.claude/workflows/web-fix-wave.js
@@ -160,8 +160,22 @@ if (!groupsFile) throw new Error('args.groupsFile is required: a wave runs from
 // a roster is a record of what happened, and rewriting one to suit the script is
 // how the record stops being evidence. `pending` normalises to null, which is
 // the fresh-fixer path -- the same outcome as before, but reached deliberately.
-const STAGE_ALIASES = { 'in-review': 'review', pending: null }
-const KNOWN_STAGES = ['done', 'merge', 'review', 'fix', 'blocked', 'in-review', 'pending']
+// Every stage tools/audit/seat/roster_lib.py's STAGE_KIND registers (the writer's
+// vocabulary: roster_edit.py refuses any other word) is known here, and routed to one
+// of this script's branches; check-wave-script.mjs refuses a registered word missing
+// (R11-CARRY-MACHINERY-CHECK carry 5: 15 of 18 were). The derivable words before any
+// work starts take the fresh-fixer path; a word naming work live in another seat
+// (design, a fixer, a handoff) or a settled disposition is HELD like `blocked`: the
+// wave starts no second fixer over it and records it for the orchestrator.
+const STAGE_ALIASES = {
+  'in-review': 'review', pending: null, 'not-started': null, planned: null, queued: null,
+  design: 'blocked', 'design-review': 'blocked', 'in-progress': 'blocked', 'in-flight': 'blocked',
+  fixing: 'blocked', handoff: 'blocked', 'rca-done': 'blocked', deferred: 'blocked',
+  refused: 'blocked', refuted: 'blocked', absorbed: 'blocked', 'carries-open': 'blocked',
+}
+const KNOWN_STAGES = ['done', 'merge', 'review', 'fix', 'blocked', 'in-review', 'pending',
+  'not-started', 'planned', 'queued', 'design', 'design-review', 'in-progress', 'in-flight',
+  'fixing', 'handoff', 'rca-done', 'deferred', 'refused', 'refuted', 'absorbed', 'carries-open']
 const normaliseStage = (raw) =>
   raw == null ? null : raw in STAGE_ALIASES ? STAGE_ALIASES[raw] : raw
 
@@ -206,6 +220,13 @@ const VERDICT_CLASSES = [
   // mechanical review's `selftest_absorb.py verify` printed a line other than
   // SELFTEST-ABSORB VERIFIED, so the regenerated table and the head's differ.
   'absorb-verify',
+  // fixer.md's mechanical-only paragraph (tvofi, 2026-11-09) and bus.sh's
+  // MECHANICAL_CLASSES, which reads a block's class to dispatch without a
+  // re-cut: a word bus.sh routes and this list lacks is one parseVerdict sends
+  // to `other` (carry 5 of R11-CARRY-MACHINERY-CHECK, D13-s2-01: 9 of 12).
+  // bus.sh's self-test refuses a MECHANICAL_CLASSES word missing here.
+  'ci-red', 'ci-wait', 'ci-pending', 'ci-cancelled', 'red-unanswered', 'body',
+  'contract', 'carry', 'ungated',
 ]
 // A class that means the fix is sound but the PROCESS owes an answer. The
 // root-cause seat runs beside a fix and never inside it (root-cause.md), so it
@@ -244,6 +265,15 @@ const VERDICT_CLAUSES = {
   'root-cause-detectable': 'fix-review.md step 11',
   'root-cause-unrecorded': 'fix-review.md step 11',
   'absorb-verify': null,
+  'ci-red': null,
+  'ci-wait': null,
+  'ci-pending': null,
+  'ci-cancelled': null,
+  'red-unanswered': null,
+  'body': null,
+  'contract': null,
+  'carry': null,
+  'ungated': null,
 }
 
 // The SHA must be the full 40-hex head SHA, not an unconstrained \S+: an
@@ -474,11 +504,12 @@ const runGroup = async (g) => {
 
   // stage 'blocked': a reviewer returned a blocked verdict and nobody has acted
   // on it. A fresh fixer would not see the verdict, so this is the orchestrator's
-  // to resolve; the wave records it and moves on rather than guessing.
+  // to resolve; the wave records it and moves on rather than guessing. A held
+  // registered stage (STAGE_ALIASES maps it to blocked) takes this branch too.
   if (stage === 'blocked') {
-    log(`${g.group}: resume.stage is blocked -- ${g.resume.note ?? 'no note'} -- skipping, the orchestrator resolves a blocked group`)
+    log(`${g.group}: resume.stage is ${g.resume.stage} -- ${g.resume.note ?? 'no note'} -- skipping, the orchestrator resolves a held group`)
     return { group: g.group, issues: g.issues, pr: g.resume.pr ?? g.resume.open_pr ?? null,
-      head_sha: g.resume.head_sha ?? null, merged: false, skipped: 'blocked', reason: g.resume.note ?? 'blocked' }
+      head_sha: g.resume.head_sha ?? null, merged: false, skipped: g.resume.stage, reason: g.resume.note ?? g.resume.stage }
   }
 
   if (stage === 'done') {
diff --git a/dev/audit/harnesses/pin_only_vs_carry.py b/dev/audit/harnesses/pin_only_vs_carry.py
new file mode 100644
index 0000000000..ba5e58b1af
--- /dev/null
+++ b/dev/audit/harnesses/pin_only_vs_carry.py
@@ -0,0 +1,106 @@
+#!/usr/bin/env python3
+"""pin_only_vs_carry.py -- mutant_run.py --pin-only against the review gate's carry (R11-CARRY-MACHINERY-CHECK carry 6).
+
+Builds a throwaway repository whose reviewed head holds one mutation-ledger
+row, then three single `ci: pin killed mutants` commits on it: one adding a
+row as github-actions[bot] (the mutation-autofix shape), one rewriting the
+row the reviewed head already holds, and one adding a row under the bot's
+name with another email. Each is judged by the review gate,
+``tools/audit/seat/review_carry.py:classify`` (which reaches
+``tools/pr/app_approve.sh --carry``), and by ``mutant_run.pin_only``.
+
+    python3 -I dev/audit/harnesses/pin_only_vs_carry.py [tree]
+
+``tree`` defaults to this checkout; pass another checkout to measure its
+copies of the two tools. RESULT lines count the shapes each carries, and the
+shapes ``--pin-only`` carries that the gate re-reviews.
+
+EXPECTED RESULT shapes=3
+EXPECTED RESULT gate_carries=1
+EXPECTED RESULT pin_only_carries=3
+EXPECTED RESULT pin_only_over_gate=2
+"""
+from __future__ import annotations
+
+import importlib.util
+import os
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+TREE = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]).resolve()
+BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
+ENV = {**os.environ, **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER")
+                        for k, v in (("NAME", "t"), ("EMAIL", "t@t"))},
+       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
+
+
+def load(rel: str):
+    spec = importlib.util.spec_from_file_location(Path(rel).stem, TREE / rel)
+    mod = importlib.util.module_from_spec(spec)
+    sys.modules[spec.name] = mod
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def git(repo: Path, *args: str, who: tuple[str, str] | None = None) -> str:
+    env = dict(ENV)
+    if who:
+        env.update(GIT_AUTHOR_NAME=who[0], GIT_AUTHOR_EMAIL=who[1],
+                   GIT_COMMITTER_NAME=who[0], GIT_COMMITTER_EMAIL=who[1])
+    return subprocess.run(["git", "-C", str(repo), *args], check=True,
+                          capture_output=True, text=True, env=env).stdout.strip()
+
+
+def main() -> int:
+    carry = load("tools/audit/seat/review_carry.py")
+    mutant = load("tools/audit/seat/mutant_run.py")
+    root = Path(tempfile.mkdtemp(prefix="pin_only_vs_carry."))
+    origin, seat = root / "origin.git", root / "seat"
+    sys.path.insert(0, str(TREE / "tests"))
+    from throwaway_git import throwaway_git_init
+    throwaway_git_init(str(origin), "-q", "--bare")
+    ENV.update(throwaway_git_init(str(seat), "-q", "-b", "main"))
+    git(seat, "remote", "add", "origin", str(origin))
+    git(seat, "commit", "-q", "--allow-empty", "-m", "base")
+    git(seat, "push", "-q", "origin", "HEAD:refs/heads/main")
+    git(seat, "fetch", "-q", "origin")
+    (seat / "tests" / "mutation_ledger").mkdir(parents=True)
+    (seat / "code.txt").write_text("reviewed\n")
+    (seat / "tests" / "mutation_ledger" / "a.json").write_text('{"row": "reviewed"}\n')
+    git(seat, "add", "-A")
+    git(seat, "commit", "-q", "-m", "reviewed: the code and its ledger row")
+    reviewed = git(seat, "rev-parse", "HEAD")
+    main = git(seat, "rev-parse", "origin/main")
+    shapes = (("add-row", "b.json", BOT), ("rewrite-reviewed-row", "a.json", BOT),
+              ("other-email", "b.json", (BOT[0], "someone@example.invalid")))
+    gate_n = pin_n = over = 0
+    for name, row, who in shapes:
+        git(seat, "checkout", "-q", "--detach", reviewed)
+        (seat / "tests" / "mutation_ledger" / row).write_text('{"row": "pinned"}\n')
+        git(seat, "add", "-A")
+        git(seat, "commit", "-q", "-m", "ci: pin killed mutants", who=who)
+        head = git(seat, "rev-parse", "HEAD")
+        git(seat, "push", "-q", "-f", "origin", head + ":refs/heads/carried-head")
+        cwd = os.getcwd()
+        os.chdir(seat)
+        try:
+            verdict = carry.classify(str(seat), reviewed, head, main)[0]
+        finally:
+            os.chdir(cwd)
+        gate = verdict == carry.CARRY
+        pin = mutant.pin_only(seat, reviewed, head) is None
+        gate_n += gate
+        pin_n += pin
+        over += pin and not gate
+        print(f"  {name:22s} gate {verdict:12s} pin-only {'PIN-ONLY' if pin else 'MOVED'}")
+    print(f"RESULT shapes={len(shapes)}")
+    print(f"RESULT gate_carries={gate_n}")
+    print(f"RESULT pin_only_carries={pin_n}")
+    print(f"RESULT pin_only_over_gate={over}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/programme/delivery/4053.md b/dev/programme/delivery/4053.md
new file mode 100644
index 0000000000..a2be4afa33
--- /dev/null
+++ b/dev/programme/delivery/4053.md
@@ -0,0 +1 @@
+- [#4053](https://github.com/tvofi/heatpump_optimizer/pull/4053) — **open**, machinery check: register the KNOWN_STAGES grammar's two readers; each pin arm checks its own answer (R11-CARRY-MACHINERY-CHECK)
diff --git a/tests/closures.json b/tests/closures.json
index bf2e1dff99..6f49b96441 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5531,6 +5531,7 @@
    "dev/audit/harnesses/nightly_drain_breakdown.py",
    "dev/audit/harnesses/owner_only_channel.py",
    "dev/audit/harnesses/owner_only_mutants.py",
+   "dev/audit/harnesses/pin_only_vs_carry.py",
    "dev/audit/harnesses/prepr_6d_arms.py",
    "dev/audit/harnesses/prepr_slot_nested.py",
    "dev/audit/harnesses/probe_verdict_census.py",
diff --git a/tools/audit/seat/bus.sh b/tools/audit/seat/bus.sh
index 2045fe1c6d..085aa6af1c 100755
--- a/tools/audit/seat/bus.sh
+++ b/tools/audit/seat/bus.sh
@@ -2353,6 +2353,13 @@ B
         | grep -o '`[a-z][a-z-]*`' | tr -d '`' | sort -u | tr '\n' ' ')
   [ -n "$pol" ] && [ "$pol" = "$(printf '%s\n' $MECHANICAL_CLASSES | sort -u | tr '\n' ' ')" ]
   expect "fixer.md's mechanical-only paragraph names exactly MECHANICAL_CLASSES (carry 11)" $?
+  # One vocabulary (D13-s2-01): a class this routes is one the wave's parseVerdict
+  # keeps, so every MECHANICAL_CLASSES word is in web-fix-wave.js's VERDICT_CLASSES literal.
+  vc=$(awk '/^const VERDICT_CLASSES = \[/ { on = 1 } on; on && /^\]/ { exit }' "$ROOT/.claude/workflows/web-fix-wave.js" \
+       | grep -v '^ *//' | grep -o "'[a-z][a-z0-9-]*'" | tr -d "'" | sort -u)
+  miss=$(printf '%s\n' $MECHANICAL_CLASSES | sort -u | comm -23 - <(printf '%s\n' "$vc"))
+  [ -n "$vc" ] && [ -z "$miss" ]
+  expect "every MECHANICAL_CLASSES word is a web-fix-wave.js VERDICT_CLASSES word (missing: ${miss//$'\n'/ })" $?
   n=41
   for c in $pol root-cause-unanswered preflight-mismatch; do
     blk4 $n "$c"; out=$(run dispatch $n "$h1" cmsg_T); rc=$?
diff --git a/tools/audit/seat/review_carry.py b/tools/audit/seat/review_carry.py
index aa43e1ac18..d05e734105 100755
--- a/tools/audit/seat/review_carry.py
+++ b/tools/audit/seat/review_carry.py
@@ -346,6 +346,40 @@ def self_test():
     v, _, _, _ = answer(reviewed, bot)
     check("a bot-subject commit after a code move answers FRESH-REVIEW", v, FRESH)
 
+    # mutation-autofix's pin commit alone (tests.yml, github-actions[bot],
+    # `ci: pin killed mutants`) leaves the reviewed diff where it was, so the
+    # review it follows carries and no reviewer is re-dispatched. The arm is
+    # app_approve.sh's bot_paths/bot_author, the same one the merge verdict
+    # carries through; a row the reviewed head already holds stays reviewed
+    # content, so a pin rewriting it, or one by another author, is a re-review.
+    def pin(parent, path, text, email="41898282+github-actions[bot]@users.noreply.github.com"):
+        _t(seat, "checkout", "-q", "--detach", parent)
+        os.makedirs(os.path.dirname(os.path.join(seat, path)), exist_ok=True)
+        with open(os.path.join(seat, path), "w") as fh:
+            fh.write(text)
+        _t(seat, "add", path)
+        who = {"GIT_%s_%s" % (r, k): x for r in ("AUTHOR", "COMMITTER")
+               for k, x in (("NAME", "github-actions[bot]"), ("EMAIL", email))}
+        subprocess.run(["git", "-C", seat, "commit", "-q", "-m", "ci: pin killed mutants"],
+                       check=True, env={**_GIT_ENV, **who})
+        return _t(seat, "rev-parse", "HEAD").strip()
+
+    _t(seat, "checkout", "-q", "-b", "fix/pin", reviewed)
+    os.makedirs(os.path.join(seat, "tests", "mutation_ledger"))
+    with open(os.path.join(seat, "tests", "mutation_ledger", "a.json"), "w") as fh:
+        fh.write("{\"row\": \"reviewed\"}\n")
+    _t(seat, "add", "tests")
+    pin_base = _commit(seat, "reviewed: the code and its ledger row")
+    # Each arm reads its own answer, never a name an earlier arm bound.
+    check("a mutation-autofix pin commit adding a ledger row answers CARRY",
+          answer(pin_base, pin(pin_base, "tests/mutation_ledger/b.json", "{\"row\": \"pinned\"}\n"))[0], CARRY)
+    check("a pin commit rewriting a ledger row the reviewed head holds answers FRESH-REVIEW",
+          answer(pin_base, pin(pin_base, "tests/mutation_ledger/a.json", "{\"row\": \"rewritten\"}\n"))[0], FRESH)
+    check("the same pin commit under the bot's name and another email answers FRESH-REVIEW",
+          answer(pin_base, pin(pin_base, "tests/mutation_ledger/b.json", "{\"row\": \"pinned\"}\n",
+                               email="someone@example.invalid"))[0], FRESH)
+    _t(seat, "checkout", "-q", "fix/x")
+
     # L6: a commit of the branch's own that leaves the reviewed patch as it
     # was -- a revert and its re-apply -- carries; a re-apply one byte away
     # does not. Both are non-merge commits, so only app_approve.sh decides.
diff --git a/tools/audit/seat/roster_lib.py b/tools/audit/seat/roster_lib.py
index 5997af9b14..dd4e6adcdb 100644
--- a/tools/audit/seat/roster_lib.py
+++ b/tools/audit/seat/roster_lib.py
@@ -1343,6 +1343,13 @@ def _self_test() -> int:
     check("the views partition the registry (derivable + disposition)",
           set(DERIVABLE) | set(DISPOSITION) == set(STAGES)
           and not set(DERIVABLE) & set(DISPOSITION), STAGE_KIND)
+    wave = (_ROOT / ".claude/workflows/web-fix-wave.js").read_text(encoding="utf-8")
+    lit = re.search(r"const KNOWN_STAGES = \[([^\]]*)\]", wave)
+    known = re.findall(r"'([a-z-]+)'", lit.group(1)) if lit else []
+    absent = [w for w in STAGES if w not in known]
+    print(f"  scope  {len(STAGES)} registered stage(s), {len(absent)} absent from web-fix-wave.js KNOWN_STAGES")
+    check("every STAGE_KIND word is one .claude/workflows/web-fix-wave.js KNOWN_STAGES knows (the wave routes or holds it)",
+          bool(lit) and bool(known) and not absent, f"absent={absent}")
     check("live claims are derivable (a merge can close them) and live",
           set(LIVE_CLAIM) <= set(DERIVABLE) and set(LIVE_CLAIM) <= set(LIVE),
           (LIVE_CLAIM, LIVE))
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 5c78ab5a5d..fa35f730d8 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -10218,6 +10218,7 @@
   "roster-library": {
    "run_sha": "ef4cbcbdebfe734c9270dab5c152611820d5f1abdb65bb51f459535bf08e8287",
    "files": [
+    ".claude/workflows/web-fix-wave.js",
     "dev/audit/config/bugclasses.json",
     "tests/throwaway_git.py",
     "tools/audit/seat/roster_lib.py",
@@ -12124,6 +12125,7 @@
   "verdict-bus": {
    "run_sha": "a781e6b79a8ef1a37712210f6277a5db65f5e0347994818965eac6f5d54e737d",
    "files": [
+    ".claude/workflows/web-fix-wave.js",
     ".github/CODEOWNERS",
     ".github/workflows/ci.yml",
     ".github/workflows/tests.yml",
diff --git a/tools/policy/agreement.mjs b/tools/policy/agreement.mjs
index 24f480457b..af7de9e3dc 100644
--- a/tools/policy/agreement.mjs
+++ b/tools/policy/agreement.mjs
@@ -576,6 +576,8 @@ const SHARED_GRAMMARS = {
   "const VERDICT_CLASSES = \\[([^\\]]*)\\]": "identical:the wave script's verdict-class list extractor, read in three tools",
   "const VERDICT_RE = new RegExp\\(\\n([\\s\\S]*?)\\n\\)": "identical:the wave script's verdict-regex extractor, read in two tools",
   "'([a-z][a-z0-9-]*)'": "identical:the word extractor applied to the VERDICT_CLASSES array text",
+  "const KNOWN_STAGES = \\[([^\\]]*)\\]": "identical:the wave script's stage-list extractor, read by check-wave-script.mjs (the rosters' stages) and roster_lib.py's self-test (STAGE_KIND's words)",
+  "'([a-z-]+)'": "identical:the word extractor applied to the KNOWN_STAGES array text, in the same two readers",
   "\\/rules\\/branches\\/main": "not-a-concept:an API path suffix; counts.mjs strips it, field_coverage.mjs matches whole paths",
   "rulesets": "not-a-concept:the GitHub endpoint word, no grammar of ours",
   "(?:\\||-\\[#\\d+\\])": "identical:the Delivery-status row anchor, counts.mjs and policy_lint.mjs",
diff --git a/tools/policy/check-wave-script.mjs b/tools/policy/check-wave-script.mjs
index 6a9e900468..ff8464c528 100644
--- a/tools/policy/check-wave-script.mjs
+++ b/tools/policy/check-wave-script.mjs
@@ -187,6 +187,15 @@ await block('group 8', async () => {
   t('stage blocked spends no agent and is recorded for the orchestrator',
     out.results[0].skipped === 'blocked' && !calls.some((c) => c.startsWith('fix ')), J(calls))
 })
+await block('group 8b', async () => {
+  // One stage vocabulary (D13 class N-vocabulary-drift): the registry comparison
+  // (STAGE_KIND against KNOWN_STAGES) lives in roster_lib.py's self-test; here only behaviour.
+  const held = await run({ groups: [G('A', { stage: 'fixing', note: 'a fixer seat holds it' })], groupsFile: 'r.json', reconResult: OK })
+  t('a registered stage naming live work (fixing) spends no agent and is held', held.out.results[0].skipped === 'fixing' && !held.calls.some((c) => c.startsWith('fix ')), J(held.calls))
+  const fresh = await run({ groups: [G('A', { stage: 'not-started' })], groupsFile: 'r.json', reconResult: OK,
+    agentImpl: async (p, o) => o.label.startsWith('fix') ? { pr: 1, head_sha: 'h' } : o.label.startsWith('review') ? { verdict: 'merge', comment: 'Fix review: merge h' } : o.label.startsWith('merge') ? { merged: true, sha: 'm' } : { green: true } })
+  t('a registered stage before any work (not-started) starts a fixer', fresh.calls.some((c) => c.startsWith('fix ')), J(fresh.calls))
+})
 await throws('an unrecognised stage refuses instead of starting a fresh fixer', /is not one of/,
   { groups: [G('A', { stage: 'halfway' })], groupsFile: 'r.json', reconResult: OK })
 

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
