#!/usr/bin/env python3
"""D7.M9: every special-cased branch of the package, one per line (the step's enumerator).

METRIC   branches (if / elif / conditional expression) whose test (magic) compares with a bare numeric literal other
         than 0, +-1, 2 or an epsilon, (product) names one maker's or platform's literal, (compat) reads a stored or
         host version, or (stated) carries a comment, on it or in the 3 lines above, that calls it an exception.
COMMAND  python3 dev/audit/rounds/round13/D7/s3/m9_enumerate.py      EXPECTED REPORT.md, table M9
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86_64
"""
import ast, glob, re, sys
P = "custom_components/heatpump_optimizer/"
STATED = re.compile(r"special.cas|exception|workaround|except (?:when|for|on|in)|only (?:for|on|when|where)|\bhack\b|legacy|\bolder\b|quirk|\bunless\b", re.I)
PRODUCT = re.compile(r"ecl110|ecl_|tibber|nordpool|danfoss|tuya|open_meteo|darwin|win32|platform", re.I)
COMPAT = re.compile(r"version|minor|migrat|legacy", re.I)


def rows():
    for f in sorted(glob.glob(P + "*.py")):
        s = open(f, encoding="utf-8").read(); L = s.splitlines(); m = f[len(P):]
        def walk(n, q):
            for c in ast.iter_child_nodes(n):
                qq = q + [c.name] if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else q
                if isinstance(c, (ast.If, ast.IfExp)):
                    t = ast.unparse(c.test); kinds = []
                    lits = [x.value for cmp in ast.walk(c.test) if isinstance(cmp, ast.Compare)
                            for x in [cmp.left] + cmp.comparators if isinstance(x, ast.Constant)
                            and isinstance(x.value, (int, float)) and not isinstance(x.value, bool)]
                    if any(abs(v) not in (0, 1, 2) and abs(v) > 1e-3 for v in lits): kinds.append("magic")
                    if PRODUCT.search(t): kinds.append("product")
                    if COMPAT.search(t): kinds.append("compat")
                    lo = max(0, c.lineno - 4)
                    com = " ".join(x.split("#", 1)[1] for x in L[lo:c.lineno] if "#" in x)
                    if STATED.search(com): kinds.append("stated")
                    if kinds:
                        yield m, c.lineno, ".".join(qq), "+".join(kinds), t[:150], com.strip()[:160]
                yield from walk(c, qq)
        yield from walk(ast.parse(s), [])


if __name__ == "__main__":
    for r in rows(): print("%s:%d\t%s\t%s\t%s\t%s" % r)
