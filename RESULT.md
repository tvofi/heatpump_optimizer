status: done (inventory + proposed repairs only; no product/doc source files modified)
not done: repairs are proposed in REPAIRS.md, not applied (read-only inventory task); 49 unverified external/historical claims left unverified; 134 excluded rows (SECURITY.md, diagnostics/privacy boundaries, PRICE-SOURCES, SENSOR-PLACEMENT) skipped; de/fi/nb/da outside en+sv scope (topology.py lines noted only); mermaid-setup-flow PNGs not regenerated.
base: 2f84075bd919e20df1bef111db879414b2e34b6d | roster: origin/handoff/audit-r13-roster (846b108c502ce26066e30a9cbcf82dbbab1ab9b3)
totals: 2120 rows | true=1670 false=27 stale=8 mismatch=232 unverified=49 excluded=134
R13-TEXT-DOCS: 856 rows | true=689 false=16 stale=6 mismatch=66 unverified=21 excluded=58
R12-TEXT-product-strings: 1264 rows | true=981 false=11 stale=2 mismatch=166 unverified=28 excluded=76
parity: strings.json == translations/en.json (2229 keys); sv.json == 2229 keys, 0 missing/extra, 0 placeholder diffs, 1121 clean simple labels summarized
already repaired on base: docs/configuration.md:1235,1241,1297 (unmeasured), en/sv.json:1784 (pump_duty_mode), en/sv.json:85,983 (#4450 max_temperature)
top false docs: README.md:68,400,432,792; docs/setup.md:189,252; docs/configuration.md:2176; docs/how-it-works.md:487; docs/heat-curve.md:291; docs/dashboard-card.md:829; docs/automations.md:18,21,58; charge_ev_from_grid_headroom.yaml:8; RELEASE_NOTES.md:1273
top false strings/py: en/sv.json:369,1249,2000,2001,2682; en.json:2193/sv.json:2189; sv.json:3688,3692; topology.py:801,158 (+de/fi/nb/da)
top sv typos/terms: lovtkalendern (sv:1073,1088-1094), Tvad/tvad (sv:1226,2405), Optimerare aktiv (sv:2841), nattläge-schema (sv:1902,2078,2869,2893), natt råd (sv:3271), prisfeedens (sv:3696), 1.0 dot (sv:65,177,461,481,1961,2056,2196,2248)
command: python3 check_docs_and_sv.py . -> rc=0 log=logs/check_docs_and_sv.log
command: python3 check_refs_and_services.py . -> rc=0 log=logs/check_refs_and_services.log (gh_broken_links=0)
command: bash verify_key_findings.sh -> rc=0 log=logs/verify_key_findings.log
command: bash verify_extra.sh -> rc=0 log=logs/verify_extra.log
command: python3 build_deliverables.py -> rc=0 log=logs/build_deliverables.log
deliverables: RESULT.md, BODY.md, TITLE.txt, INVENTORY.tsv, REPAIRS.md, logs/
