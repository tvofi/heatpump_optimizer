#!/usr/bin/env python3
"""D7.M5: which tests notice when one production function is deleted.

METRIC   per function: 1 if raising on its entry ("deletion") adds a failing check or a crash to some
         test chunk that enters it, else 0.  Key: the check lines the script prints, never an attribute.
COMMAND  (from the tree root)
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m5_spans.py trace  SCRIPT OUTDIR
  PYTHONPATH=tests/hastub python3 .../m5_spans.py mutate SCRIPT OUTDIR PLAN.json RESULTS.jsonl [--to-end] [--alone]
EXPECTED REPORT.md, table M5.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86_64, 4 cores, CPython 3.14
A script is cut into chunks (its R.section spans; else 25 top-level statements; else the whole main()),
all in one namespace. `trace` records per chunk the functions entered (sys.monitoring PY_START), its
seconds and its failing lines. `mutate` forks at a chunk's start: the child arms the deletion, runs the
chunk (with --to-end: every later chunk too) and compares its failing lines with the parent's own.
--alone runs, before a planned chunk, only the header and the chunks the plan names with an empty list; the null child shows whether the chunk stands alone.
Target "NULL:0" arms nothing: the null control, expected 0 new failing lines.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast, builtins, io, json, re, signal, sys, tempfile, time, traceback, types
import __future__ as _future
ROOT = os.getcwd()
MARK = os.sep + os.path.join("custom_components", "heatpump_optimizer") + os.sep
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="d7s3."), "plan.json"))
MON, TOOL = sys.monitoring, 3
FAIL = re.compile(r"^\s*(?:FAIL(?:ED)?|ERROR|not ok|XX|BAD|✗)\b[:\s]*(.*)$")


def fails(text):
    return sorted({m.group(1).split("  [")[0].strip()[:160] for m in map(FAIL.match, text.splitlines()) if m})


def chunks(path):
    src = open(path, encoding="utf-8").read()
    body = ast.parse(src).body
    flags = 0
    for n in body:
        if isinstance(n, ast.ImportFrom) and n.module == "__future__":
            for a in n.names:
                flags |= getattr(_future, a.name).compiler_flag

    def title(n):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == "R.section" \
                and n.value.args and isinstance(n.value.args[0], ast.Constant):
            return str(n.value.args[0].value)
    cuts = [i for i, n in enumerate(body) if title(n)]
    guard = any(isinstance(n, ast.If) and "__name__" in ast.unparse(n.test) for n in body)
    if cuts:
        cuts = [0] + [c for c in cuts if c]
    elif guard or len(body) < 40:
        cuts = [0]
    else:
        cuts = list(range(0, len(body), 25))
    out = []
    for k, c in enumerate(cuts):
        stmts = body[c:cuts[k + 1] if k + 1 < len(cuts) else len(body)]
        out.append(("%03d %s" % (k, (title(stmts[0]) or "L%d" % stmts[0].lineno)[:90]),
                    compile(ast.Module(body=stmts, type_ignores=[]), path, "exec", flags=flags, dont_inherit=True)))
    return out


def namespace(path):
    mod = types.ModuleType("__main__")
    mod.__file__, mod.__builtins__ = path, builtins
    sys.modules["__main__"] = mod
    sys.argv[:] = [path]
    sys.path.insert(0, os.path.dirname(path))
    return mod.__dict__


def run(code, ns):
    """(ended, crash text): executes one chunk as python3 would."""
    try:
        exec(code, ns)
        return False, ""
    except SystemExit as e:
        return True, "" if e.code in (None, 0) else "EXIT %s" % str(e.code)[:60]
    except BaseException as e:  # noqa: BLE001
        return False, "CRASH %s: %s @ %s" % (type(e).__name__, str(e)[:120],
                                           traceback.extract_tb(e.__traceback__)[-1].name)


class Tee(io.TextIOBase):
    def __init__(self): self.buf = []
    def write(self, s): self.buf.append(s); return len(s)
    def flush(self): pass
    def take(self): t = "".join(self.buf); self.buf.clear(); return t


def trace(script, outdir):
    path, seen, rows = os.path.abspath(script), set(), {}
    out = os.path.join(outdir, os.path.basename(script) + ".json")
    log = sys.__stdout__

    def start(code, _o):
        i = code.co_filename.rfind(MARK)
        if i >= 0:
            seen.add("%s:%d:%s" % (code.co_filename[i + len(MARK):], code.co_firstlineno, code.co_qualname))
        return MON.DISABLE
    MON.use_tool_id(TOOL, "d7s3")
    MON.register_callback(TOOL, MON.events.PY_START, start)
    MON.set_events(TOOL, MON.events.PY_START)
    cs, ns, tee = chunks(path), namespace(path), Tee()
    sys.stdout = sys.stderr = tee
    for name, code in cs:
        seen.clear(); MON.restart_events()
        t = time.time()
        ended, crash = run(code, ns)
        rows[name] = {"s": round(time.time() - t, 2), "fns": sorted(seen), "fails": fails(tee.take()), "crash": crash}
        json.dump(rows, open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
        print("CELL %s | %s | %.1fs fns=%d fails=%d %s" % (os.path.basename(script), name, rows[name]["s"],
              len(rows[name]["fns"]), len(rows[name]["fails"]), crash), file=log, flush=True)
        if ended:
            break
    print("DONE trace %s chunks=%d load1=%.2f" % (script, len(rows), os.getloadavg()[0]), file=log, flush=True)
    log.flush(); os._exit(0)


def child(target, code, rest, ns, wfd, known):
    mod, line = target.split(":")[:2]; line = int(line)
    hit = [0]
    for m in list(sys.modules.values()):  # the parent's solve worker is the parent's: a child starts its own
        if getattr(m, "__name__", "").endswith("heatpump_optimizer.coordinator") and hasattr(m, "_PROCESS_WORKER"):
            m._PROCESS_WORKER = m._JOB_IN_WORKER = None
    if mod != "NULL":
        end = MARK + mod

        def start(c, _o):
            if c.co_firstlineno == line and c.co_filename.endswith(end):
                hit[0] += 1
                raise RuntimeError("d7s3-deleted " + target)
            return MON.DISABLE
        MON.use_tool_id(TOOL, "d7s3")
        MON.register_callback(TOOL, MON.events.PY_START, start)
        MON.set_events(TOOL, MON.events.PY_START)
    tee = Tee(); sys.stdout = sys.stderr = tee
    text, crash = "", ""
    for c in [code] + rest:
        ended, crash = run(c, ns)
        text += tee.take()
        if ended or (crash and crash not in known):
            break
    os.write(wfd, json.dumps({"fails": fails(text), "crash": crash, "hits": hit[0]}).encode()[:60000])
    os._exit(0)


def mutate(script, outdir, planfile, results, to_end, alone=False):
    path = os.path.abspath(script); base = os.path.basename(script)
    tr = json.load(open(os.path.join(outdir, base + ".json")))
    plan = json.load(open(planfile)).get(base, {})
    done = set()
    if os.path.exists(results):
        for ln in open(results):
            r = json.loads(ln); done.add((r["script"], r["chunk"], r["target"], r["to_end"]))
    cs, ns = chunks(path), namespace(path)
    log, sink, res = sys.__stdout__, Tee(), open(results, "a")
    last = max((i for i, (n, _) in enumerate(cs) if plan.get(n)), default=-1)
    for i, (name, code) in enumerate(cs[:last + 1]):
        for target in plan.get(name, ()):
            if (base, name, target, to_end) in done:
                continue
            log.flush(); r, w = os.pipe(); t = time.time()
            pid = os.fork()
            if pid == 0:
                os.close(r); os.setsid()
                child(target, code, [c for _, c in cs[i + 1:]] if to_end else [], ns, w,
                      {x["crash"] for x in tr.values()})
            os.close(w)
            span = [n for n, _ in cs[i:]] if to_end else [name]
            limit = 60 + 8 * sum(tr.get(n, {"s": 0})["s"] for n in span)
            os.set_blocking(r, False); data = b""; late = False
            while True:
                try:
                    b = os.read(r, 65536)
                    if not b: break
                    data += b
                except BlockingIOError:
                    if time.time() - t > limit:
                        late = True; break
                    time.sleep(0.01)
            if late:
                os.killpg(pid, signal.SIGKILL)
            os.close(r); os.waitpid(pid, 0)
            try:
                os.killpg(pid, signal.SIGKILL)  # a worker the child left behind
            except ProcessLookupError:
                pass
            got = json.loads(data) if data else {"fails": [], "crash": "TIMEOUT" if late else "DIED", "hits": -1}
            was = {f for n in span for f in tr.get(n, {"fails": []})["fails"]}
            wasc = {tr.get(n, {"crash": ""})["crash"] for n in span}
            new = [f for f in got["fails"] if f not in was]
            crash = got["crash"] if got["crash"] not in wasc and not (got["crash"].startswith("EXIT") and not new) else ""
            v = "timeout" if late else "pinned" if new or crash else "green"
            row = {"script": base, "chunk": name, "target": target, "to_end": to_end, "verdict": v, "n_new": len(new),
                   "new": new[:3], "crash": crash, "hits": got["hits"], "s": round(time.time() - t, 2)}
            res.write(json.dumps(row) + "\n"); res.flush()
            print("CELL %s %s %s %.1fs" % (base, target, v, row["s"]), file=log, flush=True)
        if i < last and (not alone or i == 0 or name in plan):
            sys.stdout = sys.stderr = sink
            ended, crash = run(code, ns); sink.take()
            sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__
            if ended:
                break
    print("DONE mutate %s load1=%.2f" % (script, os.getloadavg()[0]), file=log, flush=True)
    log.flush(); os._exit(0)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "trace":
        trace(a[1], a[2])
    else:
        mutate(a[1], a[2], a[3], a[4], "--to-end" in a, "--alone" in a)
