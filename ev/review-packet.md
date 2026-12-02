# Review packet #4032
head: d5a26c4daff19847f8f4a668f07accb65efedd4f
base: b622014654b3fb6772feae63a7d012666e6b9af1

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143801399636 success
arch-score / arch-score id=143799312575 success
arm id=143797342060 skipped
budget-raise-gate / budget-raise-gate id=143799312595 success
cancel-superseded id=143797375145 success
codeql id=143799315873 skipped
codeql / Analyze (actions) id=143798599531 success
codeql / Analyze (javascript-typescript) id=143798599184 success
codeql / Analyze (python) id=143798599183 success
gate id=143802174453 failure
governance id=143799316341 skipped
governance / env-matrix id=143798599021 success
governance / instrument-self-tests id=143798599117 in_progress
governance / policy-docs id=143798599734 failure
governance / record id=143798603390 skipped
governance / wave-script id=143798599427 success
hassfest id=143799315324 skipped
hassfest / hassfest id=143798599206 success
kernel-points id=143799316536 skipped
pr-contract id=143802176004 skipped
prelude id=143797375806 success
sweep-self id=143802930446 skipped
tests id=143799315702 skipped
tests / arch-instrument id=143801485016 in_progress
tests / briefs id=143798599312 success
tests / browser id=143801485175 queued
tests / closure-scope id=143798599564 success
tests / closures id=143801485323 in_progress
tests / coverage id=143801485017 in_progress
tests / fast (3.14, 1/4) id=143801485256 in_progress
tests / fast (3.14, 2/4) id=143801485282 in_progress
tests / fast (3.14, 3/4) id=143801485366 in_progress
tests / fast (3.14, 4/4) id=143801485239 in_progress
tests / mutation id=143798599124 success
tests / mutation-autofix id=143800128975 skipped
tests / mutation-pins id=143800128232 skipped
tests / nightly-ha id=143801488326 skipped
tests / nightly-status id=143798599591 failure
tests / replay id=143801488041 skipped
tests / typing id=143801485136 success
validate id=143799314697 skipped
validate / validate-hacs id=143798599437 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 143798599117: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded
required-wait: required context `gate` reads concluded failure at d5a26c4daff19847f8f4a668f07accb65efedd4f in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified git ls-remote origin | python3 tools/audit/seat/topic_grammar.py census
             `git ls-remote` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         git ls-remote origin | python3 tools/audit/seat/topic_grammar.py census
             `tools/audit/seat/topic_grammar.py` is in the tree at this head
  unverified git ls-remote origin | awk '{print $2}' | grep -v '\^{}$' | awk '{print tolower($0)"\t"$0}' | sort | awk -F'\t' '{c[$1]++} END{for(k in c) if(c[k]>1) n++; print n}'
             `git ls-remote` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -nE '(handoff|handoff-wip|handoff-body|design|design-verdict|dispatch|fix)/[a-z-]*\{[^}]*(gid|group|group_id)[^}]*\}|"(handoff|fix|design|design-verdict)/" *\+ *[a-z_]*(gid|group)|(gid|group)[a-z_]*\)?\.(lower|upper)\(\)' -- 'tools/*.py' 'tools/*.sh'
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/closure.py select --diff <merge-base>
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         bash tools/pr/prepr.sh --self-test
             `tools/pr/prepr.sh` is in the tree at this head
  ok         bash tools/audit/seat/pr_args.sh --self-test
             `tools/audit/seat/pr_args.sh` is in the tree at this head
  ok         python3 -I tools/policy/agreement_py.py --restore
             `tools/policy/agreement_py.py` is in the tree at this head
  ok         python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main
             `tools/audit/machinery_ratchet.py` is in the tree at this head
  ok         tools/audit/archscore/score.py --diff <merge-base>
             `tools/audit/archscore/score.py` is in the tree at this head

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
diff --git a/.github/workflows/governance.yml b/.github/workflows/governance.yml
index ab5644b16d..70f5d60dee 100644
--- a/.github/workflows/governance.yml
+++ b/.github/workflows/governance.yml
@@ -1974,6 +1974,7 @@ jobs:
             'tools/audit/seat/ref_privacy.py' \
             'tools/audit/seat/record_row.py' \
             'tools/audit/seat/roster_lib.py' \
+            'tools/audit/seat/topic_grammar.py' \
             'tools/audit/seat/seat_gen.py' \
             'tools/audit/seat/seat_gen_selftest.py' \
             'tools/audit/seat/tmp_paths.py' \
diff --git a/.github/workflows/pr-contract.yml b/.github/workflows/pr-contract.yml
index cf47c957f5..89e641950e 100644
--- a/.github/workflows/pr-contract.yml
+++ b/.github/workflows/pr-contract.yml
@@ -117,6 +117,7 @@ jobs:
             'tools/audit/record-predicate' \
             'tools/audit/round6/D11/fix/codeowners_gap.py' \
             'tools/audit/seat/roster_lib.py' \
+            'tools/audit/seat/topic_grammar.py' \
             'tools/audit/seat/merge_train.py' \
             'tools/audit/seat/gh_read.py' \
             'tools/audit/seat/review_carry.py' \
