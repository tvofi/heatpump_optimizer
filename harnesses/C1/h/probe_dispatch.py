"""Harness: ci_probe.Probe.do_dispatch with a workflow argument that is not a file name or id.
RESULT dispatch_paths=<list>  (key: the API paths Probe.write would have been asked to POST)."""
import sys, tempfile, os
sys.path.insert(0, "tools/audit/seat"); import ci_probe as P
seen = []
log = os.path.join(tempfile.mkdtemp(), "log")
p = P.Probe(P.REPO, log, True, api=P.Fake().api if hasattr(P.Fake(), "api") else None)
p.write = lambda sub, target, method, path, fields=None, owner=False: seen.append(path) or "ok"
for wf in ("ci.yml", "../../../repos/x/y/pulls/1/merge#"):
    try: p.do_dispatch(wf, "ci-probe/t", {})
    except P.Refuse as e: print(f"refused {wf!r}: {e}")
print(f"RESULT dispatch_paths={seen}")
