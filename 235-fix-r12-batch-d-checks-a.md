Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model opus. Read CLAUDE.md, dev/governance/roles/fixer.md and dev/governance/rules/ first. Call the owner tvofi. CRITICAL PATH. Post your comms INIT line first; publish DONE with each head40 and end the session, no more signs of life. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first.

You write checks for open mutation sites of batch D in tvofi/heatpump_optimizer. Test files only, no production line, no ledger row (another seat pins).

BASE: b18bb039e9b0d5be6a057049f3fc3f31f552df30 on `handoff-wip/r12-batch-d-checks`. It must contain the sections "Batch C: ..." and "Batch D: ..." at the top of tests/features_cycle.py; if it does not, stop and say so.
SITES: the list at the end, 82 lines, all in ledger.py, config_flow.py, quick_setup.py, plan_slots.py and scenario_savings.py. The line numbers are from 86a1a305; go by the text. Kinds: GUARD_OFF (the `if` never holds), RETURN_DEL (the return gives None), CLAMP_DROP (a min, max or clip is left out), CMP_BOUND (< for <=, > for >=, and back), BOOLOP (`and` for `or`, and back), CONST (the number doubled).

THE PATTERN: read the sections "Batch C: ..." and "Batch D: ..." at the top of tests/features_cycle.py, and copy their shape.
1. One check per behaviour, not per site. A limit is a table: `_br_table(name, ask, (arguments, wanted), ...)` with the value AT the limit, one on each side, and a null control. One table usually covers the guard, the bound, the clamp and the return of one function.
2. The wanted value is written by hand from what the rule says (its docstring), never computed with the product's own formula. If what you work out and what the code answers differ, first find your own mistake. If it is the product, do not pin the wrong answer: leave the row out and report file, line and case.
3. Every call goes through `_br_say` (`_br_table` does so), so that a changed line gives a named FAIL and never a crash.
4. Names of checks are one plain sentence about the behaviour. New helper names start with `_ba_`. Stub only what the function reads (SimpleNamespace, `_BrSwap`, `_br_coord`, `_br_at_noon` are there).
5. The whole part stays under 1.5 s of CPU: no solve, no file, no clock but the frozen one.
6. PLACE: put your sections directly after the last "Batch D:" section, before the script's older body, each starting with `R.section("Batch D: ...")`. EXCEPT the checks of config_flow.py and quick_setup.py: they go into tests/features_inputs.py, directly after its `R = Results(...)` line, because only that script's closure has the config flow. Write a small guard of their own there, as `_og_put` does.
7. The script's recorded closure in tests/closures.json must not grow: compare the repository modules the script loads with its list there. A module that is missing from it means the check belongs in another script whose closure has it.

PROVE each check: for each site apply the changed line (`tests/mutation_table.py` has `candidates` and `anchor_sites`, which give the exact old and new text), run the script, and see a named `FAIL` of one of YOUR checks; restore the file. Report per site: killed (check name), survived, or why no check can see it (say the reason in one line; do not force it).