diff --git a/dev/programme/delivery/4032.md b/dev/programme/delivery/4032.md
new file mode 100644
index 0000000000..307e476e20
--- /dev/null
+++ b/dev/programme/delivery/4032.md
@@ -0,0 +1 @@
+- [#4032](https://github.com/tvofi/heatpump_optimizer/pull/4032) — **open**, R11-INSTR-ref-names: one grammar and one case from a group id to a ref name (R11-INSTR-ref-names)
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index fbb772bcf4..f5625a73e4 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -86,6 +86,7 @@ def _sibling(name: str):
 
 ref_privacy = _sibling("ref_privacy")
 roster_lib = _sibling("roster_lib")
+topic_grammar = _sibling("topic_grammar")  # the one composition of a ref name from a group id
 proof_watch = _sibling("proof_watch")  # the bus-nonce line's one Python reader
 token_ledger = _sibling("token_ledger")  # the seat-key line every payload carries
 HOME = re.compile(ref_privacy.HOME_DIR)
@@ -401,11 +402,11 @@ def render(role: str, head: str, *, env_id: str, model: str, repo: str, pr: str
     if role == "reviewer":
         if not nonce.strip():
             raise Refusal("a reviewer needs a non-empty bus nonce")
-        if not pr and topic.strip() and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", topic):
+        if not pr and topic.strip() and topic_grammar.TOPIC.fullmatch(topic):
             pass  # a reviewer at the handoff: the topic keys the dispatch until the PR opens
         elif not pr.isdigit():
             raise Refusal("a reviewer needs --pr <number> (or --topic <t>, a reviewer at the handoff before the PR opens)")
-    elif not topic.strip() or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", topic):
+    elif not topic.strip() or not topic_grammar.TOPIC.fullmatch(topic):
         raise Refusal("a fixer, probe or design seat needs --topic (letters, digits, . _ -)")
     if reviewed_head and (role != "reviewer" or not is_head(reviewed_head)):
         raise Refusal("--reviewed-head is a reviewer's: the 40-hex head a previous verdict names")
@@ -467,8 +468,8 @@ def _git(repo_dir: str, *argv: str, stdin: str | None = None) -> str:
 
 
 def _topic_of(group: dict) -> str:
-    """The topic a group's seat returns under: its branch, less the `handoff/` prefix."""
-    return roster_lib.branch_of(group).removeprefix("handoff/")
+    """The topic a group's seat returns under: its branch, less `handoff/` or `fix/`."""
+    return topic_grammar.branch_topic(roster_lib.branch_of(group))
 
 
 def _tip(repo_dir: str, ref: str) -> str:
@@ -599,7 +600,7 @@ def _prev_prompt(repo_dir: str, ref: str) -> str:
 def dispatch_ref(role: str, topic: str, pr: str) -> str:
     """`dispatch/<role>-<topic>`, or `dispatch/<role>-rev-<PR>` for a seat with no topic."""
     key = topic or (f"rev-{pr}" if pr.isdigit() else "")
-    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", key):
+    if not topic_grammar.TOPIC.fullmatch(key):
         raise Refusal("a published seat needs a topic (letters, digits, . _ -) or a --pr")
     return f"{DISPATCH_NS}/{role}-{key}"
 
@@ -628,10 +629,28 @@ def round_context(group_id: str, design: str, verdict: tuple) -> str:
             f"first line `{first}` (`git show {sha}:verdict.md`).{rng}")
 
 
+def held_ref(repo_dir: str, kind: str, group_id: str) -> "tuple[str, str]":
+    """(`<kind>/<topic>` as origin holds it, read in either case, else as composed; its tip or "").
+    Origin holding it in two spellings refuses: only archiving one decides which is the group's."""
+    out = _git(repo_dir, "ls-remote", "origin", f"refs/heads/{kind}/*")
+    name, why = topic_grammar.resolve(f"refs/heads/{kind}/{topic_grammar.ref_topic(group_id)}",
+                                      topic_grammar.held_refs(out))
+    if why:
+        raise Refusal(why)
+    sha = next((ln.split()[0] for ln in out.splitlines() if ln.split()[1:] == [name]), "")
+    return name.removeprefix("refs/heads/"), sha
+
+
+def seat_refs(role: str, topic: str, ref: str) -> "list[str]":
+    """The refs a seat dispatched at `ref` writes under `topic`: its dispatch ref and its returns."""
+    kinds = {"designer": ("design",), "design-reviewer": ("design-verdict",),
+             "fixer": ("handoff", WIP_NS, "handoff-body"), "probe": ("handoff-body",)}.get(role, ())
+    return [f"refs/heads/{ref}"] + [f"refs/heads/{k}/{topic}" for k in kinds]
+
+
 def design_tip(repo_dir: str, group_id: str) -> str:
     """The 40-hex tip of `design/<group>` on origin, or "" when the designer has pushed none."""
-    out = _git(repo_dir, "ls-remote", "origin", f"refs/heads/design/{group_id}").split()[:1]
-    return out[0] if out else ""
+    return held_ref(repo_dir, "design", group_id)[1]
 
 
 def design_approved(repo_dir: str, group_id: str) -> str:
@@ -640,10 +659,10 @@ def design_approved(repo_dir: str, group_id: str) -> str:
     tip = design_tip(repo_dir, group_id)
     if not tip:
         return ""
-    vref = f"refs/heads/design-verdict/{group_id}"
-    if not _git(repo_dir, "ls-remote", "origin", vref).split():
+    vref, vtip = held_ref(repo_dir, "design-verdict", group_id)
+    if not vtip:
         return ""
-    _git(repo_dir, "fetch", "-q", "origin", vref)
+    _git(repo_dir, "fetch", "-q", "origin", f"refs/heads/{vref}")
     first = _git(repo_dir, "show", "FETCH_HEAD:verdict.md").split("\n", 1)[0]
     return tip if first == f"Design review: approve {tip}" else ""
 
@@ -694,7 +713,9 @@ def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
         print(f"cloud_dispatch: model {model} for the {role} of {group_id}, read from {source}", file=sys.stderr)
     environ = os.environ if environ is None else environ
     known = _config(argparse.Namespace(overlay=overlay, env_id=None, model=model, repo=None), environ)
-    topic = group_id if role in DESIGN_ROLES else _topic_of(group)
+    designs = role in DESIGN_ROLES or (role == "fixer" and roster_lib.needs_design(group) and not design_exempt.strip())
+    dref = held_ref(repo_dir, "design", group_id)[0] if designs else ""
+    topic = dref.removeprefix("design/") if role in DESIGN_ROLES else _topic_of(group)
     pline = ""
     if part and role != "fixer":
         raise Refusal(f"--part is the fixer's: a {role} seat is not split")
@@ -705,17 +726,17 @@ def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
             raise Refusal(str(e))
         pline = part_line(group_id, roster_lib.pending_carries(group, legacy), part)
         if part > 1:
-            topic = f"{topic}-p{part}"
+            topic = topic_grammar.part_topic(topic, part)
             for other in roster.get("groups", []):  # a part's topic is a roster group's own: one seat ref, one wrong credit
                 if other is not group and topic in (_topic_of(other), roster_lib.norm_group(str(other.get("group")))):
                     raise Refusal(f"--part {part}: {topic} is the topic of {other.get('group')}")
     design = dline = ""
     if role == "fixer" and roster_lib.needs_design(group) and not design_exempt.strip():
         approved = design_approved(repo_dir, group_id)
-        dline = design_line(group_id, approved, bool(pline))
+        dline = design_line(dref.removeprefix("design/"), approved, bool(pline))
         if not approved:
             raise Refusal(f"{group_id} is size {group.get('size')}: no approved `Design review: approve "
-                          f"<sha>` at design-verdict/{group_id} names the current design/{group_id} tip "
+                          f"<sha>` at design-verdict names the current {dref} tip "
                           "(decision 0014). Run the designer and design reviewer, or pass "
                           "--design-exempt <reason> where an approved design, pre-study or prototype "
                           "is already on record")
@@ -724,15 +745,14 @@ def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
     if role == "design-reviewer":
         design = design_tip(repo_dir, group_id)
         if not design:
-            raise Refusal(f"no design/{group_id} on origin to review")
+            raise Refusal(f"no {dref} on origin to review")
     verdict = ()
     if role in ("designer", "design-reviewer"):  # a revise routes the next round to the verdict commit, pinned by SHA
-        vref = f"refs/heads/design-verdict/{group_id}"
-        vtip = _git(repo_dir, "ls-remote", "origin", vref).split()[:1]
+        vref, vtip = held_ref(repo_dir, "design-verdict", group_id)
         if vtip:
-            _git(repo_dir, "fetch", "-q", "origin", vref)
-            verdict = (vtip[0], _git(repo_dir, "show", f"{vtip[0]}:verdict.md").split("\n", 1)[0],
-                       int(_git(repo_dir, "rev-list", "--count", vtip[0]).strip()))
+            _git(repo_dir, "fetch", "-q", "origin", f"refs/heads/{vref}")
+            verdict = (vtip, _git(repo_dir, "show", f"{vtip}:verdict.md").split("\n", 1)[0],
+                       int(_git(repo_dir, "rev-list", "--count", vtip).strip()))
     args = dict(design=design, verdict=verdict, env_id=known["env_id"], model=model, repo=roster.get("repo") or known["repo"],
                 pr=pr, topic=topic, group=group_id,
                 brief=group_brief(group, roster, fixer=role == "fixer")
@@ -743,6 +763,13 @@ def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
         render(role, head, **args, nonce=BUS_PROBE_NONCE)  # every other refusal, before the bus records
         nonce = _bus_dispatch(repo_dir, pr, head, model, nonce, environ, reviewed_head)
     ref = dispatch_ref(role, topic, "")
+    held = topic_grammar.held_refs(_git(repo_dir, "ls-remote", "--heads", "origin"))
+    twins = [f"{w} (held: {', '.join(t)})" for w in seat_refs(role, topic, ref)
+             if (t := topic_grammar.case_twins(w, held))]
+    if twins:  # mut:cdtwin
+        raise Refusal("the seat would write a ref origin holds in another case, which a case-insensitive "
+                      f"checkout cannot hold as two: {'; '.join(twins)}. Archive the old spelling first "
+                      "(topic_grammar.py census)")
     try:
         publish_seat(repo_dir, ref, role, head, **args, nonce=nonce)
     except Refusal:
@@ -876,6 +903,13 @@ def _group_checks(check) -> None:
                 os.environ.clear()
                 os.environ.update(saved)
 
+        def refused_call(fn, *a):
+            try:
+                fn(*a)
+            except Refusal:
+                return True
+            return False
+
         def fetched(line, name):
             git(work, "fetch", "-q", str(origin), "refs/heads/" + line)
             return git(work, "show", "FETCH_HEAD:" + name)
@@ -883,6 +917,22 @@ def _group_checks(check) -> None:
         line = dispatch()
         check("a group dispatch prints one short line, the ref name",
               line == "dispatch/fixer-r10-x" and "\n" not in line and " " not in line)
+        # One spelling per ref (R11-INSTR-ref-names): a held name is read in either case and never written twice.
+        git(work, "push", "-q", "origin", f"{tip}:refs/heads/handoff-wip/R10-X")
+        check("a seat whose return ref origin holds in another case is refused, naming both spellings",
+              "handoff-wip/r10-x (held: refs/heads/handoff-wip/R10-X)" in reason("R10-X"))
+        git(work, "push", "-q", "origin", ":refs/heads/handoff-wip/R10-X")
+        check("the same seat is dispatched once the old spelling is gone (null control)", dispatch() == line)
+        git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/R10-BIG")
+        check("a design ref the designer pushed in the id's case is read through the lower-case composition",
+              design_tip(str(work), "R10-BIG") == tip and held_ref(str(work), "design", "R10-BIG")[0] == "design/R10-BIG")
+        git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/r10-big")
+        check("a design ref held in two spellings refuses its reader", refused_call(design_tip, str(work), "R10-BIG"))
+        git(work, "push", "-q", "origin", ":refs/heads/design/R10-BIG", ":refs/heads/design/r10-big")
+        check("with neither spelling held the reader finds no design and refuses nothing (null control)",
+              not refused_call(design_tip, str(work), "R10-BIG") and design_tip(str(work), "R10-BIG") == "")
+        check("a dispatch topic outside the ref grammar (a slash) is refused; one inside it is not",
+              refused_call(dispatch_ref, "fixer", "fix/a", "") and dispatch_ref("fixer", "a", "") == "dispatch/fixer-a")
         # The design steps (decision 0014).
         check("a fixer for an L group with no design ref is refused",
               refused("R10-BIG") and not git(work, "ls-remote", "origin", "refs/heads/dispatch/fixer-r10-big").strip())
@@ -892,32 +942,32 @@ def _group_checks(check) -> None:
         check("a designer for an S group is refused (only L and XL take a design)",
               refused("R10-X", "designer") and refused("R10-X", "design-reviewer"))
         check("a design reviewer with no design/<group> to review is refused, for that reason",
-              reason("R10-BIG", "design-reviewer") == "no design/R10-BIG on origin to review")
+              reason("R10-BIG", "design-reviewer") == "no design/r10-big on origin to review")
         ref = dispatch("R10-BIG", "designer")
         dtext = fetched(ref, "PROMPT.md")
         check("a designer's ref is dispatch/designer-<group>, pins the base SHA and names its contract",
-              ref == "dispatch/designer-R10-BIG" and tip in dtext
+              ref == "dispatch/designer-r10-big" and tip in dtext
               and "dev/governance/roles/designer.md" in dtext)
         check("the designer's text allows design/<group> alone and no pull request, in its own words",
-              "bus.sh push-design R10-BIG" in dtext and "refs/heads/design/R10-BIG" in dtext
+              "bus.sh push-design r10-big" in dtext and "refs/heads/design/r10-big" in dtext
               and "only to that ref" in dtext and "Open no pull request" in dtext
               and "send no code to any ref" not in dtext)
         check("a designer's text names no design-verdict ref while none exists (null control)",
               "design-verdict/" not in dtext)
-        git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/R10-BIG")
+        git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/r10-big")
         rref = dispatch("R10-BIG", "design-reviewer")
         rtext = fetched(rref, "PROMPT.md")
         check("a design reviewer pins the design tip and the base, names its contract and its one ref",
-              rref == "dispatch/design-reviewer-R10-BIG" and f"Design review: approve {tip}" in rtext
+              rref == "dispatch/design-reviewer-r10-big" and f"Design review: approve {tip}" in rtext
               and tip in rtext and "dev/governance/roles/design-review.md" in rtext
-              and "push-design-verdict R10-BIG" in rtext and "only to that ref" in rtext)
+              and "push-design-verdict r10-big" in rtext and "only to that ref" in rtext)
         check("a first-round design reviewer's text names no round and no verdict ref (null control)",
-              "This is round" not in rtext and "design-verdict/R10-BIG, commit" not in rtext)
+              "This is round" not in rtext and "design-verdict/r10-big, commit" not in rtext)
         check("a fixer is still refused with a design and no verdict", refused("R10-BIG", design_exempt=""))
