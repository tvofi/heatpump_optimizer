"""`launch_detached` of the tree over its real train.sh: settle5.py TREE WORKDIR. Origin at once, origin after 12 s, a refusal, a start that never takes train.pid."""
import pathlib
_p = pathlib.Path(__file__).resolve().parent
exec(compile((_p / "new4.py").read_text().replace("pathlib.Path(__file__).resolve().parent", repr(_p).replace("PosixPath", "pathlib.Path")).split("\nROWS = [")[0], "new4.py", "exec"))
CODE = "import sys,time,json,pathlib\nsys.path.insert(0,sys.argv[1])\nimport merge_train as m\nt=time.monotonic()\nr=m.launch_detached(json.loads(sys.argv[3]),pathlib.Path(sys.argv[2]))\nprint(json.dumps([round(time.monotonic()-t,1),*r]))"
def row(n, slow, lease=None, argv=None):
    b = Box(n); shim(b, f'case " $* " in *" ls-remote "*) sleep {slow};; esac')
    a = argv or ["bash", str(SEAT / "train.sh"), "--queue", str(b.d / "q.json"), "--repo", "o/r", "--state-dir", str(b.st), "--checkout", str(b.c),
         *map(str, lease or inl()), "--pinned-head", b.head, "--head-ref", "origin/main"]
    r = subprocess.run([PY, "-c", CODE, str(SEAT), str(b.st), json.dumps(a)], capture_output=True, text=True, env=dict(os.environ, HPO_STATE_DIR=str(b.h), PATH=str(b.d / "bin") + ":" + os.environ["PATH"]))
    if r.returncode: return f"HARNESS {r.stderr[-300:]}"
    s, pid, why = json.loads(r.stdout.splitlines()[-1]); ran = until(lambda: len(b.kids()) >= 2, 8)
    if pid: b.ps.append(pid)
    held = pf(b); b.ps += [held] if held else []
    b.clean(); return f"returned after {s} s; reports started={pid > 0} {why[:70]!r}; a train runs={ran}"
ROWS = [("S1 null: origin answers at once", lambda: row("s1", 0)), ("S2 origin answers after 12 s", lambda: row("s2", 12)),
        ("S3 refused lease", lambda: row("s3", 0, inl(-5))), ("S4 never takes train.pid", lambda: row("s4", 0, argv=["sleep", "33"]))]
with ThreadPoolExecutor(4) as ex:
    for n, f in [(n, ex.submit(g)) for n, g in ROWS]: print(n, "|", f.result(), flush=True)
