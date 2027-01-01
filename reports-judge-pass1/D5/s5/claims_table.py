# The claims, executed by claims.py. claim(file, unit hash, statement, truth) over a predicate that is True when the code contradicts it.
H = "dev/audit/harnesses/"
CC = "custom_components/heatpump_optimizer/"
MT, OT = SEAT + "merge_train.py", SEAT + "orchestrator_tick.py"


def raises(f, *a, **k):
    try:
        f(*a, **k)
    except BaseException as e:
        return e
    return None


# ---- custom_components
@claim(CC + "runs.py", "b04afbe40d", "times the horizon's dearest price", "commit prices it at the largest ABSOLUTE price: a -0.5 hour beside 0.1 gives 0.5")
def _():
    return "OUT_OF_BAND * max(float(np.max(np.abs(price)))" in code(CC + "runs.py")


@claim(CC + "runs.py", "37ecbd9289", "infinite where the scalar is out of bounds", "commit's own rule charges a finite `fine * outside`")
def _():
    return "0, 2 * half), fine * outside" in fn(CC + "runs.py", "cells")


# ---- dev/audit/harnesses
@claim(H + "ancestry_tip_runs.py", "786f91d355", "(each SHA given, else each commit of", "the merged branches' commits are measured besides the SHAs given")
def _():
    s = code(H + "ancestry_tip_runs.py")
    return "list(a.shas)" in s and "heads.append(chain[-1])" in s and "if a.merges else []" in s and "if a.shas" not in s


@claim(H + "archscore_layering_seam_census.py", "9fd7cfc015", "as the product of the statement slots against their relations plus the dynamic and guard slots", "keys() also yields read_* slots")
def _():
    return "read_" in fn(H + "archscore_layering_seam_census.py", "keys")


@claim(H + "archscore_layering_seam_census.py", "bf0aeda515", "is planted here without a second edit", "snippet() returns the guard spelling for any slot it does not name")
def _():
    return "return f\"if TYPE_CHECKING or False:" in code(H + "archscore_layering_seam_census.py")


@claim(H + "boost_freeze_fold_walk.py", None, "patched on the coordinator module", "the coordinator module has no fold_house_heat_loss: the harness dies with AttributeError when loaded (harness_imports.py)")
def _():
    return not hasattr(mod("heatpump_optimizer.coordinator"), "fold_house_heat_loss") and \
        hasattr(mod("heatpump_optimizer.fabric_learning"), "fold_house_heat_loss") and \
        "coord_mod.fold_house_heat_loss" in code(H + "boost_freeze_fold_walk.py")


@claim(H + "ceiling_probe.py", "ccc0c41d23", "an arm whose symbols the tree lacks prints ``absent``", "one of the four arms has an absent branch")
def _():
    arms = re.findall(r"(?m)^def (\w+_arm)", code(H + "ceiling_probe.py"))
    return len(arms) == 4 and sum("absent" in fn(H + "ceiling_probe.py", a) for a in arms) == 1


@claim(H + "ci-version-edit/pr_contract_shapes.py", "9bf6da3c7a", "step of .github/workflows/governance.yml", "governance.yml holds no pr-contract job; it has its own file, pr-contract.yml")
def _():
    y = (R / ".github/workflows/governance.yml").read_text()
    return (R / ".github/workflows/pr-contract.yml").exists() and "governance.yml" in code(H + "ci-version-edit/pr_contract_shapes.py") and not re.search(r"(?m)^  pr-contract:", y)


@claim(H + "ci3885_light.py", "bb51224e64", "its line says jobs_unread", "the line prints `job listings unread`")
def _():
    s = code(H + "ci3885_light.py")
    return "job listings unread" in s and "jobs_unread" not in s


@claim(H + "ci3885_queue.py", "d924196e5f", "It also counts minutes of jobs that never started", "it counts the jobs, one each, and publishes jobs_started_after_newer_head")
def _():
    s = code(H + "ci3885_queue.py")
    return "slot += 1" in s and '"jobs_started_after_newer_head": int(slot)' in s


@claim(H + "closing_keyword_ownership.py", "5281f0202c", "The twelve instances", "REVIEWER holds 13")
def _():
    n = next(n for n in ast.parse(code(H + "closing_keyword_ownership.py")).body if isinstance(n, ast.Assign) and n.targets[0].id == "REVIEWER")
    return len(n.value.elts) == 13