-        _publish(str(work), "design-verdict/R10-BIG", {"verdict.md": f"Design review: revise {tip} class-open\n"})
+        _publish(str(work), "design-verdict/r10-big", {"verdict.md": f"Design review: revise {tip} class-open\n"})
         check("a fixer is refused on a `revise` verdict", refused("R10-BIG"))
-        vtip = git(work, "ls-remote", "origin", "refs/heads/design-verdict/R10-BIG").split()[0]
-        dref = dispatch("R10-BIG", "designer")  # over the existing dispatch/designer-R10-BIG ref
+        vtip = git(work, "ls-remote", "origin", "refs/heads/design-verdict/r10-big").split()[0]
+        dref = dispatch("R10-BIG", "designer")  # over the existing dispatch/designer-r10-big ref
         dtext2 = fetched(dref, "PROMPT.md")
         check("a designer's text pins the revise verdict's own commit and first line",
               dref == ref and vtip != tip and vtip in dtext2 and f"Design review: revise {tip} class-open" in dtext2)
@@ -927,19 +977,19 @@ def _group_checks(check) -> None:
               and f"git diff {tip}..{tip}" not in rtext2)
         vclone = work.parent / "vclone"  # a second clone: this verdict commit is on origin and not in `work` until fetched
         throwaway_git_clone(origin, vclone, "-q", "--no-checkout")
