"""D14 detector, class P8: a currency resolved by divergent precedence on different
surfaces.

Command:  PYTHONPATH=tests/hastub python3 harnesses/P8/detect.py --repo .
Property: every place custom_components/ resolves the currency a money figure is
          published, labelled, bounded or compared in uses the published unit's
          precedence -- the coordinator's `figure_currency(hass, feed, adopted)`:
          the feed's declared code, else the code already adopted, else the
          instance's.  A resolution that drops `adopted` agrees with the published
          unit only while the feed is up; with the feed unavailable it falls to the
          instance currency while every sensor and the card keep the adopted code.
Seams (AST over every .py, regex over www/*.js):
  * every call of currency.figure_currency / resolve_currency / feed_currency;
  * every read of `<hass>.config.currency` outside currency.py;
  * the card's currency resolver(s) (`currency(own) {` bodies).
Classes:  figure_currency with an `adopted` argument -> guarded; the card resolver
          reading the published `currency` attribute first -> guarded;
          resolve_currency / feed_currency / config.currency inside a comparison,
          or as a dict value keyed "configured"/"declared" (the price-unit audit,
          which names the instance's code on purpose), or any resolution inside a
          def named _audit* (the price-unit audit reads the feed and the instance
          codes to compare them) -> n/a; currency.py's own
          defs -> n/a; anything else (figure_currency without adopted, a bare
          instance read used as a figure currency) -> instance.
Key:      the call's arguments and its syntactic role, not its name or a comment.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import ast
import os
import re
import sys

argv = sys.argv[1:]
REPO = os.path.abspath(argv[argv.index("--repo") + 1] if "--repo" in argv else os.getcwd())
PKG = os.path.join(REPO, "custom_components")
RESOLVERS = {"figure_currency", "resolve_currency", "feed_currency"}


def leaf(n):
    if isinstance(n, ast.Name):
        return n.id
    if isinstance(n, ast.Attribute):
        return n.attr
    return None


def enclosing_fn(stack):
    for n in reversed(stack):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return n.name
    return "<module>"


def role_na(stack):
    """True when the resolution names the instance's/feed's code for a comparison
    or an audit record rather than as a figure's currency."""
    node = stack[-1]
    for parent in reversed(stack[:-1]):
        if isinstance(parent, ast.Compare):
            return True
        if isinstance(parent, ast.Dict):
            for k, v in zip(parent.keys, parent.values):
                if v is node and isinstance(k, ast.Constant) and k.value in ("configured", "declared"):
                    return True
        if isinstance(parent, (ast.stmt,)):
            break
        node = parent
    return False


def main():
    seams = []
    for root, _d, files in os.walk(PKG):
        for f in sorted(files):
            p = os.path.join(root, f)
            rel = os.path.relpath(p, REPO)
            if f.endswith(".py"):
                tree = ast.parse(open(p, encoding="utf-8").read())
                is_currency = f == "currency.py"

                def walk(n, stack):
                    stack.append(n)
                    if isinstance(n, ast.Call) and leaf(n.func) in RESOLVERS:
                        nm = leaf(n.func)
                        fn = enclosing_fn(stack)
                        if is_currency:
                            st = "n/a (the shared resolver itself)"
                        elif role_na(stack) or fn.startswith("_audit"):
                            st = "n/a (comparison/audit)"
                        elif nm == "figure_currency":
                            st = "guarded" if len(n.args) >= 3 or any(k.arg == "adopted" for k in n.keywords) \
                                else "instance (figure_currency without adopted: instance code while the feed is down)"
                        elif nm == "resolve_currency":
                            st = "instance (instance code used as a figure currency)"
                        else:
                            st = "instance (feed code only: no fallback to the adopted code)"
                        seams.append((f"{rel}:{n.lineno}:{fn}: {nm}({len(n.args)} args)", st))
                    elif (isinstance(n, ast.Attribute) and n.attr == "currency" and isinstance(n.value, ast.Attribute)
                          and n.value.attr == "config" and not is_currency):
                        fn = enclosing_fn(stack)
                        st = "n/a (comparison/audit)" if role_na(stack) else "instance (instance code read directly)"
                        seams.append((f"{rel}:{n.lineno}:{fn}: <hass>.config.currency", st))
                    for ch in ast.iter_child_nodes(n):
                        walk(ch, stack)
                    stack.pop()
                walk(tree, [])
            elif f.endswith(".js"):
                src = open(p, encoding="utf-8").read()
                for m in re.finditer(r"\n\s*currency\(own\)\s*\{(.*?)\n\s*\}", src, re.S):
                    body = m.group(1)
                    line = src.count("\n", 0, m.start()) + 2
                    first = re.search(r"(own|this\.attrRaw\(\"currency\"|this\.config\.currency|hass\.config)", body)
                    order = re.findall(r"own\b|attrRaw\(\"currency\"|config\.currency|hass\.config", body)
                    pub = next((i for i, o in enumerate(order) if o.startswith("attrRaw")), None)
                    inst = next((i for i, o in enumerate(order) if o in ("config.currency", "hass.config")), None)
                    ok = first is not None and pub is not None and (inst is None or pub < inst)
                    seams.append((f"{rel}:{line}:currency(own) order={'>'.join(order)}",
                                  "guarded" if ok else "instance (instance/config code before the published one)"))
    inst = 0
    for s, st in seams:
        inst += st.startswith("instance")
        print(f"{s} {st}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    main()
