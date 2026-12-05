# Review packet #4098
head: 8d52b1305118f1f8c276167b83b011e9c4a53650
base: d0f1058f4fecaafce4090025eaaf76dec26daf62

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=145471286732 success
arch-score / arch-score id=145500082562 success
budget-raise-gate / budget-raise-gate id=145500121092 success
cancel-superseded id=145500139337 success
codeql id=145500083184 skipped
codeql / Analyze (actions) id=145500062560 success
codeql / Analyze (javascript-typescript) id=145500062761 success
codeql / Analyze (python) id=145500062790 success
gate id=145500080841 success
governance id=145500085620 skipped
governance / env-matrix id=145500102581 success
governance / instrument-self-tests id=145500110857 success
governance / policy-docs id=145500062752 success
governance / record id=145500115716 skipped
governance / wave-script id=145500062821 success
hassfest id=145500118542 skipped
hassfest / hassfest id=145500062788 success
kernel-points id=145500081215 skipped
pr-contract id=145500082931 skipped
pr-contract / pr-contract id=145500068127 success
prelude id=145500126988 success
sweep-self id=145500540988 skipped
tests id=145500136870 skipped
tests / arch-instrument id=145500064265 success
tests / briefs id=145500112608 success
tests / browser id=145500064691 success
tests / ci-ratchet id=145500066975 skipped
tests / claims-autofix id=145500067049 skipped
tests / closure-scope id=145500116363 success
tests / closures id=145500065215 success
tests / closures-autofix id=145500066208 skipped
tests / coverage id=145500065464 success
tests / coverage-ratchet id=145500066300 success
tests / fast (3.14, 1/3) id=145500065670 success
tests / fast (3.14, 2/3) id=145500065203 success
tests / fast (3.14, 3/3) id=145500064871 success
tests / graders-head-copy id=145500066799 success
tests / lane-proofs id=145500066666 success
tests / mutation id=145500062728 success
tests / mutation-autofix id=145500065366 skipped
tests / mutation-pins id=145500065209 skipped
tests / nightly-ha id=145500065300 skipped
tests / nightly-status id=145500062583 failure
tests / replay id=145500064538 skipped
tests / typing id=145500064649 success
validate id=145500123645 skipped
validate / validate-hacs id=145500062828 success

## Refusals
none

## Advisories
hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded

