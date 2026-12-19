STATUS: FINAL

# D10 verifier, lens 3 of 3 (V3 reach and class), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Started 2026-12-19T17:04Z. Input: 22 findings from r12pre/find/D10-k1 (11), -k2 (9), -k3 (2). Security/privacy findings dropped: 0.

## Method
- Each slice was verified in its own detached worktree at the baseline (k1 also used a second worktree for perturbations), with PYTHONPATH=tests/hastub and OMP/OPENBLAS threads at 1. load1 0.38-1.13, thread_factor 1.000.
- Every harness and its stated perturbation was re-run (both readings are in verdicts.jsonl), as was the null control where one was stated. Each perturbation was reverted afterwards with `git checkout -- .`.
- Real-HA reach was checked against the Home Assistant 2025.6.0 wheel (the hacs.json floor), read as source, and against the live quality-scale rule pages. developers.home-assistant.io/.../rules/<rule> now redirects (301) to contributors.home-assistant.io/core/quality-scale/<rule>/.
- Each finding's seam rule was checked against an independent grep/AST enumeration.

## Verdicts: 21 confirm, 1 refute, 0 void
| id | verdict | sev finder -> lens3 | class | lens-3 note |
|---|---|---|---|---|
| D10-k1-1 | confirm | low -> low | hygiene | AST scan agrees, 2 sites |
| D10-k1-2 | confirm | low -> low | hygiene | no runtime effect; pylint claim loose (check keys on the name async_setup_services) |
| D10-k1-3 | confirm | low -> low | hygiene | property scoped to hass.data; module WeakKeyDictionaries not enumerated |
| D10-k1-4 | confirm | medium -> medium | bug | independent no-stub reachability check reproduces; other WeakKeyDictionaries not driven |
| D10-k1-5 | confirm | low -> low | bug | rule text covers setup flows only; a rule extension |
| D10-k1-6 | confirm | medium -> medium | bug | real setup-retry loop; rule's "connect to a device or service" fits only loosely |
| D10-k1-7 | confirm | low -> low | hygiene | real HA logs ConfigEntryNotReady at DEBUG only (config_entries.py:801); the integration's ERROR repeats each retry |
| D10-k1-8 | confirm | low -> low | hygiene | placement only |
| D10-k1-9 | confirm | low -> low | hygiene | interval is also the MPC re-plan cadence |
| D10-k1-10 | **refute** | low | hygiene | moves 4->0, so not void; the rule binds a device/service the integration reaches, not another integration's entity read via hass.states |
| D10-k1-11 | confirm | low -> low | hygiene | fix needs a registry migration |
| D10-k2-1 | confirm | low -> low | hygiene | cosmetic; user can rename |
| D10-k2-2 | confirm | medium -> medium | bug | persistent issue reloads at startup (issue_registry.py:263); no delete path |
| D10-k2-3 | confirm | low -> low | hygiene | lexical seam rule misses dhw_legionella_above_setpoint |
| D10-k2-4 | confirm | low -> low | bug | HA writes bare Infinity (diagnostics/__init__.py:217, allow_nan default); adjacent attribute free_headroom_threshold_kw |
| D10-k2-5 | confirm | low -> low | hygiene | TEMPERATURE_DELTA absent at the 2025.6.0 floor: the gap and the fix are real only on later HA |
| D10-k2-6 | confirm | low -> low | hygiene | 'unknown' is HA's sentinel (about 4 raw keys visible); the ENUM fix must use slug options |
| D10-k2-7 | confirm | low -> low | hygiene | seam regex cut to the three sites; category choice is judgement |
| D10-k2-8 | confirm | low -> low | hygiene | rule quote paraphrased; substance real |
| D10-k2-9 | confirm | low -> low | hygiene | switches partly in prose; sensor states undocumented |
| D10-k3-1 | confirm | low -> low | hygiene | seam rule a lower bound (independent census up to 69 params + 4 attributes) |
| D10-k3-2 | confirm | low -> low | hygiene | scipy-stubs vs types- naming acceptance by hassfest unchecked |

No severity changes are proposed. Class differs from the finder's provisional class only where the finder left it unset.

## Not done
- The frontend (icon and state-translation precedence) is not in the core wheel, so it was not checked.
- hassfest's stub-name acceptance was not checked.