-        vtip3 = _publish(str(vclone), "design-verdict/R10-BIG", {"verdict.md": f"Design review: revise {'b' * 40} class-open\n"})
+        vtip3 = _publish(str(vclone), "design-verdict/r10-big", {"verdict.md": f"Design review: revise {'b' * 40} class-open\n"})
         check("the fixture's third verdict commit is absent from the dispatching clone before the dispatch (the fetch is observable)",
               subprocess.run(["git", "-C", str(work), "cat-file", "-e", vtip3], capture_output=True).returncode != 0)
         rtext3 = fetched(dispatch("R10-BIG", "design-reviewer"), "PROMPT.md")
         check("a second revise names round 3 and the range from the design it names to the design tip",
               "round 3" in rtext3 and f"git diff {'b' * 40}..{tip}" in rtext3 and vtip3 in rtext3)
-        _publish(str(work), "design-verdict/R10-BIG", {"verdict.md": f"Design review: approve {'a' * 40}\n"})
+        _publish(str(work), "design-verdict/r10-big", {"verdict.md": f"Design review: approve {'a' * 40}\n"})
         check("a fixer is refused on an approval of a design that has since moved", refused("R10-BIG"))
-        _publish(str(work), "design-verdict/R10-BIG", {"verdict.md": f"Design review: approve {tip}\n"})
+        _publish(str(work), "design-verdict/r10-big", {"verdict.md": f"Design review: approve {tip}\n"})
         check("a fixer is dispatched once the verdict approves the current design tip (null control)",
               dispatch("R10-BIG") == "dispatch/fixer-r10-big")
         # R11-PRE-TOOLCHAIN-PIN carry 10: the payload names the design, and a part line's relation to it.
