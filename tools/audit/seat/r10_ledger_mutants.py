#!/usr/bin/env python3
"""R10-ORCH-LEDGER: every plant must turn its owner's self-test red.

Metric, one line per plant: `RESULT mutant=<name> rc=<rc> fails=<n>`, then the
failing check names. Each plant is one exact one-occurrence replacement in one
of the files the ledger change touched; the driver applies it, runs that
file's owner's self-test (ledger.py for the ledger and open_pr.sh's attempt
lines, cloud_relay.sh, bus.sh, orchestrator_tick.py, beat_jobs.py,
owed_unactioned.py), and restores the file byte for
byte. It refuses to start when a target differs from HEAD, so a restore cannot
overwrite work. Expected: every plant rc=1 with fails>=1 -- a FAIL line, not a
crash (a crash is rc=1 with fails=0 and prints its tail). Each plant mutates
a predicate, never a tail.

    python3 tools/audit/seat/r10_ledger_mutants.py [plant ...]
    python3 tools/audit/seat/r10_ledger_mutants.py --null
    python3 tools/audit/seat/r10_ledger_mutants.py --self-test

Null control: `--null` runs every owner's self-test with no plant, which must
print rc=0 fails=0 each. `--self-test` runs no plant and pins the sweep's
preconditions: every anchor occurs exactly once, every plant changes its text,
and every Python mutant parses.
"""
import ast
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "dev" / "audit" / "harnesses"))
import mutant_guard  # noqa: E402 -- restores on a kill and refuses a leftover mutant
BUS = "tools/audit/seat/bus.sh"
LEDGER, RELAY, TICK, OPENER = ("tools/audit/seat/ledger.py", "tools/audit/seat/cloud_relay.sh",
                               "tools/audit/seat/orchestrator_tick.py", "tools/audit/seat/open_pr.sh")
