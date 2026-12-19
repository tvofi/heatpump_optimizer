STATUS: FINAL

# R12 pre-intake — D15, slice 1 of 3 (seat s1: steps M1, M2, M3, M4)

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktree).
Slice rule: `scopes.json` gives D15 `seats` [s1, s2, s3]; k=1 owns index 0 = `s1`, steps M1–M4 over files `**`.

## Universe
- Enumerator: `python3 tools/audit/enumerate.py d15-installs` → `universe=1 examined=0`
  (`install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7`).
- `not_reached`: `install-1` — the bundle file is not in the tree and no real bundle was
  supplied to this run (task names no path; `/mnt/user-data/uploads` and `/mnt/attach` empty;
  filesystem search found no diagnostics download). Per D15.md: *a round with no real bundle
  reports 0 of those lines, no finding; a synthetic-only anomaly is a lead.*

## Findings
0 (`findings.jsonl` is empty). DX0-owner-only count: 0.

## Null control — M1–M4 on the synthetic bundle
Bundle: `PYTHONPATH=tests/hastub python3 tools/replay/dbg_bundle_gen.py --out <tmp>` (7 days).
Harness: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round10/D15/s1/intake.py --bundle <tmp>/bundle.json`.

Held (non-findings on the synthetic arm):
- M2 `leak_probe_controls_green=46/46`; `bundle_credential_key_violations=0`; planted arm `planted_arm_violations=2` (control moves).
- M3 `tools/replay/debug_ingest.py --bundle`: `stages_ok=16/16`, `smoke_verdict=pass`, `accuracy_bias_delta=0.0`;
  perturbation `--corrupt accuracy` → `FAIL: bias-rederived`, `stages_ok=15/16`, `smoke_verdict=fail` (check is not vacuous).
  intake.py: `ingest_fails_wrapped=0`, `ingest_fails_unwrapped=0`, `replay_half_present=1`.
- M4 `store_docs=7`, `store_sanitize_dirty=0`, `store_off_domain_fields=0`, `store_refused_version=0`.
- M1: synthetic rows carry no restart gaps to attribute; version seam not exercisable without a real bundle.

## Leads (synthetic-only; not findings, no harness owed)
1. **M2, `tools/replay/export.py:violations` vs `tools/replay/dbg_bundle_gen.py`.** The generator's own
   bundle fails the privacy check D15.M2 requires to pass: `bundle_violations=137`
   (`text outside the allowlist` 109, `address-like token` 28; by section: `trace` 64,
   `payload_snapshots` 58, `manifest.replay_verdict.results.agreement` 13, `manifest.trace.arbiter` 1,
   `manifest.integration_version` 1). The bundle is synthetic and carries no personal data, so
   either the checker's allowlist/address rule over-fires on tool-generated text or the whole-bundle
   application in the round-10 harness is wider than the gate's intent (brief: stage 2 on the replay
   half). Either way M2 cannot pass on the null control as written. Owner seat: D15 s1 / replay tools.
2. **M3, `debug_ingest.py` stage 5/6** report `unfinished` on the synthetic bundle
   (`trace-arbiter` absent, `sweep-levels` no sweep on record): the null control does not exercise
   those two checks.
3. **M3 stage 4 window shape:** intake.py reads `tail_rows=192 distinct_samples_in_tail=1`
   (`bias_delta_by_t=None`) on the synthetic bundle — the tail rows repeat one sample, so the
   by-t re-derivation is vacuous on the null control.

## Coverage gaps
- All four steps on `install-1`: no real bundle available (reason above).
- `tests/replay.py` full run exceeded its 300 s timeout here; the LEAK_PROBES control count above
  comes from intake.py's call of the same probes.
