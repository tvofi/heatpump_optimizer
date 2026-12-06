RV-D5 schema re-intake, round 11 -- main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692

D5-s1-01 reproduced vote=weaken severity=low -- setup_md_mismatch=3, configuration_md_mismatch=1 (harness and my doc-reading V2 agree; null 0; perturb 3->0)
D5-s1-02 partially-fixed vote=weaken severity=low -- denial half: 0 at main, 1 at baseline (finder harness StopIteration at main, anchor renamed); count half: 5 README sentences state 3 paths over a 5-row table (null 0)
D5-s1-03 reproduced vote=verify severity=low -- missing_pages=1 ('Grid costs', 2 refs); perturb 1->0; null 0; one more seam docs/dashboard-card.md:592 'Hot water options page'
D5-s1-04 reproduced vote=verify severity=low -- refused_rules=3/3 (V2 via the page check: 4/4 over-bound, 0/2 under-bound null); perturb ->0

RETURNED 33da10a000e9a05f3183d96824f9af5368b1c327 refs/heads/handoff/audit-r11-reverify-D5