@claim(H + "codescan_1217_regex.py", "d9719386e1", "3-token tails", "tails run to 4 tokens: range(0, 5)")
def _():
    s = code(H + "codescan_1217_regex.py")
    return re.search(r"for L in range\(0, 5\) for t in itertools\.product\(\[\"/\", \"a\"", s) is not None


@claim(H + "cop_dither_fabric.py", "c544fd54e5", "(\"no space interval ...\") ``_interval_space_power`` returns for several gates", "the coordinator's method returns a float or None; the text is built elsewhere")
def _():
    s = fn(CC + "coordinator.py", "_interval_space_power")
    return "no space interval" not in s and "return None" in s


# ---- tools/audit/seat
@claim(SEAT + "agy_cloud_admin_merge.py", "481d50d927", "unconditionally restores `enforcement: active`", "the finally block puts back the enforcement it read, and only if that was not disabled")
def _():
    return has(SEAT + "agy_cloud_admin_merge.py", "restore_payload = json.dumps(ruleset_put_payload(rs, orig_enforcement))", 'if orig_enforcement != "disabled":')


@claim(SEAT + "agy_cloud_dispatch.py", "02a14b525b", "fire --role fixer|reviewer|designer|design-reviewer --topic", "fire takes ROLES, ci-runner included")
def _():
    return "ci-runner" in mod("agy_cloud_dispatch").ROLES and 'p_fire.add_argument("--role", required=True, choices=ROLES)' in code(SEAT + "agy_cloud_dispatch.py")


@claim(SEAT + "agy_sync_from_claude.py", "c9cccc5f49", "skip if origin/main SHA + outputs match", "the fast path compares a digest of the sources' content, never the SHA")
def _():
    s = fn(SEAT + "agy_sync_from_claude.py", "sync")
    return 'prev.get("sources_sha256") == cur_digest' in s and 'prev.get("sha")' not in s


@claim(SEAT + "beat_jobs.py", "e22227c2cb", "Outside `digest/` the one write is the pulse row's", "scorecard.txt, toolchain.txt and postmerge.drain.log are written outside digest/ too")
def _():
    return has(SEAT + "beat_jobs.py", '"beatd" / "toolchain.txt"', '"scorecard.txt"', 'ctx.state / "postmerge.drain.log", "a"')


@claim(SEAT + "beat_jobs_selftest.py", "c0ba364f9a", "no subprocess", "the loop-cwd cases start and poll real child processes")
def _():
    return has(SEAT + "beat_jobs_selftest.py", "subprocess.Popen([sys.executable", 'subprocess.run(["pgrep"')


@claim(SEAT + "beat_jobs_selftest.py", "408eccde1e", "No row runs git itself", "the gantt row runs git fetch and git show")
def _():
    s = code(SEAT + "beat_jobs.py")
    return '["git", "-C", str(ctx.repo)]' in s and 'ctx.run([*git, "fetch"' in s


@claim(SEAT + "beatd.py", "1ef1aa0788", "no PATH: the fixture sets it", "_shim_env sets PATH from the environment")
def _():
    m = mod("beatd")
    return m._shim_env(Path(tempfile.gettempdir())).get("PATH") == os.environ.get("PATH", "")


@claim(SEAT + "beatd.py", "e9438e44df", "Each case has a null control", "case6_beat and case7_cli carry none")
def _():
    return all("null" not in fn(SEAT + "beatd.py", c) for c in ("case6_beat", "case7_cli"))


@claim(SEAT + "body_push.sh", "1f89f53c5b", "leaves a parentless commit the push then refuses as a non-fast-forward", "a failed fetch exits 1 before any commit is made; only a failed ls-remote goes on without a parent")
def _():
    return has(SEAT + "body_push.sh", 'git fetch -q origin "refs/heads/$REF" || { echo "body_push: could not fetch $REF" >&2; exit 1; }')


@claim(SEAT + "body_push.sh", "c5f6ee8df5", "and still exit 1", "the CARRY-LANDED refusal exits 4, and the test expects 4")
def _():
    return has(SEAT + "body_push.sh", 'refuse 4 "$LD"', 'want=1; [ "$arm" != landed ] || want=4')


