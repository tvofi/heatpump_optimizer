VERDICT: INCOMPLETE

head=288372e6d031e50dd937cf6cffcc929be2e08acd
base=origin/main at bb113e71a625d0147772f1ef50977e09192b802e (set by update-ref, no fetch after)
main=bb113e71a625d0147772f1ef50977e09192b802e
tree=cd664a75980c063837c8c495be74234973dedb1b
python (typing venv): 3.14.7
numpy (ci venv): 2.5.5

Planned commands, each with its rc or NOT RUN:
- setup-typing: rc=0
- setup-ci: rc=0
- typing: rc=0
- mutation: rc=1
- ratchet: rc=2
- ratchet-selftest: rc=NOT RUN

Commands as run (tests.yml's flags and environment):
- setup-typing: venv-typing pip install --require-hashes --no-deps --build-constraint tests/requirements-build.txt -r tests/requirements-typing.txt
- setup-ci: venv-ci pip install --require-hashes --build-constraint tests/requirements-build.txt -r tests/requirements-ci.txt (python 3.13)
- typing: venv-typing/bin/python tests/typing_ruler.py --mypy --emit typing-census.json (no PYTHONPATH, as tests.yml)
- mutation: PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --max 10 --jobs 3 --budget-minutes 120 (no fetch step; origin/main set above)
- ratchet: PYTHONPATH=tests/hastub python3 tests/ci_ratchet.py (no arguments, as the brief names it)
- ratchet-selftest: python3 -I tests/ci_ratchet.py --self-test

## mutation: failing lines and log tail
    | --- last 40 lines of mutation.log ---
    |     ADDED UNPINNED custom_components/heatpump_optimizer/presets.py:182 RETURN_DEL: return round(max(0.1, _EMITTER_RADIATOR_LOOP_MASS_PER_M2 * _loop_area_m2
    |     ADDED UNPINNED custom_components/heatpump_optimizer/presets.py:231 GUARD_OFF: if preset.lower_emitter == EMITTER_FLOOR:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:60 CMP_BOUND: fed = not params.zone_groups and not (params.two_zone_enabled and params
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:63 CMP_BOUND: and params.slab_thermal_mass <= presets.radiator_loop_mass(house))
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:64 RETURN_DEL: return math.inf if radiators else SLAB_SEED_MAX_ABOVE_ROOM_K
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:69 RETURN_DEL: return loop_stopped(reader), above_room_limit(config, params)
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:74 CMP_BOUND: return return_c - room_c > limit_k
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:74 RETURN_DEL: return return_c - room_c > limit_k
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:100 GUARD_OFF: if hot_water_run(signals):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:102 GUARD_OFF: if defrost_interval(signals.defrosting):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:104 GUARD_OFF: if stopped:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:115 GUARD_OFF: if above_room(return_c, room_c, limit_k):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:117 RETURN_DEL: return set_aside(signals, stopped)
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:127 BOOLOP: if return_c is not None and refusal(return_c, state.room_temperature, si
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:127 GUARD_OFF: if return_c is not None and refusal(return_c, state.room_temperature, si
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:141 BOOLOP: high = value is not None and above_room(value, room_c, limit_k)
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:142 GUARD_OFF: if value is None or set_aside(signals, stopped) is None:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:152 BOOLOP: return value is not None and refusal(value, room_c, signals, stopped, li
    |     ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:152 RETURN_DEL: return value is not None and refusal(value, room_c, signals, stopped, li
    | MUTATION TABLE REFUSED -- 432 unpinned site(s) against 409 at the ratchet base bb113e71a625d0147772f1ef50977e09192b802e, 28 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base origin/main` records every one a driver kills.
    |     custom_components/heatpump_optimizer/__init__.py:157 GUARD_OFF: if payload is None or stamped_at is None:
    |     custom_components/heatpump_optimizer/__init__.py:166 CMP_BOUND: if age_min > interval_minutes:
    |     custom_components/heatpump_optimizer/accuracy.py:128 GUARD_OFF: if not raw:
    |     custom_components/heatpump_optimizer/accuracy.py:167 CONST: LEAD_SIGMA_ALPHA = 0.05
    |     custom_components/heatpump_optimizer/accuracy.py:259 GUARD_OFF: if not np.isfinite(predicted_temp):
    |     custom_components/heatpump_optimizer/accuracy.py:282 GUARD_OFF: if not np.isfinite(actual_temp):
    |     custom_components/heatpump_optimizer/accuracy.py:290 GUARD_OFF: if not np.isfinite(predicted):
    |     custom_components/heatpump_optimizer/accuracy.py:296 CMP_BOUND: if age_h <= window:
    |     custom_components/heatpump_optimizer/accuracy.py:350 CMP_BOUND: or distance < best[0] - 1e-12
    |     custom_components/heatpump_optimizer/accuracy.py:351 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    |     custom_components/heatpump_optimizer/accuracy.py:351 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    |     custom_components/heatpump_optimizer/accuracy.py:392 CMP_BOUND: usable = pred > 0.05
    |     custom_components/heatpump_optimizer/accuracy.py:400 GUARD_OFF: if pred.size == 0:
    |     custom_components/heatpump_optimizer/accuracy.py:404 CMP_BOUND: if abs(total_act) < 1e-6:
    |     custom_components/heatpump_optimizer/accuracy.py:445 CMP_BOUND: if self.lead_counts.get(lead, 0) > 0
    |     custom_components/heatpump_optimizer/accuracy.py:683 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    |     custom_components/heatpump_optimizer/accuracy.py:683 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    |     custom_components/heatpump_optimizer/away.py:42 GUARD_OFF: if TYPE_CHECKING:
    |     custom_components/heatpump_optimizer/away.py:63 CONST: RECOVERY_MARGIN_HOURS = 1.0
    |     custom_components/heatpump_optimizer/away.py:66 CONST: MAX_RECOVERY_HOURS = 24.0

## ratchet: failing lines and log tail
    | --- last 40 lines of ratchet.log ---
    |                   printed beside its recorded reference on every push and
    |                   never graded, so its growth never fails the job. Four
    |                   redefinitions (#2839..#3228) did not stop it reading the
    |                   hosted runners' draw; its band row is deleted with it. The
    |                   recorded value stays the reference orchestrator_tick.py's
    |                   ETA check reads.
    | 
    | WHAT IS DELIBERATELY NOT HERE, so nobody re-adds it wrongly:
    | 
    |   * a scoped-FRACTION ratchet. Measured before refusing it: 33 of the last
    |     60 merges are full-case BY DESIGN (gate files, closures.json, unscoped
    |     docs each force MODE: FULL -- CLAUDE.md rule 1's push-forces-full is the
    |     same defensive pattern), so a full-share ratchet would refuse legitimate
    |     merges the day two gate-file PRs land in one window. The flapping-gate
    |     and perverse-incentive pitfalls every ratchet source warns about. The
    |     per-event absolute counts above are the honest form.
    |   * complexity. tests/structure_budgets.json already ratchets max_cc,
    |     functions_cc_over_* and the rest, one-way; a second file with the same
    |     metric would be a duplicate owner. Pylint --fail-under, xenon and
    |     pitest/Stryker thresholds are the same pattern with one owner each.
    | 
    | Usage (the ci-ratchet job; stdlib only besides the archscore import):
    | 
    |     python3 tests/ci_ratchet.py --metrics-dir DIR [--runs-json FILE]
    |     python3 tests/ci_ratchet.py --metrics-dir DIR --runs-json FILE         --record "reason"
    |     python3 tests/ci_ratchet.py --gather --metrics-dir DIR   # the job's fetch
    |     python3 tests/ci_ratchet.py --gather-runs FILE [--window N]  # its runs.json
    |     python3 tests/ci_ratchet.py --self-test                  # offline, no network
    | 
    | --metrics-dir holds the ci-metrics artifacts of this run and the recent
    | window, flat: lines of
    |   <lane>        <script>        <full|scoped|reused>    <rc>    <seconds>       <event> <run id>
    | (the event and run id come from the runner environment, so a window's three
    | lane artifacts of one run group as one run), plus the fast lane's single
    | <fast>  mode    <full|scoped>   <n_run> <n_skip>        <event> <run id>.
    | --runs-json is the GitHub API workflow-runs listing for critical path, each
    | run carrying its own `jobs` (what --gather-runs writes).
    | --record re-records every metric from what was just derived, refusing without
    | a reason.
    | 
