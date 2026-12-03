import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); src = (wt / "dev/audit/harnesses/features_freeze.py").read_text()
M = {
 "R1 class scope not skipped": ('if (first or scope.kind != "class") and name in scope.bound:', 'if name in scope.bound:'),
 "R2 global decl ignored in is_module": ("            if name in scope.globals:\n                return True\n", ""),
 "R3 walrus binds comprehension": ('        while scope.kind == "comprehension":\n            scope = scope.parent\n', ""),
 "R4 first iterable visited inside comp": ("        self.visit(first.iter)\n        outer = self.scope\n        comp = self._enter(\"comprehension\")\n        self._visit_in(comp, [first.target,",
                                          "        outer = self.scope\n        comp = self._enter(\"comprehension\")\n        self._visit_in(comp, [first.iter, first.target,"),
 "R5 defaults visited inside fn": ("        self._visit_in(self.scope, args.defaults + args.kw_defaults)\n", ""),
 "R6 except name not bound": ("        if node.name:\n            self.scope.bound.add(node.name)\n        self.generic_visit(node)\n\n    def visit_MatchAs", "        self.generic_visit(node)\n\n    def visit_MatchAs"),
 "R7 seam_imports resolves shortcut removed": ("        if name in seam_imports:  # spelled as its origin, so the text comparison compared it\n            return True\n", ""),
 "R8 visit_Global re-spell dropped": ("        n.names = [self.reads.get(name, name) for name in n.names]\n", ""),
}
pd = wt / "dev/audit/harnesses"; surv = []
for k, (a, b) in M.items():
    assert src.count(a) == 1, k
    p = pd / ("_mut_" + k.split()[0] + ".py"); p.write_text(src.replace(a, b))
    out = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "mut.py"), str(wt), str(p)], capture_output=True, text=True, cwd=wt).stdout
    last = out.strip().splitlines()[-1] if out.strip() else "CRASH"
    fails = [l[5:60] for l in out.splitlines() if l.startswith("FAIL")]
    killed = "fail=0" not in last
    if not killed: surv.append(k)
    print(f"{k}: {last} {'KILLED' if killed else 'SURVIVED'} {fails}")
print(f"RESULT mutants={len(M)} survivors={len(surv)} {surv}")