RUN before you hand over: tests/features_cycle.py whole, tests/typing_ruler.py, and `python3 tests/mutation_table.py` is not needed. Python 3.14 as in CI, `PYTHONPATH=tests/hastub`.
DELIVER: one commit on top of the base, on branch `handoff-wip/r12-d-checks-a` (never on batch D's branch, never a pull request), author as the repository's pinned identity, no attribution line, no home path, no tool name in the text. Push after the first ten checks and again at the end; the report goes in the commit message body: sites killed, sites left with their reason, findings.
Another seat writes the checks for zone_learning, zone_groups, tariff, valve_store, slot_drivers, room_source and rooms; a third covers optimizer, zone_solver, dhw_charges, lockstep, thermal_model and sysid. Do not touch those.

SITES:
config_flow:1332 RETURN_DEL return vol.Schema({**_user_credentials_fields(), **price, **_user_sensor
config_flow:2053 GUARD_OFF if cleaned.get(CONF_DSO_PRODUCT) == stored.get(CONF_DSO_PRODUCT, DEFAULT
config_flow:2601 GUARD_OFF if (mixed := isinstance(stored, bool) != isinstance(posted, bool)) or st
config_flow:2779 RETURN_DEL return await self.async_step_price_tibber()
config_flow:2791 RETURN_DEL return _in_force(self._reconfigure_entry) if self._reconfigure_entry els
config_flow:2798 RETURN_DEL return await self._price_page("price_tibber", CONF_TIBBER_TOKEN, CONF_PR
config_flow:2806 RETURN_DEL return await self._price_page("price_sensor", CONF_PRICE_ENTITY, CONF_TI
config_flow:2817 BOOLOP if user_input is not None and error is None:
config_flow:2817 GUARD_OFF if user_input is not None and error is None:
config_flow:2820 GUARD_OFF if self._reconfigured.get(other):
config_flow:3029 RETURN_DEL return await _setup_overview_form(self, self._data, last_step=True)
config_flow:3425 BOOLOP return await flow._page(step_id, user_input, placeholders=placeholders a
config_flow:3588 RETURN_DEL return await _setup_overview_form(self, self._current)
config_flow:3624 GUARD_OFF if (written := quick_setup.reanswer(answers, self._current, _QUESTIONNAI
config_flow:3626 RETURN_DEL return await self._save_or_menu({**derived, **routing}, answered=answere
config_flow:3627 GUARD_OFF if routing.get(CONF_AFTER_SAVE) == AFTER_SAVE_CLOSE:
config_flow:3629 RETURN_DEL return await self._parent_menu("quick_setup")
config_flow:3834 GUARD_OFF if (fee_problem := grid_fee.spec_problem(submit.get(CONF_GRID_FEE_RULES,
config_flow:3871 RETURN_DEL return {**current, ADOPTED_KEY: adopted_currency(self._entry)}
ledger:92 CONST REFERENCE_BASIS = 6
ledger:233 GUARD_OFF if price is None or added is None:
ledger:235 RETURN_DEL return float(price + added) if fee else float(price)
ledger:237 GUARD_OFF if all(p.surplus is None for p in self.pieces):
ledger:239 RETURN_DEL return tuple((p.hours, of(p), p.surplus) for p in self.pieces)
ledger:274 RETURN_DEL return cast(float, _mean_of(paid, hours)), share
ledger:304 BOOLOP if spot is None and (known := reads.spots([start])):
ledger:304 GUARD_OFF if spot is None and (known := reads.spots([start])):
ledger:306 RETURN_DEL return row
ledger:312 GUARD_OFF if first is None or all(v == first for v in values):
ledger:314 RETURN_DEL return sum(cast(float, v) * h for v, h in zip(values, hours)) / sum(hour
ledger:322 RETURN_DEL return SettledPart(found[0][0], sum(hours), spot, fee, scenario, pieces)
ledger:327 GUARD_OFF if held := pending.get("price_steps"):
ledger:354 CMP_BOUND row = next((r for r, x in zip(reversed(rows), reversed(offsets)) if x <=
ledger:360 GUARD_OFF if len(parts) == 1:
ledger:362 RETURN_DEL return parts
ledger:371 GUARD_OFF if part.spot is None or part.fee is None:
ledger:374 RETURN_DEL return _mean_of(prices, [part.hours for part in parts])
ledger:647 GUARD_OFF if first:
ledger:694 CLAMP_DROP actual = drawn(over, export_price, float(actual_kwh) / max(float(dt), 1e
ledger:701 GUARD_OFF if terms.wood_free:
ledger:788 RETURN_DEL return {"kwh": kwh, "sek": sum(part["sek"] for part in parts) - covered[
ledger:873 GUARD_OFF if at[1]:
ledger:908 CMP_BOUND if part.fee is not None and part.fee != 0.0 and bought > 0:
ledger:910 BOOLOP fee_sek = energy * (price - at_spot) if share and part.spot is not None
ledger:912 GUARD_OFF if resistive_line:
ledger:914 BOOLOP if share and part.spot is not None:
ledger:914 GUARD_OFF if share and part.spot is not None:
ledger:916 GUARD_OFF if not np.isfinite(price):
ledger:1050 GUARD_OFF if code == REASON_SOLAR_SURPLUS and covered is not None:
ledger:1052 CMP_BOUND if covered < 1.0:
ledger:1052 GUARD_OFF if covered < 1.0:
ledger:1055 CMP_BOUND if kwh <= 0.0:
plan_slots:33 CLAMP_DROP m = 0 if values is None else min(n, len(values))
plan_slots:34 GUARD_OFF if m:
plan_slots:36 RETURN_DEL return out
plan_slots:43 RETURN_DEL return draw, _aligned(getattr(result, "pv_surplus", None), n)
plan_slots:49 RETURN_DEL return share
plan_slots:54 GUARD_OFF if not getattr(result, "pv_surplus", None):
plan_slots:56 RETURN_DEL return {"pv_export_price": round(result.pv_export_price, 4)}
plan_slots:70 RETURN_DEL return paid
plan_slots:75 RETURN_DEL return float(sum(p * price for p, price in zip(powers, prices))) * dt_ho
plan_slots:86 RETURN_DEL return result
quick_setup:202 GUARD_OFF if answer[FIELD_DHW_TANK] != said[FIELD_DHW_TANK]:
quick_setup:204 GUARD_OFF if answer[FIELD_BUFFER_TANK] != said[FIELD_BUFFER_TANK]:
quick_setup:208 RETURN_DEL*2 return written
quick_setup:215 BOOLOP if said and not tank:
quick_setup:215 GUARD_OFF if said and not tank:
quick_setup:217 BOOLOP written = {key: None for key in WOOD_PROBES if current.get(key) is not N
quick_setup:219 GUARD_OFF if tank and not (said and recorded):
quick_setup:250 BOOLOP cleared = {key for key in WOOD_PROBES if answered and not submitted.get(
quick_setup:252 BOOLOP if answers.keys() == shown.keys() and all(same(answers[key], shown[key])
quick_setup:252 GUARD_OFF if answers.keys() == shown.keys() and all(same(answers[key], shown[key])
quick_setup:256 GUARD_OFF if CONF_DHW_ENABLED not in changed:
quick_setup:258 RETURN_DEL return derived, changed
scenario_savings:619 BOOLOP if cov["kwh"] > 0 and pre > 0:
scenario_savings:619 CMP_BOUND*2 if cov["kwh"] > 0 and pre > 0:
scenario_savings:620 CLAMP_DROP*2 sek = sek * max(0.0, 1.0 - cov["kwh"] / pre) + cov["sek"] * min(1.0, kwh
scenario_savings:621 CMP_BOUND if kwh > 0 or name != SCENARIO_COMFORT_LINE:
scenario_savings:621 GUARD_OFF if kwh > 0 or name != SCENARIO_COMFORT_LINE:
scenario_savings:631 CMP_BOUND live = ledger.line(month, scenario + COVERED_SUFFIX) if live_h > 0 else
scenario_savings:632 CLAMP_DROP out.append({key: max(0.0, held[key] - live[key]) if key == "kwh" else he
scenario_savings:634 RETURN_DEL return out

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-batch-d-checks-a`