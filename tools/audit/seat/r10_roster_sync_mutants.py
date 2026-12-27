#!/usr/bin/env python3
"""R10-ROSTER-OPS' roster-sync mutants: each plant must turn its own arm red.

    python3 tools/audit/seat/r10_roster_sync_mutants.py [plant ...]
    python3 tools/audit/seat/r10_roster_sync_mutants.py --null
    python3 tools/audit/seat/r10_roster_sync_mutants.py --self-test

One line per plant: `RESULT mutant=<name> rc=<rc> fails=<n>`, then the failing
check names the self-test printed. Each plant is an exact one-occurrence
replacement in `roster_sync.py`, `topic_grammar.py` or `carry_audit.py`; the
driver applies one, runs the reconciler's own self-test (`run_self_test`,
offline), restores the file byte for byte, and refuses to start on a dirty
tree. Expected: every plant rc=1 with fails>=1 -- a named FAIL, never a crash.
The run exits 1 and names each plant that reads ERR (stale anchor), survives or
crashes without a FAIL line. The null run applies nothing and must read
rc=0, fails=0, so a plant's red is attributable to its replacement.
`--self-test` runs no plant: it checks every anchor still applies.

Plants:
  M1_deferred_overwritten     every stage is treated as derivable, so a
                              `deferred` stage is overwritten by its PR.
  M2_open_not_in_progress     an OPEN pull request makes no change, so the
                              stage a queued group derives from is never set.
  M3_merged_without_commit    a MERGED pull request sets `done` but not
                              `resume.commit` at the merge commit.
  M4_carry_to_done_appended   the `carry_receivable` destination guard is
                              dropped, so a `Carry: <done group>` lands instead
                              of refusing.
  M5_second_parser            carry_audit's parser is replaced by a line
                              regex, which also reads a quoted marker in a
                              code span.
  M6_dry_run_writes           the `--apply` gate is dropped, so a dry run
                              writes the roster.
  M7_exact_match_only         the `<topic>-` arm is dropped, so a head
                              `r9-arm-p0` no longer answers for `r9-arm`.
  M8_sibling_decides          the longest-topic rule is dropped, so a
                              sibling's PR also decides the shorter topic.
  M9_carry_dedupe_dropped     an item the destination already holds is
                              appended again.
  M10_issue_dest_appended     the group-token filter is dropped, so an issue
                              destination is planned (and refused) as a group.
  M11_rc_path_no_reset        a lint-refused commit is left on the local
                              branch (the exception path's reset is M-free).
  M12_length_test             a short `resume.commit` is invalid by length,
                              the test the design removed.
  M13_off_main_accepted       a commit off origin/main is a valid record.
  M14_ambiguous_accepted      an ambiguous prefix is a valid record.
  M15_record_invalid_silent   a RECORD-INVALID finding is not printed.
  M16_open_head_on_main       an open group's handoff head must be on
                              origin/main too, so a live handoff is invalid.
  M17_unreadable_ancestry_ok  an unreadable ancestry (rc 128: no origin/main)
                              reads as on main, so the record is valid.
  M18_non_commit_counted      the commit-type filter is dropped, so a prefix
                              resolving only to a blob counts as a commit.
  M19_sha_grammar_dropped     the sha grammar is skipped, so a value outside
                              it is refused only as unresolvable.
  M20_shared_topic_first_only a pull request answers for the first group of
                              a shared topic alone.
  M21_live_claim_rewritten    a live claim under an open pull request is
                              rewritten to `in-progress` (the claim lost).
  M22_live_claim_stranded     a live claim is never closed by its merge, so a
                              merged group stays open forever (the class).
  M23_done_rewritten          a settled `done` group is rewritten by an open
                              pull request matching its topic.
  M24_size_scan_blind         the size drift check returns nothing whatever
                              the rosters carry.
  M25_hold_dropped            a merged group owning an open issue nothing
                              else owns is written `done` (the orphan).
  M26_apply_unheld            the hold runs on the dry run only, so the write
                              path's re-derive orphans the issue anyway.
  M27_owners_before_close     the owners are read from the roster before the
                              transition, so a closing group owns its own
                              issue and nothing is ever held.
  M28_issue_state_ignored     carry_audit's `orphaned` ignores the issue
                              state, so a closed issue holds its group open.
  M29_hold_without_legacy     the hold's projection drops the cut-over set,
                              so a legacy-only group projects carries-open,
                              owns its own issue, and is never held.
"""
import contextlib
import io
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "dev" / "audit" / "harnesses"))
import mutant_guard  # noqa: E402 -- restores on a kill and refuses a leftover mutant

