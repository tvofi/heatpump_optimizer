# Review packet #3941
head: 78d71a608cab46716b0ce203acb98462dd742e5b
base: 1059c04a8b693920217315c9ca6d52fd6fc25990

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141192557538 success
arch-score / arch-score id=141192593145 success
arm id=141192335231 skipped
budget-raise-gate / budget-raise-gate id=141192593114 success
cancel-superseded id=141192342869 success
codeql id=141192594093 skipped
codeql / Analyze (actions) id=141192504011 success
codeql / Analyze (javascript-typescript) id=141192503982 success
codeql / Analyze (python) id=141192503998 success
gate id=141193012080 failure
governance id=141192593906 skipped
governance / env-matrix id=141192503977 success
governance / instrument-self-tests id=141192503942 success
governance / policy-docs id=141192503946 success
governance / record id=141192505157 skipped
governance / wave-script id=141192503926 success
hassfest id=141192593774 skipped
hassfest / hassfest id=141192503975 success
kernel-points id=141192594276 skipped
pr-contract id=141193013408 skipped
prelude id=141192343168 success
sweep-self id=141193220147 skipped
tests id=141192594058 skipped
tests / arch-instrument id=141192764056 success
tests / briefs id=141192503937 success
tests / browser id=141192764057 success
tests / claims-autofix id=141197980855 skipped
tests / closure-scope id=141192503928 success
tests / closures id=141192764053 success
tests / closures-autofix id=141199701299 skipped
tests / coverage id=141192764060 in_progress
tests / fast (3.14, 1/4) id=141192764046 success
tests / fast (3.14, 2/4) id=141192764068 success
tests / fast (3.14, 3/4) id=141192764050 success
tests / fast (3.14, 4/4) id=141192764122 success
tests / mutation id=141192503932 success
tests / mutation-autofix id=141192767859 skipped
tests / mutation-pins id=141192767592 skipped
tests / nightly-ha id=141192765130 skipped
tests / nightly-status id=141192504099 failure
tests / replay id=141192764025 success
tests / typing id=141192764021 success
validate id=141192594075 skipped
validate / validate-hacs id=141192503887 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at 78d71a608cab46716b0ce203acb98462dd742e5b in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified import itertools, re, sys
             no segment of this names a program this check knows
  unverified sys.path[:0] = [sys.argv[1] + "/tests/hastub", sys.argv[1] + "/tests"]
             no segment of this names a program this check knows
  unverified import replay
             no segment of this names a program this check knows
  unverified BASE = r"\n  replay:\n(?:    .*\n|[ \t]*\n)*?    timeout-minutes: (\d+)\n"
             no segment of this names a program this check knows
  unverified NOTAB = r"\n  replay:\n(?:    .*\n| {0,3}\n)*?    timeout-minutes: (\d+)\n"
             no segment of this names a program this check knows
  unverified LINES = ["\n", " \n", "   \n", "    \n", "     \n", "\t\n", "  \t \n", "   \t\n",
             no segment of this names a program this check knows
  unverified "\t    \n", "    \t\n", "    needs: [x]\n", "      run: y\n", "   x\n",
             no segment of this names a program this check knows
  unverified "  next:\n", "    timeout-minutes: 45\n", "      timeout-minutes: 7\n",
             no segment of this names a program this check knows
  unverified "    timeout-minutes: x\n", "  \n  replay:\n", "\t timeout-minutes: 3\n",
             no segment of this names a program this check knows
  unverified "    timeout-minutes: ٤٥\n", "    \r\n", " \r\n", "    timeout-minutes: 4\r\n"]
             no segment of this names a program this check knows
  unverified HEADS = ["\n  replay:\n", "jobs:\n  replay:\n", "\n  replay:\n\n  replay:\n", "x"]
             no segment of this names a program this check knows
  unverified TAILS = ["", "  next:\n", "    timeout-minutes: 9\n", "\n", "    timeout-minutes: 8"]
             no segment of this names a program this check knows
  unverified def key(pat, s):
             no segment of this names a program this check knows
  unverified if callable(pat):
             no segment of this names a program this check knows
  unverified return pat(s)
             no segment of this names a program this check knows
  unverified m = re.search(pat, s)
             no segment of this names a program this check knows
  unverified return int(m.group(1)) if m else None
             no segment of this names a program this check knows
  unverified n = dh = dn = matched = 0
             no segment of this names a program this check knows
  unverified for k in range(4):
             no segment of this names a program this check knows
  unverified for body in itertools.product(LINES, repeat=k):
             no segment of this names a program this check knows
  unverified for h in HEADS:
             no segment of this names a program this check knows
  unverified for t in TAILS:
             no segment of this names a program this check knows
  unverified s = h + "".join(body) + t; n += 1
             no segment of this names a program this check knows
  unverified b = key(BASE, s); matched += b is not None
             no segment of this names a program this check knows
  unverified dh += b != key(replay.replay_timeout_minutes, s); dn += b != key(NOTAB, s)
             no segment of this names a program this check knows
  unverified print(f"corpus {n} strings, base matched {matched}; head disagrees on {dh}; null control disagrees on {dn}")
             no segment of this names a program this check knows
  unverified sys.exit(0 if dh == 0 and dn > 0 else 1)
             no segment of this names a program this check knows
  ok         tests/replay.py
             `tests/replay.py` is in the tree at this head
  ok         tests/debug_collect.py
             `tests/debug_collect.py` is in the tree at this head
  ok         tests/dst_checks.py
             `tests/dst_checks.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  unverified PYTHONPATH=tests/hastub python3 tests/<s>.py
             the path `tests/<s>.py` is a template or an expansion, not a literal
  ok         python3 tests/closure.py select --diff 98541868ad
             `tests/closure.py` is in the tree at this head
  unverified python import itertools, re, sys sys.path[:0] = [sys.argv[1] + "/tests/hastub", sys.argv[1] + "/tests"] import replay BASE = r"\n  replay:\n(?:    .*\n|[ \t]*\n)*?    timeout-minutes: (\d+)\n" NOTAB = r"\n  replay:\n(?:    .*\n| {0,3}\n)*?    timeout-minutes: (\d+)\n" LINES = ["\n", " \n", "   \n", "    \n", "     \n", "\t\n", "  \t \n", "   \t\n", "\t    \n", "    \t\n", "    needs: [x]\n", "      run: y\n", "   x\n", "  next:\n", "    timeout-minutes: 45\n", "      timeout-minutes: 7\n", "    timeout-minutes: x\n", "  \n  replay:\n", "\t timeout-minutes: 3\n", "    timeout-minutes: ٤٥\n", "    \r\n", " \r\n", "    timeout-minutes: 4\r\n"] HEADS = ["\n  replay:\n", "jobs:\n  replay:\n", "\n  replay:\n\n  replay:\n", "x"] TAILS = ["", "  next:\n", "    timeout-minutes: 9\n", "\n", "    timeout-minutes: 8"] def key(pat, s): if callable(pat): return pat(s) m = re.search(pat, s) return int(m.group(1)) if m else None n = dh = dn = matched = 0 for k in range(4): for body in itertools.product(LINES, repeat=k): for h in HEADS: for t in TAILS: s = h + "".join(body) + t; n += 1 b = key(BASE, s); matched += b is not None dh += b != key(replay.replay_timeout_minutes, s); dn += b != key(NOTAB, s) print(f"corpus {n} strings, base matched {matched}; head disagrees on {dh}; null control disagrees on {dn}") sys.exit(0 if dh == 0 and dn > 0 else 1)
             `import` does not look like a path in this tree

FIGURES: 5 resolved, 29 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/3941.md b/dev/programme/delivery/3941.md
new file mode 100644
index 0000000000..7434b0d82d
--- /dev/null
+++ b/dev/programme/delivery/3941.md
@@ -0,0 +1 @@
+- [#3941](https://github.com/tvofi/heatpump_optimizer/pull/3941) — **open**, Bound the replay-job timeout regex to one parse per line (R11-REPLAY-REGEX-LINEAR)
diff --git a/tests/replay.py b/tests/replay.py
index 03cade941f..eb40cb4108 100644
--- a/tests/replay.py
+++ b/tests/replay.py
@@ -609,6 +609,8 @@ COST_ARMS_SKIPPED: dict[str, str] = {
 #: The pull-request ``replay`` job in this file, whose ``timeout-minutes`` the
 #: lane checks its own wall time against (``headroom_offenders``).
 REPLAY_WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"
+#: The job's cap line, matched whole against one line of it.
+_REPLAY_CAP_LINE = re.compile(r"    timeout-minutes: (\d+)")
 #: The job's seconds before ``tests/replay.py`` starts: checkout, Python and
 #: the pinned install (about 20 s on the runs P-R11-REPLAY-TIMEOUT measured).
 REPLAY_JOB_SETUP_S = 20.0
@@ -985,9 +987,25 @@ def arms_skip_offenders(skipped: set[str], committed: set[str]) -> list[str]:
 
 def replay_timeout_minutes(workflow: str) -> int | None:
     """The ``replay`` job's ``timeout-minutes`` in tests.yml's text, or None
-    when the job or its cap is not there (the caller reads None as red)."""
-    m = re.search(r"\n  replay:\n(?:    .*\n|[ \t]*\n)*?    timeout-minutes: (\d+)\n", workflow)
-    return int(m.group(1)) if m else None
+    when the job or its cap is not there (the caller reads None as red).
+    Read line by line from each ``  replay:`` header in turn: the first
+    newline-terminated cap line wins, and a line neither indented four spaces
+    nor blank (spaces and tabs only) ends the job. No regex loops over the
+    lines, so the read is linear in each job's length; a repeated-line regex
+    here once backtracked exponentially over blank four-space lines."""
+    header = "\n  replay:\n"
+    start = workflow.find(header)
+    while start != -1:
+        pos = start + len(header)
+        while (end := workflow.find("\n", pos)) != -1:
+            line = workflow[pos:end]
+            if cap := _REPLAY_CAP_LINE.fullmatch(line):
+                return int(cap.group(1))
+            if not line.startswith("    ") and line.strip(" \t"):
+                break
+            pos = end + 1
+        start = workflow.find(header, start + 1)
+    return None
 
 
 def budget_wall_s(draw: dict[str, float] = REPLAY_SIZING_DRAW) -> float:
@@ -1312,8 +1330,18 @@ def controls() -> list[tuple[str, bool, str]]:
                 and replay_timeout_minutes(job.replace("  replay:", "  other:")) is None
                 and replay_timeout_minutes(job.replace("    timeout", "      timeout")) is None
                 and replay_timeout_minutes(job.replace("    timeout-minutes: 45\n  next:\n",
-                                                       "  next:\n    timeout-minutes: 45\n")) is None,
+                                                       "  next:\n    timeout-minutes: 45\n")) is None
+                and replay_timeout_minutes(job.replace("\n\n", "\n\t\n  \t \n    \n")) == 45
+                and replay_timeout_minutes("\n  replay:\n  other:\n" + job[1:]) == 45,
                 f"read {replay_timeout_minutes(job)}"))
+    # Blank four-space lines before a missing cap: one parse per line keeps
+    # the search linear; two parses per line (an overlapping blank arm) take
+    # seconds at this length and double with each line added.
+    t0 = time.perf_counter()
+    unread = replay_timeout_minutes("\n  replay:\n" + "    \n" * 23 + "x")
+    took_s = time.perf_counter() - t0
+    res.append(("control:headroom:cap_read_is_linear", unread is None and took_s < 0.25,
+                f"read {unread} in {took_s:.3f} s"))
     pair("away:covered_names_are_committed",
          away_covered_offenders({"owner-2026-10-30-awya.json"},
                                 {"owner-2026-10-30-away.json"}),

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
