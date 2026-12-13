# Review packet #4261
head: 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1
base: cd983524fb22e34b93f3c1b56491194a10caefcb

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=150819027999 success
arch-score / arch-score id=150835843568 success
budget-raise-gate / budget-raise-gate id=150835843012 success
cancel-superseded id=150835842762 success
codeql id=150835843461 skipped
codeql / Analyze (actions) id=150818088800 success
codeql / Analyze (javascript-typescript) id=150818088835 success
codeql / Analyze (python) id=150818088824 success
gate id=150835842480 success
governance id=150835868728 skipped
governance / env-matrix id=150818088925 success
governance / instrument-self-tests id=150818088889 failure
governance / policy-docs id=150818088849 success
governance / record id=150818090861 skipped
governance / wave-script id=150818088848 success
hassfest id=150835843368 skipped
hassfest / hassfest id=150818088766 success
kernel-points id=150835873646 skipped
pr-contract id=150835843243 skipped
pr-contract / pr-contract id=150829294827 success
prelude id=150835887804 success
sweep-self id=150836635891 skipped
tests id=150835882048 skipped
tests / arch-instrument id=150820520487 success
tests / briefs id=150818088924 success
tests / browser id=150820520507 success
tests / ci-ratchet id=150827651553 skipped
tests / claims-autofix id=150827560632 skipped
tests / closure-scope id=150818088888 success
tests / closures id=150820520502 success
tests / closures-autofix id=150827651260 skipped
tests / coverage id=150820520516 success
tests / coverage-ratchet id=150821277541 success
tests / fast (3.14, 1/4) id=150820520565 success
tests / fast (3.14, 2/4) id=150820520542 success
tests / fast (3.14, 3/4) id=150820520648 success
tests / fast (3.14, 4/4) id=150820520602 success
tests / graders-head-copy id=150821277584 success
tests / lane-proofs id=150827559179 success
tests / mutation id=150818088819 success
tests / mutation-autofix id=150818778084 skipped
tests / mutation-pins id=150818777893 skipped
tests / nightly-ha id=150820523035 skipped
tests / nightly-status id=150818088820 success
tests / replay id=150820522352 skipped
tests / typing id=150820520625 success
validate id=150835843249 skipped
validate / validate-hacs id=150818088978 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4261's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
introduced-red: INTRODUCED `Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal`: a step of the non-required instrument-self-tests job red at 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 that the diff's scope reaches (head job 150818088889 failure scope leaves 75 step(s) out), a finding of this pull request (fix-review.md)
introduced-red: INTRODUCED `Show the self-tests outside tools/audit/seat/ refusing their own fixtures`: a step of the non-required instrument-self-tests job red at 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 that the diff's scope reaches (head job 150818088889 failure scope leaves 75 step(s) out), a finding of this pull request (fix-review.md)

## Advisories
none

## carry_audit at the head
NOTE body item 8b7cf631: dismissed:the brief text, not a tree defect; the scope check ran.
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/audit/seat/merge_train.py --self-test
             `tools/audit/seat/merge_train.py` is in the tree at this head
  ok         python3 tools/audit/seat/merge_train.py blast-replay --since 2026-12-12T00:00:00Z --until 2026-12-12T20:18:03Z --watch 4154,4179,4224,4222
             `tools/audit/seat/merge_train.py` is in the tree at this head
  unverified git log --first-parent --format='%H %ct %P' -n 60 refs/pull/<n>/head
             `git log` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 67722f94e4
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/closure.py selftest
             `tests/closure.py` is in the tree at this head
  ok         tests/layout.py
             `tests/layout.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/env_drift.py --claims-only origin/main
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/env_drift.py --claims-only 67722f94e4
             `tests/env_drift.py` is in the tree at this head

FIGURES: 11 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4261.md b/dev/programme/delivery/4261.md
new file mode 100644
index 0000000000..6e81ec56c5
--- /dev/null
+++ b/dev/programme/delivery/4261.md
@@ -0,0 +1 @@
+- [#4261](https://github.com/tvofi/heatpump_optimizer/pull/4261) — **open**, Train order: within a tier, the PRs whose merge stales the fewest others land first (R11-TRAIN-THROUGHPUT-P2)
diff --git a/tools/audit/seat/instruments/merge_train.py.md b/tools/audit/seat/instruments/merge_train.py.md
index 053d5cd69a..ecf404acbc 100644
--- a/tools/audit/seat/instruments/merge_train.py.md
+++ b/tools/audit/seat/instruments/merge_train.py.md
@@ -113,6 +113,26 @@
   critical-path entries, then arrival order; an entry maps to its group by
   branch, else by its pull request (`roster_lib.group_for_pr`), so a fork head
   ranks as its group does.
+  Inside each of those tiers, never across them, the blast rank orders the
+  drain (R11-TRAIN-THROUGHPUT-P2, owner order tvofi 2026-12-12): `blast_world`
+  reads every open pull request (`gh pr list`, `ls-remote`, a fetch by sha),
+  and an entry lands earlier the fewer open PRs its merge newly makes conflict
+  (`blast_sets` HARD: clean on main, conflicting on main+entry under `git
+  merge-tree` with this clone's claimnotes/ledgermerge drivers, `BlastOracle`),
+  counting first those holding a merge verdict at or carrying to their live
+  head (`churn_guard.parse_verdict`, `review_carry.classify`), then all, then
+  file-sharing SOFT ones, then roster dependents unblocked (`blast_key`); ties
+  keep arrival order, and a record pull request (`record_pr`) or one already
+  conflicting with main is never ranked. A spool drain is then walked onto
+  main+A1+A2... (`Train.drain_batches`, `blast_batch`): an entry conflicting
+  with the accumulated tip is logged `BLAST LEFT #<pr>` with the paths and
+  becomes the next batch. Any failed read is `BLAST unread`: arrival order and
+  one batch, as before. `blast-replay --since ISO --until ISO --watch N,...`
+  (read-only) replays a window's main moves under the realized order and the
+  blast order and prints each watched PR's re-merges (a move adding a path
+  GitHub's merge of its head leaves conflicted, `conflicts`) and lost merge
+  verdicts (a content conflict, `dirty_repair`, while a merge verdict is
+  committed); its rules are `blast_replay`'s docstring.
   A head that is a fork's (`Train.fork_head`: `tools/pr/outside.py`'s
   `pull_facts` and `cross_repository`, executed only once the checkout's copy
   is byte-equal to origin/main's blob) is put to outside.py's whole `check` at
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index 13ef089ccb..fd833b52dd 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -1580,6 +1580,218 @@ QUEUE_SEEN = "queue.seen.json"        # every PR the live train held: {pr: {verd
 ADD_SETTLE_SECONDS = 10              # how long `add` waits on a train.sh starting, or one closing
 
 