## carry_audit at the head
NOTE body item 251cbb09: R11-CARRY-TICK-OWED-P2: R11-CARRY-TICK-OWED-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 96a764e5: R11-CARRY-TICK-OWED-P2: R11-CARRY-TICK-OWED-P2 resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/audit/seat/cloud_dispatch.py --self-test
             `tools/audit/seat/cloud_dispatch.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r10_seat_selftests_mutants.py cloud_dispatch-11 cloud_dispatch-24 ... cloud_dispatch-32
             `dev/audit/harnesses/r10_seat_selftests_mutants.py` is in the tree at this head
  unverified git grep -c PREPR_SKIP_CLOSURES <rev> -- tools/audit/seat/cloud_dispatch.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -c -i foreground 659e9bd5d7 -- tools/audit/seat/cloud_dispatch.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/closure.py select --diff 659e9bd5d7
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 4 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/r10_seat_selftests_mutants.py b/dev/audit/harnesses/r10_seat_selftests_mutants.py
index f31ef6473e..746df5646f 100644
--- a/dev/audit/harnesses/r10_seat_selftests_mutants.py
+++ b/dev/audit/harnesses/r10_seat_selftests_mutants.py
@@ -90,7 +90,7 @@ MUTANTS = [
      "Wait for CI on this head \"\n            f\"somehow"),
     # r10-flow-design-stages-p2 E: the setup line's toolchain check.
     ("cloud_dispatch-11", "cloud_dispatch.py",
-     'f"`{SETUP_CHECK}`, and on REFUSE stop: report its line as your result and start no work. "', '""'),
+     'f"`{SETUP_CHECK}`, and on REFUSE {STOP_CHANNEL}, stated below, holding its line, and start no work. "', '""'),
     # r10-flow-design-stages-p2 F: the roster's model ruling, enforced at the dispatch.
     ("cloud_dispatch-12", "cloud_dispatch.py", "if not ruled or _family(model) == _family(ruled):", "if True:"),
     ("cloud_dispatch-13", "cloud_dispatch.py", "if not ruled or _family(model) == _family(ruled):", "if not ruled:"),
@@ -599,6 +599,19 @@ MUTANTS = [
     ("cloud_dispatch-21", "cloud_dispatch.py", 'if role == "reviewer" and (carry_only or record_pr):', "if False:"),
     ("cloud_dispatch-22", "cloud_dispatch.py", "    if fixer and roster is not None:  # the generated lines, after everything the roster wrote", "    if False:"),
     ("cloud_dispatch-23", "cloud_dispatch.py", "        at_handoff = not pr\n", "        at_handoff = False\n"),
+    # R11-DISPATCH-STOP-TEXT: each role's stop sentence and the design routes that read the design roles' stops.
+    ("cloud_dispatch-24", "cloud_dispatch.py", 'return first if first.startswith("Design blocked:") else ""', 'return ""'),
+    ("cloud_dispatch-25", "cloud_dispatch.py", "return sum(not verdict_first(repo_dir, c).endswith(SEAT_REFUSED) for c in shas)",
+     "return len(shas)"),
+    ("cloud_dispatch-26", "cloud_dispatch.py", 'if role == "designer" and verdict[1].endswith(SEAT_REFUSED):', "if False:"),
+    ("cloud_dispatch-27", "cloud_dispatch.py", '"body), repair the body as the refusal line names and re-run `body_push.sh`, "', '"body), "'),
+    ("cloud_dispatch-28", "cloud_dispatch.py", 'KERNELS_LINE + " " + FOREGROUND_LINE)', "KERNELS_LINE)"),
+    ("cloud_dispatch-29", "cloud_dispatch.py", '"not print your commit. " + FOREGROUND_LINE)', '"not print your commit.")'),
+    ("cloud_dispatch-30", "cloud_dispatch.py", '"`PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so "',
+     '"rather than stopping, and say so "'),
+    ("cloud_dispatch-31", "cloud_dispatch.py", 'f"{STOP_CHANNEL}.")', '"report it in your result instead.")'),
+    ("cloud_dispatch-32", "cloud_dispatch.py", '    _git(repo_dir, "fetch", "-q", "origin", sha)\n    r = subprocess.run(["git", "-C", repo_dir, "show", f"{sha}:design.md"]',
+     '    r = subprocess.run(["git", "-C", repo_dir, "show", f"{sha}:design.md"]'),
     ("bus-16", "bus.sh", '  [ "$tip" = "$h" ] || die "dispatch-handoff: handoff/$t is at ${tip:-nothing}, not $h; a reviewer is dispatched at the handoff tip"  # mut:handofftip', "  true"),
     ("bus-17", "bus.sh", """  if awk -v k="topic:$t $h " 'index($0, k) == 1 { f = 1 } END { exit !f }' "$S/dispatched" 2>/dev/null; then  # mut:handoffdup""", "  if false; then"),
     ("bus-18", "bus.sh", """  done < <(awk -v k="topic:$t " 'index($0, k) == 1' "$S/dispatched" 2>/dev/null)  # mut:rekeyfilter""", "  done < /dev/null"),
