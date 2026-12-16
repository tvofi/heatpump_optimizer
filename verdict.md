Design review: approve 7eab89ffce5f8429773a899dd2b2a4ca71885096

Round 2. Reviewed the delta a84b613a84..7eab89ffce (design.md only, +19/-4) against code base 3efca419f5 and upstream Home Assistant 2026.12.2 in /opt/hpo/venv-ha; round-1 settled points (64ae3865bc) carry.

Round-1 point 1 (class-open, services.yaml floor row) is answered:
- design.md:47 gives `ai_task_entity` in services.yaml an entity selector filtered by `domain: ai_task` only, with the feature bit owned by the handler's availability check and upstream's entity check; design.md:45 keeps the feature filter only on the Python-built page selector, built only when availability holds.
- design.md:83 adds the D12 row (services.yaml at floor and typed: every field selector validates; no supported_features string of a domain absent at the floor).
- design.md:118-121 names two checks: a validate_selector contract in tests/ha_contract.py, which tests.yml:2091 runs in the lane that covers both images (floor and current stable, ha_contract.py:64-75), and an offline PR-gate check in tests/entities.py against `module:homeassistant.components.<domain>` keys of tests/ha_floor_names.json (key form present at the base; recorded only through `tests/ha_floor.py record`, whose header states the procedure). Missing key refuses, so the check is fail-closed.
- design.md:107 (null control 5) and :135 make re-adding the feature filter the mutation target, with both runs owed in the body.
The five round-1 fixer notes are folded into section 8 (design.md:154-160) with carry markers.

No new behaviour, seam or file enters with the delta; cost unchanged. No code on the branch, so the round note's vacuous probe has no head to read; the fixer runs it before handoff.

Notes for the fixer (carried, not revise points):
- The entities.py services.yaml check passes with zero supported_features strings in the file at merge; its only proof that it detects is null control 5, so show the refusal run with the filter re-added, not only the green run. Carry: R11-AI-SETUP-ASSISTANT-P3 (item services-yaml-check-proof)

Open decisions: none.
D12 gaps outside scope: none found.
Token count: not reported by this harness.