@claim(SEAT + "bottleneck_check.py", "e730069647", "(`judge`'s, or `state_of`'s)", "run_mutants plants in `worse` and `remembered` too")
def _():
    return all(f'("{x}", *m)' in fn(SEAT + "bottleneck_check.py", "run_mutants") for x in ("worse", "remembered"))


@claim(SEAT + "ci_pause.py", "6e695a93d4", "through train.run like every other read here", "_roster reads git through roster_lib, not train.run")
def _():
    s = fn(SEAT + "ci_pause.py", "_roster")
    return "rl.show_roster" in s and "run" not in re.sub(r"rl\.\w+", "", s)


@claim(SEAT + "ci_predict_replay.sh", "d14ad1e379", "closures:<ci>/<predicted> mutation:<ci>/<predicted>", "each row ends in a fifth column, fast-unclassified")
def _():
    return "fast-unclassified:%s" in code(SEAT + "ci_predict_replay.sh") and "fast-unclassified" not in "\n".join(
        x for x in (R / (SEAT + "ci_predict_replay.sh")).read_text().split("\n") if x.startswith("#"))


@claim(SEAT + "ci_probe.py", "2be206fcc5", "JSON fields go as -F / --input", "only --input is ever sent")
def _():
    m, seen = mod("ci_probe"), []
    real, m.subprocess = m.subprocess, NS(run=lambda c, **k: seen.append(c) or NS(returncode=0, stdout="", stderr=""))
    try:
        next(getattr(m, n.name) for n in ast.parse(code(SEAT + "ci_probe.py")).body
             if isinstance(n, ast.FunctionDef) and '"--input", "-"' in fn(SEAT + "ci_probe.py", n.name))("POST", "x", {"a": 1})
    finally:
        m.subprocess = real
    return "--input" in seen[0] and "-F" not in seen[0]


@claim(SEAT + "closeout.py", "1ebab90c7d", "[--json]", "the parser has no --json")
def _():
    return '"--json"' not in fn(SEAT + "closeout.py", "main") and raises(mod("closeout").main, ["--json"]).code == 2


@claim(SEAT + "closeout.py", "b5d662fcff", "A count that cannot be read is None, never 0", "a failed tag, worktree or branch read counts 0")
def _():
    class C:
        remote = "origin"
        def heads(self): return []
        def open_issues(self): return None
        def open_prs(self): return None
        def git(self, *a): return NS(stdout="", returncode=128, stderr="fatal")
        def __getattr__(self, n): return None
    got = mod("closeout").snapshot(C())
    return got.get("archive_tags") == 0 or got.get("worktrees") == 0 or got.get("local_branches") == 0


@claim(SEAT + "closeout.py", "d15fad48f7", '"problems": [...]}', "the returned dict carries a fourth key, gc")
def _():
    return 'return {"kept": kept, "removed": removed, "gc": gc, "problems": []}' in code(SEAT + "closeout.py")


@claim(SEAT + "cloud_dispatch.py", "7bfe6e790a", "or a reviewer with no --pr", "render accepts a reviewer with a topic and no --pr")
def _():
    return "if not pr and topic.strip() and topic_grammar.TOPIC.fullmatch(topic):\n            pass" in code(SEAT + "cloud_dispatch.py")


@claim(SEAT + "cloud_dispatch.py", "ca35740f96", "(the verdict ref's commit count plus one)", "design_rounds leaves seat-refused commits out of the count")
def _():
    m = mod("cloud_dispatch")
    real = m._git, m.verdict_first
    m._git, m.verdict_first = (lambda *a: "a\nb\nc\n"), (lambda d, c: "x " + m.SEAT_REFUSED if c == "b" else "x")
    try:
        return m.design_rounds(".", "t") == 2
    finally:
        m._git, m.verdict_first = real


@claim(SEAT + "cloud_relay.sh", "5760c14897", "is recorded as applied and left alone", "a body newer than the head is owed and NOT recorded")
def _():
    return has(SEAT + "cloud_relay.sh", 'body_only_owed "$pr" "$topic" "$bs" "$head" "its body carries no Code: trailer" || echo "$topic $bs" >> "$bf"')


