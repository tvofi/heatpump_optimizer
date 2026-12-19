STATUS: FINAL

# R12 pre-intake finder, D10 slice k3 of 3 (seat s3: platinum tier, steps M1+M2)

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree, PYTHONPATH=tests/hastub.

## Slice and coverage
- Slice rule: scopes.json D10 has a `seats` list (s1, s2, s3); k=3 owns index 2 = s3.
- Enumerator: `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D10-s3`
  -> universe=150 cells (files x {platinum} x M1+M2; 128 are .py). examined=150, not_reached=0.
- Platinum rules on HA's current tiers list (`docs/core/integration-quality-scale/_includes/tiers.json`,
  developers.home-assistant master): async-dependency, inject-websession, strict-typing. All three
  have a row in quality_scale.yaml under `# Platinum` (Q1 row-presence: 3/3).
- Each rule was checked over all 128 .py files by AST (harnesses walk every file); the 22 non-.py
  cells (brand PNGs, json, yaml, translations) carry no code a platinum rule reaches and were
  examined by listing only.

## Findings: 2 (findings.jsonl)
- D10-k3-1 (low, hygiene): 16 config-entry parameters typed Any; register comment's "none bare"
  holds only because its census counts the bare name ConfigEntry. entry_any 16 -> 15 under perturbation.
- D10-k3-2 (low, hygiene): strict-typing row is todo (Q1 fails), and its stated cause omits scipy,
  the second untyped requirement. untyped_requirements 2 -> 1 under perturbation.

## Non-findings examined (held)
- inject-websession (done): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D10/websession.py`
  -> own_sessions=0, shared_session_calls=3 (config_flow.py:427, coordinator.py:6774 feeding
  price_model._tibber_post, open_meteo.py:347), foreign_imports=0. Perturbation (open_meteo uses
  aiohttp.ClientSession()) -> own_sessions=1, shared_session_calls=2: the harness moves.
- async-dependency (done): the three requirements (numpy, scipy, threadpoolctl) perform no I/O;
  the integration's own HTTP is aiohttp on HA's shared session. Blocking-I/O grep (open, read_text,
  time.sleep, subprocess, os.path/shutil) over all .py: services.py:463 reads en.json at import
  (outside the loop), debugger.py:238 `_read_stores` is executor-only, coordinator subprocess worker
  is driven through hass.async_add_executor_job (coordinator.py:2194). Lead, not a finding: per the
  rule page's exception ("dependencies do not perform any I/O, this rule does not apply") the row
  could read `exempt` with that reason; `done` does not fail Q1.
- strict-typing, other halves: py.typed present; doc_claims coordinator census holds.
- mypy --strict (stub on MYPYPATH, provisional, stub-confounded; M3 count is seat s1's):
  700 errors in 63 files (597 in integration files: 308 no-untyped-call, 175 attr-defined, 52 misc,
  19 untyped-decorator, 15 no-any-return, ...). Most trace to the untyped tests/hastub, so no count
  is claimed as a finding here.

## Security/privacy
DX0 matters found: 0.

## Coverage gaps
None in the slice. Not measured: mypy against a real homeassistant install (not installed; the
stub confounds the count), which belongs to seat s1's M3.

## Harnesses
dev/audit/rounds/round12/D10/{entry_any.py,req_typed.py,websession.py}, run from the repo root at the baseline.
