"""D5 C1: merge_train.py comments on module constants that the constants (and wait_ci's code) contradict.
Usage: python3 -I mt_const_comments.py ROOT   -> RESULT mt_stale_const_comments=<n>
 (a) the comment above POLL_SECONDS: "One check-runs read per head every five minutes ...; 24 reads wait
     two hours". wait_ci's loop sleeps `min(POLL_SECONDS, HEARTBEAT_SECONDS)` per check-runs read (parsed
     from the source); the stated cadence (300 s) and total (7200 s for 24 reads) must equal that.
 (b) the comment above RULESET: "These three are written only by a pull-request event": PR_ONLY, the
     tuple of such contexts, must hold three names.
Constants are read with ast.literal_eval of their module-level assignments (no import of the module).
"""
import ast, re, sys
src = open(sys.argv[1] + "/tools/audit/seat/merge_train.py").read()
tree = ast.parse(src)
const = {}
for node in tree.body:
    tgt = node.targets[0] if isinstance(node, ast.Assign) else (node.target if isinstance(node, ast.AnnAssign) else None)
    if isinstance(tgt, ast.Name) and node.value is not None:
        try:
            const[tgt.id] = ast.literal_eval(node.value)
        except Exception:
            pass
bad = 0
# (a)
said = re.search(r"# One check-runs read per head every five minutes.*?\n# .*?24 reads wait two hours", src, re.S)
wc = re.search(r"def wait_ci\(.*?\n    def ", src, re.S).group(0)
sleep = re.findall(r"self\.sleep\(([^)]*\))?\)", wc)
expr = re.search(r"self\.sleep\((min\(POLL_SECONDS, HEARTBEAT_SECONDS\)|POLL_SECONDS|HEARTBEAT_SECONDS)\)", wc).group(1)
cadence = eval(expr, {"min": min}, const)
if said:
    ok = cadence == 300 and 24 * cadence == 7200
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} POLL_SECONDS comment: 300 s / read, 24 reads = 7200 s; wait_ci sleeps {expr} = {cadence} s, 24 reads = {24*cadence} s")
# (b)
if re.search(r"These three are written only by a pull-request event", src):
    n = len(const.get("PR_ONLY", ()))
    ok = n == 3
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} RULESET comment says three PR-only contexts; PR_ONLY holds {n}")
print(f"RESULT mt_stale_const_comments={bad}")