BEAT, OWED_U = "tools/audit/seat/beat_jobs.py", "tools/audit/seat/owed_unactioned.py"
OWNER = {LEDGER: LEDGER, OPENER: LEDGER, RELAY: RELAY, TICK: TICK, BUS: BUS, BEAT: BEAT, OWED_U: OWED_U}
PLANTS = {
    # the ledger: event closers, the level's closers, aging, refusals, stores
    "L1_readback_no_close": (LEDGER, '                how = "read-back"', "                how = None"),
    "L2_moved_head_kept": (LEDGER, 'else "superseded" if sha != "-" and live[subj] != sha else None)', "else None)"),
    "L3_any_verdict_posts": (LEDGER, '(text in lines or (named and verdict_head(text) is None) if kind == "verdict-unposted"',
                             '(bool(lines) if kind == "verdict-unposted"'),
    "L4_added_lines_unchecked": (LEDGER, "if not add <= have or rem & have:", "if rem & have:"),
    "L5_no_ancestry_close": (LEDGER, '''        if rc == 0 and out.strip() == "0":
            return "ancestor"''', '''        if False:
            return "ancestor"'''),
    "L6_no_content_close": (LEDGER, '        if covered(git, main, tip):\n            return "content"',
                            '        if False:\n            return "content"'),
    "L19_no_reverse_apply": (LEDGER, '        if reverse_applies(git, main, tip):', '        if False:'),
    "L20_forward_not_refused": (LEDGER, '                and git(["apply", "--cached", "--check", patch], env)[0] != 0)', '                and True)'),
    "L21_merges_unchecked": (LEDGER, '            rc, merges = git(["rev-list", "--merges", tip, "--not", main, *heads])\n            if rc == 0 and all(',
                             '            rc, merges = git(["rev-list", "--merges", tip, "--not", main, *heads])\n            if rc == 0 and True or all('),
    "L22_merges_with_nonmerges": (LEDGER, '["rev-list", "--no-merges", "--count", tip,', '["rev-list", "--count", tip,'),
    "L23_moved_add_unchecked": (LEDGER, "            if b_tip.strip() not in blobs:\n                return False",
                                "            if False:\n                return False"),
    "L24_body_own_line": (LEDGER, '        elif t in code and not ref.startswith("refs/heads/handoff/"):', '        elif False:'),
    "L25_merged_ignored": (LEDGER, "        elif t in merged and ct.get(", "        elif False and ct.get("),
    "L26_merged_any_time": (LEDGER, "and int(ct[code.get(t, sha)]) <= merged[t]:", ":"),
    "L27_deletion_unguarded": (LEDGER, '        if st == "D":\n            if rc_m == 0:', '        if st == "D":\n            if False:'),
    "L28_deletion_always_refused": (LEDGER, '        if st == "D":\n            if rc_m == 0:', '        if st == "D":\n            if True:'),
    "L29_same_blob_arm_off": (LEDGER, "        elif rc_m == 0 and b_main == b_tip:\n            continue",
                              "        elif False:\n            continue"),
    "L30_merged_strictly_before": (LEDGER, "and int(ct[code.get(t, sha)]) <= merged[t]:", "and int(ct[code.get(t, sha)]) < merged[t]:"),
    "L31_merged_last_listed": (LEDGER, "merged[f[0]] = max(merged.get(f[0], 0), int(when))", "merged[f[0]] = int(when)"),
    "L32_dispose_home_silent": (LEDGER, "            if home.resolve() != Path(default_log()).parent.resolve():", "            if False:"),
    "L33_imported_verdict_unclosable": (LEDGER, "(text in lines or (named and verdict_head(text) is None) if", "(text in lines if"),
    "L35_import_sha_dropped": (LEDGER, 'kind, when, sha = "verdict-unposted", f[1], f[3] if is_sha(f[3]) else "-"', 'kind, when, sha = "verdict-unposted", f[1], "-"'),
    "L34_backlog_escalates": (LEDGER, '        if last_open is not None and int(kv["ct"]) <= last_open:', '        if False:'),
    "B4_orphans_merged_pr_ignored": (BUS, '      if [ "$mt" -ge "$ct" ]; then mrg=$((mrg + 1)); continue; fi', '      if false; then mrg=$((mrg + 1)); continue; fi'),
    "R6_merged_unread_clears": (RELAY, '"$state/cloud-merged.$$" \\\n    || { echo "cloud_relay: could not list merged PRs',
                                '"$state/cloud-merged.$$" \\\n    || true || { echo "cloud_relay: could not list merged PRs'),
    "B1_orphans_merges_stranded": (BUS, "    case $why in ancestor|merges-only) anc=", "    case $why in ancestor) anc="),
    "B3_orphans_classifier_unchecked": (BUS, '    || die "orphans: ledger.py landed could not classify',
                                        '    || true || die "orphans: ledger.py landed could not classify'),
    "B2_orphans_no_content": (BUS, '    if [ "$why" = reverse-apply ] || [ "$why" = content ]; then', '    if [ "$why" = content ]; then'),
    "L7_no_threshold": (LEDGER, "           if age >= aging[0]]", "           if True]"),
    "L8_one_tip_blanks_all": (LEDGER, '        if rc == 0 and out.strip().isdigit():\n            ct[sha]',
                              '        if rc == 0 and out.strip().isdigit() and False:\n            ct[sha]'),
    "L18_body_refs_unfetched": (LEDGER, ' f"+refs/heads/handoff-body/*:{NS}/handoff-body/*",', ""),
    "L9_unknown_kind_taken": (LEDGER, "    if kind not in KINDS:\n        raise Refused", "    if False:\n        raise Refused"),
    "L10_first_disposition": (LEDGER, "        last.pop(f[0], None)\n        last[f[0]] = f[1]", "        last.setdefault(f[0], f[1])"),
    "L11_bad_row_read": (LEDGER, "            raise Unreadable(f\"{EVENTS}: a row '{op} {kind} {sha}' of no ledger shape\")",
                         "            pass"),
    "L12_board_owed_rc0": (LEDGER, "            return 1 if open_ else 0", "            return 0"),
    "L13_no_pr_owed_ignored": (LEDGER, "        if not topic_grammar.owes_pr(t):", "        if False:"),
    "L14_disposition_ignored": (LEDGER, '        elif disp.get(ref, ("",))[0] == sha:', "        elif False:"),
    "L15_reader_persists": (LEDGER, "        if persist:\n            _write(home / EVENTS", "        if True:\n            _write(home / EVENTS"),
    "L16_moved_design_owed": (LEDGER, "if not m or designs.get(t) != m.group(1):", "if not m:"),
    "L17_dispatch_ignored": (LEDGER, " or (str(n), head) in dispatched:", ":"),
    "O1_no_attempt_on_exit": (OPENER, "pr_exit_trap 'python3 -I \"$SEAT/ledger.py\" attempt", "pr_exit_trap ': python3 -I \"$SEAT/ledger.py\" attempt"),
    # the relay writes through the ledger
    "R1_verdict_not_owed": (RELAY, '  ledger_open verdict-unposted "$pr" "$head" "$first"\n', ""),
    "R2_reviewer_not_owed": (RELAY, '    ledger_open reviewer-fire "$pr" "$nh" "nonce=$nonce"', "    :"),  # job_tail's, R11-CARRY-RELAY-P12
    "R3_update_level_unset": (RELAY, '  level_set handoff-update "$state/cloud-level-update.$$"\n', ""),
    "R4_unreadable_clears": (RELAY, "  case $? in 0|1) level_set handoff-no-pr", "  case $? in *) level_set handoff-no-pr"),
    "R5_disposition_unread": (RELAY, 'disposed() { ledger disposed "$1" "$2"; }', "disposed() { false; }"),
    # the tick reads the ledger
    "T1_unkinded_printed": (TICK, "            if len(f) > 2 and f[2] in lg.KINDS:", "            if True:"),
    "T2_no_reads_fold": (TICK, 'lg.fold(rows, getattr(self, "_live", None), getattr(self, "_readback", None))', "lg.fold(rows)"),
    "T3_review_owed_silent": (TICK, '''lg.git_recarry(self.checkout or ".", "origin/main")):
                self.line(S, text, flag=not text.startswith("CARRY:"))''',
                              'lg.git_recarry(self.checkout or ".", "origin/main")):\n                pass'),
    "T4_no_escalation": (TICK, "                                aging, group_of, last_open):\n            self.line(S, text, flag=True)",
                         "                                aging, group_of, last_open):\n            pass"),
    "T5_no_design_build": (TICK, "        self.design_builds(S, rl, roster)\n", ""),
    "T6_unreadable_silent": (TICK, '            self.unreadable(S, "obligations ledger", str(e)[:100])\n            return\n        if not rows',
                             "            return\n        if not rows"),
    "T7_readback_uncollected": (TICK, '            self._readback[str(n)] = [(c.get("body") or "").split("\\n", 1)[0].rstrip("\\r") for c in vs]',
                                "            pass"),
    # R10-CARRY-RESIDUE: the CARRY arm, RECORD-OWED, and the family readers of RECORD-OWED
    "C1_recarry_conflict_unchecked": (LEDGER, "if resolved is None or resolved.strip() or any(",
                                      "if resolved is None or any("),
    "C2_recarry_side_merge": (LEDGER, "if resolved is None or resolved.strip() or any(",
                              "if resolved is None or resolved.strip() or False and any("),
    "C3_record_owed_strict": (LEDGER, "        if age >= minutes:", "        if age > minutes:"),
    "C4_tick_no_recarry": (TICK, ',\n                                       lg.git_recarry(self.checkout or ".", "origin/main")', ""),
    "C5_tick_carry_flagged": (TICK, 'flag=not text.startswith("CARRY:")', "flag=True"),
    "C6_tick_no_record_owed": (TICK, "for text in lg.record_owed(prs, now):", "for text in []:"),
    "C7_beat_family_no_record": (BEAT, "|RECORD-OWED:|", "|"),
    "C8_owed_family_no_record": (OWED_U, "|RECORD-OWED:|", "|"),
    "C9_blocked_prior_carries": (LEDGER, 'for h, l in newest.items() if l.startswith("Fix review: merge ")]', "for h, l in newest.items()]"),
    "C10_record_owed_unkeyed": (OWED_U, '    m = re.match(r"RECORD-OWED: (#\\d+) ([0-9a-f]{12}) \\d+m$", body)',
                                '    m = None'),
    "C11_recarry_no_ancestor": (LEDGER, '        if subprocess.run(["git", "-C", cwd, "merge-base", "--is-ancestor", prior, head],',
                                '        if False and subprocess.run(["git", "-C", cwd, "merge-base", "--is-ancestor", prior, head],'),
    "C12_recarry_any_commit": (LEDGER, 'if files is None or set(files.split()) != {f"dev/programme/delivery/{n}.md"}:',
                               "if files is None:"),
    "C13_record_owed_unapproved": (LEDGER, '                or (pr.get("reviewDecision") or "").upper() != "APPROVED":',
                                   "                or False:"),
    "C14_dispatched_not_prior": (LEDGER, " \\\n            + sorted(h for k, h in dispatched if k == str(n) and h not in newest)", ""),
    "C15_blocked_dispatched_prior": (LEDGER, "if k == str(n) and h not in newest)", "if k == str(n))"),
}


