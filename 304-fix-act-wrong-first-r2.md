Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it and CLAUDE.md. R12-TEXT-act-wrong-first, repair of refs/heads/handoff/r12-fix-act-wrong-first at 40f28ce0 (body refs/heads/handoff-body/r12-fix-act-wrong-first). Repair every point of the verdict below, check each corrected string against the code it describes, then push to the same handoff ref and the body with tools/audit/seat/body_push.sh. Open no pull request. Finding texts: design-input/r12-finding-texts f6b271e8, findings/D<n>.md (D6 is there now; where a section's ruling differs from the claim, the ruling holds). If check scopes refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c. tests/features.py has about 30 text units left: new checks go into the features_* files. Merge main only at a real conflict. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. Post DONE with the head40 and end.

## The verdict
Fix review: blocked 40f28ce09c9d91d6cb69128306778af3948b0719 text-false: three of the twelve facts are still told wrongly in the strings this diff writes (5 pre-fill source, 6 hand switch-off, 11 reset action)

First review, handoff head 40f28ce0, base 7e94959a, body 7237e2d0 (its head SHA is the one measured). Nine facts hold against the code. The three below need new wording in `strings.json`, `en.json` and the five translations; no code change is asked.

## Blocking

1. **Fact 5: five of the six pre-fill texts name a matching route the wizard does not have.** Each says the entity was "matched by a published definition or by its name". Read from `device_prefill._SOURCES` and `name_match.ROLE_FILTERS`:

   | field | published definition | name |
   |---|---|---|
   | `dhw_setpoint` | yes | yes |
   | `dhw_min_temperature` | no | yes |
   | `dhw_legionella_temperature` | no | yes |
   | `heat_pump_max_power` | no | yes |
   | `compressor_freq_sensor` | no | yes |
   | `heat_pump_capacity_limited_entity` | yes | no |

   The disinfection temperature is therefore always a guess from a name, and the text offers a published definition as its possible source. Night mode is never matched by name (`name_match.py`, comment on `ROLE_FILTERS`: "A name is no evidence for any of them"), and the only definition row that fills it is a `switch`, so "It can be the switch ... rather than a sensor" should say that it is the switch. A stated source that is not the source is D6-s11-08's own metric. Driven: on a `tuya_heat_pump` device night mode and the set-point resolve from the definition and the compressor frequency by name; the same entities on another platform give the last two by name and no night mode.
   Fix: name the one real route per field; keep both only on `dhw_setpoint`. Extend the pre-fill check to compare each text with those two tables, since the register check passes on this wording.
   Carry: R12-TEXT-act-wrong-first

2. **Fact 11: the `services.factory_reset` text omits two of the four things the body's row 11 says it now states.** The options page names the savings ledger, the billed peaks, the operating mode and what was learned about a room heat source. The action names only the first two. The code keeps all four: `_FACTORY_VOID` leaves `mode` and `peaks` in the `accuracy` store, and the room-source store is not in `_restored_stores`. A user of the action still reads that the learned values return to a fresh installation, with room-source learning not named as an exception.
   Fix: add both to the action's kept list, in every language.
   Carry: R12-TEXT-act-wrong-first

3. **Fact 6: "at the next plan step ... that asks for the pump" does not happen while the plan already had the pump on.** `pump_arbiter._supply_half` writes at a step boundary only where `on != last` or a write is held; a switch-off by hand changes neither. The finder's `exec_fault.py`, `plan_on`: off at minute 3, the 15-minute step boundary at minute 15 asks for the pump and writes nothing, and the pump comes on at minute 30, the cycle. A plan step switches it on only where the plan goes from off to on. The brief's own fact 6 has this wording, so the correction is to the brief as well.
   Fix: "at the next planning cycle that asks for the pump, or earlier where the plan switches it from off to on".
   Carry: R12-TEXT-act-wrong-first

## The other facts, checked against the code

- 1 holds: `supply_hold.return_heating` has no duty-mode term and requires `no_cooling_circuit`; the arbiter returns before any write unless the duty mode is Control. `f_off_writes_mode.py`: 2, null 0.
- 2 holds: `disinfection_switch_surface.py`: 0 entities, `--publish` control run too.
- 3 holds: `_retry_hours` returns the whole interval without a probe. The two sibling notices that say "about a day" (`dhw_legionella_unreachable`, `dhw_legionella_overdue`) are raised only with a tank sensor.
- 4 holds: the elastic branch asks for the earliest re-run interval (default 5 days) and a price at or under the learned daily minimum; 14 less 5 is 9.
- 6, second half, holds: `exec_return.py` rewrites every 5 minutes with a switch and heat planned, else at 0, 30 and 60.
- 7 holds: `supply_sensor_effect.py`: 10 of 10 cells, 0 of 10 with `--no-prior`.
- 8 holds: `flow_setpoint_for_level` slides from inlet plus lift to the ceiling, and `_feedback` returns that base unchanged when off.
- 9 holds: `_money` labels by `figure_currency`, the feed first. `exec_currency_labels.py`, EUR feed on a SEK instance: EUR on 10 of 10 fields.
- 10 holds: `_UNITS_PER_SEK` scales HUF by 50 and JPY by 20.
- 12 holds: the cap needs `fuse_guard_enabled`, default off. `findings2.py` at the base: 5.0 kW, guard on 3.68. Both docs sentences agree.

## Contract steps

- Mutation proof: the new `tests/entities.py` over the base's catalogues fails 21 checks (three in each of seven catalogues); at the head the same 21 pass. No production `.py` line changes, so no mutant is drawn.
- Finders' harnesses run at base and head: the same readings, `findings2.py` excepted (note 5). `f_false_rows.py wizard` reads 6 at both ends and 5 with `--perturb`: it reads code, so it cannot see item 1.
- Class sweep over `strings.json`, `services.yaml` and the card for each fact's old wording: no uncorrected sibling beyond items 1 to 3. The options page's register texts are true there.
- Languages: every fact, condition, number, placeholder and quoted option label agrees with the English in the five translations, so items 1 to 3 are wrong in all of them alike.
- `VERSION`, manifest, release notes and `tests/golden` untouched. The head merges cleanly with main at 9f4fa043. `structure.py` and `policy_lint.mjs` pass at the head. `scopes.json` is byte-identical to 69b4891c and `check_scopes.py` reports ok.
- Drift: `env_drift.py --all 7e94959a` checked 57 scenarios, none unclaimed and no stale fixture, rc 0; the branch claims nothing.
- Not re-run, taken from the body: the scoped gate and the architecture score.

## Notes

4. Note: carry-missing: the body dismisses the forward-carry because R12-TEXT-docs-mechanics "is not yet a group of the live roster". It is one at handoff/audit-r12-roster 24b2e717, not started, and its brief names none of the stale rows the body lists for facts 1, 2, 4, 6, 7 and 8. The list belongs in that brief.
   Carry: R12-TEXT-docs-mechanics
5. Note: figure: the body says every harness reads the same at base and head. `findings2.py --only fuse_ceiling_without_guard` reads 5.0 at the base and, at the head, `GONE` with 0, because it is keyed to the sentence this diff removed.
   Carry: dismissed: body wording only, the movement is the fix itself
6. Note: harness: the body names no class-enumeration rule although #4533 quotes two texts in four places. The sweep above stands in for it here; the next body should name one.
   Carry: R12-TEXT-act-wrong-first


If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-act-wrong-first-r2`