@claim(SEAT + "cloud_relay.sh", None, "or a detached worktree of this checkout at <head>", "review_freeze reads bus.sh's dispatched record alone")
def _():
    s = code(SEAT + "cloud_relay.sh")
    b = s[s.index("review_freeze() {"):]
    b = b[:b.index("\n}")]
    return "$bus/dispatched" in b and "worktree" not in b


@claim(SEAT + "corpus_mirror.py", "9030ef040c", "[--checkout DIR]", "the parser refuses --checkout")
def _():
    return raises(mod("corpus_mirror").main, ["cost", "--private-root", tempfile.gettempdir(), "--checkout", "."]).code == 2


@claim(SEAT + "corpus_mirror.py", "89851b6ad8", "in a way a later run cannot repair", "a failed depth-1 fetch returns 1, and the next run fetches again")
def _():
    return 'self.missed("S2", "the depth-1 fetch of main failed")\n            return 1' in code(SEAT + "corpus_mirror.py")


@claim(SEAT + "corpus_mirror.py", "332aa3b5c3", "an asset or artifact above this", "the cap is read for release assets alone; no artifact is read")
def _():
    s = code(SEAT + "corpus_mirror.py")
    return "MAX_DOWNLOAD" in s and "are history and are not read" in fn(SEAT + "corpus_mirror.py", "s5") and "download" not in fn(SEAT + "corpus_mirror.py", "s5")


@claim(SEAT + "corpus_mirror.py", "67f3bda79c", "Any other state is no answer", "answered() also takes every `refused: ` state")
def _():
    m = mod("corpus_mirror")
    return m.answered("refused: x") and "refused: x" not in m.ANSWERED


@claim(SEAT + "corpus_mirror.py", "2df97d4943", "MemoryError is no Exception's child", "issubclass(MemoryError, Exception) is True")
def _():
    return issubclass(MemoryError, Exception)


@claim(SEAT + "delivery_row.sh", "8d28afa0c6", "refuses a head without its row", "dispatch no longer reads the row; bus.sh's self-test pins that")
def _():
    return "dispatch no longer requires the head to carry a delivery row (card C5)" in code(SEAT + "bus.sh")


@claim(SEAT + "finder_overlap.py", "64a98be34a", "the one declaration, read by every caller", "paired_dims reads the raw key itself")
def _():
    return 'e.get("owner_only") is not True' in fn(SEAT + "finder_overlap.py", "paired_dims")


@claim(SEAT + "finder_overlap.py", "09f308791f", "-> seat --prior-estimate", "the self-test never passes --prior-estimate")
def _():
    s = code(SEAT + "finder_overlap.py")
    return s.count('"--prior-estimate"') == 1 and 'add_argument("--prior-estimate"' in s


@claim(SEAT + "hooks/git_identity.py", "c408a0dd60", "prints one `GIT-IDENTITY set` line", "one line per differing key: two when name and email both differ")
def _():
    s = code(SEAT + "hooks/git_identity.py")
    return 'out.append(f"GIT-IDENTITY set {key}"' in s and "for key, want in" in s


@claim(SEAT + "hooks_setup.py", "9b9c63e257", "liveness SessionStart, PostCompact hooks/liveness.py", "HOOKS wires liveness to UserPromptSubmit too")
def _():
    return "UserPromptSubmit" in dict((h[0], h[2]) for h in mod("hooks_setup").HOOKS)["liveness"]


@claim(SEAT + "hooks_setup.py", "9989033c93", "each status line shape it reads", "the stub prints no UNREADABLE line, which liveness.py reads")
def _():
    s = code(SEAT + "hooks_setup.py")
    stub = next(x for x in s.split("\n") if "STALE-CODE b" in x and "print(" in x)
    return "UNREADABLE" not in stub and '"STALE-CODE", "UNREADABLE"' in code(SEAT + "hooks/liveness.py")


@claim(SEAT + "ledger.py", "9fc895d7fc", "of every owed-family kind this module decides", "DESIGN-BUILD and DESIGN-REVIEW OWED have no arm")
def _():
    k = " ".join(mod("ledger").discharge_arms())
    return "DESIGN-BUILD" not in k and "DESIGN-REVIEW" not in k and has(SEAT + "ledger.py", 'f"DESIGN-REVIEW OWED:')


@claim(SEAT + "loop_ledger.py", "55c706560a", "two countermeasures", "the fixture holds three groups with an rca")
def _():
    return sum(bool(g.get("rca")) for g in mod("loop_ledger")._fixture()) == 3


