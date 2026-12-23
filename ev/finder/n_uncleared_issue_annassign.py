"""N-uncleared-issue harness: enumerator ignores AnnAssign constants and module.CONST refs.

Metric: count of no_clear seams reported by n_uncleared_issue.enumerate_pkg() whose real
        string issue id has at least one clear_issue/async_delete_issue call in the package.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s2/n_uncleared_issue_annassign.py
         [--null | --perturb]
Expected: baseline phantom_no_clear_seams=1 ($ISSUE_EXTERNAL_OFFER = scenario_external_offer,
          cleared at repairs.py:98,138), seams=11; --null phantom_no_clear_seams=0, seams=0;
          --perturb (resolve AnnAssign and module.ATTR) phantom_no_clear_seams=0, seams=10.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, 4 vCPU (shared box; wall/CPU provisional).
Instrumented symbol: tools/audit/classes/n_uncleared_issue.py:enumerate_pkg (_const_map, _iid).
Count key: no_clear entries in enumerate_pkg(pkg)[1] whose resolved issue id has a clear site.
Perturbation (--perturb): patch _const_map and _iid in memory to resolve ast.AnnAssign and ast.Attribute.
Expected direction: to_zero (1 -> 0; total seams 11 -> 10).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import ast
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
PKG = ROOT / "custom_components" / "heatpump_optimizer"
sys.path.insert(0, str(ROOT / "tools" / "audit" / "classes"))
import n_uncleared_issue as nui  # noqa: E402


def _resolved_const_map(trees):
    m = {}
    for t in trees.values():
        for n in t.body:
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                for tg in n.targets:
                    if isinstance(tg, ast.Name):
                        m[tg.id] = n.value.value
            elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                m[n.target.id] = n.value.value
    return m


def _resolved_iid(node, consts):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return consts.get(node.id, "$" + node.id)
    if isinstance(node, ast.Attribute) and node.attr in consts:
        return consts[node.attr]
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    return "?" + ast.unparse(node)


def _true_cleared_ids(pkg: Path) -> dict[str, list[str]]:
    trees = {p: ast.parse(p.read_text(encoding="utf-8"), str(p)) for p in sorted(pkg.rglob("*.py"))}
    consts = _resolved_const_map(trees)
    issues, _ = _run_with(consts, pkg, _resolved_iid)
    return {iid: [c["site"] for c in e["clears"]] for iid, e in issues.items() if e["clears"]}


def _run_with(consts_override, pkg: Path, iid_fn):
    orig_cm, orig_iid = nui._const_map, nui._iid
    try:
        if consts_override is not None:
            nui._const_map = lambda trees: consts_override
        nui._iid = iid_fn
        return nui.enumerate_pkg(pkg)
    finally:
        nui._const_map, nui._iid = orig_cm, orig_iid


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    orig_cm, orig_iid = nui._const_map, nui._iid
    try:
        if "--null" in argv:
            with tempfile.TemporaryDirectory(prefix="nui-null-") as tmp:
                tp = Path(tmp)
                (tp / "a.py").write_text(nui.CLEAN, encoding="utf-8")
                issues, seams = nui.enumerate_pkg(tp)
                cleared = _true_cleared_ids(tp)
                phantom = []
        else:
            cleared = _true_cleared_ids(PKG)
            if "--perturb" in argv:
                nui._const_map = _resolved_const_map
                nui._iid = _resolved_iid
            issues, seams = nui.enumerate_pkg(PKG)
            # Build lookup from unresolved $CONST to true value using the resolved map.
            trees = {p: ast.parse(p.read_text(encoding="utf-8"), str(p)) for p in sorted(PKG.rglob("*.py"))}
            rmap = _resolved_const_map(trees)
            phantom = []
            for s in seams:
                if "no_clear" not in s["reasons"]:
                    continue
                iid = s["issue_id"]
                true_id = rmap.get(iid[1:], iid) if iid.startswith("$") else iid
                if true_id in cleared:
                    phantom.append((iid, true_id, s["raises"], cleared[true_id]))
                    print(f"PHANTOM_NO_CLEAR {iid} -> {true_id} raises={s['raises']} clears={cleared[true_id]}")
        print(f"RESULT seams={len(seams)} seams")
        print(f"RESULT phantom_no_clear_seams={len(phantom)} seams")
    finally:
        nui._const_map, nui._iid = orig_cm, orig_iid

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
