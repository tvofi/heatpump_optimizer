STATUS: FINAL
# R12 pre-intake — D15, slice 3 of 3 (seat s3: steps M7, M8, M9)

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, in a detached worktree. Slice rule: `dev/audit/config/scopes.json` D15 `seats` = [s1, s2, s3]; index 2 (2 mod 3 = k-1 = 2) = s3, cells `files: ** x steps M7, M8, M9`.

## Universe
- `python3 tools/audit/enumerate.py d15-installs` → `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` (rc 0). **universe=1 examined=0** on the real bundle.
- No real diagnostics bundle was named in this task or present on the box (`/mnt/attach` empty; the install-1 bundle is not tracked). By D15.md: *a round with no real bundle reports 0 of those lines, no finding; a synthetic-only anomaly is a lead.*
- **Findings: 0.** `findings.jsonl` is empty. DX0 count: 0.

## Null control (synthetic bundle), every owned step run on it
Bundle: `PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 1 --out <tmp>` (hpo-debug/2, 48 cycles, 1440 trace minutes). Precondition `tools/replay/debug_ingest.py --bundle B`: `stages_ok=16/16 unfinished=2 smoke_verdict=pass`; stage-4 bias store=rows=deque=-0.184 (shared 47/47).

| step | command | result (universe / examined on synthetic) |
|---|---|---|
| M7 row scan | ad-hoc scan of `cycle_rows` / `payload_snapshots` (solve_failures, solve_wall_ms vs 3x median, weather_stale_h>3, input_health, prices_rows<12, action_mode vs heat_pump_on, wall < payload solve time) | 48/48 rows: solve_failure_rows=0, stale_weather=0, input_health_not_ok=0, short_price=0, action_vs_onflag_mismatch=0, wall_lt_payload=0; wall median 281.6 ms, max 1062.8 ms, outliers_gt3x=3 (synthetic; lead L1) |
| M8 anomaly to seam | `tools/replay/debug_replay.py --bundle B` and `--start 2026-01-15T03:00:00+00:00 --end 2026-01-15T04:00:00+00:00` (window of the first wall outlier) | full: cycles=48, finite/unit/no_default/agreement/cycle offenders all 0, smoke pass; window: cycles=2, all offenders 0, pass. No step-7 anomaly on a real bundle to map to `tests/seam_map.json` |
| M9 same-information oracle | `tools/audit/regret_oracle.py installs` ; `--bundle syn=B` ; `--self-test` | installs: `install-1 … not read: no --bundle`, `RESULT read=regret-installs universe=1 examined=0 value=NO-READ`; synthetic label refused (`--bundle names no install of d15-installs: syn`, by design); `SELF-TEST passed (64 arms)` |

## Non-findings (held, with the number)
- M7 on synthetic: all row checks 0 offenders except the wall-time spread above (48 rows).
- M8 replay judges: 0 offenders over 48 cycles and over the 2-cycle outlier window.
- M9 oracle self-test: 64/64 arms pass; `C_same` prints NO-READ per install-day as D15 step 9 requires.

## Leads (synthetic-only; not findings, no harness)
- L1 — owner D15 next round with a real bundle / generator: `tools/replay/dbg_bundle_gen.py` emits 3 of 48 `solve_wall_ms` > 3x median (1062.8 ms max, at 03:30, 15:30, 22:30Z); a real-bundle M7 should check whether such spikes occur live and map them via M8.
- L2 — owner D1 / replay seeding: `debug_replay.py` logs `heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-15T22:00 is ahead of the clock; bounded to 2026-01-14 23:00` — the replay seeds the end-of-window store at window start; bounded, judges pass, but a replay that starts from a future-dated store state may mask a slab-state staleness defect.
- L3 — owner D15/D3 generator coverage: synthetic bundle leaves `trace-arbiter` (no arbitration pass) and `sweep-levels` (no sweep) unfinished in `debug_ingest.py`, so those checks are never exercised by the null control.

## Coverage gaps
- M7, M8, M9 on the real install-1 bundle: **not_reached** — bundle not available to this seat (none named in the task, none on the box). Redispatch with the bundle path.