diff --git a/dev/programme/delivery/4098.md b/dev/programme/delivery/4098.md
new file mode 100644
index 0000000000..7169990511
--- /dev/null
+++ b/dev/programme/delivery/4098.md
@@ -0,0 +1 @@
+- [#4098](https://github.com/tvofi/heatpump_optimizer/pull/4098) — **open**, seat text: per-role stop channels in cloud_dispatch (part 1) (R11-DISPATCH-STOP-TEXT)
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index 95f4b64b2b..60ca4afc84 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -139,6 +139,15 @@ WAIT_LINE = "Never wait in one tool call longer than 240 s; poll again instead."
 KERNELS_LINE = ("A diff under `custom_components/` is checked under every kernel CI draws, not only the "
                 "pinned one: run its killing checks with `bash tools/audit/seat/cloud-setup.sh --kernels "
                 "<command>` and read its `red on` list.")
+#: The fixer and the reviewer only (R10-RELAY-NOBODY-STALL carry 4): a seat that handed a wait to a background
+#: task and ended its turn went idle 70 min with no ref pushed; a re-fire told to wait in the foreground returned.
+FOREGROUND_LINE = ("Never end your turn on a wait handed to a background task or subagent: wait in the foreground, "
+                   "bounded, re-checking the condition, and push a ref (your return or your stop channel) before "
+                   "the session can end.")
+#: Nothing reads a cloud seat's result; its only return is a pushed ref (R10-RCA-FIXER-NOBODY-STALL C1). The
+#: shared lines name no ref: each role's text states its own stop channel, a ref that role already pushes, in
+#: a grammar that ref's reader already parses (design R11-CARRY-TOOLCHAIN D (ii), invariant K6).
+STOP_CHANNEL = "stop by your role's stop channel"
 
 
 #: The owner's frugal-routing directive (tvofi 2026-11-06, triage s6-batch127 P398), stated
@@ -242,9 +251,8 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
     setup = ("Setup: `git fetch --unshallow --tags origin`. " + pin + "The session-start `toolchain:` line "
              "says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with "
              "`eval \"$(bash .claude/hooks/session-start.sh --env-lines)\"`. Then run "
-             f"`{SETUP_CHECK}`, and on REFUSE stop: report its line as your result and start no work. "
-             "Run anything heavy in "
-             "the background with Monitor and no timeout. " + WAIT_LINE)
+             f"`{SETUP_CHECK}`, and on REFUSE {STOP_CHANNEL}, stated below, holding its line, and start no work. "
+             "Heavy work may still run in the background, with Monitor and no timeout. " + WAIT_LINE)
     if role in PACK_ROLE:
         setup += (f" Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render "
                   f"{PACK_ROLE[role]} --out $HOME/role-pack.md`, then that file in place of your role "
@@ -324,7 +332,7 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             f"pushes `Fix review: blocked {head} seat-refused: <the refusing line>`; never end your turn while "
             "a background poll runs. After the push, read the ref back with "
             f"`git ls-remote origin refs/heads/probe/{ref_key}-{nonce.strip()[:8]}`, and push again if it does "
-            "not print your commit.")
+            "not print your commit. " + FOREGROUND_LINE)
     elif role == "fixer":
         body = (
             "Role: read dev/governance/roles/fixer.md from main, and follow it exactly, "
@@ -337,17 +345,25 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             "current main. Merge origin/main and rerun prepr.sh only when "
             "`git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request "
             "reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's "
-            "driverless merge cannot). If you must stop on a question, "
-            f"first push `BLOCKED.md` with a `Question:` line to refs/heads/{WIP_NS}/{topic}, even with no code. Then push the code to "
+            "driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with "
+            "`PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so "
+            "in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). "
+            "Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) "
+            f"first pushes `BLOCKED.md` to refs/heads/{WIP_NS}/{topic}, code or no code, holding the refusing "
+            "command and its last lines; a question opens it with a `Question:` line. Then push the code to "
             f"refs/heads/handoff/{topic}, then write the PR body and run "
             f"`bash tools/audit/seat/body_push.sh {topic} <body.md>`, which pushes "
             f"refs/heads/handoff-body/{topic}; that second push is the return signal. Once it succeeds, "
-            f"delete the step ref: `git push origin :refs/heads/{WIP_NS}/{topic}`. When body_push.sh "
+            f"delete the step ref: `git push origin :refs/heads/{WIP_NS}/{topic}`. When body_push.sh refuses "
+            "with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale "
+            "body), repair the body as the refusal line names and re-run `body_push.sh`, "
+            f"until refs/heads/handoff-body/{topic} names your code tip. When it "
             f"exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster "
             f"you may not write: push a BLOCKED.md holding that output to refs/heads/{WIP_NS}/{topic} and stop; "
-            "the relay folds the carries and re-runs body_push.sh. Push nothing "
+            "the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body "
+            "stops the same way. Push nothing "
             "else, open no pull request and write no delivery row. A return push carries only your own "
-            "result: no system-file dumps, no environment output. " + KERNELS_LINE)
+            "result: no system-file dumps, no environment output. " + KERNELS_LINE + " " + FOREGROUND_LINE)
     elif role == "designer":
         body = (
             "Role: read dev/governance/roles/designer.md from main, and follow it exactly. The base "
@@ -356,7 +372,10 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             f"tools/audit/seat/bus.sh push-design {topic} <design.md>`, which pushes "
             f"refs/heads/design/{topic}; that push is the return signal, and the design/{topic} tip "
             "is the SHA you hand off. You may push only to that ref. Open no pull request, push no "
-            "handoff ref and write no delivery row."
+            "handoff ref and write no delivery row. Your stop channel: a stop (a refusal, a hook, a setup "
+            f"REFUSE, an environment failure, a question) pushes, by the same push-design command, a design.md "
+            "whose first line is `Design blocked: <the refusing line>`, then the refusing command and its last "
+            "lines; the dispatcher refuses a design reviewer over it."
             + (f" The design reviewer's verdict is at design-verdict/{topic}, commit {verdict[0]}, "
                f"first line `{verdict[1]}`: read it first, answer every point in a new design.md pushed "
                f"on top of design/{topic}, and do not restart." if verdict else ""))
