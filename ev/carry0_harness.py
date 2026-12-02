import importlib.util, os, subprocess, sys, tempfile
tree, spelling = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("cd", os.path.join(tree, "tools/audit/seat/cloud_dispatch.py"))
cd = importlib.util.module_from_spec(spec); spec.loader.exec_module(cd)
d = tempfile.mkdtemp(); o, w = os.path.join(d, "o.git"), os.path.join(d, "w")
run = lambda *a, cwd=None: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
run("init", "-q", "--bare", o); run("init", "-q", w)
run("-c", "user.name=x", "-c", "user.email=x@x", "commit", "-q", "--allow-empty", "-m", "x", cwd=w)
tip = run("rev-parse", "HEAD", cwd=w); run("remote", "add", "origin", o, cwd=w)
run("push", "-q", "origin", f"{tip}:refs/heads/design/{spelling}", cwd=w)
got = cd.design_tip(w, "R10-BIG")
print(f"design/{spelling}: {'FOUND' if got == tip else 'MISSED'}")