def target_self_test(owner):
    argv = ["bash", owner, "--self-test"] if owner.endswith(".sh") else [sys.executable, "-I", owner, "--self-test"]
    r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=900)
    fails = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("FAIL")]
    return r.returncode, fails, (r.stdout + r.stderr).strip().splitlines()[-3:]


def report(name, rc, fails, tail):
    print(f"RESULT mutant={name} rc={rc} fails={len(fails)}")
    for f in fails:
        print("   ", re.sub(r" \(rc=.*\)$", "", f))
    if rc and not fails:
        print("    crash tail:", *tail, sep="\n      ")


def self_test():
    passed = failed = 0

    def ck(name, ok):
        nonlocal passed, failed
        passed, failed = passed + ok, failed + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    for name, (target, old, new) in PLANTS.items():
        text = (ROOT / target).read_text()
        ck(f"{name}: anchor occurs once in {target}", text.count(old) == 1)
        ck(f"{name}: the plant changes the text", new != old)
        if target.endswith(".py"):
            try:
                compile(text.replace(old, new), target, "exec")
                ok = True
            except SyntaxError:
                ok = False
            ck(f"{name}: the mutant parses", ok)
    ck("every plant's target has an owner self-test", all(t in OWNER for t, _, _ in PLANTS.values()))
    src = Path(__file__).read_text()
    ck("main keeps its guard and selector (#4635, #4636), and an unarmed copy is seen (planted)",
       not mutant_guard.defects(ast.parse(src))
       and "guard" in mutant_guard.defects(ast.parse(src.replace("mutant_guard.arm(", "str("))))
    print(f"r10_ledger_mutants self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    targets = sorted({t for t, _, _ in PLANTS.values()})
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *targets], cwd=ROOT).returncode != 0:
        print(f"refusing: a target differs from HEAD ({', '.join(targets)})", file=sys.stderr)
        return 2
    if argv == ["--null"]:
        for owner in sorted(set(OWNER.values())):
            report(f"null:{owner}", *target_self_test(owner))
        return 0
    names = mutant_guard.select(PLANTS, argv)
    mutant_guard.arm(targets, root=ROOT)
    survivors = []
    for name in names:
        target, old, new = PLANTS[name]
        path = ROOT / target
        original = path.read_bytes()
        try:
            text = original.decode("utf-8")
            if text.count(old) != 1:
                print(f"plant {name}: anchor occurs {text.count(old)} times", file=sys.stderr)
                return 2
            path.write_bytes(text.replace(old, new).encode("utf-8"))
            rc, fails, tail = target_self_test(OWNER[target])
        finally:
            path.write_bytes(original)
        report(name, rc, fails, tail)
        if not fails:
            survivors.append(name)
    print(f"plants: {len(names)}, without a FAIL line: {survivors or 'none'}")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
