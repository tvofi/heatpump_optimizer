#!/usr/bin/env python3
"""R10-ROSTER-OPS' roster-sync mutants: each plant must turn its own arm red.

    python3 tools/audit/seat/r10_roster_sync_mutants.py [plant ...]
    python3 tools/audit/seat/r10_roster_sync_mutants.py --null

One line per plant: `RESULT mutant=<name> rc=<rc> fails=<n>`, then the failing
check names the self-test printed. Each plant is an exact one-occurrence
replacement in `roster_sync.py`; the driver applies one, runs the reconciler's
own self-test (`run_self_test`, offline), restores the file byte for byte, and
refuses to start on a dirty tree. Expected: every plant rc=1 with fails>=1 --
a named FAIL, never a crash. The null run applies nothing and must read
rc=0, fails=0, so a plant's red is attributable to its replacement.

Plants:
  M1_deferred_overwritten     every stage is treated as derivable, so a
                              `deferred` stage is overwritten by its PR.
  M2_open_not_in_progress     an OPEN pull request makes no change, so the
                              stage a queued group derives from is never set.
  M3_merged_without_commit    a MERGED pull request sets `done` but not
                              `resume.commit` at the merge commit.
  M4_carry_to_done_appended   the done-destination guard is dropped, so a
                              `Carry: <done group>` lands instead of refusing.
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
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "dev" / "audit" / "harnesses"))
import mutant_guard  # noqa: E402 -- restores on a kill and refuses a leftover mutant

SRC = "tools/audit/seat/roster_sync.py"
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
        (SRC, "                elif not roster_lib.is_open(g):",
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
        (SRC, "if t and (name == t or name.startswith(t + \"-\"))]",
              "if t and name == t]  # M7")],
    "M8_sibling_decides": [
        (SRC, "                if n == longest:",
              "                if True:  # M8")],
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
        (SRC, "                    out[gid].append(pr)\n",
              "                    out[gid].append(pr)\n                    break  # M20\n")],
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


def run(name, edits):
    orig = {f: open(f).read() for f in {e[0] for e in edits}}
    try:
        for f, old, new in edits:
            s = open(f).read()
            if s.count(old) != 1:
                print(f"RESULT mutant={name} rc=ERR fails=0\n"
                      f"    anchor not unique in {f}: {old[:70]!r} ({s.count(old)})")
                return
            open(f, "w").write(s.replace(old, new))
        r = subprocess.run([sys.executable, "-c", RUN], capture_output=True,
                           text=True, timeout=900)
        lines = (r.stdout + r.stderr).splitlines()
        fails = [ln for ln in lines if ln.startswith("FAIL")]
        print(f"RESULT mutant={name} rc={r.returncode} fails={len(fails)}")
        for ln in fails:
            print("    " + ln.strip()[:200])
        if r.returncode and not fails:
            for ln in lines[-4:]:
                print("    tail: " + ln[:200])
    finally:
        for f, s in orig.items():
            open(f, "w").write(s)
    sys.stdout.flush()


def main():
    left = subprocess.run(["git", "status", "--short", "--", SRC, CA],
                          capture_output=True, text=True).stdout
    if left.strip():
        sys.exit(f"refusing: {SRC} or {CA} is modified")
    args = sys.argv[1:]
    if args == ["--null"]:
        run("NULL_no_plant", [])
        return
    chosen = mutant_guard.select(PLANTS, args)
    mutant_guard.arm(sorted({e[0] for edits in PLANTS.values() for e in edits}), root=Path.cwd())
    for name in chosen:
        run(name, PLANTS[name])
    left = subprocess.run(["git", "status", "--short", "--", SRC, CA],
                          capture_output=True, text=True).stdout
    print("restored" if not left.strip() else "NOT RESTORED:\n" + left)


if __name__ == "__main__":
    main()