ROOT = Path(__file__).resolve().parents[3]
SRC = "tools/audit/seat/roster_sync.py"
TG = "tools/audit/seat/topic_grammar.py"
CA = "tools/audit/carry_audit.py"
RUN = ("import sys; sys.path.insert(0, 'tools/audit/seat'); "
       "import roster_sync; sys.exit(roster_sync.run_self_test())")


PLANTS = {
    "M1_deferred_overwritten": [
        (SRC, "        if stage not in DERIVABLE_STAGES:",
              "        if False:  # M1")],
    "M2_open_not_in_progress": [
        (SRC, "            if stage != \"in-progress\" or resume.get(\"pr\") != pr.number:",
              "            if False:  # M2")],
    "M3_merged_without_commit": [
        (SRC, "        changes.append(Change(gid, closed, pr.number, pr.merge_commit,\n"
              "                              stage, pr.state))",
              "        changes.append(Change(gid, closed, pr.number, None,\n"
              "                              stage, pr.state))  # M3")],
    "M4_carry_to_done_appended": [
        (SRC, "                elif not roster_lib.carry_receivable(g):",
              "                elif False:  # M4")],
    "M5_second_parser": [
        (SRC, "        result = carry_audit.audit(pr_body(pr, repo, pr_state), [],\n"
              "                                   carry_audit.Dests(roster, set()))",
              "        result = {\"rows\": [\n"
              "            {\"text\": line, \"dests\": re.findall(\n"
              "                r\"Carry:\\s*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\", line)}\n"
              "            for line in pr_body(pr, repo, pr_state).splitlines()\n"
              "            if \"Carry:\" in line]}  # M5")],
    "M6_dry_run_writes": [
        (SRC, "        if not a.apply:",
              "        if False:  # M6")],
    "M7_exact_match_only": [
        (TG, "if t and (name == t or name.startswith(t + \"-\"))]",
             "if t and name == t]  # M7")],
    "M8_sibling_decides": [
        (TG, "return [gid for n, gid in hits if n == longest]",
             "return [gid for n, gid in hits]  # M8")],
    "M9_carry_dedupe_dropped": [
        (SRC, "if text in (g.get(\"carry\") or []) or (dest, text) in appends:",
              "if (dest, text) in appends:  # M9")],
    "M10_issue_dest_appended": [
        (SRC, "                if not carry_audit.GROUP_TOK.match(dest):",
              "                if False:  # M10")],
    "M11_rc_path_no_reset": [
        (SRC, "            if rc != 0:\n                _reset(made, base)",
              "            if rc != 0:\n                pass  # M11")],
    "M12_length_test": [
        (SRC, "        if not SHA_RE.match(sha):",
              "        if len(sha) != 40 or not SHA_RE.match(sha):  # M12")],
    "M13_off_main_accepted": [
        (SRC, "    if not on_main:",
              "    if False:  # M13")],
    "M14_ambiguous_accepted": [
        (SRC, "    if len(commits) > 1:",
              "    if False:  # M14")],
    "M15_record_invalid_silent": [
        (SRC, "            print(f\"roster_sync: RECORD-INVALID {gid} {why}\")",
              "            pass  # M15")],
    "M16_open_head_on_main": [
        (SRC, "        if len(commits) == 1 and not roster_lib.is_open(g):",
              "        if len(commits) == 1:  # M16")],
    "M17_unreadable_ancestry_ok": [
        (SRC, "on_main = {0: True, 1: False}.get(rc)",
              "on_main = {0: True, 1: False}.get(rc, True)  # M17")],
    "M18_non_commit_counted": [
        (SRC, "if ln.split()[1:2] == [\"commit\"]]",
              "if ln.split()]  # M18")],
    "M19_sha_grammar_dropped": [
        (SRC, "        if not SHA_RE.match(sha):\n            out.append",
              "        if False:  # M19\n            out.append")],
    "M20_shared_topic_first_only": [
        (SRC, "            out[gid].append(pr)\n",
              "            out[gid].append(pr)\n            break  # M20\n")],
    "M21_live_claim_rewritten": [
        (SRC, "            if stage in roster_lib.LIVE_CLAIM:\n                continue",
              "            if False:  # M21\n                continue")],
    "M22_live_claim_stranded": [
        (SRC, "        if stage in roster_lib.DONE_STAGES:\n            continue",
              "        if stage in roster_lib.DONE_STAGES or stage in "
              "roster_lib.LIVE_CLAIM:\n            continue  # M22")],
    "M23_done_rewritten": [
        (SRC, "        if stage in roster_lib.DONE_STAGES:\n            continue",
              "        if False:  # M23\n            continue")],
    "M25_hold_dropped": [
        (SRC, "        out.append(c._replace(stage=HOLD_STAGE, held=tuple(held)) if held else c)",
              "        out.append(c)  # M25")],
    "M26_apply_unheld": [
        (SRC, "            changes = hold_open(roster, changes, dests_for((made,)), legacy)\n",
              "")],
    "M27_owners_before_close": [
        (SRC, "    apply_plan(projected, changes, [], legacy)\n    dests = dests_for(projected)",
              "    dests = dests_for(projected)  # M27")],
    "M29_hold_without_legacy": [
        (SRC, "    apply_plan(projected, changes, [], legacy)\n    dests = dests_for(projected)",
              "    apply_plan(projected, changes, [])  # M29\n    dests = dests_for(projected)")],
    "M28_issue_state_ignored": [
        (CA, "            and (dests.issue_state(n) if dests.issue_state else None) in (None, \"open\")]",
             "            ]  # M28")],
    "M24_size_scan_blind": [
        (SRC, "    return {s: w for s, w in seen.items() if s not in model}",
              "    return {}  # M24")],
}


