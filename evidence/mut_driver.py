import subprocess, sys, os, pathlib
S = sys.argv[1]; wt = pathlib.Path(S) / "wt"
CC = "custom_components/heatpump_optimizer/"
SK = ("# --- R11-OWNER-STEP-KICK: the step-start kick", "# --- R11-SEAM-learners: one freeze predicate", f"{S}/pre_sk.py")
T11 = ("# T11, the design's frost-entry carry", "# A switch-on into a hold leads with the hold's mode", f"{S}/pre_t11.py")
M = [
 ("M0-none", None, None, None, None),
 ("M1 take() call deleted", "pump_arbiter.py", "    held.swaps.take(_settle(held, inp), held.last_pass, FEEDBACK_START_HOLD)\n", "", "SK"),
 ("M2 2*settle->settle", "flow_anchor.py", "not _within(swap, rec.at, 2 * settle):", "not _within(swap, rec.at, settle):", "SK"),
 ("M3 tailed guard off", "flow_anchor.py", "            if self.tailed == swap:\n                return\n", "", "SK"),
 ("M4 duty filter deleted", "flow_anchor.py", " or rec.duty not in SPACE_DUTIES", "", "T11"),
 ("M5 _settle->held.served", "pump_arbiter.py", "held.swaps.take(_settle(held, inp),", "held.swaps.take(held.served,", "SK"),
 ("M6 swap_passes view deleted", "diagnostics.py", '    ("swap_passes", lambda c: flow_anchor.diagnostics_view(pump_arbiter.state_for(c).swaps)),\n', "", "SK"),
 ("M7 SWAP_LOG_ROWS 193", "flow_anchor.py", "SWAP_LOG_ROWS = 192", "SWAP_LOG_ROWS = 193", "SK"),
 ("M8 2*settle->3*settle", "flow_anchor.py", "2 * settle", "3 * settle", "SK"),
 ("M9 row swap_at<-at (reviewer)", "flow_anchor.py", '"swap_at": swap,', '"swap_at": rec.at,', "SK"),
 ("M10 space_inlet_c dropped (reviewer)", "flow_anchor.py", '"space_inlet_c": space[0]', '"space_inlet_c": None', "SK"),
 ("M11 level_kw<-drawn (reviewer)", "flow_anchor.py", '"level_kw": rec.level_kw', '"level_kw": rec.drawn_kw', "SK"),
 ("M12 tailed not set (reviewer)", "flow_anchor.py", "            self.tailed = swap\n", "", "SK"),
 ("M13 band_low_kw None (reviewer)", "flow_anchor.py", '"band_low_kw": rec.band_low_kw', '"band_low_kw": None', "SK"),
 ("M14 gate_c None (reviewer)", "flow_anchor.py", '"gate_c": rec.gate_c', '"gate_c": None', "SK"),
 ("M15 origin None (reviewer)", "flow_anchor.py", '"origin": rec.origin', '"origin": None', "SK"),
]
env = dict(os.environ, PYTHONPATH="tests/hastub:custom_components:tests")
for name, f, old, new, blk in M:
    p = wt / CC / (f or "flow_anchor.py"); orig = p.read_text()
    blocks = [SK, T11] if blk is None else [SK if blk == "SK" else T11]
    try:
        if f:
            assert orig.count(old) == 1, (name, orig.count(old)); p.write_text(orig.replace(old, new))
        for b in blocks:
            r = subprocess.run([sys.executable, "tools/audit/seat/features_block.py", "--prelude", f'exec(open("{b[2]}").read())', b[0], b[1]],
                               cwd=wt, env=env, capture_output=True, text=True, timeout=1800)
            out = r.stdout + r.stderr
            fails = [l[:150] for l in out.splitlines() if l.startswith("FAIL") or "Error" in l][:3]
            last = [l for l in out.splitlines() if l.strip()][-1:] 
            print(f"{name} | block={'SK' if b is SK else 'T11'} | rc={r.returncode} | {fails or last}", flush=True)
    finally:
        p.write_text(orig)