@@ -371,7 +390,10 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             f"and run `bash tools/audit/seat/bus.sh push-design-verdict {topic} <verdict.md>`, which "
             f"pushes refs/heads/design-verdict/{topic} and refuses a design that has moved; that push "
             "is the return signal. You may push only to that ref. Write no design, open no pull "
-            "request and push no code."
+            "request and push no code. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an "
+            f"environment failure, a question) pushes, by the same push-design-verdict command, a verdict.md "
+            f"whose first line is `Design review: revise {design} seat-refused`, then the refusing line, the "
+            "command and its last lines; it is not a round."
             + (round_context(topic, design, verdict) if verdict else ""))
     else:
         body = (
@@ -379,12 +401,14 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             f"{head} (`git fetch origin {head}`); change no tracked file and send no code to any ref.\n"
             f"Output: write your result as a body file and run `bash tools/audit/seat/body_push.sh "
             f"{topic} <result.md>`, which pushes refs/heads/handoff-body/{topic}; that push is the "
-            "return signal. A return push carries only your own result tokens.")
+            "return signal. A return push carries only your own result tokens. Your stop channel: a stop (a "
+            "refusal, a hook, a setup REFUSE, an environment failure, a question) writes that body holding the "
+            "refusing command and its last lines, and pushes it the same way.")
     if role in OWED_REDS_ROLES:
         body += "\n" + OWED_REDS_LINE
     refs = f"your return refs and refs/heads/{WIP_NS}/{topic} and refs/heads/{WIP_NS}/{topic}-body" if role == "fixer" else "your return refs"
     tail = (f"Never write to any branch except {refs}. Never work around a hook or a refusal; "
-            "report it in your result instead.")
+            f"{STOP_CHANNEL}.")
     text = "\n".join([first, setup, body, tail, FRUGAL_LINE]) + "\n"
     if brief:
         text += "\nBrief (snapshotted when this payload was rendered):\n" + brief.rstrip("\n") + "\n"
@@ -726,6 +750,30 @@ def design_approved(repo_dir: str, group_id: str) -> str:
     return tip if first == f"Design review: approve {tip}" else ""
 
 
