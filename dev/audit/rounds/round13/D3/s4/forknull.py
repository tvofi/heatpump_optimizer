"""Null control of forkdrive.py: each section that killed a mutant, run in an unmutated fork.

metric: check names that fail in an unmutated fork and are green in the unforked baseline (a kill by one of them is void)
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/forknull.py tests/SCRIPT.py REACH.json SPANS(comma list) OUT.json
expected: OUT.json {span: [names]}; empty lists unless the section owns processes or threads
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import json, os, sys, time, signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forkdrive as fd
path, reachf, want, out = sys.argv[1], sys.argv[2], {int(x) for x in sys.argv[3].split(",")}, sys.argv[4]
known = {l.split("  [")[0].strip() for l in open(reachf.replace(".json", ".out"))}; J = json.load(open(reachf)); R = J["spans"]; res = {}
class Rec(fd.Out):
    def write(self, s):
        self.buf += s
        while "\n" in self.buf:
            l, self.buf = self.buf.split("\n", 1)
            if fd.FAIL.match(l) and l.split("  [")[0].strip() not in self.known: os.write(self.fd, (l.strip()[:300] + "\n").encode())
        return len(s)
codes, _ = fd.spans(path, J.get("cuts")); ns = fd.namespace(path); dn = open(os.devnull, "w"); sys.stdout = dn
for i, c in enumerate(codes):
    if i > max(want): break
    if i in want:
        r, w = os.pipe(); pid = os.fork()
        if pid == 0:
            try:
                os.close(r); os.setpgid(0, 0); sys.stdout = Rec(w, known); sys.stderr = dn
                try: exec(c, ns)
                except SystemExit as e: os.write(w, f"exit {e.code}\n".encode() if e.code else b"")
                except BaseException as e: os.write(w, f"raised {type(e).__name__}: {e}\n".encode())
            finally: os._exit(0)
        os.close(w); t0 = time.time(); lim = 3 * R[i]["s"] + 20
        while not os.waitpid(pid, os.WNOHANG)[0]:
            if time.time() - t0 > lim: os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0); res.setdefault(i, []).append("timeout"); break
            time.sleep(0.01)
        b = b""
        os.set_blocking(r, False)
        try:
            while (x := os.read(r, 65536)): b += x
        except BlockingIOError: pass
        os.close(r); res.setdefault(i, []).extend(b.decode(errors="replace").split("\n")[:-1]); json.dump(res, open(out, "w"))
    try: exec(c, ns)
    except SystemExit: break
sys.stdout = sys.__stdout__; bad = {k: v for k, v in res.items() if v}
print(f"RESULT null_failures={sum(map(len, bad.values()))} checks in {len(res)} sections of {path}: {str(bad)[:600]}"); sys.stdout.flush(); os._exit(0)