FILES = sorted({f for edits in PLANTS.values() for f, _, _ in edits})


def bad_plants(results):
    """The names in (name, rc, fails) results that are not a clean kill: rc
    "ERR" is a stale anchor, rc 0 or no FAIL line a survivor or a crash."""
    return [name for name, rc, fails in results if rc in ("ERR", 0) or not fails]


def run(name, edits):
    """Apply one plant, run the self-test, restore; returns (name, rc, fails)."""
    orig = {f: (ROOT / f).read_bytes() for f in {e[0] for e in edits}}
    try:
        for f, old, new in edits:
            s = (ROOT / f).read_text()
            if s.count(old) != 1:
                print(f"RESULT mutant={name} rc=ERR fails=0\n"
                      f"    anchor not unique in {f}: {old[:70]!r} ({s.count(old)})")
                return name, "ERR", 0
            (ROOT / f).write_text(s.replace(old, new))
        # -B: a plant of its anchor's length, written in the same second, would
        # run the bytecode cached for the file it replaced.
        r = subprocess.run([sys.executable, "-B", "-c", RUN], cwd=ROOT, capture_output=True,
                           text=True, timeout=900)
        lines = (r.stdout + r.stderr).splitlines()
        fails = [ln for ln in lines if ln.startswith("FAIL")]
        print(f"RESULT mutant={name} rc={r.returncode} fails={len(fails)}")
        for ln in fails:
            print("    " + ln.strip()[:200])
        if r.returncode and not fails:
            for ln in lines[-4:]:
                print("    tail: " + ln[:200])
        return name, r.returncode, len(fails)
    finally:
        for f, s in orig.items():
            (ROOT / f).write_bytes(s)
        sys.stdout.flush()