+#: The class a design reviewer's stop verdict carries (its stop channel): not a round, and no designer's input.
+SEAT_REFUSED = " seat-refused"
+
+
+def verdict_first(repo_dir: str, sha: str) -> str:
+    """Line 1 of verdict.md at `sha`, or "" when the commit holds none."""
+    r = subprocess.run(["git", "-C", repo_dir, "show", f"{sha}:verdict.md"], capture_output=True, text=True)
+    return r.stdout.partition("\n")[0] if r.returncode == 0 else ""
+
+
+def design_rounds(repo_dir: str, vtip: str) -> int:
+    """The verdicts on design-verdict up to `vtip` that are rounds: every commit but a seat-refused stop."""
+    shas = _git(repo_dir, "rev-list", vtip).split()
+    return sum(not verdict_first(repo_dir, c).endswith(SEAT_REFUSED) for c in shas)
+
+
+def design_blocked(repo_dir: str, sha: str) -> str:
+    """Line 1 of design.md at `sha` when it is the designer's stop (`Design blocked: ...`), else ""."""
+    _git(repo_dir, "fetch", "-q", "origin", sha)
+    r = subprocess.run(["git", "-C", repo_dir, "show", f"{sha}:design.md"], capture_output=True, text=True)
+    first = r.stdout.partition("\n")[0] if r.returncode == 0 else ""
+    return first if first.startswith("Design blocked:") else ""
+
+
 def design_line(group_id: str, sha: str, part: bool, block: bool = False) -> str:
     """The generated brief line naming the approved design a fixer builds from. A fixer of a part
     is also told how the two cuts relate: `part_line` cuts by carry index and a design by seam, and
@@ -872,13 +920,17 @@ def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
         design = design_tip(repo_dir, group_id)
         if not design:
             raise Refusal(f"no {dref} on origin to review")
+        if blocked := design_blocked(repo_dir, design):
+            raise Refusal(f"{dref} at {design[:10]} reads `{blocked}`: the designer stopped: re-dispatch the designer")
     verdict = ()
     if role in ("designer", "design-reviewer"):  # a revise routes the next round to the verdict commit, pinned by SHA
         vref, vtip = held_ref(repo_dir, "design-verdict", group_id)
         if vtip:
             _git(repo_dir, "fetch", "-q", "origin", f"refs/heads/{vref}")
-            verdict = (vtip, _git(repo_dir, "show", f"{vtip}:verdict.md").split("\n", 1)[0],
-                       int(_git(repo_dir, "rev-list", "--count", vtip).strip()))
+            verdict = (vtip, verdict_first(repo_dir, vtip), design_rounds(repo_dir, vtip))
+            if role == "designer" and verdict[1].endswith(SEAT_REFUSED):
+                raise Refusal(f"{vref} at {vtip[:10]} reads `{verdict[1]}`: the design reviewer stopped: "
+                              "re-dispatch the design reviewer")
     args = dict(design=design, verdict=verdict, env_id=known["env_id"], model=model, repo=roster.get("repo") or known["repo"],
                 pr=pr, topic=topic, group=group_id,
                 brief=group_brief(group, roster, fixer=role == "fixer")
@@ -1145,6 +1197,28 @@ def _group_checks(check) -> None:
         _publish(str(work), "design-verdict/r10-big", {"verdict.md": f"Design review: approve {tip}\n"})
         check("a fixer is dispatched once the verdict approves the current design tip (null control)",
               dispatch("R10-BIG") == "dispatch/fixer-r10-big")
+        # R11-DISPATCH-STOP-TEXT (design D (ii)): each design role's stop channel, read by the other's route.
+        rounds = lambda t: (re.search(r"This is round (\d+)", t) or re.search("$", "")).group(1) if "This is round" in t else ""
+        r_before = rounds(fetched(dispatch("R10-BIG", "design-reviewer"), "PROMPT.md"))
+        _publish(str(work), "design-verdict/r10-big", {"verdict.md": f"Design review: revise {tip} seat-refused\nbus: REFUSE\n"})
+        check("a designer is refused over a design reviewer's seat-refused verdict, which names the reviewer to re-dispatch",
+              "re-dispatch the design reviewer" in reason("R10-BIG", "designer"))
+        check("a seat-refused verdict is not a round: the next design reviewer is told the same round",
+              r_before and rounds(fetched(dispatch("R10-BIG", "design-reviewer"), "PROMPT.md")) == r_before)
+        _publish(str(work), "design-verdict/r10-big", {"verdict.md": f"Design review: revise {tip} architecture-unsound\n"})
+        check("a revise of any other class still counts as a round and still dispatches the designer (null control)",
+              rounds(fetched(dispatch("R10-BIG", "design-reviewer"), "PROMPT.md")) == str(int(r_before) + 1)
+              and dispatch("R10-BIG", "designer") == "dispatch/designer-r10-big")
+        btip = _publish(str(vclone), "design/r10-big", {"design.md": "Design blocked: bus: REFUSE: the note is empty\n"})
+        check("the blocked design tip is absent from the dispatching clone before the dispatch (its fetch is observable)",
+              subprocess.run(["git", "-C", str(work), "cat-file", "-e", btip], capture_output=True).returncode != 0)
+        check("a design reviewer is refused over a `Design blocked:` design tip, which names the designer to re-dispatch",
+              "re-dispatch the designer" in reason("R10-BIG", "design-reviewer"))
+        _publish(str(work), "design/r10-big", {"design.md": "# Design note\n\nDesign blocked: in a body line is a note\n"})
+        check("a design note whose first line is not `Design blocked:` is reviewed (null control)",
+              dispatch("R10-BIG", "design-reviewer") == "dispatch/design-reviewer-r10-big")
+        git(work, "push", "-q", "-f", "origin", f"{tip}:refs/heads/design/r10-big")
+        _publish(str(work), "design-verdict/r10-big", {"verdict.md": f"Design review: approve {tip}\n"})
         # R11-PRE-TOOLCHAIN-PIN carry 10: the payload names the design, and a part line's relation to it.
         dnamed = (f"Approved design (decision 0014): design.md at {tip}, the design/r10-big tip "
                   f"(`git fetch origin {tip} && git show {tip}:design.md`).")
@@ -1796,7 +1870,7 @@ def self_test() -> int:
                     rf"complete then, push `Fix review: blocked {head} ci-wait: <the last classify line>`", rv, re.S)
           is not None and "ci-wait" not in hv)
     check("no other role is told any reviewer stop push (null control: the fixer prompt carries none)",
-          all("seat-refused" not in t and "ci-wait" not in t and "refs/heads/probe/" not in t
+          all("Fix review: blocked" not in t and "ci-wait" not in t and "refs/heads/probe/" not in t
               for r, t in prompts.items() if r != "reviewer"))
     check("no other role is told to wait on merge_train.py classify (null control)",
           all("merge_train.py classify" not in t and "pgrep" not in t for r, t in prompts.items() if r != "reviewer"))
@@ -1820,9 +1894,42 @@ def self_test() -> int:
     check("the reviewer blocks on main only for a merge-tree conflict, never a clean head behind main",
           "`git merge-tree --write-tree origin/main <head>`); block on main only when that reports a conflict" in rv
           and "never on a head that is behind main but merges cleanly" in rv)
-    check("the fixer is told to push BLOCKED.md with a Question line before stopping on a question",
-          f"first push `BLOCKED.md` with a `Question:` line to refs/heads/{WIP_NS}/t-1" in fx
+    # R11-DISPATCH-STOP-TEXT: every cloud stop goes to the role's stop channel, a pushed ref; nothing reads a "result".
+    pr_ = prompts["probe"]
+    check("no role's text routes a stop to `your result`: the probe's own body is its one result channel",
+          all("your result" not in t for r, t in prompts.items() if r != "probe") and "your result" not in hv
+          and pr_.count("your result") == 1 and "write your result as a body file" in pr_)
+    check("every role's setup REFUSE and its tail stop by the role's stop channel",
+          all("on REFUSE stop by your role's stop channel, stated below" in t.splitlines()[1]
+              and "Never work around a hook or a refusal; stop by your role's stop channel." in t for t in prompts.values()))
+    check("the fixer routes every stop, code or no code, to BLOCKED.md on its step ref with the refusing command",
+          f"Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` "
+          f"to refs/heads/{WIP_NS}/t-1, code or no code, holding the refusing command and its last lines" in fx
+          and "a question opens it with a `Question:` line" in fx
           and all("BLOCKED.md" not in t for r, t in prompts.items() if r != "fixer"))
+    check("the designer stops on a `Design blocked:` note and the design reviewer on a `seat-refused` revise, each by its own push",
+          "a design.md whose first line is `Design blocked: <the refusing line>`" in prompts["designer"]
+          and f"`Design review: revise {head} seat-refused`" in prompts["design-reviewer"]
+          and "bus.sh push-design t-1" in prompts["designer"] and "push-design-verdict t-1" in prompts["design-reviewer"])
+    check("the probe stops by its result body holding the refusing command; body_push.sh stays its only output (null control)",
+          "the refusing command and its last lines" in pr_ and "refs/heads/handoff-body/t-1" in pr_
+          and "BLOCKED" not in pr_ and "push-design" not in pr_ and "refs/heads/probe/" not in pr_)
+    check("the fixer repairs a body_push.sh refusal other than CARRY-LANDED in the seat and keeps CARRY-LANDED as the stop",
+          "When body_push.sh refuses with anything but CARRY-LANDED" in fx
+          and "repair the body as the refusal line names and re-run `body_push.sh`" in fx
+          and "until refs/heads/handoff-body/t-1 names your code tip" in fx
+          and "exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`)" in fx
+          and re.search(r"re-run `body_push.sh`.*exits 4 \(its output", fx, re.S) is not None)
+    check("no other role is told the in-seat body repair (null control)",
+          all("re-run `body_push.sh`" not in t for r, t in prompts.items() if r != "fixer"))
+    check("the fixer reruns prepr.sh with PREPR_SKIP_CLOSURES=1 when its closures step fails here, said in Friction; no other role (null)",
+          "rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, "
+          "and say so in a `## Friction` line of the body" in fx
+          and all("PREPR_SKIP_CLOSURES" not in t for r, t in prompts.items() if r != "fixer"))
+    fg = ("Never end your turn on a wait handed to a background task or subagent: wait in the foreground, bounded, "
+          "re-checking the condition, and push a ref (your return or your stop channel) before the session can end.")
+    check("the fixer and the reviewer carry the foreground-wait sentence, at the PR and at the handoff; no other role (null)",
+          all(fg in t for t in (fx, rv, hv)) and all(fg not in t for r, t in prompts.items() if r not in ("fixer", "reviewer")))
     check("no other role is told the merge-tree block rule (null control)",
           all("behind main but merges cleanly" not in t for r, t in prompts.items() if r != "reviewer"))
     check("no other role is licensed a step ref (null control)",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
