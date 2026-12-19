#!/usr/bin/env python3
"""A04 / D5 C1: services.py comments that misstate the module they sit in, measured on its AST.

Run from the tree root: python3 <this> --root .
Key of the count: one per comment claim contradicted by the module's own code.

Arm (a): the comment above SERVICE_SCHEMA_ASSIGN_ENTITY says assign_entity is "One of <N>
services that write to the config entry". Measured: the handler functions (handle_*) whose
body calls ``async_update_entry``. Contradiction when that count differs from the N the
comment states.
Arm (b): ``_canonical_quiet_spec``'s docstring cites "the hot-water canonicalisation above".
Measured: the line of the only hot-water canonicalisation (``format_weekly_windows`` applied to
CONF_DHW_WINDOWS in handle_apply_schedule) against the docstring's line. Contradiction when
the canonicalisation sits below.
Null control: the module docstring's "The domain's eighteen services", against the count of
``async_register``/``async_register_admin_service`` calls in async_register_services (reads 18).
"""
import argparse, ast, os, re

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
         "eight": 8, "nine": 9, "ten": 10, "eighteen": 18}
ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
path = os.path.join(a.root, "custom_components/heatpump_optimizer/services.py")
src = open(path, encoding="utf-8").read()
tree = ast.parse(src)
lines = src.splitlines()

# (a)
writers = []
for node in tree.body:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("handle_"):
        if any(isinstance(n, ast.Attribute) and n.attr == "async_update_entry" for n in ast.walk(node)):
            writers.append(node.name)
m = re.search(r"#\s*One of (\w+) services that write to the config entry", src)
stated = WORDS.get(m.group(1).lower()) if m else None
contra_a = int(stated is not None and stated != len(writers))
print(f"# (a) stated={stated} writers={len(writers)} {writers}")
print(f"RESULT config_entry_writers={len(writers)}")

# (b)
mb = re.search(r"hot-water\s+canonicalisation above", src)
doc_line = src.count("\n", 0, mb.start()) + 1 if mb else None
canon_line = None
for node in ast.walk(tree):
    if isinstance(node, ast.AsyncFunctionDef) and node.name == "handle_apply_schedule":
        for n in ast.walk(node):
            if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "format_weekly_windows":
                canon_line = n.lineno
contra_b = int(doc_line is not None and canon_line is not None and canon_line > doc_line)
print(f"# (b) docstring line={doc_line} hot-water canonicalisation line={canon_line}")

# null control
reg = 0
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name == "async_register_services":
        for n in ast.walk(node):
            if isinstance(n, ast.Call):
                f = n.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                reg += name in ("async_register", "async_register_admin_service")
md = re.search(r"The domain's (\w+) services", src)
print(f"RESULT null_registered={reg} null_stated={WORDS.get(md.group(1).lower()) if md else None}")
print(f"RESULT contradictions={contra_a + contra_b}")