+# THE BLAST RANK (R11-TRAIN-THROUGHPUT-P2, carries 8ffdacdb and 8f089ac0; owner
+# order tvofi 2026-12-12). The ruleset is not strict, so a merge stales another
+# open pull request only when git's merge of the new main with its head
+# conflicts, with this clone's claimnotes/ledgermerge drivers applied: that PR
+# must absorb main, which drops its CI proof and, for a content conflict
+# (`dirty_repair`), its merge verdict. Inside a tier the train lands first the
+# entry whose merge does that to the fewest others, and walks the order into
+# one batch whose accumulated tip every entry merges onto clean.
+
+class BlastOracle:
+    """`onto(tip, head)` -> (the merge commit, or None on a conflict; the
+    conflicted paths): `git merge-tree --write-tree` with this clone's merge
+    drivers, the tree committed so the next merge can build on it. Memoised:
+    a pair is asked once per oracle. Raises RuntimeError when git cannot
+    answer, never reads a failure as clean."""
+
+    def __init__(self, run):
+        self.run, self.memo = run, {}
+
+    def onto(self, tip: str, head: str) -> "tuple[str | None, list[str]]":
+        if (tip, head) not in self.memo:
+            code, o = self.run(["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", tip, head])
+            lines = [x.strip() for x in o.splitlines() if x.strip()]
+            if code not in (0, 1) or not lines or not is_sha(lines[0]):
+                raise RuntimeError(f"merge-tree {tip[:8]} {head[:8]}: rc {code} {o.strip()[-160:]}")
+            if code:
+                self.memo[(tip, head)] = (None, sorted(set(lines[1:])))
+            else:
+                c, m = self.run(["git", "-c", "user.name=blast", "-c", "user.email=blast@invalid",
+                                 "commit-tree", lines[0], "-p", tip, "-p", head, "-m", "blast tip"])
+                if c or not is_sha(m.strip()):
+                    raise RuntimeError(f"commit-tree {lines[0][:8]}: rc {c} {m.strip()[-160:]}")
+                self.memo[(tip, head)] = (m.strip(), [])
+        return self.memo[(tip, head)]
+
+
+def blast_sets(onto, main: str, prs: dict, cands) -> dict:
+    """{a: {"hard": [b...], "soft": [b...]}} for each candidate a. HARD: the
+    open pull requests b that merge clean onto main but conflict once a is
+    on it (`onto`, drivers applied). SOFT: the others sharing a changed file
+    with a. Two heads sharing no changed file cannot conflict, so only a
+    shared file is merged. <prs> maps a number to {"head", "files"}."""
+    clean = {n: onto(main, p["head"])[0] is not None for n, p in prs.items()}
+    out = {}
+    for a in cands:
+        tip = onto(main, prs[a]["head"])[0]
+        hard, soft = [], []
+        for b in sorted(prs):
+            if b == a or not set(prs[a]["files"]) & set(prs[b]["files"]):
+                continue
+            if tip and clean[b] and onto(tip, prs[b]["head"])[0] is None:  # mut:blast-hard
+                hard.append(b)
+            else:
+                soft.append(b)
+        out[a] = {"hard": hard, "soft": soft}
+    return out
+
+
+def blast_key(n: int, prs: dict, inter: dict) -> tuple:
+    """The rank inside a tier (the caller's outer key, never crossed): hard
+    blast over the ready and near-ready pull requests, then over every open
+    one, then soft, then roster dependents unblocked (more first). Ties keep
+    the caller's order (arrival in the train, number in `order`)."""
+    hard = inter[n]["hard"]
+    return (sum(1 for b in hard if prs[b].get("state") in ("ready", "near")),  # mut:blast-key
+            len(hard), len(inter[n]["soft"]), -int(prs[n].get("dependents") or 0))
+
+
+def blast_batch(onto, main: str, heads: dict, ranked) -> "tuple[list, str, dict]":
+    """(batch, its tip, {left out: the conflicted paths}): <ranked> walked
+    onto main+A1+A2...; an entry conflicting with the accumulated tip is
+    left out, so main moves once for a batch no member of which breaks
+    another."""
+    tip, batch, left = main, [], {}
+    for n in ranked:
+        new, files = onto(tip, heads[n])
+        if new is None:  # mut:blast-tip
+            left[n] = files
+            continue
+        tip = new
+        batch.append(n)
+    return batch, tip, left
+
+
+MERGE_SUBJECT = re.compile(r"^Merge pull request #(\d+) from [^/\s]+/(\S+)")
+
+
+def blast_replay(run, since: str, until: str, watch: "list[int]", out=print) -> dict:
+    """`blast-replay`: <watch>'s re-merges and lost merge verdicts over the main
+    moves in [since, until], under the realized order (what drain_order landed)
+    and under the blast order re-sequencing the same merges. Rules, stated:
+    - a watched PR keeps its head live at <since> (its first head when opened
+      later); a move OWES it a re-merge when GitHub's merge of that head with the
+      new tip (`conflicts`) leaves a path conflicted that its last re-merge did
+      not; that re-merge LOSES its verdict when a merge verdict on verdict/<pr>
+      is committed by then and a path is no claim file (`dirty_repair`'s rule);
+    - a move with no PR (a stamp, a bot push) keeps its slot; at a PR slot the
+      blast order takes, among the PRs merged later in the window holding a
+      merge verdict by then and merging clean onto the simulated tip, the least
+      (tier, `blast_key`) over those PRs and the unmerged watched ones, ties in
+      realized order; a merged PR's content is its merged head.
+    Returns {"old": {pr: [re-merges, lost]}, "new": ..., "seq_old", "seq_new"}."""
+    import churn_guard
+    import roster_lib
+    when = lambda iso: datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()  # noqa: E731
+
+    def git(*a: str) -> str:
+        code, o = run(["git", *a])
+        if code:
+            raise RuntimeError(f"git {' '.join(a[:2])}: {o.strip()[-160:]}")
+        return o
+    t0, t1 = when(since), when(until)
+    moves = []
+    for ln in git("log", "--first-parent", "--format=%H %ct %P%x09%s", "origin/main").splitlines():
+        meta, _, subj = ln.partition("\t")
+        sha, ct, *par = meta.split()
+        if float(ct) < t0:
+            break
+        mm = MERGE_SUBJECT.match(subj)
+        if float(ct) <= t1:
+            moves.append({"sha": sha, "t": float(ct), "pr": int(mm[1]) if mm and len(par) > 1 else None,
+                          "branch": mm[2] if mm else None, "head": par[1] if len(par) > 1 else sha})
+    moves.reverse()
+    if not moves:
+        raise RuntimeError("no main move in the window")
+    base0 = git("rev-parse", moves[0]["sha"] + "^1").strip()
+    nums = sorted({m["pr"] for m in moves if m["pr"]} | set(watch))
+    refs = {r.strip(): s for s, _, r in (ln.partition("\t") for ln in git(
+        "ls-remote", "origin", *[f"refs/heads/verdict/{n}" for n in nums],
+        *[f"refs/pull/{n}/head" for n in watch]).splitlines())}
+    git("fetch", "-q", "--no-tags", "origin", *refs.values())
+    verdicts = {}
+    for n in nums:
+        tip = refs.get(f"refs/heads/verdict/{n}")
+        rows = [(float(ct), churn_guard.parse_verdict(s)) for ct, _, s in
+                (ln.partition("\t") for ln in (git("log", "--format=%ct%x09%s", tip).splitlines() if tip else []))]
+        verdicts[n] = sorted(ct for ct, v in rows if v and v[0] == "merge")
+    holds = lambda n, t: any(ct <= t for ct in verdicts.get(n, []))  # noqa: E731
+    h0 = {}
+    for n in watch:
+        chain = [ln.split() for ln in git("log", "--first-parent", "--format=%H %ct", "-n", "400",
+                                          refs[f"refs/pull/{n}/head"]).splitlines()]
+        before = [h for h, ct in chain if float(ct) < t0]
+        h0[n] = before[0] if before else chain[-1][0]
+    try:
+        rref = roster_lib.reader_ref(str(ROOT), None)
+        roster, crit = roster_lib.show_roster(str(ROOT), rref), roster_lib.critical_path_groups(str(ROOT), rref) or set()
+    except Exception:
+        roster, crit = {"groups": []}, set()
+    tier = {}
+    for m in moves:
+        if m["pr"]:
+            gid = roster_lib.group_for_branch(roster, m["branch"] or "") or roster_lib.group_for_pr(roster, m["pr"])
+            tier[m["pr"]] = roster_lib.dispatch_rank(roster, gid, crit) if gid else roster_lib.RANK_OTHER
+    files = {}
+
+    def changed(h: str) -> "list[str]":
+        if h not in files:
+            files[h] = git("diff", "--no-renames", "--name-only", f"{base0}...{h}").split()
+        return files[h]
+    oracle = BlastOracle(run)
+    rank = {m["sha"]: i for i, m in enumerate(moves)}
+    claim_attr = lambda f: git("check-attr", "merge", "--", f).strip().endswith(": claimnotes")  # noqa: E731
+
+    def simulate(blast: bool):
+        tip, seq, merged = base0, [], set()
+        seen = {p: set(conflicts(run, tip, h0[p]) or []) for p in watch}
+        counts = {p: [0, 0] for p in watch}
+        left = list(moves)
+        for i, slot in enumerate(moves):
+            mv = slot
+            if blast and slot["pr"]:
+                pool = [m for m in left if m["pr"] and oracle.onto(tip, m["head"])[0] is not None]
+                cands = [m for m in pool if m is slot or holds(m["pr"], slot["t"])] or pool[:1]
+                mv = cands[0] if cands else next(m for m in left if m["pr"])
+                if len(cands) > 1:
+                    prs = {m["pr"]: {"head": m["head"], "files": changed(m["head"]), "state": "ready"} for m in cands}
+                    prs.update({p: {"head": h0[p], "files": changed(h0[p]),
+                                    "state": "near" if holds(p, slot["t"]) else "open"}
+                                for p in watch if p not in merged and p not in prs})
+                    inter = blast_sets(oracle.onto, tip, prs, [m["pr"] for m in cands])
+                    mv = min(cands, key=lambda m: (tier[m["pr"]], blast_key(m["pr"], prs, inter), rank[m["sha"]]))
+            left.remove(mv)
+            seq.append(mv["pr"] or mv["sha"][:8])
+            new = mv["sha"] if not blast else oracle.onto(tip, mv["head"])[0]
+            if new is None:
+                raise RuntimeError(f"slot {i}: {mv['sha'][:8]} conflicts with the simulated tip")
+            tip = new
+            if mv["pr"] in counts:
+                merged.add(mv["pr"])
+            for p in watch:
+                if p in merged:
+                    continue
+                now = set(conflicts(run, tip, h0[p]) or [])
+                added = now - seen[p]
+                if added:
+                    counts[p][0] += 1
+                    counts[p][1] += bool(holds(p, slot["t"]) and "does not carry" in dirty_repair(
+                        sorted(added), [f for f in added if claim_attr(f)]))
+                    seen[p] = now
+        return counts, seq
+    old, seq_old = simulate(False)
+    new, seq_new = simulate(True)
+    out(f"BLAST-REPLAY {since} .. {until}: {len(moves)} main moves, base {base0[:10]}")
+    out("ORDER old " + " ".join(f"#{s}" if isinstance(s, int) else s for s in seq_old))
+    out("ORDER new " + " ".join(f"#{s}" if isinstance(s, int) else s for s in seq_new))
+    for p in watch:
+        out(f"PR #{p} head {h0[p][:8]}: old re-merges={old[p][0]} verdicts-lost={old[p][1]}; "
+            f"new re-merges={new[p][0]} verdicts-lost={new[p][1]}")
+    return {"old": old, "new": new, "seq_old": seq_old, "seq_new": seq_new}
+
+
 def queue_batches(raw) -> "list[list[dict]]":
     """The queue file as batches, in order: a list of entries is ONE batch (the
     format every caller wrote before, run exactly as before); a list of
@@ -2222,7 +2434,7 @@ class Train:
                  skip_bad: bool = False, overlap: bool = False,
                  approval_carry: bool = False, main_moved_tries: int = 0,
                  bot_prs: bool = False, pre_flight: bool = False,
-                 free_holders: bool = False, critical=None, outside=None, hotfix=None,
+                 free_holders: bool = False, critical=None, outside=None, hotfix=None, blast=None,
                  clock: "callable" = time.monotonic, wall: "callable" = time.time, stamp: bool = False,
                  detach=None) -> None:
         self.repo, self.state, self.mandate, self.role = repo, state, mandate, role
@@ -2269,6 +2481,11 @@ class Train:
         # Is an entry's group a hotfix (`roster_lib.is_hotfix`), the --priority
         # tier without the flag; the roster's by default.
         self.hotfix = hotfix or self._hotfix
+        # The blast world of a drain (entries -> {"main", "heads", "keys"} or
+        # None, `blast_world`'s shape): the live read by default, a fixture's
+        # in the self-test. None is arrival order inside each tier, today's.
+        self.blast = blast or self._blast_live
+        self.blast_last: "dict | None" = None  # the world drain_order last read
         self.cp_read: "tuple[dict, set] | None" = None  # (roster, critical ids), read once per run
         self.skipped: list[dict] = []
         self.approved: dict[int, str] = {}  # {pr: head} this run approved (P86: never twice at one head)
@@ -5314,10 +5531,107 @@ class Train:
                                            "--json", "headRefName", "--jq", ".headRefName").strip()
             return {"branch": b, "pr": e["pr"]}
         items = {id(e): item(e) for e in added}
-        return sorted(added, key=lambda e: (not (e.get("priority") or e.get("front")
-                                                 or self.hotfix(items[id(e)])),  # mut:drain-hotfix
-                                            not (self.outside(items[id(e)])  # mut:drain-outside
-                                                 or self.critical(items[id(e)]))))  # mut:drain
+        self.blast_last = w = self.blast(added)
+        keys = (w or {}).get("keys") or {}
+        return sorted(added, key=lambda e: ((not (e.get("priority") or e.get("front")
+                                                  or self.hotfix(items[id(e)])),  # mut:drain-hotfix
+                                             not (self.outside(items[id(e)])  # mut:drain-outside
+                                                  or self.critical(items[id(e)]))),  # mut:drain
+                                            keys.get(int(e["pr"]), ())))  # mut:blast-fence
+
+    def drain_batches(self, added: "list[dict]") -> "list[list[dict]]":
+        """`drain_order`'s entries as batches: the order walked onto the base
+        (`blast_batch`) is one batch, and the entries conflicting with its
+        accumulated tip are the next, logged `BLAST LEFT` with the paths, so
+        main moves once per batch no member of which breaks another. No blast
+        world read is the one batch of today."""
+        order = self.drain_order(added)
+        w = self.blast_last if len(order) > 1 else None
+        if not w:
+            return [order] if order else []
+        _, _, left = blast_batch(w["onto"], w["main"], w["heads"],
+                                 [int(e["pr"]) for e in order if int(e["pr"]) in w["heads"]])
+        for n, files in left.items():
+            self.log(f"BLAST LEFT #{n}: conflicts with the batch tip in {', '.join(files[:4]) or '(unnamed)'}; next batch")
+        return [b for b in ([e for e in order if int(e["pr"]) not in left],
+                            [e for e in order if int(e["pr"]) in left]) if b]
+
+    def _blast_live(self, entries: "list[dict]") -> "dict | None":
+        """`blast_world` over the drained entries; None (logged) when any
+        read fails, so an unread world is today's arrival order."""
+        try:
+            return self.blast_world({int(e["pr"]) for e in entries})
+        except Exception as e:
+            self.log(f"BLAST unread ({str(e)[:160]}): arrival order inside each tier")
+            return None
+
+    def blast_world(self, ready: "set[int]") -> dict:
+        """The blast read over every open pull request: {"main", "heads",
+        "keys": {pr: blast_key} for each candidate in <ready> (never a record
+        pull request, `record_pr`, nor one already conflicting with the base),
+        "inter", "prs", "onto"}. A ready-set member is "ready"; another is
+        "near" when its newest verdict (`churn_guard.parse_verdict` over
+        verdict/<pr>) is `merge` at its live head or `review_carry.classify`
+        carries it there. Raises on any failed read."""
+        import churn_guard
+        import review_carry
+        code, o = self.run(["gh", "pr", "list", "--repo", self.repo, "--state", "open", "--limit", "200",
+                            "--json", "number,headRefOid,headRefName"])
+        raw = json.loads(o) if code == 0 else None
+        if not isinstance(raw, list):
+            raise RuntimeError(f"open pull requests unread: {o.strip()[-160:]}")
+        code, o = self.run(["git", "ls-remote", "origin", f"refs/heads/{self.base}", "refs/heads/verdict/*"])
+        if code:
+            raise RuntimeError(f"ls-remote: {o.strip()[-160:]}")
+        refs = {r.strip(): sha for sha, _, r in (ln.partition("\t") for ln in o.splitlines())}
+        main = refs.get(f"refs/heads/{self.base}")
+        heads = {int(p["number"]): p["headRefOid"] for p in raw}
+        vtips = {n: refs[f"refs/heads/verdict/{n}"] for n in heads if f"refs/heads/verdict/{n}" in refs}
+        code, o = self.run(["git", "fetch", "-q", "--no-tags", "origin", main, *heads.values(), *vtips.values()])
+        if code or not main:
+            raise RuntimeError(f"fetch: {o.strip()[-160:]}")
+        prs = {}
+        for p in raw:
+            n = int(p["number"])
+            code, o = self.run(["git", "diff", "--no-renames", "--name-only", f"{main}...{heads[n]}"])
+            if code:
+                raise RuntimeError(f"diff #{n}: {o.strip()[-160:]}")
+            prs[n] = {"head": heads[n], "files": [x for x in o.splitlines() if x], "branch": p.get("headRefName")}
+        oracle = BlastOracle(self.run)
+        cands = [n for n in sorted(ready) if n in prs and not record_pr(prs[n]["files"])
+                 and oracle.onto(main, heads[n])[0] is not None]
+        inter = blast_sets(oracle.onto, main, prs, cands)
+        for n in {b for a in inter.values() for b in a["hard"]} | set(cands):
+            prs[n]["state"] = "ready" if n in ready else self._near(n, heads[n], vtips.get(n), main,
+                                                                     churn_guard, review_carry)
+        for n in cands:
+            item = {"branch": prs[n]["branch"], "pr": n}
+            try:
+                gid, crit = self._roster_group(item)
+                roster = self.cp_read[0]
+                st = churn_guard.standing(roster, crit, {n: gid}, {}, n)
+                prs[n]["dependents"] = st["cp_dependents"] + st["other_dependents"]
+            except Exception:  # an unread roster: no dependents, as `_critical` reads nothing critical
+                prs[n]["dependents"] = 0
+        keys = {n: blast_key(n, prs, inter) for n in cands}
+        keys.update({n: (float("inf"),) for n in ready if n in prs and n not in keys})
+        return {"main": main, "heads": heads, "keys": keys, "inter": inter, "prs": prs, "onto": oracle.onto}
+
+    def _near(self, n: int, head: str, vtip: "str | None", main: str, churn_guard, review_carry) -> str:
+        """"near" when <n>'s newest parsed verdict is `merge` at <head> or
+        carries to it (`review_carry.classify`), else "open"."""
+        if not vtip:
+            return "open"
+        code, o = self.run(["git", "log", "--format=%s", vtip])
+        v = next((x for x in map(churn_guard.parse_verdict, o.splitlines() if code == 0 else []) if x), None)
+        if not v or v[0] != "merge":
+            return "open"
+        if v[1] == head:
+            return "near"
+        try:
+            return "near" if review_carry.classify(str(ROOT), v[1], head, main)[0] == "CARRY" else "open"
+        except Exception:
+            return "open"
 
     def queue_take(self, batches: "list[list[dict]]", k: int) -> bool:
         """Between batches: drain the spool into ONE new batch after those still
@@ -5331,7 +5645,7 @@ class Train:
             for ln in bad:
                 self.log(f"ADD UNREADABLE (dropped): {ln[:160]}")
             fresh = []
-            for e in self.drain_order(added):
+            for e in added:
                 held = already_held(int(e["pr"]), e.get("verdict"), self._seen, set(),
                                     lambda n=int(e["pr"]): self.live_head(n))
                 if held:
@@ -5339,9 +5653,9 @@ class Train:
                     continue
                 self._seen[str(int(e["pr"]))] = {"verdict": e.get("verdict"), "state": "pending"}
                 fresh.append(e)
-            if fresh:
-                batches.append(fresh)
-                self.log(f"ADDED {' '.join('#%d' % int(e['pr']) for e in fresh)}: batch {len(batches)} of this train")
+            for b in self.drain_batches(fresh):
+                batches.append(b)
+                self.log(f"ADDED {' '.join('#%d' % int(e['pr']) for e in b)}: batch {len(batches)} of this train")
             if k >= len(batches):
                 for f in (QUEUE_OPEN, QUEUE_PENDING, QUEUE_SEEN):
                     (self.state / f).unlink(missing_ok=True)
@@ -5757,6 +6071,9 @@ def _self_test() -> int:
     # object no fixture below answers: every case here is a branch of ours, and
     # `_outside_self_test` puts the real reader back for the cross-repository cases.
     real_fork_head, Train.fork_head = Train.fork_head, lambda self, pr: None
+    # No fixture below reads a blast world (gh, ls-remote, fetch): each drains in
+    # arrival order inside its tier, and `_blast_self_test` injects its own.
+    real_blast_live, Train._blast_live = Train._blast_live, lambda self, entries: None
 
     def check(name: str, cond: bool) -> None:
         nonlocal passed, failed
@@ -7689,10 +8006,241 @@ def _self_test() -> int:
     _introduced_self_test(check)
     _moved_head_readmit_self_test(check)
     _undefined_names_self_test(check)
+    _blast_self_test(check, real_blast_live)
     print(f"merge_train self-test: {passed + failed} checks, {failed} failed")
     return 1 if failed else 0
 
 
+def _blast_cases(m, real_blast_live=None) -> "dict[str, bool]":
+    """The blast rank's cases over one throwaway repository, through module <m>
+    (this one, or a mutant `_blast_self_test` loads): #1 edits lines 2 and 8 of
+    x.txt, #2 line 2, #3 line 8, #4 y.txt; #5 and #6 the same line of a file a
+    union `ledgermerge` driver merges; #7 and #8 files no one else touches.
+    `blast_world` is read through a stub answering gh, ls-remote and fetch, with
+    every other git call made in the repository. Each case is True when it holds."""
+    sys.path.insert(0, str(ROOT / "tests"))
+    from throwaway_git import throwaway_git_init
+    res: "dict[str, bool]" = {}
+    with tempfile.TemporaryDirectory() as d:
+        env = throwaway_git_init(d, "-q", "-b", "main")
+
+        def git(*a: str) -> str:
+            return subprocess.run(["git", *a], cwd=d, env=env, check=True, capture_output=True, text=True).stdout
+
+        def write(path: str, text: str) -> None:
+            Path(d, path).write_text(text)
+        x = [str(i) for i in range(1, 10)]
+        for path, text in (("x.txt", "\n".join(x) + "\n"), ("y.txt", "y\n"), ("v.json", "0\n"),
+                           ("z.txt", "z\n"), ("w.txt", "w\n"), (".gitattributes", "v.json merge=ledgermerge\n")):
+            write(path, text)
+        git("config", "merge.ledgermerge.driver", "git merge-file --union %A %O %B")
+        git("add", "-A")
+        git("commit", "-qm", "base")
+        main = git("rev-parse", "HEAD").strip()
+
+        def branch(n: int, edits: dict) -> str:
+            git("checkout", "-q", "-b", f"b{n}", main)
+            for path, text in edits.items():
+                write(path, text)
+            git("commit", "-qam", f"pr {n}")
+            git("checkout", "-q", "main")
+            return git("rev-parse", f"b{n}").strip()
+        line = lambda **kw: "\n".join(kw.get(f"l{i}", v) for i, v in enumerate(x, 1)) + "\n"  # noqa: E731
+        heads = {1: branch(1, {"x.txt": line(l2="A", l8="A")}), 2: branch(2, {"x.txt": line(l2="B")}),
+                 3: branch(3, {"x.txt": line(l8="C")}), 4: branch(4, {"y.txt": "d\n"}),
+                 5: branch(5, {"v.json": "5\n"}), 6: branch(6, {"v.json": "6\n"}),
+                 7: branch(7, {"z.txt": "7\n"}), 8: branch(8, {"w.txt": "8\n"})}
+
+        def world(open_prs):
+            def run(argv, cwd=ROOT, stdin=None):
+                if argv[:3] == ["gh", "pr", "list"]:
+                    return 0, json.dumps([{"number": n, "headRefOid": heads[n], "headRefName": f"b{n}"}
+                                          for n in open_prs])
+                if argv[:2] == ["git", "ls-remote"]:
+                    return 0, f"{main}\trefs/heads/main\n"
+                if argv[:2] == ["git", "fetch"]:
+                    return 0, ""
+                p = subprocess.run(argv, cwd=d, env=env, capture_output=True, text=True)
+                return p.returncode, p.stdout + p.stderr
+            return run
+
+        def train(open_prs, blast=True, cp=()):
+            box = []
+            t = m.Train("o/r", Path(d), None, "", (), 1, run=world(open_prs), log=box.append,
+                        critical=lambda it: it["pr"] in cp, outside=lambda it: False, hotfix=lambda it: False,
+                        blast=(lambda e: t.blast_world({int(q["pr"]) for q in e})) if blast else (lambda e: None))
+            t.cp_read, t.box = ({"groups": []}, set()), box
+            return t
+        ents = lambda *ns, prio=(): [{"pr": n, "branch": f"b{n}", **({"priority": True} if n in prio else {})}  # noqa: E731
+                                     for n in ns]
+        def take(t, spooled):
+            with tempfile.TemporaryDirectory() as sd:
+                t.state, t._seen, batches = Path(sd), {}, [[{"pr": 99}]]
+                for e in spooled:
+                    spool_append(t.state, e)
+                t.queue_take(batches, 1)
+                return [[e["pr"] for e in b] for b in batches]
+        prs = {n: {"head": heads[n], "files": git("diff", "--no-renames", "--name-only", f"{main}...{heads[n]}").split()}
+               for n in heads}
+        oracle = m.BlastOracle(world(()))
+        try:
+            inter = m.blast_sets(oracle.onto, main, prs, list(prs))
+            res["blast"] = ({n: inter[n]["hard"] for n in (1, 2, 3, 4, 5)}
+                            == {1: [2, 3], 2: [1], 3: [1], 4: [], 5: []} and inter[5]["soft"] == [6]
+                            # the driver's null: GitHub's driver-free merge of the same pair conflicts
+                            and conflicts(world(()), oracle.onto(main, heads[6])[0], heads[5]) == ["v.json"])
+        except Exception:
+            res["blast"] = False
+        cases = {
+            # inside one tier the smallest blast lands first, #1 (it breaks #2 and #3) last
+            "order": lambda: [e["pr"] for e in train(range(1, 9)).drain_order(ents(1, 2, 3, 4))] == [4, 2, 3, 1],
+            # a priority #1 (and a critical-path one) stays first, its blast notwithstanding
+            "fence": lambda: ([e["pr"] for e in train(range(1, 9)).drain_order(ents(2, 3, 4, 1, prio=(1,)))]
+                              == [1, 4, 2, 3]
+                              and [e["pr"] for e in train(range(1, 9), cp=(1,)).drain_order(ents(2, 1, 4))] == [1, 4, 2]),
+            # the walk onto the accumulated tip leaves out what conflicts with it, into the next batch
+            "batch": lambda: ([[e["pr"] for e in b] for b in train(range(1, 9)).drain_batches(ents(1, 2, 3, 4))]
+                              == [[4, 2, 3], [1]]
+                              and [[e["pr"] for e in b] for b in
+                                   train(range(1, 9)).drain_batches(ents(2, 3, 4, 1, prio=(1,)))] == [[1, 4], [2, 3]]),
+            # a spool drained between batches lands as those batches, after the ones still to run
+            "take": lambda: take(train(range(1, 9)), ents(1, 2, 3, 4)) == [[99], [4, 2, 3], [1]]
+            and take(train(range(1, 9), blast=False), ents(1, 2, 3, 4)) == [[99], [1, 2, 3, 4]],
+            # null control: heads sharing no file order and batch exactly as without the blast read
+            "null": lambda: all([[e["pr"] for e in b] for b in train(range(1, 9)).drain_batches(ents(*q))]
+                                == [[e["pr"] for e in b] for b in train(range(1, 9), blast=False).drain_batches(ents(*q))]
+                                == [list(q)] for q in ((8, 4, 7), (7, 8, 4), (4, 7, 2))),
+        }
+        for name, case in cases.items():
+            try:
+                res[name] = bool(case())
+            except Exception:
+                res[name] = False
+        if real_blast_live is not None:  # an unreadable world is arrival order, logged
+            t = train((1, 2))
+            t.run = lambda argv, cwd=ROOT, stdin=None: (1, "gh: network down")
+            res["unread"] = (real_blast_live(t, ents(1, 2)) is None and any("BLAST unread" in s for s in t.box))
+    return res
+
+
+def _blast_replay_cases() -> "dict[str, bool]":
+    """`blast_replay` over a throwaway origin: main merges #1 (x.txt line 8)
+    then #2 (y.txt); watched #3 edits line 8 and is never merged; every PR's
+    merge verdict predates the window. And its null: #1 edits z.txt instead,
+    so no PR shares a file and the blast order is the realized one."""
+    sys.path.insert(0, str(ROOT / "tests"))
+    from throwaway_git import throwaway_git_init, throwaway_git_clone
+    res: "dict[str, bool]" = {}
+    for shared in (True, False):
+        with tempfile.TemporaryDirectory() as d:
+            o, c = Path(d, "o"), Path(d, "c")
+            env = throwaway_git_init(o, "-q", "-b", "main")
+
+            def git(*a: str, date: str = "2010-01-01T00:00:00Z") -> str:
+                e = {**env, "GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date}
+                return subprocess.run(["git", *a], cwd=o, env=e, check=True, capture_output=True, text=True).stdout
+            x = "".join(f"{i}\n" for i in range(1, 10))
+            for path, text in (("x.txt", x), ("y.txt", "y\n"), ("z.txt", "z\n")):
+                Path(o, path).write_text(text)
+            git("add", "-A")
+            git("commit", "-qm", "base", date="2001-01-01T00:00:00Z")
+            base = git("rev-parse", "HEAD").strip()
+
+            def branch(n: int, path: str, text: str) -> str:
+                git("checkout", "-q", "-b", f"b{n}", base)
+                Path(o, path).write_text(text)
+                git("commit", "-qam", f"pr {n}", date="2002-01-01T00:00:00Z")
+                git("checkout", "-q", "main")
+                h = git("rev-parse", f"b{n}").strip()
+                git("checkout", "-q", "--orphan", f"verdict/{n}")
+                git("commit", "-q", "--allow-empty", "-m", f"verdict: #{n} Fix review: merge {h}", date="2002-01-01T00:00:00Z")
+                git("checkout", "-q", "-f", "main")
+                return h
+            branch(1, "x.txt" if shared else "z.txt", x.replace("8\n", "A\n") if shared else "A\n")
+            branch(2, "y.txt", "B\n")
+            h3 = branch(3, "x.txt", x.replace("8\n", "C\n"))
+            git("update-ref", "refs/pull/3/head", h3)
+            git("config", "uploadpack.allowAnySHA1InWant", "true")
+            for n in (1, 2):
+                git("merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from o/b{n}", f"b{n}")
+            throwaway_git_clone(o, c, "-q")
+
+            def run(argv, cwd=None, stdin=None):
+                p = subprocess.run(argv, cwd=c, env=env, capture_output=True, text=True)
+                return p.returncode, p.stdout + p.stderr
+            try:
+                got = blast_replay(run, "2005-01-01T00:00:00Z", "2100-01-01T00:00:00Z", [3], out=lambda s: None)
+            except Exception as e:
+                print(f"  blast_replay fixture raised: {e}")
+                got = {}
+            if shared:  # #1 breaks the watched #3 in either order; the blast order lands #2 first
+                res["replay"] = (got.get("seq_old") == [1, 2] and got.get("seq_new") == [2, 1]
+                                 and got.get("old") == {3: [1, 1]} and got.get("new") == {3: [1, 1]})
+            else:
+                res["replay-null"] = (got.get("seq_old") == got.get("seq_new") == [1, 2]
+                                      and got.get("old") == got.get("new") == {3: [0, 0]})
+    return res
+
+
+def _blast_self_test(check, real_blast_live) -> None:
+    """R11-TRAIN-THROUGHPUT-P2's cases (`_blast_cases`) on this module, then on
+    mutants: the source with one marked line replaced, loaded as a module of its
+    own, each owing a red in the case it names."""
+    got = _blast_cases(sys.modules[__name__], real_blast_live)
+    check("BLAST: #1 (lines 2 and 8) breaks #2 and #3, each breaks #1, #4 none; the ledgermerge driver "
+          "resolves #5 x #6, so that pair is soft, never hard", got.get("blast", False))
+    check("BLAST order: inside one tier #4 (blast 0), #2, #3 (1 each, arrival), #1 (2) last", got.get("order", False))
+    check("BLAST tier fence: a priority #1 and a critical-path #1 drain first, whatever their blast",
+          got.get("fence", False))
+    check("BLAST batch tip: #1 conflicts with the tip #4+#2+#3 and is the next batch; a priority #1 first "
+          "leaves #2 and #3 out instead", got.get("batch", False))
+    check("BLAST queue_take: a spool drained between batches lands as the blast batches, after the batch "
+          "still to run (null: no blast read is the one batch of arrival order)", got.get("take", False))
+    check("BLAST null: heads sharing no file drain in the order and the one batch of no blast read",
+          got.get("null", False))
+    check("BLAST unread: a failed read is None and logged, arrival order inside each tier", got.get("unread", False))
+    rep = _blast_replay_cases()
+    check("BLAST replay: #1 re-merges the watched #3 once, its verdict lost, in either order; the blast order "
+          "lands #2 first", rep.get("replay", False))
+    check("BLAST replay null: no PR shares a file, so the blast order is the realized one, counts equal",
+          rep.get("replay-null", False))
+    mark = "# mut" + ":"
+    src = Path(__file__).resolve().read_text().split("\n")
+    def fence(body, i):  # the blast term crosses the tier fence: it becomes the outer key
+        body[i - 4] = body[i - 4].replace("key=lambda e: ((", "key=lambda e: (keys.get(int(e[\"pr\"]), ()), (")
+        body[i] = body[i].replace("keys.get(int(e[\"pr\"]), ())))", "()))")
+
+    def drop(body, i):  # the blast term dropped: arrival order inside each tier
+        body[i] = body[i].replace("keys.get(int(e[\"pr\"]), ())))", "()))")
+
+    def line(repl):
+        def put(body, i):
+            body[i] = body[i][:len(body[i]) - len(body[i].lstrip())] + repl
+        return put
+    mutants = (("blast-fence", fence, "fence"), ("blast-fence", drop, "order"),
+               ("blast-hard", line("if tip and clean[b] and False:"), "blast"),
+               ("blast-tip", line("if new is None and False:"), "batch"))
+    for name, edit, owed in mutants:
+        hit = [i for i, ln in enumerate(src) if ln.rstrip().endswith(mark + name)]
+        if len(hit) != 1:
+            check(f"  mutant {name}: one marked line (found {len(hit)})", False)
+            continue
+        body = list(src)
+        edit(body, hit[0])
+        if body == src:
+            check(f"  mutant {name} ({edit.__name__}): the edit changed nothing", False)
+            continue
+        mod = type(sys)("merge_train_mutant")
+        mod.__file__ = str(Path(__file__).resolve())
+        try:
+            exec(compile("\n".join(body), mod.__file__, "exec"), mod.__dict__)
+            red = not _blast_cases(mod).get(owed, False)
+        except Exception as e:
+            red = False
+            print(f"  mutant {name} did not load: {e}")
+        check(f"  mutant {name} ({edit.__name__}): the {owed} case goes red", red)
+
+
 def _ruleset_etag_self_test(check) -> None:
     """R10-GH-READ-RESIDUE-P3 item 1: the train's two ruleset reads are conditional and shared
     through the state dir (P625: 235 reads an hour from 120 processes, each reading once)."""
@@ -13155,6 +13703,12 @@ def _parser() -> argparse.ArgumentParser:
                              "flow --bench-green's file); rc 1 when any has none, 2 unreadable")
     ga.add_argument("out")
     ga.add_argument("prs", type=int, nargs="+")
+    br = sub.add_parser("blast-replay", parents=[common],
+                        help="re-merges and lost merge verdicts of --watch over a window's main moves, under the "
+                             "realized order and the blast order (`blast_replay`); read-only")
+    br.add_argument("--since", required=True)
+    br.add_argument("--until", required=True)
+    br.add_argument("--watch", required=True, help="comma-separated pull request numbers")
     sub.add_parser("owed-reds", parents=[common],
                    help="the check names whose red a pull-request body owes an answer, one per line: "
                         "judged(gating_names(required(pr_head=True))); an unreadable ruleset is rc 2")
@@ -13225,6 +13779,13 @@ def main(argv: list[str]) -> int:
         return 1 if isinstance(got, str) else 0
     if a.cmd == "green-at":
         return green_at_cmd(Train(a.repo, Path("."), None, "", (), a.min_runs), a.prs, Path(a.out))
+    if a.cmd == "blast-replay":
+        try:
+            blast_replay(Train._run, a.since, a.until, [int(n) for n in a.watch.split(",") if n.strip()])
+        except (RuntimeError, ValueError) as e:
+            print(f"REFUSE blast-replay: {e}")
+            return 2
+        return 0
     if a.cmd == "owed-reds":
         rc, out = owed_reds(Train(a.repo, Path("."), None, "", (), a.min_runs))
         print(out)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
