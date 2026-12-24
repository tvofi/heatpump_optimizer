"""Reviewer's driver: tests/entities.py's own "no migrated module reads a key off a mapping" census,
its definitions executed alone, on each ref given. Run from a clone: python3 entry_config_barrier.py <ref>...
"""
import ast, os, re, subprocess, sys
PKG = "custom_components/heatpump_optimizer/"
sh = lambda *a: subprocess.check_output(["git", *a], text=True)
for ref in sys.argv[1:]:
    src = sh("show", f"{ref}:tests/entities.py")
    names = [p for p in sh("ls-tree", "--name-only", ref, PKG).split() if p.endswith(".py")]
    ns = {"ast": ast, "re": re, "_P2_SOURCES": {os.path.basename(p): sh("show", f"{ref}:{p}") for p in names}}
    for node in ast.parse(src).body:
        t = node.targets[0] if isinstance(node, ast.Assign) else None
        t = t.value if isinstance(t, ast.Subscript) else t
        name = getattr(node, "name", None) or getattr(t, "id", "")
        if name == "_p2_conf" or name.startswith("_EC_") or name in (
                "_ec_mapping_reads", "_ec_hits", "_ec_stray", "_ec_stale", "_ec_unclassified", "_ec_residual_stale"):
            exec(compile(ast.Module([node], []), "entities", "exec"), ns)
    bad = {k: ns[k] for k in ("_ec_stray", "_ec_stale", "_ec_unclassified", "_ec_residual_stale")}
    sites = [h for h in ns["_ec_hits"] if h[0] == "entry_config.py"]
    print(f"RESULT entry_config_barrier {ref[:12]} {'FAILS' if any(bad.values()) else 'passes'} {bad} entry_config_reads={sites}")
