# M5's findings, the orphan of M6, the coverage rows and the tables (exec'd by report_data.py's reader).
M5 = lambda k: v("m5_report", k).split()[0]
FINDINGS += [
 finding(10, "M5", "No test reads room source B: its three sensors can be swapped with A's unnoticed", "medium",
  "room_source._read_slot_b is entered by none of the 34 test scripts traced; with it replaced by slot A's reader every section that steps a room source stays green, so a wrong key there would feed room B's heat from room A's sensors silently.",
  "_read_slot_a and _read_slot_b are copies that differ only in three CONF_ROOM_SOURCE_A/B keys, and the tests drive slot A alone. It is the only function of the package with a body that no script enters, beside protocol stubs, overloads, one __repr__ and the orphan of D7-s3-11.",
  "m5_slot_b.py", " features_inputs", ("m5_slot_b_features_inputs", "slot_b_reads"), "calls of slot B's reader", "room_source:_read_slot_b", "one configured slot B is stepped after the sections (--perturb, run on features_actuation)", "up", v("m5_slot_b_p", "slot_b_reads"),
  "calls of _read_slot_b while the script's room-source sections run, with it replaced by _read_slot_a (slot A's reader gets 16)", "each slot of a per-slot setting is driven by a test that would see another slot's key",
  "trace every tests/*.py with " + R + "m5_spans.py trace SCRIPT DIR, then python3 " + R + "m5_plan.py DIR none report | grep NEVER-ENTERED", "bug", "I1", [P + "room_source.py", "tests/features_inputs.py"], "One _read_slot that takes the slot's keys from a table, and the slot A checks run over both slots."),
 finding(11, "M6", "learning_freeze.space_evidence is dead and the ratchet counts it live", "low",
  "One module-level function of the package, learning_freeze.space_evidence, has no caller, while tests/structure.py's dead_top_level_symbols reads 0.",
  "ThermalLearning.space_evidence took its place and passes the store's capacity, which the dead copy does not, so a caller of the old one would judge a combi store by the 200-litre threshold. The ratchet resolves by bare name, so the eleven uses of the method keep the function alive; tests/entities.py lists it as a deciding seam.",
  "m6_orphans.py", "", ("m6_orphans", "orphan_functions"), "module-level functions no load resolves to", "learning_freeze:space_evidence", "each orphan is imported by another module, in memory (--perturb)", "to_zero", v("m6_orphans_p", "orphan_functions"),
  "top-level functions with no own-module name load, no from-import and no attribute load on their module, lazy loads included", "a function is live only when a load resolves to it",
  "PYTHONPATH=tests/hastub python3 " + R + "m6_orphans.py", "hygiene", "N-structure-blind", [P + "learning_freeze.py", P + "thermal_learning.py", "tests/structure.py", "tests/entities.py"], "Delete the function and its row in tests/entities.py; resolve top-level symbols by module in the ratchet."),
]
FINDINGS.sort(key=lambda f: f["id"])
NON += [
 NF("every module has a pinning test: the deletion of at least one of its functions turns a check red (schema_lib.py holds no function)", "python3 " + R + "m5_plan.py TRACES 'RESULTS*' report", M5("modules_without_a_pinning_test") + " of 160 without one"),
 NF("every function a script enters is pinned but one, lockstep._Lane._run, whose deletion hangs the script in each of the 24 chunks tried (a thread that never answers), so a gate sees it as a timeout", "python3 " + R + "m5_plan.py TRACES 'RESULTS*' report", M5("pinned") + " of " + M5("entered") + " entered functions pinned (per function: out/m5_verdicts.tsv)"),
 NF("the null child, which deletes nothing, stays green (the exception is the section on the solve worker, which the forked child restarts)", "python3 " + R + "m5_plan.py TRACES 'RESULTS*' report", M5("null_not_green") + " of " + M5("null_children")),
 NF("tests/dst_checks.py's eight reds under a bare run are the missing HASTUB_TZ, which its header asks for", "HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests:tests/hastub python3 tests/dst_checks.py", "162 of 162 pass"),
]
row = lambda s, enum, n, red, ev: {"step": "D7." + s, "enumerator": enum, "universe": n, "examined": n, "not_reached": [], "redispatched": [{"item": r, "state": "examined"} for r in red], "evidence": ev}
SC = "python3 tools/audit/check_scopes.py --repo $REPO --ref %s --seat D7-s3" % SHA
COVERAGE = [
 row("M5", SC, 160, ["C1", "C2"], "34 scripts traced by function entry; every entered function deleted in at least one chunk that enters it, %s pinned. Of item C1's functions %s are pinned now, %s stay open and the rest are gone from the tree; the 18 C2 names were not in the task, so all functions of the seven groups' modules were driven. Docs and owner: m5_owner.py." % (M5("pinned"), v("m5_carried", "carried_pinned").split()[0], v("m5_carried", "carried_open").split()[0])),
 row("M6", SC, 160, ["C3"], "m6_dead.py and m6_orphans.py read all 160 modules; m6_sentinel.py and m6_params.py run what they list."),
 row("M8", ENUM, int(len(open(H + "/out/m8_enumerate.txt").read().splitlines())), ["C4"], "Every candidate read; the 49 numeric service fields, the card's rules and the Python pairs were then driven with the same probes (m8_ranges.py, m8_card.mjs, m8_rules.py)."),
 row("M9", "python3 " + R + "m9_enumerate.py", 158, ["C5"], "One verdict each in m9_ledger.py; the 24 branches a golden plan reaches were measured, the 11 ever true ablated one by one (m9_ablation.jsonl)."),
]
UNFINISHED = []
TABLES = "\n".join(["### " + n + "\n\n```\n" + "\n".join(l.rstrip()[:200] for l in open(H + "/out/" + f + ".txt", encoding="utf-8") if l.startswith("RESULT")) + "\n```\n" for n, f in
    (("M5", "m5_report"), ("M5, carried item C1", "m5_carried"), ("M5, defrost", "m5_defrost"), ("M5, owners", "m5_owner"), ("M6", "m6_dead"), ("M6, sentinel", "m6_sentinel"), ("M6, parameters", "m6_params"), ("M6, orphans", "m6_orphans"),
     ("M8, ranges", "m8_ranges"), ("M8, card", "m8_card"), ("M8, rules", "m8_rules"), ("M9, ledger", "m9_ledger"), ("M9, worth", "m9_worth"))])