def _drive_checks(ck):
    """run() over a scratch root, and main()'s exits over a stubbed run()."""
    held = {k: globals()[k] for k in ("ROOT", "run", "modified")}
    quiet = contextlib.redirect_stdout(io.StringIO())
    with tempfile.TemporaryDirectory() as d, quiet, contextlib.redirect_stderr(io.StringIO()):
        try:
            globals()["ROOT"] = Path(d)
            p = Path(d, SRC)
            p.parent.mkdir(parents=True)
            p.write_text("def run_self_test():\n    x = 1\n    if x != 1:\n        print('FAIL x')\n    return int(x != 1)\n")
            ran = [run("null", []), run("kill", [(SRC, 'x = 1\n', 'x = 2\n')]), run("stale", [(SRC, "gone", "x")])]
            restored = p.read_text() == "def run_self_test():\n    x = 1\n    if x != 1:\n        print('FAIL x')\n    return int(x != 1)\n"
        finally:
            globals().update(held)
        exits, armed = {}, []
        try:
            first, unplanted, dirty = list(PLANTS)[0], (0, 0), ""
            globals()["modified"] = lambda: dirty
            for label, argv, plant, unplanted, dirty in (
                    ("clean kill", [first], (1, 2), (0, 0), ""), ("survivor", [first], (0, 0), (0, 0), ""),
                    ("null green", ["--null"], None, (0, 0), ""), ("null red", ["--null"], None, (1, 1), ""),
                    ("unknown", ["no-such-plant"], (1, 2), (0, 0), ""), ("dirty", [first], (1, 2), (0, 0), " M x")):
                globals()["run"] = lambda name, edits: (name, *(unplanted if name == "NULL_no_plant" else plant))
                try:
                    # The real arm refuses a modified tree, in which this self-test still answers.
                    with mock.patch.object(mutant_guard, "arm", lambda paths, root: armed.append((label, paths, root))):
                        exits[label] = main(argv)
                except SystemExit as e:
                    exits[label] = e.code if isinstance(e.code, int) else str(e.code).split(":")[0]
        finally:
            globals().update(held)
    ck("run(): the unplanted run is green, a plant is killed with its FAIL, a stale anchor is ERR",
       ran == [("null", 0, 0), ("kill", 1, 1), ("stale", "ERR", 0)])
    ck("run(): the file is restored", restored)
    ck("modified(): answers with git's status text", isinstance(modified(), str))
    ck("main(): the restore guard is armed over every planted file before a plant, and only then",
       armed == [(label, FILES, ROOT) for label in ("clean kill", "survivor")])
    for label, want in [("clean kill", 0), ("survivor", 1), ("null green", 0), ("null red", 1), ("unknown", 2), ("dirty", "refusing")]:
        ck(f"main(): {label} exits {want}", exits[label] == want)


def self_test():
    passed = failed = 0

    def ck(name, ok):
        nonlocal passed, failed
        passed, failed = passed + ok, failed + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    for name, edits in PLANTS.items():
        texts = {}
        for f, old, new in edits:
            text = texts.get(f) or (ROOT / f).read_text()
            ck(f"{name}: anchor occurs once in {f}", text.count(old) == 1)
            ck(f"{name}: the plant changes the text", new != old)
            texts[f] = text.replace(old, new)
        for f, text in texts.items():
            try:
                compile(text, f, "exec")
                ok = True
            except SyntaxError:
                ok = False
            ck(f"{name}: the mutant parses", ok)
    for label, result, want in (("a stale anchor", ("p", "ERR", 0), ["p"]),
                                ("a survivor", ("p", 0, 0), ["p"]),
                                ("a crash without FAIL", ("p", 1, 0), ["p"]),
                                ("a clean kill", ("p", 1, 2), [])):
        ck(f"exit rows: {label}", bad_plants([result]) == want)
    _drive_checks(ck)
    print(f"r10_roster_sync_mutants self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def modified():
    return subprocess.run(["git", "status", "--short", "--", *FILES], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()


def main(args):
    if args == ["--self-test"]:
        return self_test()
    chosen = mutant_guard.select(PLANTS, [] if args == ["--null"] else args)
    if modified():
        sys.exit(f"refusing: one of {', '.join(FILES)} is modified")
    if args == ["--null"]:
        _, rc, fails = run("NULL_no_plant", [])
        return 1 if rc != 0 or fails else 0
    mutant_guard.arm(FILES, root=ROOT)
    results = [run(name, PLANTS[name]) for name in chosen]
    left = modified()
    print("restored" if not left else "NOT RESTORED:\n" + left)
    bad = bad_plants(results)
    print(f"plants: {len(results)}, bad: {', '.join(bad) or 'none'}")
    return 1 if bad or left else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
