import pathlib, subprocess, sys
p = pathlib.Path("tests/mutation_table.py"); orig = p.read_text()
M = [("head_moved_none", '    now = _rev(ROOT, "HEAD")\n    return now if now != start else None', "    return None"),
     ("intersect_pass", "            allow = [s for s in allow if s in gate]", "            pass"),
     ("run_to_skip", '                                      closure.base_closures(args.base))["run"])', '                                      closure.base_closures(args.base))["skip"])'),
     ("if_moved_off", "        moved = head_moved(pin_head)\n        if moved:", "        moved = head_moved(pin_head)\n        if False:"),
     ("refused_return_del", "                  f\"written, rerun at the new head\")\n            return 2", "                  f\"written, rerun at the new head\")\n            pass"),
     ("scope_guard_off", '        if args.scope == "changed":\n            import closure', '        if False:  # if args.scope == "changed":\n            import closure')]
for name, old, new in M:
    assert orig.count(old) == 1, name
    p.write_text(orig.replace(old, new))
    r = subprocess.run([sys.executable, sys.argv[1], "."], capture_output=True, text=True)
    print(("KILLED " if r.returncode else "SURVIVED ") + name, r.stdout.replace("\n", "; "))
p.write_text(orig)
