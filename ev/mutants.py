M = {
 "M1_sortkey_ignores_record": ("tests/mutation_table.py", 'key=lambda a: (measured(a), hashlib', 'key=lambda a: (False, hashlib'),
 "M2_measured_ignores_old": ("tests/mutation_table.py", 's["old"] == row.get("old") for s in by_anchor[anchor]', 'True for s in by_anchor[anchor]'),
 "M3_record_keeps_dead_rows": ("tests/mutation_table.py", 'if (a, e.get("old")) in live}', 'if True}'),
 "M4_writeset_refuses_record": ("tests/mutation_table.py", 'if path == SURVIVORS_REL and code.strip() == "M":', 'if path == SURVIVORS_REL and code.strip() == "Z":'),
 "M5_pushset_admits_delete": ("tests/mutation_table.py", 'if code == "M" and path == SURVIVORS_REL:', 'if path == SURVIVORS_REL:'),
 "M6_yml_no_stage": (".github/workflows/nightly.yml", 'git add tests/mutation_ledger/killed_by/ tests/mutation_survivors.json', 'git add tests/mutation_ledger/killed_by/'),
 "M7_survived_counts_timeouts": ("tests/mutation_table.py", 'if v == "LIVES"}', 'if v != "SKIP-BUDGET"}'),
 "M8_reapply_rewrites_run": ("tests/mutation_table.py", 'if (anchor, old) in live and anchor not in record:', 'if (anchor, old) in live:'),
 "M9_record_ignores_live_on_add": ("tests/mutation_table.py", 'if (anchor, old) in live and anchor not in record:', 'if anchor not in record:'),
}
import sys, pathlib
name = sys.argv[1]; f, a, b = M[name]
p = pathlib.Path(f); t = p.read_text(); assert t.count(a) == 1, (name, t.count(a)); p.write_text(t.replace(a, b)); print("applied", name)
