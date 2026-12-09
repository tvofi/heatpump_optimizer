import subprocess, sys, tempfile, pathlib, os
HEAD="32e1463b06cca8ca97d7cac54f26aaf9eb321696"
F="tools/audit/seat/merge_train.py"
M={
 "drop_defer": ('"--queue-state", q, "--defer"])  # mut:postmerge', '"--queue-state", q])  # mut:postmerge'),
 "q_is_train_state": ('self.queue_state = Path(os.environ.get("HPO_STATE_DIR") or Path.home() / ".local/state/hpo")', 'self.queue_state = Path(state)'),
 "history_ignored": ('for r in [*history, *runs] if', 'for r in runs if'),
 "hold_logged_every_refresh": ('if method == "POST":  # a create', 'if True:  # a create'),
 "pushfirst_removed": ('pushed()  # mut:pushfirst', 'pass  # mut:pushfirst'),
 "pushed_never_on_lone": ('            if len(kept) < 2:\n                if pushed:\n                    pushed()\n', '            if len(kept) < 2:\n'),
}
name=sys.argv[1]; a,b=M[name]
d=tempfile.mkdtemp()
subprocess.run(f"git -C {os.environ['HOME']}/wt archive {HEAD} | tar -x -C {d}",shell=True,check=True)
p=pathlib.Path(d,F); s=p.read_text(); assert s.count(a)==1,(name,s.count(a)); p.write_text(s.replace(a,b))
r=subprocess.run([sys.executable,F,"--self-test"],cwd=d,capture_output=True,text=True,timeout=230)
out=r.stdout+r.stderr
fails=[l for l in out.splitlines() if l.lstrip().startswith(("FAIL","not ok","✗")) or " FAIL " in l]
print(f"MUTANT {name}: rc={r.returncode} {out.strip().splitlines()[-1] if out.strip() else ''}")
for l in fails[:5]: print("   ",l[:220])