@claim(SEAT + "loop_ledger.py", "0f3346df15", "a two-commit repository", "the loop commits three times")
def _():
    return '(rdir / "wave-r10-groups.json", fx[:1], "2026-11-17T12:00:00Z")' in code(SEAT + "loop_ledger.py")


@claim(SEAT + "gh_read.py", None, "stated once in `INSTRUMENTS.md`", "INSTRUMENTS.md states no such rule")
def _():
    t = "".join(p.read_text() for p in (R / SEAT).glob("INSTRUMENTS.md"))
    return bool(t) and not re.search(r"read-back|settl", t)


@claim(SEAT + "handoff_push.sh", None, 'the body\'s own "Fixes/Closes #N" lines', "`resolves #N` counts as well")
def _():
    return "(fixes|closes|resolves) #[0-9]+" in code(SEAT + "handoff_push.sh")


@claim(SEAT + "handover_prompt.py", None, "neither not-started nor done", "absorbed, refused and deferred groups are left out as well")
def _():
    m = mod("handover_prompt")
    return m.in_flight({"groups": [{"group": "R9-X", "resume": {"stage": "deferred"}}]}) == [] and \
        len(m.in_flight({"groups": [{"group": "R9-X", "resume": {"stage": "in-progress"}}]})) == 1


@claim(SEAT + "churn_guard.py", None, "`act(pr, c)` returns", "act is called with three arguments")
def _():
    return "act(pr, c, cause(c, fired))" in code(SEAT + "churn_guard.py")


@claim(SEAT + "owed_watch.py", "87135fe74e", "every timestamp 60 min before now", "the world also stamps t+60, t+90, t+120 and t+300 seconds")
def _():
    s = fn(SEAT + "owed_watch.py", "_world")
    return all(x in s for x in ("t + 60", "t + 90", "t + 120", "t + 300"))


@claim(SEAT + "ledger.py", "bbca103501", "A draft, DIRTY, BEHIND, UNKNOWN or an unsettled check (one_pr's) prints no merge level", "a draft or unsettled pull request whose merge state is CLEAN prints MERGE-READY")
def _():
    h = "a" * 40
    rows = mod("ledger").verdict_levels(
        [{"number": 7, "headRefOid": h, "mergeStateStatus": "CLEAN", "isDraft": True}], {"7": ["v"]}, {"7": ("v", "t")}, {},
        lambda f: ("merge", h), lambda n: None, lambda n, x: None, lambda b, a: None, unsettled=frozenset({7}))
    return [r[1] for r in rows] == [f"MERGE-READY: #7 {h[:8]}"]


@claim(SEAT + "failure_logs.sh", None, "the one reader", "replay_draws.py reads the job-log endpoint itself")
def _():
    return 'actions/jobs/{j[\'job\']}/logs' in code(SEAT + "replay_draws.py")


@claim(SEAT + "cloud_relay.sh", None, "body_push.sh keeps each refused body as a NEW parentless commit", "a second refusal is committed onto the kept ref's tip")
def _():
    return has(SEAT + "body_push.sh", 'kp="-p $kt"', 'git commit-tree "$kx" $kp -m')


@claim(SEAT + "content_guard.py", None, "each case's content is on main or is empty", "the second-name cases use a new blob, `new here`")
def _():
    return 'input="new here\\n"' in code(SEAT + "content_guard.py")


# ---- orchestrator_tick.py
@claim(OT, "9d634c83e7", "(dispatch/fixer-<topic>, handoff/<topic>, handoff-wip/<topic>)", "SEAT_REFS lists five families")
def _():
    return len(mod("owed_watch").SEAT_REFS) == 5


@claim(OT, "ed0300baa2", "`n/a` for a group with no predecessor", "it returns `(no predecessor)`")
def _():
    m = mod("orchestrator_tick")
    c = next(c for c in vars(m).values() if inspect.isclass(c) and any("(no predecessor)" in repr(getattr(v, "__code__", NS(co_consts=())).co_consts) for v in vars(c).values()))
    f = next(v for v in vars(c).values() if "(no predecessor)" in repr(getattr(v, "__code__", NS(co_consts=())).co_consts))
    return f(NS(), None, {}, {"after": []}) == "(no predecessor)"


