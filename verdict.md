Fix review: merge a4e4dee14d649dc7f7c5e0641991eab5e50af449

bus-nonce: 83c85f87755f97aedb954211f5eca9ba
pending-ci: gate

## Evidence

- Round 1 of review (no `--reviewed-head`); scope full. Head reviewed a4e4dee14d649dc7f7c5e0641991eab5e50af449 (`ev/HEAD.txt`), REST `pulls/4246` head equal at read (`ev/pr.txt`). Role contract current: `git diff <merge-base>...origin/main -- dev/governance/roles/` empty.
- Diff (three-dot, `ev/diffstat.txt`): `docs/configuration.md` (+51/-4) and the PR's own row `dev/programme/delivery/4246.md`. No executable line; `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden` untouched (`ev/version_untouched.txt`: 0 diff lines). No claim file moves, so `env_drift.py` has nothing to compare.
- Merge with main: `git merge-tree --write-tree origin/main a4e4dee1` exits 0, tree a5c3161b (`ev/merge_tree.txt`).
- Mutation (step 1): no production line added, so no mutant exists; `vacuous_probe.py` at the head: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Finder's harness (step 2): `repro_echoed_mode.py` exported from b386d08b (sha1 29df849a, matches body), run at the head: `VERDICT mode_alone_decides=yes control_flat=no-rise` rc 0; `--mode-heating`: `VERDICT mode_alone_decides=no control_flat=space-instead` rc 1 (`ev/finder_harness_head.txt`) — equals the body. Not re-run at the base: the diff touches no file the harness imports, so base and head production are byte-identical; flat by construction, as the body states.
- D12 matrix (owner order): not owed — nothing under `custom_components/` or `www/` changes.
- Each documented claim re-derived from production at the head:
  - Vocabulary: `pump_mode._fold` strips case, spaces and punctuation; `_ALIASES` holds the five `MODES[*].options`, `hot water`, `heat + dhw` and the enum keys `HEATDHW`/`COOLDHW`; an unresolved state gives `FULL_CAPABILITY` (`capability`). Correct.
  - "A mode the select does not offer is never written": `pump_arbiter._mode_for` returns a key only where `pump_mode.option_for` finds it in the options, else Heating + DHW if offered, else None. Correct.
  - Ledger echo: `duty_ledger._actual` reads a measured, running step with `dhw_mode` as `dhw`; `_against_plan` gives `no-rise` only when the tank was read at both ends and did not rise (`step_verdict`'s `read and not rose`), else `delivered` for a dhw/both plan; `dhw_min` is from `dhw_s`, the minutes the mode read hot water. Correct.
  - Hold echo: `pump_arbiter.hold` compares `_observed` (the select state) with the write via `_differs`; an echoing select never differs, so no rewrite and no `_not_held` (the repair *The heat pump does not hold a setting the optimizer wrote*, strings.json); a differing state drops the record so it is rewritten. Correct.
  - Climate set-points: `inputs.setpoint_and_unit` reads a climate's `temperature` attribute; `inputs.write_setpoint` sends one `SETPOINT_SERVICES` field and no HVAC mode; no non-entity module reads `hvac_action`/`hvac_mode` of a configured entity. Correct.
  - Cooling left alone with *No cooling circuit* off: matches the existing *A pump in cooling is left alone* paragraph; option labels *Space-heating set-point entity*, *What that set-point entity expects*, *Indoor temperature* present in strings.json.
- Scoped checks at the head (`ev/scoped_checks.txt`): `MODE: SCOPED -- 4 script(s) run, 37 scoped out.`; `tests/doc_claims.py` `ALL 473 checks PASSED`; `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED` (with `PYTHONPATH=tests/hastub:tests:custom_components`); `node tests/md_tables.mjs` swallowed/orphaned/misrendered all 0. `tests/entities.py` cited from CI, not re-run.
- Body figure "no file outside `docs/configuration.md` changed" holds at the authored code head 01f0bad; the head adds `dev/programme/delivery/4246.md`, which the body's `## Head` section states.
- Red checks: `owed-reds` set is `tests / mutation`, `tests / typing`, `validate / validate-hacs`; CI classify at this head in `ev/classify.txt`.
- Forward-carry: part 2 (code, D12 matrix, echo-caveat update) is carried to the group's own roster entry R11-OUTSIDE-DHW-EVIDENCE; packet's carry_audit: `R11-OUTSIDE-DHW-EVIDENCE resolved on origin/handoff/audit-r11-roster`, 1 routed, 0 unrouted.
- Heartbeat: the seat_comms loop was stopped by the session's 30-min background limit at the end of the CI wait; inbox read empty at each checkpoint.
