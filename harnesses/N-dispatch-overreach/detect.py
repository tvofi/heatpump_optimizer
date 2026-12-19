"""D14 detector, class N-dispatch-overreach.

Property: a code caller that dispatches a workflow starts one unit of work:
under that dispatch's event (workflow_dispatch), ref and inputs, the jobs the
target workflow can start form ONE connected group of its `needs:` graph. Two
or more independent groups mean the dispatch API's unit (a workflow) is wider
than the caller's (a job), as stamp.py's record flush was when it posted
{"ref": "main"} to nightly.yml for record-autofix alone.

Command:  PYTHONPATH=tests/hastub python3 harnesses/N-dispatch-overreach/detect.py --repo .
Count key: per dispatch call site, the number of independent job groups the
          target workflow can start under the inputs/ref that call site passes
          (job-level `if:` evaluated three-valued: event_name, ref and
          inputs.* substituted, everything else -- needs outputs, actor --
          unknown and so "may run"; a job with needs runs only if they may run,
          unless its if uses !cancelled()/always()).
Seam:     every call site in tools/, tests/, .claude/, .github/, dev/audit/harnesses
          that dispatches a workflow: a Python call argument or assigned
          value that is a list beginning "gh","workflow","run", or a call argument a string holding
          "workflows/<x>/dispatches"; a shell/YAML line running
          `gh workflow run <x>` (not echoed, not a comment).
Instance: a seam whose dispatch starts >= 2 independent job groups.
          A seam whose workflow is a caller argument is `n/a` (counted as seam,
          not instance).
Output:   `SEAM <file>:<line> <workflow> inputs=<keys> groups=<n> guarded|instance|n/a`,
          then `RESULT seams=<N> instances=<M>`.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import re
import shlex
import sys

import yaml

SCAN = ("tools", "tests", ".claude", ".github", "dev/audit/harnesses")
SKIP = {".git", "__pycache__", "node_modules", "hastub"}
UNK = object()


# ---------------------------------------------------------------- seams (Python)
def module_consts(tree):
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except Exception:
                pass
    return out


def parents(tree):
    par = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            par[c] = n
    return par


def resolve_name(name, node, par, consts):
    """Values a Name can take: a module constant, or an element of a module
    constant iterated by an enclosing `for` whose target binds it."""
    if name in consts:
        return [consts[name]]
    p = par.get(node)
    while p is not None:
        if isinstance(p, ast.For) and isinstance(p.iter, ast.Name) and p.iter.id in consts:
            tgt = p.target
            names = [e.id for e in tgt.elts] if isinstance(tgt, ast.Tuple) else [getattr(tgt, "id", None)]
            if name in names:
                i = names.index(name)
                seq = consts[p.iter.id]
                return [el[i] if isinstance(tgt, ast.Tuple) else el for el in seq]
        p = par.get(p)
    return None


def argv_inputs(argv):
    inputs, ref = {}, UNK
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-f", "-F", "--field", "--raw-field") and i + 1 < len(argv):
            k, _, v = str(argv[i + 1]).partition("=")
            inputs[k] = v if not v.startswith(("$", "{")) and v else UNK
            i += 2
            continue
        if a in ("--ref", "-r") and i + 1 < len(argv):
            ref = argv[i + 1] if isinstance(argv[i + 1], str) and not argv[i + 1].startswith(("$", "{")) else UNK
            i += 2
            continue
        i += 1
    return inputs, ref


def lit(node):
    if isinstance(node, ast.Constant):
        return node.value
    return UNK


def py_seams(src, rel):
    try:
        tree = ast.parse(src, rel)
    except SyntaxError:
        return []
    consts, par, out = module_consts(tree), parents(tree), []
    for call in ast.walk(tree):
        if isinstance(call, ast.Assign) and isinstance(call.value, (ast.List, ast.Tuple)):
            cand = [call.value]  # argv = ["gh", "workflow", "run", ...]; run(argv)
        elif isinstance(call, ast.Call):
            cand = list(call.args)
        else:
            continue
        for arg in cand:
            # gh workflow run <wf> ...
            if isinstance(arg, (ast.List, ast.Tuple)) and len(arg.elts) >= 4 and \
                    [lit(e) for e in arg.elts[:3]] == ["gh", "workflow", "run"]:
                wfn = arg.elts[3]
                wfs = [lit(wfn)] if lit(wfn) is not UNK else (
                    resolve_name(wfn.id, wfn, par, consts) if isinstance(wfn, ast.Name) else None)
                tail = []
                for e in arg.elts[4:]:
                    if isinstance(e, ast.Starred) and isinstance(e.value, ast.Name):
                        # `*extra` bound with the workflow by the same for-loop
                        vals = resolve_name(e.value.id, e.value, par, consts)
                        tail.append(("STAR", vals))
                    else:
                        if isinstance(e, ast.JoinedStr):
                            tail.append("".join(str(p.value) if isinstance(p, ast.Constant) else "{}" for p in e.values))
                        else:
                            tail.append(lit(e) if lit(e) is not UNK else "$x")
                for k, wf in enumerate(wfs or [None]):
                    flat = []
                    for t in tail:
                        if isinstance(t, tuple) and t and t[0] == "STAR":
                            flat.extend(list(t[1][k]) if t[1] else [])
                        else:
                            flat.append(t)
                    inputs, ref = argv_inputs(flat)
                    out.append((f"{rel}:{call.lineno}", wf, inputs, ref))
            # POST .../actions/workflows/<wf>/dispatches
            if isinstance(arg, ast.JoinedStr) or (isinstance(arg, ast.Constant) and isinstance(arg.value, str)):
                parts = arg.values if isinstance(arg, ast.JoinedStr) else [arg]
                text = "".join(str(p.value) if isinstance(p, ast.Constant) else "{}" for p in parts)
                if not re.search(r"workflows/[^/]*/dispatches$", text):
                    continue
                wf = None
                m = re.search(r"workflows/([A-Za-z0-9._-]+\.ya?ml)/dispatches$", text)
                if m:
                    wf = m.group(1)
                else:
                    for p in parts:
                        if isinstance(p, ast.FormattedValue) and isinstance(p.value, ast.Name):
                            vals = resolve_name(p.value.id, p.value, par, consts)
                            if vals and isinstance(vals[0], str) and vals[0].endswith((".yml", ".yaml")):
                                wf = vals[0]
                body = None
                for other in list(call.args) + [kw.value for kw in call.keywords]:
                    for n in ast.walk(other):
                        if isinstance(n, ast.Dict) and any(lit(k) == "ref" for k in n.keys):
                            body = n
                        elif isinstance(n, ast.Name) and isinstance(consts.get(n.id), dict) and "ref" in consts[n.id]:
                            body = consts[n.id]
                inputs, ref = {}, UNK
                if isinstance(body, dict):
                    ref = body.get("ref", UNK)
                    inputs = dict(body.get("inputs", {}))
                elif isinstance(body, ast.Dict):
                    for k, v in zip(body.keys, body.values):
                        if lit(k) == "ref":
                            ref = lit(v)
                        if lit(k) == "inputs" and isinstance(v, ast.Dict):
                            inputs = {lit(a): lit(b) for a, b in zip(v.keys, v.values)}
                out.append((f"{rel}:{call.lineno}", wf, inputs, ref))
    return out


# ---------------------------------------------------- seams (shell / YAML run:)
def sh_seams(src, rel):
    out = []
    for i, line in enumerate(src.splitlines(), 1):
        s = line.strip()
        if s.startswith("#") or "gh workflow run" not in s:
            continue
        pre = s.split("gh workflow run", 1)[0]
        if re.search(r"\becho\b|printf|['\"]$", pre) or pre.count('"') % 2 or pre.count("'") % 2:
            continue
        cmd = "gh workflow run" + s.split("gh workflow run", 1)[1]
        cmd = cmd.split("||")[0].split("&&")[0].split(";")[0].rstrip("\\ ")
        try:
            argv = shlex.split(cmd)
        except ValueError:
            argv = cmd.split()
        wf = argv[3] if len(argv) > 3 else None
        inputs, ref = argv_inputs(argv[4:])
        if isinstance(ref, str) and "$" in ref:
            ref = UNK
        out.append((f"{rel}:{i}", wf, inputs, ref))
    return out


# ------------------------------------------------------------ workflow model
def load_wf(repo, wf):
    path = os.path.join(repo, ".github", "workflows", wf)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def ev_if(expr, event, ref, inputs):
    """True / False / None(unknown) for a job-level if:."""
    if expr is None:
        return True
    e = str(expr).strip()
    if e.startswith("${{") and e.endswith("}}"):
        e = e[3:-2].strip()
    e = " ".join(e.split())
    toks = re.findall(r"'(?:[^']|'')*'|&&|\|\||!=|==|!|\(|\)|,|[A-Za-z_][\w.\-]*(?:\(\))?|\S", e)
    known = {"github.event_name": event,
             "github.ref": ("refs/heads/main" if ref == "main" else UNK) if ref is not UNK else UNK}
    for k, v in inputs.items():
        known["inputs." + k] = v
    # python source with a three-valued encoding: None = unknown
    py = []
    for t in toks:
        if t == "&&":
            py.append(" & ")
        elif t == "||":
            py.append(" | ")
        elif t == "!":
            py.append(" ~ ")
        elif t in ("==", "!="):
            py.append(" %s " % ("@EQ@" if t == "==" else "@NE@"))
        elif t.startswith("'"):
            py.append("V(%r)" % t[1:-1].replace("''", "'"))
        elif t in ("cancelled()", "failure()"):
            py.append("V(False)")
        elif t in ("always()", "success()"):
            py.append("V(True)")
        elif re.match(r"^(github|inputs|needs|env|vars|steps|matrix)\.", t):
            v = known.get(t, UNK)
            py.append("V(%r)" % (v,) if v is not UNK else "V(UNK)")
        elif t in ("true", "false"):
            py.append("V(%s)" % (t == "true"))
        elif t in ("(", ")", ","):
            py.append(t)
        elif re.match(r"^[A-Za-z_]\w*$", t):  # contains / format / startsWith ...
            py.append("FN")
        else:
            py.append(" ")
    src = "".join(py)
    # function calls -> unknown value
    while "FN(" in src:
        i = src.index("FN(")
        depth, j = 0, i + 2
        while j < len(src):
            depth += src[j] == "("
            depth -= src[j] == ")"
            j += 1
            if depth == 0:
                break
        src = src[:i] + "V(UNK)" + src[j:]
    src = re.sub(r"(V\([^()]*\))\s*@EQ@\s*(V\([^()]*\))", r"\1.eq(\2)", src)
    src = re.sub(r"(V\([^()]*\))\s*@NE@\s*(V\([^()]*\))", r"\1.ne(\2)", src)
    try:
        r = eval(src, {"V": V, "UNK": UNK})
    except Exception:
        return None
    return r.v if isinstance(r.v, bool) else (None if r.v is UNK else bool(r.v))


class V:
    def __init__(self, v):
        self.v = v.v if isinstance(v, V) else v

    def _b(self):
        if self.v is UNK:
            return None
        return bool(self.v)

    def eq(self, o):
        return V(UNK if UNK in (self.v, o.v) else str(self.v).lower() == str(o.v).lower())

    def ne(self, o):
        r = self.eq(o)
        return V(UNK if r.v is UNK else not r.v)

    def __and__(self, o):
        a, b = self._b(), o._b()
        return V(False if False in (a, b) else (UNK if None in (a, b) else True))

    def __or__(self, o):
        a, b = self._b(), o._b()
        return V(True if True in (a, b) else (UNK if None in (a, b) else False))

    def __invert__(self):
        a = self._b()
        return V(UNK if a is None else not a)


def groups(doc, event, ref, inputs):
    on = doc.get(True, doc.get("on")) or {}
    wd = on.get("workflow_dispatch") if isinstance(on, dict) else None
    declared = ((wd or {}).get("inputs") or {}) if isinstance(wd, dict) else {}
    full = {k: (v or {}).get("default", "") for k, v in declared.items()}
    full.update(inputs)
    jobs = doc.get("jobs") or {}
    may = {}

    def run(j):
        if j in may:
            return may[j]
        may[j] = False
        spec = jobs[j] or {}
        needs = spec.get("needs") or []
        needs = [needs] if isinstance(needs, str) else needs
        cond = ev_if(spec.get("if"), event, ref, full)
        tolerant = bool(re.search(r"always\(\)|cancelled\(\)", str(spec.get("if") or "")))
        ok = cond is not False and (tolerant or all(run(n) for n in needs if n in jobs))
        may[j] = ok
        return ok

    live = [j for j in jobs if run(j)]
    # connected components over needs edges among live jobs
    adj = {j: set() for j in live}
    for j in live:
        needs = (jobs[j] or {}).get("needs") or []
        needs = [needs] if isinstance(needs, str) else needs
        for n in needs:
            if n in adj:
                adj[j].add(n)
                adj[n].add(j)
    seen, comps = set(), []
    for j in live:
        if j in seen:
            continue
        stack, comp = [j], []
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            comp.append(x)
            stack.extend(adj[x] - seen)
        comps.append(sorted(comp))
    return comps


def files(repo):
    for top in SCAN:
        for dp, dns, fns in os.walk(os.path.join(repo, top)):
            dns[:] = sorted(d for d in dns if d not in SKIP)
            for fn in sorted(fns):
                yield os.path.relpath(os.path.join(dp, fn), repo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    seams = instances = 0
    for rel in files(a.repo):
        if not rel.endswith((".py", ".sh", ".yml", ".yaml", ".bash")):
            continue
        with open(os.path.join(a.repo, rel), encoding="utf-8", errors="replace") as fh:
            src = fh.read()
        found = py_seams(src, rel) if rel.endswith(".py") else sh_seams(src, rel)
        for where, wf, inputs, ref in found:
            seams += 1
            doc = load_wf(a.repo, wf) if isinstance(wf, str) else None
            keys = ",".join(sorted(str(k) for k in inputs)) or "-"
            if doc is None:
                print(f"SEAM {where} {wf} inputs={keys} groups=? n/a")
                continue
            comps = groups(doc, "workflow_dispatch", ref, inputs)
            verdict = "instance" if len(comps) >= 2 else "guarded"
            instances += verdict == "instance"
            shown = " | ".join("+".join(c) for c in comps)
            print(f"SEAM {where} {wf} inputs={keys} ref={'?' if ref is UNK else ref} "
                  f"groups={len(comps)} {verdict} [{shown}]")
    print(f"RESULT seams={seams} instances={instances}")


if __name__ == "__main__":
    sys.exit(main())
