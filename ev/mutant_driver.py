import subprocess, sys, pathlib, os
W = open(os.path.expanduser("~/W.txt")).read().strip()
wt = pathlib.Path(os.path.expanduser("~/wt"))
M = [
 ("M1 fix reverted in grade", "tests/ci_ratchet.py", "spans = [_unread_left_out(runs[:PUSH_WINDOW], unread)]", "spans = [runs[:PUSH_WINDOW]]", "ci"),
 ("M2 escalate >", "tools/audit/seat/unread.py", "return count >= ESCALATE_AFTER", "return count > ESCALATE_AFTER", "both"),
 ("M3 running->unreadable", "tools/audit/seat/review_packet.py", 'return [], (f"pending: {how} has not concluded', 'return [], (f"unreadable: {how} has not concluded', "rp"),
 ("M4 no verdict.md fallback", "tools/audit/seat/review_packet.py", 'return show(sha, "VERDICT.md") or show(sha, "verdict.md")', 'return show(sha, "VERDICT.md")', "rp"),
 ("M5 tally never resets", "tools/audit/seat/unread.py", "n = int(counts.get(key, 0)) + 1 if unread else 0", "n = int(counts.get(key, 0)) + 1", "rp"),
 ("M6 never escalate in build", "tools/audit/seat/review_packet.py", "(refusals if unread.escalated(n) else intro_adv).append", "(intro_adv).append", "rp"),
 ("M7 grade constant 1", "tests/ci_ratchet.py", 'grade = 1 + sum(1 for n in window[:i] if n.get("status") == "completed")', "grade = 1", "ci"),
 ("M8 no escalation raise in ratchet", "tests/ci_ratchet.py", "            if l3.escalated(grade):\n                raise SystemExit(l3.line(\"ci-ratchet\", why, grade))\n", "", "ci"),
 ("M9 gather loses unread state", "tools/audit/seat/review_packet.py", "ci = ci_facts(a.pr, head, base, state=unread_state())", "ci = ci_facts(a.pr, head, base)", "rp"),
 ("M10 main drops warning print", "tests/ci_ratchet.py", '        print(f"::warning::{u}")', "        pass", "ci"),
 ("M11 live previous_verdict drops probe shas", "tools/audit/seat/review_packet.py", 'shas += git("log", "--no-walk", "--format=%H", *probes).split()', "pass", "rp"),
 ("M12 probe_tips loose regex", "tools/audit/seat/review_packet.py", r'refs/heads/probe/rev-{pr}-[0-9a-f]+$', r'refs/heads/probe/rev.?-{pr}.*$', "rp"),
 ("M13 unreadable state not restarted", "tools/audit/seat/unread.py", "    except (OSError, ValueError):\n        counts = {}\n", "    except (OSError,):\n        counts = {}\n", "rp"),
]
T = {"ci": ["python3","-I","tests/ci_ratchet.py","--self-test"], "rp": ["python3","-I","tools/audit/seat/review_packet.py","--self-test"]}
out = []
for name, f, a, b, which in M:
    p = wt / f; orig = p.read_text()
    assert orig.count(a) == 1, (name, orig.count(a))
    p.write_text(orig.replace(a, b))
    res = []
    try:
        for k in (["ci","rp"] if which=="both" else [which]):
            r = subprocess.run(T[k], cwd=wt, capture_output=True, text=True, timeout=200)
            last = (r.stdout+r.stderr).strip().splitlines()
            summ = [l for l in last if "self-test:" in l and "checks" in l]
            fails = [l.strip() for l in last if l.strip().startswith("FAIL")]
            res.append(f"{k}: rc={r.returncode} {summ[-1] if summ else last[-1] if last else ''} | " + " ; ".join(fails[:6]))
    finally:
        p.write_text(orig)
    line = f"{name}: " + " || ".join(res)
    print(line, flush=True); out.append(line)
open(f"{W}/ev/mutants.txt","w").write("head 6cb92c0abbad46b3cdaf426a1237eed110c483ff\n" + "\n".join(out) + "\n")
