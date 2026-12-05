import subprocess, sys, pathlib
W = pathlib.Path(sys.argv[1]); out = []
M = [
 ("M1 packet ci_facts asks only on required red (revert)", "tools/audit/seat/review_packet.py",
  '"required_read": (classify or required_reading)(pr, head),',
  '"required_read": (classify or required_reading)(pr, head) if set(gate[2]) & set(REQUIRED) else None,',
  "python3 -I tools/audit/seat/review_packet.py --self-test"),
 ("M2 stage_refusal: ready refuses too", "tools/audit/seat/review_packet.py",
  'if not m or m.group(2) == "ready":', 'if not m:', "python3 -I tools/audit/seat/review_packet.py --self-test"),
 ("M3 build drops staged refusal", "tools/audit/seat/review_packet.py",
  'refusals = ([staged] if staged else []) + refusals', 'refusals = refusals', "python3 -I tools/audit/seat/review_packet.py --self-test"),
 ("M4 non-commit id read as commit", "tools/audit/seat/review_packet.py",
  'if not commit(sha):', 'if False:', "python3 -I tools/audit/seat/review_packet.py --self-test"),
 ("M5 hot_reading always refuses", "tools/audit/seat/review_packet.py",
  'if boarded is not None:', 'if True:', "python3 -I tools/audit/seat/review_packet.py --self-test"),
 ("M6 stage flag dropped in packet", "tools/audit/seat/review_packet.py",
  '"--repo", REPO, "--pr", str(pr), "--stage", "review"]', '"--repo", REPO, "--pr", str(pr)]', "python3 -I tools/audit/seat/review_packet.py --self-test"),
 ("M7 merge_pr not-ready proceeds", "tools/audit/seat/merge_pr.sh",
  '[ "$crc" = 0 ] || { echo "NOT READY: $cls"; exit 1; }', 'true || { echo "NOT READY: $cls"; exit 1; }', "bash tools/audit/seat/merge_pr.sh --self-test"),
 ("M8 merge_pr UNSTABLE refused", "tools/audit/seat/merge_pr.sh",
  'CLEAN|HAS_HOOKS|UNSTABLE) ;;', 'CLEAN|HAS_HOOKS) ;;', "bash tools/audit/seat/merge_pr.sh --self-test"),
 ("M9 merge_pr stage flag dropped", "tools/audit/seat/merge_pr.sh",
  '--pr $PR --stage merge 2>&1', '--pr $PR 2>&1', "bash tools/audit/seat/merge_pr.sh --self-test"),
 ("M10 pre-flight skips fetch", "tools/audit/seat/queue_pre_flight.py",
  'self.t.fetch_head(pr, h)', 'pass', "python3 tools/audit/seat/queue_pre_flight.py --self-test"),
 ("M11 fetch_head drops cat-file check", "tools/audit/seat/merge_train.py",
  'if code or self.run(["git", "cat-file", "-e", f"{h}^{{commit}}"])[0]:', 'if code:', "python3 tools/audit/seat/queue_pre_flight.py --self-test"),
 ("M12 fetch_head never raises", "tools/audit/seat/merge_train.py",
  'if code or self.run(["git", "cat-file", "-e", f"{h}^{{commit}}"])[0]:', 'if False:', "python3 tools/audit/seat/queue_pre_flight.py --self-test"),
 ("M13 fetch_head skips refs/pull fallback (first fetch return guard off)", "tools/audit/seat/merge_train.py",
  'if not self.run(["git", "fetch", "-q", "origin", h])[0]:\n            return', 'self.run(["git", "fetch", "-q", "origin", h])', "python3 tools/audit/seat/queue_pre_flight.py --self-test"),
 ("M14 hook guard off", "tools/audit/seat/merge_train.py",
  'if __name__ == "__main__" and sys.argv[1:2] == ["classify"] and os.environ.get("HPO_CLASSIFY"):', 'if False:', "bash tools/audit/seat/ci-watch.sh --self-test"),
 ("M15 hook fires for any subcommand", "tools/audit/seat/merge_train.py",
  'if __name__ == "__main__" and sys.argv[1:2] == ["classify"] and os.environ.get("HPO_CLASSIFY"):', 'if __name__ == "__main__" and os.environ.get("HPO_CLASSIFY"):', "bash tools/audit/seat/ci-watch.sh --self-test"),
 ("M16 hook keeps HPO_CLASSIFY in child env", "tools/audit/seat/merge_train.py",
  '_env = {k: v for k, v in os.environ.items() if k != "HPO_CLASSIFY"}', '_env = dict(os.environ)', "bash tools/audit/seat/ci-watch.sh --self-test"),
 ("M17 admit reverts to unchecked fetch", "tools/audit/seat/merge_train.py",
  '        self.fetch_head(pr, h)\n        files =', '        self.run(["git", "fetch", "-q", "origin", h])\n        files =', "SELFTEST_TRAIN"),
]
only = sys.argv[2:] or None
for name, f, a, b, cmd in M:
    if only and name.split()[0] not in only: continue
    p = W / f; src = p.read_text()
    if src.count(a) != 1:
        out.append(f"{name}: NOT-APPLIED (anchor count {src.count(a)})"); print(out[-1], flush=True); continue
    p.write_text(src.replace(a, b))
    try:
        if cmd == "SELFTEST_TRAIN":
            cmd = "python3 -I tools/audit/seat/merge_train.py --self-test"
        r = subprocess.run(cmd, shell=True, cwd=W, capture_output=True, text=True, timeout=1800)
        o = r.stdout + r.stderr
        fails = [l.strip() for l in o.splitlines() if "FAIL" in l][:3]
        tail = [l for l in o.splitlines() if l.strip()][-1:] 
        verdict = "KILLED" if r.returncode != 0 else "SURVIVED"
        out.append(f"{name}: {verdict} rc={r.returncode} by `{cmd}`; first FAIL lines: {fails}; tail: {tail}")
    finally:
        p.write_text(src)
    print(out[-1], flush=True)