@claim(OT, "1d97026087", "Each ORPHAN line is printed whole", "a held topic's repair word is rewritten to `held by ruling`")
def _():
    return "held by ruling" in code(OT) and re.search(r"(replace|sub)\([^\n]*held by ruling", code(OT)) is not None


@claim(OT, None, "One `ls-remote` over the handoff families", "one ls-remote per family: three")
def _():
    return 'for fam in ("handoff", "handoff-wip", "handoff-body"):\n            code, o = self.git(["ls-remote"' in code(OT)


@claim(OT, None, "One batched GraphQL read for every open PR's updatedAt", "only the first 50 pull requests are read")
def _():
    return "for p in prs[:50])" in fn(OT, "body_staleness")


@claim(OT, None, "(budget_raise_gate's own shape)", "the gate also takes `issuecomment-<id>`, which the tick's pattern misses")
def _():
    b, t = mod("budget_raise_gate").MANDATE_CITE, mod("orchestrator_tick").MANDATE_CITE
    return bool(b.search("see issuecomment-6893738184")) and not t.search("see issuecomment-6893738184")


# ---- merge_train.py
@claim(MT, "a4cb2b2f3d", "`gate` is ci.yml's last job", "sweep-self needs gate and runs after it")
def _():
    return re.search(r"(?m)^  sweep-self:\n    needs: gate$", (R / ".github/workflows/ci.yml").read_text()) is not None


@claim(MT, "9ba4a78a6c", "Every Actions job-log read in the tree goes through here", "replay_draws.py, inherited_red.py and others read the log endpoint themselves")
def _():
    return has(SEAT + "replay_draws.py", 'body = gh(f"repos/{REPO}/actions/jobs/{j[\'job\']}/logs")') and \
        "actions/jobs/{c['id']}/logs" in code("dev/audit/rca/inherited_red.py")


@claim(MT, "fd3e3df7d9", "the newest failed one carry a stamp", "every failed entry must carry one")
def _():
    return "all(passes) and all(fails)" in code(MT)


@claim(MT, "b25616ea05", "when a GITHUB_TOKEN push put it there", "None once the head's pull_request runs are approved")
def _():
    return "return subject if code or not runs_approved(runs) else None" in code(MT)


@claim(MT, "b498d526ed", "Reads only.", "it runs git fetch, which moves the remote-tracking ref")
def _():
    return 'self.run(["git", "fetch", "-q", "origin", br])' in fn(MT, "freeable")


@claim(MT, "4406be31dc", 'a HOTFIX name or kind "bug"', "is_hotfix ignores kind; it reads the hotfix field or the name")
def _():
    f = mod("roster_lib").is_hotfix
    return not f({"group": "R9-X", "kind": "bug"}) and f({"group": "R9-X", "hotfix": True})


@claim(MT, "b0034fe334", "[] on any failed read", "one proof's failed read drops that proof alone")
def _():
    m = mod("merge_train")
    a, b = "a" * 40, "b" * 40
    t = NS(repo="o/r", base="main", run=lambda *_, **__: (0, f"{a}\n{b}\n"), _check_runs=lambda h: None if h == a else [{"id": 1}])
    t.pages = lambda *_, **__: (0, [], "")
    return m.Train.proof_history(t) == [{"id": 1}]


@claim(MT, "ec1208307b", "and returns None; success returns", "every refusal raises Stop")
def _():
    return fn(MT, "policy_gate").count('raise Stop("policy"') >= 3


@claim(MT, "4f55010e8f", "the newest review at <h> must carry this body", "any approved review at the head carrying it passes")
def _():
    return "if not any(r.get(\"state\") == \"APPROVED\" and r.get(\"commit_id\") == h" in fn(MT, "_post_carry")


@claim(MT, "78048f2fc1", "`self.mandate_read` here", "the method is _mandate_read; Train has no mandate_read")
def _():
    t = mod("merge_train").Train
    return hasattr(t, "_mandate_read") and not hasattr(t, "mandate_read")


@claim(MT, "9037d66214", "anything else parks the entry with the reason", "a settling approver review run with every context green waits as well")
def _():
    return "the policy has not caught up\"), True, False" in code(MT)


