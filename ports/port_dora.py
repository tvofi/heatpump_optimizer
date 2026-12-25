#!/usr/bin/env python3
"""D13 r12pre slice 3 (step M4) -- drives the PRODUCTION
dev/audit/rounds/round4/D11/dora_keys.py:main (and its cfr_keyings / cfr_by_name /
latest_by_name / load_exclusions) over the window 2026-12-12T14:15:42Z ..
2026-12-19T14:15:42Z (baseline 20d2f3a9e5's committer date; 116 first-parent merges),
feeding d11lib's api/merged_prs/check_runs from the REST cache d13_collect.py filled
(GraphQL, which d11lib.merged_prs uses, is refused in this seat; REST
commits/<sha>/pulls is the set oracle).

COMMAND (from a worktree at the baseline):
  D13_CACHE=<cache> python3 d13_dora.py [--perturb=MODE]
MODES
  none             production as is.
  workflow-key     F1 perturbation: rename every push run to its workflow file's
                   `name:` (CI) instead of its dynamic run-name -> cfr_tests moves.
  record-fail      F2 fixture: one merge commit's `governance / record` run set to
                   failure -> the "excluded" merge-keyed rate moves by 1/116.
  record-fail-bare F2 null control: the same fixture with the run named `record`
                   -> the excluded rate does not move.
  ci-only          F3 perturbation: at the merge commit keep only check runs of the
                   CI push run (ci.yml job ids and `<unit> / ` names) -> merge-keyed
                   unexcluded rate falls.
  measured-only    F5 perturbation: only merges whose merge-commit `gate` run concluded
                   success/failure (not cancelled) enter the denominator -> the
                   merge-keyed rate rises. Prints merge_commit_gate_conclusions.
  drop-nightly-status  F4 perturbation: `tests / nightly-status` dropped from the head
                   keying -> head-keyed rate falls.
KEY: a merge is counted by its merge commit sha (first-parent of HEAD in window);
a check-run name is the full name GitHub delivers (the instrument's own key).
"""
import json, os, sys, glob, pathlib, re, io, contextlib
CACHE = pathlib.Path(os.environ.get("D13_CACHE", "cache"))
MODE = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--perturb=")), "none")
os.environ.setdefault("D11_WINDOW_START", "2026-12-12T14:15:42Z")
os.environ.setdefault("D11_WINDOW_END", "2026-12-19T14:15:42Z")
os.environ.setdefault("D13_SINCE", "dc0facbae733e874449a7733d8f349964c8c68a0")
os.environ.setdefault("D13_HEAD", "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674")
os.environ["D11_CACHE"] = str(CACHE / "d11")
sys.path.insert(0, "dev/audit/rounds/round4/D11")
import dora_keys as D  # noqa
L = D.L
rows = json.load(open(CACHE / "window.json"))
runs = [r for f in sorted(glob.glob(str(CACHE / "runs/p*.json"))) for r in json.load(open(f))["workflow_runs"]]
if MODE == "workflow-key":
    for r in runs:
        r["name"] = {"ci.yml": "CI", "nightly.yml": "Nightly"}.get(r["path"].rsplit("/", 1)[-1], r["name"])
CI_JOBS = {"prelude", "cancel-superseded", "tests", "codeql", "governance", "hassfest", "validate",
           "kernel-points", "arch-score", "budget-raise-gate", "pr-contract", "gate", "sweep-self"}
by_sha = {}
for r in rows:
    m = [dict(c) for c in r["runs_merge"]]
    h = [dict(c) for c in r["runs_head"]]
    if MODE == "ci-only":
        m = [c for c in m if c["name"] in CI_JOBS or c["name"].split(" / ")[0] in CI_JOBS]
    if MODE == "drop-nightly-status":
        h = [c for c in h if c["name"] != "tests / nightly-status"]
    by_sha.setdefault(r["merge"], []).extend(m)
    by_sha.setdefault(r["head"], []).extend(h)
if MODE.startswith("record-fail"):
    tgt = rows[0]["merge"]
    for c in by_sha[tgt]:
        if c["name"] == "governance / record":
            c["conclusion"] = "failure"; c["started_at"] = "9999"
            if MODE == "record-fail-bare":
                c["name"] = "record"
# PORT (p2): a failed run's jobs come from the API through the instrument's own cached reader.
_api = L.api
L.api = lambda path, paginate=False, cache=True: [{"workflow_runs": runs}] if "actions/runs?" in path else _api(path, paginate, cache)
L.check_runs = lambda sha: by_sha.get(sha, [])
def _gate(r):
    g = [c for c in r["runs_merge"] if c["name"] == "gate"]
    return max(g, key=lambda c: c.get("started_at") or "")["conclusion"] if g else None
import collections as _c
print("merge_commit_gate_conclusions=" + json.dumps(_c.Counter(str(_gate(r)) for r in rows)))
if MODE == "measured-only":
    rows = [r for r in rows if _gate(r) in ("success", "failure")]
L.merged_prs = lambda cache=True: {r["pr"]: {"number": r["pr"], "mergedAt": r["merged_at"], "headRefOid": r["head"],
                                             "mergeCommit": {"oid": r["merge"]}} for r in rows}
print(f"MODE={MODE}")
print("exit", D.main())
