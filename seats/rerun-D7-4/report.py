import json, os
d = os.path.expanduser("~/rerun-D7-4")
got = {}
for n in ("rows-1", "rows-2", "rows-twin"):
    x = json.load(open(f"{d}/{n}.json"))
    got.update({r["id"]: r for r in (x if isinstance(x, list) else x["rows"])})
D = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/"
H = "expected compared by hand (no RESULT line in the header, and tolerance '0' is not a rule the tool reads)"
S4 = H + "; load1 printed, thread_factor is a literal 1.0 in the harness, not measured"
TW = H + "; on the tree as laid out the harness exited 1 decoding a ._*.py sidecar file, re-run from a copy with those 5 files removed"
# id: expected, got, perturbed, null, null_value, loo, command, note
R = {
 "01": (3, 3, "3 -> 0 (dS_A=17.8556)", "not stated", "finding states none", "1 with the largest clone class (2) dropped", "s4/arch_delta.py A", S4),
 "02": (97, 97, "97 -> 28 (dS_B=1.7567)", "not stated", "finding states none", "90 with the largest clone class (7) dropped", "s4/arch_delta.py B", S4),
 "03": (6, 6, "6 -> 4 (dS_C=2.0704, arm shared with 04)", "not stated", "finding states none", "5 with one function dropped", "s4/arch_delta.py C", S4 + "; apply() skips pC.patch's tests/ hunks"),
 "04": (2, 2, "2 -> 0", "not stated", "finding states none", "1 with one crossing dropped", "s4/arch_delta.py C", S4 + "; apply() skips pC.patch's tests/ hunks"),
 "05": (12, 12, "12 -> 3 (card_clone_copies 38 -> 34, dS_D=0.1561)", "not stated", "finding states none", "9 with the largest rule class (3) dropped; classes 3,3,2,2,2", "s4/arch_delta.py D; loo: loo05.py", S4),
 "71": (2, 2, "2 -> 0 (dS=1.5850)", "holds", "18 -> 18 with passthrough_properties patched", "1 with one of the 2 reads dropped", "s4-twin/c5_view_blindspot.py", TW),
 "72": (97, 97, "97 -> 90 (dS=0.1069)", "holds", "control_local_hop_value=2", "90 with the largest clone class (7) dropped", "s4-twin/literal_clones_unsound_inline.py", TW),
 "73": (3, 3, "3 -> 0 (adjacent_copies)", "holds", "3 after removing the dead held_limits line", "1 with the 3-member class (2 copies) dropped", "s4-twin/c3_duplication_census.py", TW),
 "74": (1, 1, "1 -> 0", "holds", "drift violations 0", "not an aggregate: one violation", "s4-twin/layering_rank0_glue.py", TW),
 "75": (2, 2, "2 -> 0", "holds", "pin_is_free_call_sites=7", "1 with one crossing dropped", "s4-twin/private_cross_census.py", TW),
 "76": (0.8035, 0.8035, "0.8035 -> 0.4018", "holds", "base share 0.0000", "not an aggregate: one metric's dS over the target", "s4-twin/target_headroom.py", TW),
 "77": (97, 97, "97 -> 91", "holds", "distinct_or_idiom_copies=29", "90 with the largest clone class (7) dropped", "s4-twin/genuine_literal_clones.py", TW + "; partition genuine 55, non-spec 13, distinct 29 is a hard-coded heuristic in the harness"),
 "78": (1, 1, "unpatched raised 1 -> patched failed 0", "holds", "patched_passed=10 of 10", "not an aggregate: one exception", "s4-twin/gate_selftest_no_git.py", H),
}
out = []
for k, (e, g, pv, n, nv, loo, cmd, note) in R.items():
    i = "D7-s4-" + k; r = got[i]
    assert str(r["got"]).rstrip("0") == str(g).rstrip("0"), (i, r["got"], g)
    assert r["perturbation"] == "moved", i
    out.append({"id": i, "reproduced": "yes", "expected": e, "got": g, "tolerance": "exact (finding: 0 or exact)", "perturbation": "moved", "perturbed": pv,
                "null": n, "null_value": nv, "leave_one_out": loo, "load1": r["load1"], "thread_factor": r["thread_factor"], "how": "batch", "command": D + cmd, "note": note})
json.dump({"unit": "rerun-D7-4", "rows": out}, open(d + "/REPORT.json", "w"), indent=1)
print(len(out))