-        dnamed = (f"Approved design (decision 0014): design.md at {tip}, the design/R10-BIG tip "
+        dnamed = (f"Approved design (decision 0014): design.md at {tip}, the design/r10-big tip "
                   f"(`git fetch origin {tip} && git show {tip}:design.md`).")
         btext = fetched("dispatch/fixer-r10-big", "PROMPT.md")
         check("a fixer of a group with an approved design is given the design's ref and SHA in one generated line, its last",
@@ -1043,12 +1093,12 @@ def _group_checks(check) -> None:
             check("--part 1 keeps the group's own topic and names carries 0-4",
                   "topic r10-split, at head" in p1text and "\nPart 1 of 4: build carries 0-4; the others" in p1text)
             # R11-PRE-TOOLCHAIN-PIN carry 10: a part of a designed group.
-            git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/R10-DSPLIT")
+            git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/r10-dsplit")
             check("a design with no verdict ref is not approved by another group's verdict of the same commit, fetched just before",
                   design_approved(str(work), "R10-BIG") == tip and why_any("R10-DSPLIT", part=2).startswith("R10-DSPLIT is size L"))
-            _publish(str(work), "design-verdict/R10-DSPLIT", {"verdict.md": f"Design review: approve {tip}\n"})
+            _publish(str(work), "design-verdict/r10-dsplit", {"verdict.md": f"Design review: approve {tip}\n"})
             stext = fetched(dispatch("R10-DSPLIT", part=2), "PROMPT.md").splitlines()
-            cuts = [ln for ln in stext if ln.startswith("Approved design (decision 0014): design.md at " + tip + ", the design/R10-DSPLIT tip")]
+            cuts = [ln for ln in stext if ln.startswith("Approved design (decision 0014): design.md at " + tip + ", the design/r10-dsplit tip")]
             check("a part of a designed group names both cuts: the design line says its parts are not the part line's, "
                   "and the part line follows it, the payload's last",
                   len(cuts) == 1 and cuts[0].endswith(" Its parts are cut by seam and are not the part line's, which is cut by "
diff --git a/tools/audit/seat/handoff_push.sh b/tools/audit/seat/handoff_push.sh
index f99928d8f9..fea2f73094 100644
--- a/tools/audit/seat/handoff_push.sh
+++ b/tools/audit/seat/handoff_push.sh
@@ -42,7 +42,7 @@ handoff_push_self_test() (
     && git -C "$o" update-ref refs/heads/handoff-body/t "$body" \
     && throwaway_git_clone -q "$o" "$m" \
     && mkdir -p "$m/tools/audit/seat" "$m/tools/pr" "$t/bin" \
-    && cp "$src/handoff_push.sh" "$src/pr_args.sh" "$src/ref_privacy.py" "$m/tools/audit/seat/" \
+    && cp "$src/handoff_push.sh" "$src/pr_args.sh" "$src/ref_privacy.py" "$src/topic_grammar.py" "$m/tools/audit/seat/" \
     && cp "$src/../../pr/head_note.py" "$m/tools/pr/head_note.py" \
     && printf '#!/bin/bash\n[ "$(git -C "$2" rev-parse HEAD)" = "$(git -C "$2" rev-parse --verify "refs/heads/$3")" ] || { echo "app_push: REFUSE: HEAD is not the committed tip of $3"; exit 1; }\nprintf "%%s\\n" "$*" >> "$PUSH_LOG"\necho "PUSHED pull request #42"\n' > "$m/tools/pr/app_push.sh" \
     && chmod +x "$m/tools/pr/app_push.sh" \
@@ -60,7 +60,7 @@ handoff_push_self_test() (
       git -C "$m" worktree remove --force "$w" 2>/dev/null
     done
     git -C "$m" branch -D "fix/$topic" >/dev/null 2>&1
-    cp "$src/handoff_push.sh" "$src/pr_args.sh" "$src/ref_privacy.py" "$m/tools/audit/seat/"
+    cp "$src/handoff_push.sh" "$src/pr_args.sh" "$src/ref_privacy.py" "$src/topic_grammar.py" "$m/tools/audit/seat/"
     [ "$topic" = h ] && git -C "$m" worktree add -q -b fix/h "$wr/fix-h" origin/fix/h
     [ "$exists" = "$t/pr-exists" ] && : > "$exists"
     : > "$t/push"
@@ -95,6 +95,12 @@ handoff_push_self_test() (
   run trailer "$(git -C "$o" rev-parse handoff/t)"
   [ "$(cat "$t/rc")" = 1 ] && [ ! -s "$t/push" ] && grep -q 'co-author-trailer in the message of' "$t/out"
   ck "a code head carrying a co-author trailer is refused, and nothing is pushed" $?
+  # R11-INSTR-ref-names: a PR head origin holds in another case is refused before any push; `run open` above is its null.
+  git -C "$o" branch fix/G "$base"
+  run open
+  [ "$(cat "$t/rc")" = 1 ] && [ ! -s "$t/push" ] && grep -q 'fix/g collides ignoring case with refs/heads/fix/G' "$t/out"
+  ck "a PR head origin holds in another case is refused, and nothing is pushed" $?
+  git -C "$o" branch -D fix/G >/dev/null
   rm -rf "$t"
   echo "handoff_push self-test: $n checks, $f failed"
   [ "$f" = 0 ]
@@ -127,6 +133,14 @@ push_app() { # <tail count>: the push, asynchronously into its log; its REFUSE/P
 git fetch -q origin "handoff/$TOPIC" || { echo "no handoff/$TOPIC"; exit 1; }
 T="origin/handoff/$TOPIC"
 git merge-base --is-ancestor "$CODE" "$T" || { echo "code head $CODE is not under $T"; exit 1; }
+# The PR head takes one spelling (topic_grammar.py, R11-INSTR-ref-names): a name origin holds in another
+# case is two refs a case-insensitive checkout cannot hold, so it is refused before anything is pushed.
+tw=$(git ls-remote --heads origin | python3 -I "$SEAT/topic_grammar.py" case-twins "refs/heads/$BR"); rc=$?
+case $rc in
+  0) ;;
+  1) echo "REFUSE: $BR collides ignoring case with $(echo $tw) on origin; archive the old spelling first (topic_grammar.py census); nothing pushed"; exit 1 ;;  # mut:hptwin
+  *) echo "REFUSE: the case check of $BR could not run (rc $rc); nothing pushed"; exit 1 ;;
+esac
 CODE=$(git rev-parse "$CODE")
 # Every commit the code head adds over main, judged before any worktree or pull
 # request exists: the cloud harness pushed handoff/<topic> with no guard of its
diff --git a/tools/audit/seat/pr_args.sh b/tools/audit/seat/pr_args.sh
index f460ae909e..3389d9cca3 100644
--- a/tools/audit/seat/pr_args.sh
+++ b/tools/audit/seat/pr_args.sh
@@ -495,10 +495,11 @@ pr_args_self_test() (
   # The programs under test are copied from a snapshot of them taken here, never from the live
   # checkout: a job step that moves the checkout mid-run (tick_loop.sh's restart onto origin/main)
   # would otherwise hand the later arms the base's copies (R10-HOTFIX-UPDATEPR-FIGURE-REFRESH).
-  # Only the files the arms copy in, and roster_lib.py, which pr_cap.py loads from beside itself: an arm
-  # naming one not listed fails at its cp, never reads the tree.
+  # Only the files the arms copy in, roster_lib.py, which pr_cap.py loads from beside itself, and
+  # topic_grammar.py, which roster_lib.py and handoff_push.sh load: an arm naming one not listed fails
+  # at its cp, never reads the tree.
   seat=$t/seat; mkdir "$seat" && (cd "$src" && cp -p delivery_row.sh gh_read.py handoff_push.sh open_pr.sh \
-    pr_args.sh pr_cap.py ref_privacy.py remerge_main.sh roster_lib.py update_pr.sh "$seat/") \
+    pr_args.sh pr_cap.py ref_privacy.py remerge_main.sh roster_lib.py topic_grammar.py update_pr.sh "$seat/") \
     || { echo "pr_args self-test: no snapshot of the programs under test"; rm -rf "$t"; return 1; }
   # The pusher stubs the reap arms drive read this directory ($T is open_pr's topic).
   REAP_DIR=$t; export REAP_DIR
@@ -553,7 +554,7 @@ STUB
   # line), a fresh state root, the output in $t/out and the status in $t/rc.
   copyin() { # <mutant|->: copies of the scripts, less the named mutant's line
     local g
-    for g in open_pr.sh update_pr.sh handoff_push.sh remerge_main.sh delivery_row.sh pr_args.sh pr_cap.py ref_privacy.py gh_read.py; do
+    for g in open_pr.sh update_pr.sh handoff_push.sh remerge_main.sh delivery_row.sh pr_args.sh pr_cap.py ref_privacy.py gh_read.py topic_grammar.py; do
       if [ "$1" = - ]; then cp "$seat/$g" "$m/tools/audit/seat/$g"
       else grep -v "# mut:$1\$" "$seat/$g" > "$m/tools/audit/seat/$g"; fi
     done
diff --git a/tools/audit/seat/roster_lib.py b/tools/audit/seat/roster_lib.py
index fe3c7df64b..5997af9b14 100644
--- a/tools/audit/seat/roster_lib.py
+++ b/tools/audit/seat/roster_lib.py
@@ -28,6 +28,9 @@ import subprocess
 import sys
 from pathlib import Path
 
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+import topic_grammar  # noqa: E402  the one composition of a ref name from a group id
+
 # ------------------------------------------------------------- the stage set
 #
 # ONE registry, so the roster's stage vocabulary cannot drift between the
@@ -873,9 +876,9 @@ def one_line_brief(group: dict, limit: int = 160) -> str:
 
 def branch_of(group: dict) -> str:
     """The branch a group's work rides: `resume.branch`, else
-    `handoff/<group id lowercased>`."""
+    `handoff/<topic>`, the topic `topic_grammar.ref_topic` composes from the id."""
     return ((group.get("resume") or {}).get("branch")
-            or "handoff/" + str(group.get("group") or "").lower())
+            or "handoff/" + topic_grammar.ref_topic(group.get("group")))
 
 
 #: The sizes whose fixer waits for an approved design (decision 0014).
@@ -1302,6 +1305,10 @@ def _self_test() -> int:
         if not ok:
             fails.append(f"{name} (got: {got})")
 
+    bo = [branch_of(g) for g in ({"group": "R11-INSTR-ref-names"}, {"group": "r11-a"},
+                                  {"group": "R11-A", "resume": {"branch": "fix/R11-A"}})]
+    check("branch_of: the grammar's one lower-case topic, a lower-case id unchanged, a recorded branch as recorded",
+          bo == ["handoff/r11-instr-ref-names", "handoff/r11-a", "fix/R11-A"], bo)
     briefs = sorted(p.stem for p in (_ROOT / "dev/governance/dimensions").glob("*.md"))
     check("every brief of the tree is a finder dimension, DX0 included; a near-miss is none",
           len(briefs) > 1 and all(_dimension(d, _ROOT) for d in briefs) and not any(_dimension(d, _ROOT) for d in ("DX01", "DXO", "dX0")),
diff --git a/tools/audit/seat/topic_grammar.py b/tools/audit/seat/topic_grammar.py
index 60be231759..0a294e0a67 100644
--- a/tools/audit/seat/topic_grammar.py
+++ b/tools/audit/seat/topic_grammar.py
@@ -4,6 +4,9 @@
     python3 tools/audit/seat/topic_grammar.py pr-topic <head>
     python3 tools/audit/seat/topic_grammar.py handoff-topics <head>...
     python3 tools/audit/seat/topic_grammar.py family-refs <topic> <kind>[,<kind>...] < ls-remote-text
+    python3 tools/audit/seat/topic_grammar.py ref-topic <group-id>
+    python3 tools/audit/seat/topic_grammar.py case-twins <ref> < ls-remote-text
+    python3 tools/audit/seat/topic_grammar.py census < ls-remote-text
     python3 tools/audit/seat/topic_grammar.py --self-test
 
 The topic is the join key between the dispatch ref (`dispatch/fixer-<topic>`), the return refs
@@ -26,6 +29,19 @@ group. A split adds `-p<N>` partway through the work, so a join keyed on the exa
               body check (moved unchanged from open_driver.resolve).
   owner_topic the group(s) a head answers for: the longest matching topic's alone (moved
               unchanged from roster_sync.matches).
+  ref_topic   the one spelling of a ref name composed from a roster group id: lower case. Ids are
+              mixed case; a ref written in the id's case beside one lower-cased differs only in case,
+              which a case-insensitive file system (every local seat's) cannot hold as two refs: a
+              fetch of all branches fails or flips one (R11-INSTR-ref-names). An id already lower
+              case composes what it composed before.
+  branch_topic / part_topic  a branch less one `handoff/` or `fix/` (a topic holds no slash), and
+              a topic's part `<base>-p<N>`, never a second suffix on a topic that carries one.
+  case_twins  the held refs a name collides with ignoring case, ancestors counted (`fix/a` against
+              `Fix/b`); `resolve` reads a name in either case until the old spelling is archived,
+              and refuses when origin holds it in two. `census` lists every colliding set on origin;
+              it is a dry run, archiving is the orchestrator's.
+
+`case-twins` prints each twin and exits 1 when there is one, 0 when the name is free to push.
 
 `family-refs` prints `<sha> <ref>` per match, for the bash callers.
 """
@@ -35,6 +51,68 @@ import re
 import sys
 
 PART = re.compile(r"(.+)-p\d+")
+TOPIC = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # bus.sh topic_ok, cloud_dispatch.dispatch_ref
+
+
+def ref_topic(group_id: str) -> str:
+    """The topic a ref composed from `group_id` carries: the id in lower case, one spelling."""
+    return str(group_id or "").lower()
+
+
+def branch_topic(branch: str) -> str:
+    """The topic a group's branch returns under: one leading `handoff/` or `fix/` off."""
+    for pre in ("handoff/", "fix/"):
+        if branch.startswith(pre):
+            return branch[len(pre):]
+    return branch
+
+
+def part_topic(topic: str, part: int) -> str:
+    """Part `part` of `topic`: `<base>-p<part>`, whatever part suffix the topic already carries."""
+    return f"{base(topic)}-p{part}"
+
+
+def held_refs(ls_remote_text: str) -> "list[str]":
+    """The ref names of `git ls-remote` output, peeled `^{}` lines dropped."""
+    return [f[1] for f in (ln.split() for ln in ls_remote_text.splitlines())
+            if len(f) == 2 and not f[1].endswith("^{}")]
+
+
+def case_twins(ref: str, held) -> "list[str]":
+    """The held refs `ref` collides with on a case-insensitive file system: some path prefix the
+    two share ignoring case is spelled differently (the name itself, or an ancestor directory)."""
+    mine, out = ref.split("/"), []
+    for h in held:
+        for a, b in zip(mine, h.split("/")):
+            if a.lower() != b.lower():
+                break
+            if a != b:  # mut:tgcase
+                out.append(h)
+                break
+    return out
+
+
+def resolve(ref: str, held) -> "tuple[str, str]":
+    """(name, "") the name to read `ref` under: as held, in either case; ("", why) when origin
+    holds it in two spellings, which only archiving one resolves."""
+    same = sorted({h for h in held if h.lower() == ref.lower()})
+    if len(same) > 1:  # mut:tgtwo
+        return "", (f"{ref} is held on origin in {len(same)} spellings ({', '.join(same)}): archive all "
+                    "but the lower-case one first (topic_grammar.py census)")
+    return (same or [ref])[0], ""
+
+
+def census(held) -> "list[list[str]]":
+    """Every set of held names that collide ignoring case, at the shortest colliding prefix: one
+    list per prefix, its distinct spellings each followed by the held refs under it."""
+    spell: "dict[str, dict[str, list[str]]]" = {}
+    for h in held:
+        parts = h.split("/")
+        for k in range(1, len(parts) + 1):
+            spell.setdefault("/".join(parts[:k]).lower(), {}).setdefault("/".join(parts[:k]), []).append(h)
+    hit = sorted(k for k, v in spell.items() if len(v) > 1)
+    top = [k for k in hit if not any(k.startswith(p + "/") for p in hit)]
+    return [[f"{sp}: {' '.join(refs)}" for sp, refs in sorted(spell[k].items())] for k in top]
 
 
 def pr_topic(head: str) -> str:
@@ -109,6 +187,67 @@ def owner_topic(name: str, topics: dict) -> list:
     return [gid for n, gid in hits if n == longest]
 
 
+def cli_in(argv, stdin_text):
+    import contextlib
+    import io
+    out, old = io.StringIO(), sys.stdin
+    sys.stdin = io.StringIO(stdin_text)
+    try:
+        with contextlib.redirect_stdout(out):
+            rc = main(list(argv))
+    finally:
+        sys.stdin = old
+    return out.getvalue(), rc
+
+
+def case_insensitive(d: str) -> bool:
+    """Whether directory `d` folds case: a file written as `a` is found as `A`."""
+    import os
+    probe = os.path.join(d, "case-probe")
+    with open(probe, "w"):
+        pass
+    try:
+        return os.path.exists(os.path.join(d, "CASE-PROBE"))
+    finally:
+        os.remove(probe)
+
+
+def _arm_dirs():
+    """The directories the git arm runs in: a fresh temporary one (case-sensitive on Linux, folded
+    on a macOS seat), and $HPO_CASEFOLD_DIR when set, which names a folded one on a host that has none."""
+    import os
+    import tempfile
+    for root in [None] + ([os.environ["HPO_CASEFOLD_DIR"]] if os.environ.get("HPO_CASEFOLD_DIR") else []):
+        d = tempfile.mkdtemp(dir=root)
+        yield ("case-insensitive" if case_insensitive(d) else "case-sensitive"), d
+
+
+def _git_arm(d: str, kind: str) -> bool:
+    """An origin holding design/R10-X in `d`: the grammar refuses design/r10-x and reads the held
+    spelling; git itself keeps two refs in a case-sensitive directory and one in a folded one,
+    which is the collision a local seat meets. Refs are written in place, nothing is pushed."""
+    import os
+    import shutil
+    import subprocess
+    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tests"))
+    from throwaway_git import throwaway_git_init
+    o = os.path.join(d, "o.git")
+    try:
+        env = throwaway_git_init(o, "-q", "--bare")
+        g = lambda *a: subprocess.run(["git", *a], cwd=o, env=env, input="", capture_output=True, text=True).stdout
+        tree = g("mktree").strip()  # the empty tree, from empty stdin
+        c = g("commit-tree", tree, "-m", "x").strip()
+        g("update-ref", "refs/heads/design/R10-X", c)
+        held = held_refs(g("ls-remote", "."))
+        refused = case_twins("refs/heads/design/r10-x", held) == ["refs/heads/design/R10-X"]
+        g("update-ref", "refs/heads/design/r10-x", c)
+        n = len(held_refs(g("ls-remote", ".", "refs/heads/design/*")))
+        return refused and resolve("refs/heads/design/r10-x", held)[0] == "refs/heads/design/R10-X" \
+            and n == (1 if kind == "case-insensitive" else 2)
+    finally:
+        shutil.rmtree(d, ignore_errors=True)
+
+
 def self_test() -> int:
     bad = 0
 
@@ -157,6 +296,42 @@ def self_test() -> int:
     ck("owner_topic: the longest topic wins, shared topics share, none is empty",
        owner_topic("r10-stale-paths-2", {"A": "r10-stale-paths", "B": "r10-stale-paths-2"}) == ["B"]
        and owner_topic("x", {"A": "x", "B": "x"}) == ["A", "B"] and owner_topic("y", {"A": "x"}) == [])
+    ck("ref_topic: a mixed-case id composes one lower-case spelling; a lower-case id composes itself (null control)",
+       ref_topic("R11-INSTR-ref-names") == "r11-instr-ref-names" == ref_topic("r11-instr-ref-names")
+       and ref_topic(None) == "")
+    ck("branch_topic: one handoff/ or fix/ off, so a fix/ resume branch yields no slash",
+       [branch_topic(b) for b in ("handoff/a", "fix/a", "a", "fix/handoff/a")] == ["a", "a", "a", "handoff/a"])
+    ck("part_topic: a part suffix is set, never appended twice",
+       [part_topic(t, 2) for t in ("a", "a-p2", "a-p1", "a-2")] == ["a-p2", "a-p2", "a-p2", "a-2-p2"])
+    held = ["refs/heads/design/R10-X", "refs/heads/Fix/b", "refs/heads/design/r10-y"]
+    ck("case_twins: the name in another case, and an ancestor in another case, collide; the same or "
+       "a distinct name does not", case_twins("refs/heads/design/r10-x", held) == ["refs/heads/design/R10-X"]
+       and case_twins("refs/heads/fix/a", held) == ["refs/heads/Fix/b"]
+       and case_twins("refs/heads/design/R10-X", held) == [] and case_twins("refs/heads/design/r10-z", held) == [])
+    ck("resolve: a held spelling is read in either case, an unheld name is itself, two spellings refuse",
+       resolve("refs/heads/design/r10-x", held) == ("refs/heads/design/R10-X", "")
+       and resolve("refs/heads/design/r10-z", held) == ("refs/heads/design/r10-z", "")
+       and resolve("refs/heads/design/r10-y", held + ["refs/heads/design/R10-Y"])[0] == "")
+    ck("census: each colliding set once, at its shortest prefix; a held set with none lists nothing",
+       census(held + ["refs/heads/design/R10-Y", "refs/heads/fix/c", "refs/heads/fix/C"])
+       == [["refs/heads/design/R10-Y: refs/heads/design/R10-Y", "refs/heads/design/r10-y: refs/heads/design/r10-y"],
+           ["refs/heads/Fix: refs/heads/Fix/b", "refs/heads/fix: refs/heads/fix/c refs/heads/fix/C"]]
+       and census(held[:1] + held[2:]) == [])
+    ck("case-twins CLI: rc 1 and each twin on a collision, rc 0 and nothing when the name is free",
+       cli_in(["case-twins", "refs/heads/design/r10-x"], "1\trefs/heads/design/R10-X\n")
+       == ("refs/heads/design/R10-X\n", 1)
+       and cli_in(["case-twins", "refs/heads/design/r10-x"], "1\trefs/heads/design/r10-x\n") == ("", 0))
+    ck("TOPIC: letters, digits, . _ - and no slash or leading dash",
+       [bool(TOPIC.fullmatch(t)) for t in ("r11-a.b_c", "fix/a", "-a", "")] == [True, False, False, False])
+    ck("ref-topic CLI prints the lower-case topic, rc 0", cli_in(["ref-topic", "R11-A"], "") == ("r11-a\n", 0))
+    ck("census CLI: one line per colliding set and the count, rc 0; a free set counts 0",
+       cli_in(["census"], "1\trefs/heads/a/X\n2\trefs/heads/a/x\n")
+       == ("collide: refs/heads/a/X: refs/heads/a/X  |  refs/heads/a/x: refs/heads/a/x\n"
+           "census: 1 colliding set(s); a dry run, nothing archived\n", 0)
+       and cli_in(["census"], "1\trefs/heads/a/x\n")[0].endswith("census: 0 colliding set(s); a dry run, nothing archived\n"))
+    for kind, d in _arm_dirs():  # the refusal is the grammar's, so it reads the same in either directory
+        ck(f"a held upper-case ref refuses its lower-case twin, read from a real origin in a {kind} directory",
+           _git_arm(d, kind))
     print(f"topic_grammar self-test: {bad and 'FAILED' or 'ok'}")
     return 1 if bad else 0
 
@@ -175,6 +350,20 @@ def main(argv) -> int:
         for sha, ref in family_refs(argv[1], sys.stdin.read(), argv[2].split(",")):
             print(sha, ref)
         return 0
+    if len(argv) == 2 and argv[0] == "ref-topic":
+        print(ref_topic(argv[1]))
+        return 0
+    if len(argv) == 2 and argv[0] == "case-twins":
+        twins = case_twins(argv[1], held_refs(sys.stdin.read()))
+        for t in twins:
+            print(t)
+        return 1 if twins else 0
+    if argv == ["census"]:
+        sets = census(held_refs(sys.stdin.read()))
+        for spellings in sets:
+            print("collide: " + "  |  ".join(spellings))
+        print(f"census: {len(sets)} colliding set(s); a dry run, nothing archived")
+        return 0
     print(__doc__, file=sys.stderr)
     return 2
 
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 8a8874118c..fc29fc4416 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -5198,6 +5198,7 @@
     "tools/audit/seat/handoff_push.sh",
     "tools/audit/seat/pr_args.sh",
     "tools/audit/seat/ref_privacy.py",
+    "tools/audit/seat/topic_grammar.py",
     "tools/pr/head_note.py"
    ],
    "probes": [
@@ -10183,6 +10184,7 @@
     "dev/audit/config/bugclasses.json",
     "tests/throwaway_git.py",
     "tools/audit/seat/roster_lib.py",
+    "tools/audit/seat/topic_grammar.py",
     "tools/ci/shards.py",
     "tools/plan/replan.py",
     "tools/release/stamp.py"
@@ -11750,12 +11752,22 @@
   "topic-grammar": {
    "run_sha": "40ac264ceeb40c59d850cd2d025f52a4c92776ec61b0806bd6c52bd159cec58d",
    "files": [
+    "tests/throwaway_git.py",
     "tools/audit/seat/topic_grammar.py"
    ],
    "probes": [
-    "."
+    ".",
+    "config",
+    "objects",
+    "refs",
+    "tests",
+    "tools",
+    "tools/audit",
+    "tools/audit/seat"
+   ],
+   "dirs": [
+    "tests"
    ],
-   "dirs": [],
    "index": false,
    "objects": false,
    "git": []
diff --git a/tools/pr/prepr.sh b/tools/pr/prepr.sh
index 49e733e5e1..7a3bee15c9 100755
--- a/tools/pr/prepr.sh
+++ b/tools/pr/prepr.sh
@@ -4035,7 +4035,7 @@ EOF
     throwaway_git_clone -q --no-local "$CA/o" "$CA/c"
     cd "$CA/c"; git update-ref refs/remotes/origin/handoff/audit-r10-roster main
     mkdir -p tools/audit/seat
-    cp "$TOP/tools/audit/carry_audit.py" tools/audit/; cp "$TOP/tools/audit/seat/roster_lib.py" tools/audit/seat/
+    cp "$TOP/tools/audit/carry_audit.py" tools/audit/; cp "$TOP/tools/audit/seat/roster_lib.py" "$TOP/tools/audit/seat/topic_grammar.py" tools/audit/seat/
     printf '{"groups": [{"group": "R10-MAINLINE", "resume": {"stage": "in-progress"}}, {"group": "R10-LOCAL", "resume": {"stage": "in-progress"}}]}\n' > "$RP"
   ) >/dev/null 2>&1
   printf '## Forward-carry\n\n- The widget leaks on restart. Carry: %s\n' R10-ROUND > "$CA/routed.md"

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
