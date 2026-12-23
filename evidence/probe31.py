"""Reviewer's live probe of operation_runner: gaps on the clean tree and with the coordinator's cycle call given literal False."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
T = Path(sys.argv[1]).resolve()
CO = "off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, self._mode == MODE_OFF, stale and not fault_hold.held(self.entry))"
NEW = "off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, False, False)"
def gaps(edit):
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "t"
        subprocess.run(["git", "-C", str(T), "worktree", "add", "-q", "--detach", str(d), "HEAD"], check=True)
        try:
            f = d / "custom_components/heatpump_optimizer/coordinator.py"
            s = f.read_text(); assert s.count(CO) == 1, s.count(CO)
            if edit: f.write_text(s.replace(CO, NEW))
            p = subprocess.run([sys.executable, "-I", "tools/audit/operation_runner.py", "run"], cwd=d, capture_output=True, text=True, timeout=100)
            return p.returncode, [l for l in (p.stdout + p.stderr).splitlines() if "gaps" in l][-1:] or (p.stdout + p.stderr)[-300:]
        finally:
            subprocess.run(["git", "-C", str(T), "worktree", "remove", "--force", str(d)])
print("clean", *gaps(False), flush=True)
print("coordinator cycle off=False stale=False", *gaps(True), flush=True)
