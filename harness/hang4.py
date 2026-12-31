"""Does the watcher outlive one origin reading that hangs 25 s, and a lease file that is a JSON list for 1.5 s? hang4.py TREE WORKDIR"""
import pathlib
_p = pathlib.Path(__file__).resolve().parent
exec(compile((_p / "new4.py").read_text().replace("pathlib.Path(__file__).resolve().parent", repr(_p).replace("PosixPath", "pathlib.Path")).split("\nROWS = [")[0], "new4.py", "exec"))
def w(p): return [int(x) for x in subprocess.run(["pgrep", "-P", str(p.pid), "-f", "watch-lease"], capture_output=True, text=True).stdout.split()]
def hang():
    b = Box("h"); shim(b, f'case " $* " in *" ls-remote "*) if [ -e {b.d}/fault ]; then rm {b.d}/fault; exec sleep 25; fi;; esac')
    p = b.go("a", *inl(), "--pinned-head", b.head, "--head-ref", "origin/main", PATH=str(b.d / "bin") + ":" + os.environ["PATH"], HPO_LOOP_POLL_S="0.5"); b.ran(); fault(b); time.sleep(20)
    r = f"watchers={len(w(p))}; {b.read(p)}"; return r
def lst():
    b = Box("l"); f = b.d / "l.json"; f.write_text(ltxt()); p = b.go("a", "--lease", f, HPO_LOOP_POLL_S="0.5"); b.ran(); t = f.read_text(); f.write_text("[1]"); time.sleep(1.5); f.write_text(t); time.sleep(2)
    r = f"watchers={len(w(p))}; {b.read(p)}"; return r
for n, f in (("H1 origin hangs 25 s once", hang), ("H2 lease file is a list for 1.5 s", lst)): print(n, "|", f(), flush=True)
