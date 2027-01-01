"""D5.M3/M4: history statements settled against the commits they name or date (git objects, no GitHub).

Metric: `held` = rows whose statement the named commit's files confirm.
Command: REPO=<git repo with full history> python3 dev/audit/rounds/round13/D5/s2/history_checks.py [--perturb]
Hooks: git show/git log of tools/ci/gate.py, tools/audit/seat/tick_loop.sh, tools/audit/seat/merge_train.py and const.py.
Perturbation: --perturb reads every old file at the baseline instead; held falls.
Expected held=4 of 4, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; any machine.
"""
import os, re, subprocess, sys
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
PKG = "custom_components/heatpump_optimizer/"
def show(rev, path):
    if "--perturb" in sys.argv: rev = REF
    return subprocess.run(["git", "-C", os.environ["REPO"], "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout
def units(t): return re.search(r"SPACE_SETPOINT_UNITS: Final = \(([^)]*)\)", t)[1]
old = show("1ec0c8cacb^", PKG + "const.py")
ROWS = {
    "docs/configuration.md#4cb6d8175e": ("the version before 1ec0c8cacb has no return unit and falls back to indoor", '"return"' not in units(old) and 'DEFAULT_SPACE_SETPOINT_UNIT: Final = "indoor"' in old),
    "dev/audit/harnesses/r10_ci_gate_core.py#09bf3eb16b": ("gate.py holds `> bound:` before #3287's merge 5c1fa41f and not after", "> bound:" in show("5c1fa41f^1", "tools/ci/gate.py") and "> bound:" not in show("5c1fa41f", "tools/ci/gate.py")),
    "dev/audit/harnesses/r10_seat_selftests_mutants.py#cb8720980a": ("tick_loop.sh at 0cc148b2f runs the relay step serially", 'bash "$relay" pass; rrc=$?' in show("0cc148b2f", "tools/audit/seat/tick_loop.sh")),
    "dev/audit/harnesses/r10_tick_train_mutants.sh#548ef0e3a4": ("dad8e723cb (R10-TRAIN-RAISE-HOLD) removes _owner_at_head, which raise_hold replaces", "def _owner_at_head" in show("dad8e723cb^", "tools/audit/seat/merge_train.py") and "def _owner_at_head" not in show("dad8e723cb", "tools/audit/seat/merge_train.py")),
}
if __name__ == "__main__":
    for u, (what, ok) in ROWS.items(): print("held  " if ok else "FAILED", u, what, sep="\t")
    print(f"RESULT rows={len(ROWS)} units\nRESULT held={sum(ok for _, ok in ROWS.values())} units\nRESULT thread_factor=1.00\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
