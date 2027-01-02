Fix done: 96d11111bad05732664f53ee36a347b67819d247

Not done: none (all 8 harnesses ran at base f67d358409ef and head 96d11111ba, rc 0; entities, doc_claims, structure whole ran at head, rc 0).
Branch: refs/heads/handoff-wip/r13-ha-rules-e at 96d11111bad05732664f53ee36a347b67819d247 (over 8ef45c567198e4c7623eeb3fdc1b214b400bd2f7; custom_components/ untouched).
Mended (async_setup_services fallback to async_register_services) across the 8 named harnesses under dev/audit/rounds/:
- round4/D6/d6_own_D6-01.py: base/head rc=0/0 services_registered=16 arch_modules_on_disk=159 (logs/base_d6_own_D6-01.log, logs/head_d6_own_D6-01.log)
- round10/D10/leads/bogus_entry_actions.py: base/head rc=0/0 actions_total=16 actions_silent_on_bogus_entry=0 (logs/base_bogus_entry_actions.log, logs/head_bogus_entry_actions.log)
- round10/D10/s1/rules.py: base/head rc=0/0 rules_checked=28 rules_todo=2 (logs/base_rules.log, logs/head_rules.log)
- round10/D6/s1/claims.py: base/head rc=0/0 claims_checked=20 claims_false=5 (logs/base_claims.log, logs/head_claims.log)
- round11/D10/s1/btn_actions.py: base/head rc=0/0 cases=2 silent_refusals=0 (logs/base_btn_actions.log, logs/head_btn_actions.log)
- round11/D10/s1/svc_set_away.py: base/head rc=0/0 cases=6 acknowledged_unparseable=0 (logs/base_svc_set_away.log, logs/head_svc_set_away.log)
- round11/D6/s6/facts.py: base/head rc=0/0 services=16 entity_keys=88 (logs/base_facts.log, logs/head_facts.log)
- round11/D12/s3/surfaces.py --entry: base/head rc=0/0 cells=32 fail_count=1 (base_mended_switch also rc=0; logs/base_surfaces_entry.log, logs/base_mended_switch_surfaces_entry.log, logs/head_surfaces_entry.log)
Whole-tree grep (product, tests, tools, dev): 79 files in TABLE.tsv (2 product untouched, 5 tests + 5 dev already mended, 8 mended here, 59 dev frozen/pre-broken/AST/label); 0 ninth reader.
tests/entities.py: PYTHONPATH=tests/hastub python3 -u tests/entities.py -> rc=0, ALL 3528 ENTITY CHECKS PASSED (logs/head_entities.log)
tests/doc_claims.py: PYTHONPATH=tests/hastub python3 -u tests/doc_claims.py -> rc=0, ALL 502 checks PASSED (logs/head_doc_claims.log)
tests/structure.py: PYTHONPATH=tests/hastub python3 -u tests/structure.py -> rc=0, STRUCTURE RATCHET PASSED (logs/head_structure.log)
Status: done
