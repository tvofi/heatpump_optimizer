"""points.py DESIGN_HARNESS: the reviewer's own cases against closing() (points 2 and 3) and oldread.py (point 4)."""
import sys, os, re, json, subprocess, tempfile, shutil
H = os.path.abspath(sys.argv[1]); src = open(H + "/shards.py").read(); i = src.rindex("\nif __name__") if "\nif __name__" in src else src.index("\ndef self_test")
ns = {"__name__": "shards", "__file__": H + "/shards.py"}; exec(compile(src[:i] if "\nif __name__" in src else src[:i], "shards.py", "exec"), ns); closing = ns["closing"]
B = ["t::a#1", "t::same#1", "t::same#2", "t::c#1"]; F = {b: 5 for b in B}; b = lambda n, c=5, e=True: dict(name=n, checks=c, end=e)
rc = lambda k, bl, t="T", of=2: dict(tree=t, shard=k, of=of, blocks=bl)
ok = [rc(1, [b(B[0]), b(B[1])]), rc(2, [b(B[2]), b(B[3])])]
C = [("null control", ok, 0), ("end mark False, all checks there", [ok[0], rc(2, [b(B[2]), b(B[3], 5, False)])], 1), ("block stopped after its last check but one", [ok[0], rc(2, [b(B[2]), b(B[3], 4)])], 1),
     ("second of two equal titles missing", [ok[0], rc(2, [b(B[3])])], 1), ("first of two equal titles twice, second never", [ok[0], rc(2, [b(B[1]), b(B[3])])], 1), ("both shards say 1 of 2", [ok[0], rc(1, [b(B[2]), b(B[3])])], 1),
     ("end mark missing from the receipt", [ok[0], rc(2, [b(B[2]), dict(name=B[3], checks=5)])], 1), ("one check swapped for another, same count", [ok[0], rc(2, [b(B[2]), b(B[3])])], 0)]
for n, r, want in C: f = closing("T", B, r, F); print(f"{'as wanted' if bool(f) == bool(want) else 'NOT AS WANTED':<14} closing: {n}: {f or 'no fault'}")
try: print("receipt as lane.py writes it:", closing("T", B, [dict(script="t", sha="x", rc=0, inputs_differ=0, blocks=ok[0]["blocks"])], F))
except Exception as e: print(f"note: a receipt as lane.py writes it (no tree, shard, of) is refused with {type(e).__name__}: {e}")
W = tempfile.mkdtemp(); g = lambda *a, d=W, e={}: subprocess.run(["git", *a], cwd=d, capture_output=True, text=True, env={**os.environ, "GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@x", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x", **e})
o = W + "/o"; os.mkdir(o); g("init", "-qb", "main", d=o); g("config", "uploadpack.allowFilter", "true", d=o); g("config", "uploadpack.allowAnySHA1InWant", "true", d=o)
for v in "12": open(o + "/cap.json", "w").write(v); open(o + "/b.txt", "w").write("x" + v); g("add", ".", d=o); g("commit", "-qm", v, d=o)
for name, cmd in (("git show OLD:file", ["show", "HEAD^:cap.json"]), ("git diff OLD NEW", ["diff", "HEAD^", "HEAD"]), ("git cat-file -e", ["cat-file", "-e", "HEAD^:b.txt"]), ("git log -p", ["log", "-p"]), ("null: a path that never was", ["show", "HEAD^:none"]), ("null: git diff --name-only", ["diff", "--name-only", "HEAD^", "HEAD"])):
    for host in ("answers", "silent"):
        c = f"{W}/c"; shutil.rmtree(c, ignore_errors=True); g("clone", "-q", "--filter=blob:none", "file://" + o, c)
        if host == "silent": g("remote", "set-url", "origin", "file:///nowhere", d=c)
        t = f"{W}/t"; shutil.rmtree(t, ignore_errors=True); os.mkdir(t); r = g(*cmd, d=c, e={"GIT_TRACE2_EVENT": t})
        q = subprocess.run([sys.executable, H + "/oldread.py", t], capture_output=True, text=True); want = host == "silent" and not name.startswith("null")
        print(f"{'as wanted' if bool(q.returncode) == want else 'NOT AS WANTED':<14} old contents: {name:<28} host {host:<8} git rc {r.returncode:<4} job {'red' if q.returncode else 'green'}")
shutil.rmtree(W)
