"""Classify a trace result as strong (executed call, raise guard, selector config, or a behaviour-shaped code
pattern) or weak (only an identifier located in the deciding module)."""
import re, ast
def strong(res):
    parts = res.split(" ; ")
    if len(parts) > 1:
        return all(strong(p) for p in parts)
    m = re.match(r"^[\w.]+ (?:code|body) (?:matches|lacks) (\[.*\])$", res)
    if not m:
        return True
    pats = ast.literal_eval(m.group(1))
    return all(len(p) >= 12 and re.search(r"[(.+>=\\ ]", p) for p in pats)