@claim(MT, "25feab4313", "merge_tries x 30-s loop bounds the wait", "a wait is given back to the attempt count and bounded by polls")
def _():
    return has(MT, "if waits >= self.polls:", "waits, k = waits + 1, k - 1")


@claim(MT, "7e2000a3d2", "(unreadable, or dated ahead of this clock)", "a hold dated ahead returns its negative age, not None")
def _():
    m = mod("merge_train")
    f = next(v for v in vars(m.Train).values() if "or dated" in (getattr(v, "__doc__", "") or "") and "stamp hold" in v.__doc__)
    sha = "a" * 40
    t = NS(repo="o/r", out=lambda *a, **k: "2999-01-01T00:00:00Z" if any("commits/" in x for x in a) else sha,
           run=lambda *a, **k: (0, sha), pages=lambda *a, **k: (0, sha, ""))
    got = f(t)
    return got is not None and got < 0


@claim(MT, "4a66d9008f", "release the worktrees, then the hold, ignoring a second stop", "it resumes the paused CI as a third step")
def _():
    return 'self.pause_resume("train exit")' in code(MT).split("def unwind(self) -> None:")[1][:500]


@claim(MT, "eb967b39eb", "the merge_fastpath classes that route it serial", "a GITHUB_TOKEN tip adds BOT_ROUTE, which is no merge_fastpath class")
def _():
    return "({BOT_ROUTE} if bot else set())" in code(MT)


@claim(MT, "3f116ef484", "lie in the closure of every script the proof's failing jobs name", "a file in ONE failing script's closure is enough")
def _():
    return "for a in kept for s in scripts for t in tables" in code(MT)


@claim(MT, "ff121620ef", "is a function of two things and nothing else", "grade_tree also runs undefined_collisions over base and head, which the key omits")
def _():
    return "self.undefined_collisions(commit, base, head)" in fn(MT, "grade_tree") and "self.graded[(tree, structure)] = red" in code(MT)


@claim(MT, "5cadda6761", "the verdict grammar's one Python reader", "churn_guard.parse_verdict reads the same first line")
def _():
    return mod("churn_guard").parse_verdict("Fix review: merge " + "a" * 40) is not None


@claim(MT, "ad0447e385", "`_outside_self_test` puts the real reader back", "no such function exists")
def _():
    return "_outside_self_test" not in code(MT)


@claim(MT, "a1365eaab5", "budget_raise_gate.stale_run", "budget_raise_gate has no stale_run")
def _():
    return not hasattr(mod("budget_raise_gate"), "stale_run")


@claim(MT, None, "in spool order, then outside entries", "blast keys order the entries inside each rank")
def _():
    return "keys.get(int(e[\"pr\"]), ())))" in fn(MT, "drain_order")


@claim(MT, None, "drain the spool into ONE new batch", "every batch drain_batches returns is appended")
def _():
    return "for b in self.drain_batches(fresh):\n                batches.append(b)" in code(MT)


@claim(MT, None, "Rules: `shape`, `open`, `base`, `verdict`", "a ninth rule, `readiness`, refuses too")
def _():
    return 'return f"readiness: {ans.cause}' in code(MT)


@claim(MT, None, "the spool drains priority (HOTFIX) entries first, then critical-path, then arrival order", "front and roster-hotfix entries rank first, and outside entries with critical")
def _():
    s = fn(MT, "drain_order")
    return all(x in s for x in ('e.get("front")', "self.hotfix(", "self.outside("))


@claim(MT, None, "a `carry` PARK has none", "it is recorded with class PREFLIGHT_PARK")
def _():
    return 'rec["8"] == {"verdict": V7, "state": "skipped", "class": PREFLIGHT_PARK}' in code(MT)


@claim(MT, None, "None an unreadable listing", "None makes one push's check-run read answer HTTP 502; `listed` False is the unreadable listing")
def _():
    return 'return (1, "HTTP 502") if runs is None else' in code(MT)


@claim(MT, None, "(ev/check-runs-head.jsonl)", "no such file is tracked")
def _():
    return not list(R.rglob("check-runs-head.jsonl"))


@claim(MT, None, "asks head_ready's table through `Train.readiness`", "classify_cmd calls readiness_facts and head_ready.decide itself")
def _():
    s = fn(MT, "classify_cmd")
    return "readiness_facts(" in s and ".decide(" in s and ".readiness(" not in s
