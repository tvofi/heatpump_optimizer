STATUS: PASS
JOB: r12-post1500-w3-carry-audit-nzone-and-card
NONCE: 594bba68

Audited all 18 roster carry items (plus design-verdict N1-N3 heading-comment/order notes and omitted commit acab636346) across:
- R12-NZONE-CARD-DOCS (4 carries)
- R12-NZONE-CYCLE-SURFACE (8 carries)
- R12-OWNER-CARD-MODULES (6 carries)

Refs inspected:
- origin/main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
- origin/handoff/r12-batch-e-r2: 91edbd6e72a926e785ec810fee42de9f18f45d11 (no r12-batch-e-r3 ref exists on origin)
- origin/handoff/r12-batch-v-card: d4e38a0b2db4fefe76a3989fa806b545d9709b31 (includes r12-nzone-card-docs-r3 466dd22a9d; blocked per probe/rev-batch-v-card-4ee4cd91)
- origin/handoff/r12-owner-card-modules-r2: d4cde08a3b0efe7c071a2425cf0628ea54dd3e7d (ancestor of origin/main)
- handoff/r12-carry-nzone-card: 528b11f3c8e1e81bd9fa429dd91e72a82d738bb0 (fixes applied on top of 5316ce35843d)

Disposition summary (18 roster carries):
- FIXED on handoff/r12-carry-nzone-card (5):
  - R12-NZONE-CARD-DOCS #1 (#3783 card number/range inputs via n_step_grid.py) and #4 (re-apply 6bf1fbbee7 + 20 claimed drift states)
  - R12-NZONE-CYCLE-SURFACE #4 (DHWScheduleSensor dhw_schedule attribute rows assertion in tests/entities.py)
  - R12-NZONE-CYCLE-SURFACE #5 (bounded layoutArrange above 72 perms + bbox guards for 5, 8, 32 zone groups)
  - R12-NZONE-CYCLE-SURFACE #8 (topology._zone_places omits emitter_share <= 0.0 groups so layout_edges draws no dead pipe)
- ALREADY SHIPPED on origin/main (7):
  - R12-NZONE-CARD-DOCS #3 (tests/card.mjs:1189 sanitization loop, commit a077656d12)
  - R12-NZONE-CYCLE-SURFACE #1 (room_source.py ledger pins 9abf7252, 97963251 killed; da9e8e97 triaged equivalent)
  - R12-OWNER-CARD-MODULES #1 (stretch target stop rule honored in d4cde08a3b, card_clone_copies 45 -> 38)
  - R12-OWNER-CARD-MODULES #3 (M5 N1: WhatIfPanel.html defines saved)
  - R12-OWNER-CARD-MODULES #4 (M5 N2: onField accepts selector lists)
  - R12-OWNER-CARD-MODULES #5 (M5 N3: boost strip, .asst-ask, .asst-apply, [data-scenario-toggle] pinned in tests/card.mjs)
  - R12-OWNER-CARD-MODULES #6 (M5 N4: ruleSites/failing-test-first checks merged via #4935)
- CONDITIONAL / ROUTED to R12-TEXT-* (3):
  - R12-NZONE-CARD-DOCS #2, R12-NZONE-CYCLE-SURFACE #2, R12-OWNER-CARD-MODULES #2 (ADR-R12-049 text rule; no sentence of listed findings altered here; stays with R12-TEXT-* / batch-v-card)
- PARTIAL / IN-FLIGHT or DEFERRED (3):
  - R12-NZONE-CYCLE-SURFACE #3 (design 75477dff notes: _horizon_weather/_day_mean_weather on main; two_floors/P1/P2 in batch-e-r2 and batch-v-card, not yet on origin/main; Part 3 payload/entities unshipped)
  - R12-NZONE-CYCLE-SURFACE #6 (owner D12 matrix zone-group learner rows: unshipped across main, batch-e-r2, batch-v-card; requires dedicated closed-loop solver/benchmark PR)
  - R12-NZONE-CYCLE-SURFACE #7 (Duty 2 docs + ZoneView/ZonesView real-builder shape test: tests/zone_rows.py and docs/architecture.md:504-505 are on batch-v-card only; docs/dashboard-card.md Duty 2 sentences and payload.ZoneView producer builder unshipped; blocked on batch-v-card + cycle-surface Part 3 + R12-NZONE-CONFIG-FLOW)

Additional checks (R12-OWNER-CARD-MODULES design-verdict 7ff69b01 notes + omitted commit):
- N1 (WHY_RUNNING_KW comment removed above whyClock at line 13437): SHIPPED on origin/main.
- N2 (windowFieldsHtml / removeWindowHtml above WhatIfPanel comment at line 17646): SHIPPED on origin/main.
- N3 (picker assign calls host.render() before showNote()): SHIPPED on origin/main.
- Omitted commit acab636346 (static place list in setupSvgHtml house box()): DEFERRED (applies once R12-NZONE-CARD-DOCS / batch-v-card merges topo.groups onto origin/main).

Verification at 528b11f3c8e1e81bd9fa429dd91e72a82d738bb0:
- node tests/card.mjs: exit 0 (ALL CARD CHECKS PASSED)
- node tests/card_drift.mjs origin/main: exit 0 (20 state(s) moved and claimed, 30 identical)
- tools/audit/archscore/metrics/card.py: card_clone_copies=38, card_dead_definitions=0, card_rule_copies=12
- PYTHONPATH=tests/hastub python3 tests/features_surface.py: exit 0 (ALL 1369 FEATURE CHECKS (surface) PASSED)
- PYTHONPATH=tests/hastub python3 tests/structure.py: STRUCTURE RATCHET PASSED
- python3 tests/closure.py no-copies: no test file defines a symbol production also defines
- python3 tests/comment_ratchet.py --base origin/main: long_units_base=1908 long_units_head=1908, OK
- PYTHONPATH=tests/hastub python3 tools/audit/classes/n_step_grid.py --no-card: seams_selectors=0, seams_writes=0, write_sites=10, seams_total=0
- Card input step check via n_step_grid.card_inputs(): wi-temp=0.1 (21.3 OK), wi-dhw-min=0.1 (45.3 OK), wi-quiet-frac=0.01 (0.62 OK), wi-wood-liters=1 (unbound), sp-setpoint=any (21.3 OK)
- layoutArrange benchmark: 2-3-5 columns 606 ms (base) -> 12 ms (head); 5/8/32 zone groups 11/8/185 ms (head)
- python3 -m py_compile topology.py tests/entities.py tests/features_surface.py: exit 0
- Isolated DHWScheduleSensor rows probe: exit 0 (exact match)
- Isolated topology.layout_edges unheated probe across all 5 layouts: exit 0
- python3 -I tools/audit/seat/ref_privacy.py guard --strict: exit 0
- Scope notes: Playwright Chromium unavailable here so n_step_grid surface C was verified analytically from card_inputs(); full tests/entities.py timed out at 360 s (rc 124) after completing past the new assertion block, so the exact assertion was verified standalone and by py_compile; full CI owns tests/entities.py and browser suites.
- python3 tools/pr/ci_predict.py --base origin/main: no closures, fast, governance or instrument red predicted; 1 warning: added unpinned site topology.py:944 CMP_BOUND (`group.emitter_share > 0.0`, killed by the new unheated-group check in tests/features_surface.py when mutated to `>= 0.0`).
