Fix done: 6b587fdfbd2d2e3cd067600029e980ad5929cdcf

# R13-MESSAGE-PATH

Code: `refs/heads/handoff-wip/r13-message-path` at `6b587fdfbd2d2e3cd067600029e980ad5929cdcf`. Body and title: `BODY.md`, `TITLE.txt` on this ref. No pull request, no comment, nothing pushed elsewhere.

Stacked on `design/r13-message-path` da1a06c1d6, `handoff-wip/r13-notices` e93b801c1f, its finished head, which has main at 4a56951fdb in it and with that the joined repairs. Every edit of `coordinator.py` is in the last commit alone, as asked.

## Decision this job feeds

Whether R13-MESSAGE-PATH may open after v12.0.1. From this side: after R13-SEAM-NOTICES has merged, as this diff stands on its head, and after the D6 seats s6 and s8 are re-cut in `dev/audit/config/scopes.json` (below).

## The brief's points

| point | state |
|---|---|
| `house_cold` said again while it stands | met: after 1 h, then every 12 h; 3, 5 and 15 messages in 24, 48 and 168 h. The first two go through quiet hours, the rest wait for the morning |
| dead pump on a first holiday date, 24 h rule | taken with 36 h: with 24 h healthy weekday absences gave a false alarm in three winters of four; with 36 h every healthy count is that of the run without the rule. Longest 113 h, was 163 h |
| mold guard's moving floor | met: read down to half a degree |
| `issues.standing` | renamed `issues.up_now`. Commit 2 of the approved design names `standing`; the design of R13-ALL-WELL takes that name for its own reader |
| texts in every language, short and true | met, six languages, each text checked for its placeholders and its use |
| coordinator edits alone in the last commit | met |
| no budget raised | met. Four rows fall |

## Live review and second reader

All settled, each with a check that failed first: M1 to M7, the live review's N1, the second reader's B1, B2, N1 to N4, and the released manual step that was still told after its plan had ended.

Left as found, outside this group: after a refused token no update runs, so a pump written by the last plan stays as it was written until somebody signs in. The notice says that no plan is made. The second reader found this by reading; nobody ran it.

The switch for heat pump, hot water and prices is on by default in the new blueprint, also for who had all five old switches off. Left so: the release note says it.

The four places that write a notice past `issues.set_issue` were named by that group's reviewer (legionella's lost switch, `pump_arbiter.py`, `store.py`, the hand-over). Not changed here: their severity comes from their own call, their message from the table all the same.

Left: after a restart a few checks need longer than the three hours an untold end is waited for, `dhw_disinfection_reverted` and `dhw_disinfection_write_failed` until the next disinfection cycle. Their notice leaves Repairs at the restart and comes back with the new evidence, and is then told a second time. The reviewer of R13-SEAM-NOTICES found it; not run here.

The six points of the roster entry are answered in the body.

## Not met

- **Check scopes refuses** (prepr step 3f10): D6 s6 holds 4527 text units and s8 4543, of 4500. s8 stood at exactly 4500 before this change. A re-cut of the seats is the rule's own remedy, and this brief allows none beyond the D5 s2 line. Needed from the lead: the re-cut, or leave to make it.

## Runs on the final tree

| run | result |
|---|---|
| `features.py`, `features_surface.py`, `entities.py`, `features_plan.py`, `features_actuation.py` | pass |
| `finite_boundary.py`, `guard_pins.py`, `ha_contract.py`, `class_ratchet.py`, `doc_claims.py`, `worker_deadlines.py`, `harness_headers.py` | pass |
| `dst_checks.py`, with `HASTUB_TZ=Europe/Stockholm` as the gate sets it | pass |
| typing census under the pinned tools | 0 errors |
| `structure.py`, `closure.py no-copies`, `mutation_table.py --scope changed --max 0` | pass, no raise, no site left |
| `env_drift.py --all` against the merge base, mode drift; `cycle_lane.py` and the other feature, form and lane scripts | pass |
| real Home Assistant 2026.12.0: a start with the nightly lane's own check, and a reload. The other five starts ran before four names were changed | pass |

The scoped gate (`GATE_SCOPE=auto`, 44 scripts) ran whole once, before the last four moves of the predecessor were merged; the last of them brings tests and pins only. Four scripts were red in it, `entities.py`, `guard_pins.py`, `ha_contract.py` and `harness_headers.py`; they are repaired and pass in the table above. Not run again after those moves: `stress.py`, the solver suites (`validate.py`, `edge.py`, `backtest.py`, `optimality.py`, `boost_drift_replay.py`), `arch_score.py` and the two card scripts, which all passed in it.

One site is pinned by `tests/features.py`, all others by `tests/features_surface.py`. Ledger rows of replaced lines were removed.
