# verify-D5-10: 51 findings of D5-s10

Votes: {'weaken': 8, 'verify': 42, 'refute': 1}. File findings: 318 of 326 units stand.

Tree: $HOME/audit-r13-baseline; its code equals commit 9b111749 (22 of 18758 files differ, those shown being audit evidence). The export also holds macOS `._*.py` files that stop tests/features_model.py and tests/features.py with a UnicodeDecodeError, so test runs were taken in clean clones of the commit.
Method for D5-s10-06 to -51: the 326 units were read one by one against the code. Read-only helpers fetched the code lines; the verifier decided every unit a helper doubted, and the helper's answer was not taken where the code said otherwise. Counts do not move with load; the box ran at load1 1.5 to 10.

## Miss rate of the seat's ledgers (30 `true` rows each, seed 13; sample_ledgers.py)

- ledger_m3.tsv: 1 of 30 false (3 %). Lead: tests/features_model.py#0ff5c7471d, line 11547, "one 2.1 h after a two-hour sample is [folded]": the sample 2.1 h earlier (4.5 h) is a half-hour one; the folded sample is the two-hour one.
- ledger_m4.tsv: 2 of 30 false (7 %). Leads: tools/policy/check-wave-script.mjs#65750be3b6, line 637, "the 'deadbeef' null control below": it stands above, at line 590, and the later matches are an unrelated 'deadbeefcafe'; tests/gate_lock.py#4c8703449f, line 1702, "origin/main's copy ..., where the ordering arms fail because the base lease ignores ... priority": the baseline is main's own commit and its lease reads the priority.
- The other 57 rows: no contradiction found. Commit hashes and issue numbers they cite were not resolved.


## D5-s10-01: weaken (low)

- value: 1
- metric_definition: R.check calls of tests/features_model.py whose text the compiler drops from the bytecode because they follow an unconditional return
- method: v01_bytecode.py compiles the script and looks for each check's text in the constants; run_fm.sh and v01_drift.sh run the scripts on single-line production mutants in clean clones, beside an unmutated clone
- reproduced: dead_checks 1, after the repair 0, revived_runs 6, revived_failures 0; load1 1.76, thread_factor 1.038 (counts)
- independent_value: 1 of 973 checks dropped, 0 after the move; 1 production mutant (zone_physics.py:447, factor 1.05) that of the scripts run only the dead check sees
- attacks: The count holds: 1 of 973 checks is dropped, and moving the two lines of _ct_uncertified above the loop gives 0. Is anything lost? Mutants of the certificate `sure`: valve_store.py:243 x3 fails 4 guard pins and zone_physics.py:292 (_unvalved_flows) x3 fails 2, so both are covered elsewhere. zone_physics.py:862 x3 fails neither the revived check nor the guard pins. zone_physics.py:447 (_direct_span) x3 is caught by features_plan.py (1 of 690, twice with the same figures, the unmutated clone passes 690), though by a check on solver starts and not on the ceiling. THE GAP: custom_components/heatpump_optimizer/zone_physics.py:447, `limits.sure *` -> `limits.sure * 1.05 *`: the revived check fails in 4 of 6 cases, while guard_pins (1198), features_model (1199), features_plan (690), features_dhw (217), features (6435), optimality (116) and env_drift --all (57 scenarios) all pass; x1.3 fails the revived check alike and passes features_plan, the only other script it was run on. The other scripts of tests/run.sh were not run on a mutant. What the house does wrong today: nothing, the revived check passes 6 of 6. What could slip in is a modest error in when the supply-ceiling law is skipped on an unvalved house; a threefold one is refused already. That is low, not medium. Related: D5-s10-08 counts units db7202f3c7 and 57425c819a over the same dead block.
- reachable: the dead check is developer tooling; the line it guards (the supply ceiling of an unvalved plant in the trajectory walk) is production code outside the test stub
- class: I1
- seam_rule_enumerates: partly: dead() reads features_model.py only. My walk over every tests/*.py finds no second dead check, so nothing was missed

## D5-s10-02: weaken (low)

- value: 7
- metric_definition: named pins of tests/guard_pins.py that stay true when the production module they name is an empty object, or are assigned a literal True without calling the target
- method: v0245.py evaluates the pin expressions against an empty namespace; v02_vacuous_scan.py searches every tests/*.py for guards on names absent from the production text
- reproduced: 7 pins, 0 after the perturbation; load1 1.13, thread_factor 1.000 (a count)
- independent_value: 7 of 7 pins true on an empty module; 6 absent production names
- attacks: The count holds: 7 of 7 pins stay true on an empty module, and the control pin (entry_config) raises there. Three further bare-True pins (lines 16565, 16582, 16587) do call production first and fail on an exception, so they are not vacuous. Production mutation missed: none can be named, since all six guarded names are gone from production; a pin for absent code hides no live defect. What a developer meets is 7 of 1198 green lines that say nothing, not a wrong house: low, not medium. Related: D5-s10-06 counts the comment unit 4384ae14e7 over the same wood_valve_position pin.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I1
- seam_rule_enumerates: no: it reads guard_pins.py only. tests/setup_check.py:1363 holds the same guard on wood_valve_position with the same `vs_ok = True` fallback

## D5-s10-03: verify (medium)

- value: 5
- metric_definition: rosters in dev/programme/rosters/ that the no-argument brief_lint run neither names nor fails on
- method: v03_plant.sh plants a roster that is not JSON beside the live ones in a clone and runs the linter as tests.yml:764 does; v03_roster_reach.mjs compares the two directories
- reproduced: live_rosters 5, default_run_names 0, unlinted_errors 4; perturbed: named 5, unlinted 0; load1 2.93, thread_factor 1.0 (counts)
- independent_value: 5 of 5 rosters unreached; planted unreadable roster: default rc 0, named rc 1
- attacks: Planted broken roster: the default run exits 0 and names it in 0 lines; linted by name it exits 1 with a shape error. So the CI job is green over an unreadable live roster, and .claude/workflows holds one old roster only. Against severity: the current round's roster (r13) has 0 such errors and the 4 found sit in r10 and r11, so nothing is wrong today; but the one automatic check of every brief a seat is dispatched from covers none of the 5, and nothing else in that job stops it. Medium stands for the process; no household effect.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I3
- seam_rule_enumerates: yes: it globs the roster directory and runs the production linter, so a new roster is counted

## D5-s10-04: verify (low)

- value: 2
- metric_definition: case inputs named in a check that the compiled bytecode never loads outside the failure message
- method: v0245.py counts load instructions for each case variable with dis; the finder walks the AST
- reproduced: cases_never_run 2, cases_after 0; load1 1.13, thread_factor 1.000 (a count)
- independent_value: 2 cases
- attacks: space_flow_val is loaded 0 times in _r3_2z_parity (control ef: 1) and _lay once, for the failure list (control _two: 3). Production mutation missed: none can be named. space_flow is no production name, and valve_sample_owner and ValveCurveShift.observe take no layout, so no layout-dependent fault can exist there. The check names promise cases the code cannot tell apart: a naming fault, low.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I1
- seam_rule_enumerates: no: drive.py names the two sites by hand (a function name and a line bound), so a third unread case would not be found

## D5-s10-05: verify (low)

- value: 6
- metric_definition: sentences in the grant texts that the mergePrompt of the same file breaks by carrying both grants
- method: v0245.py parses the grant constants and the placeholders of every mergePrompt under .claude/workflows
- reproduced: 6 units, 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 6 sentences in the 3 scripts, 8 with web-fragments.md
- attacks: Each of the three scripts breaks two sentences: 'Never together with the merge grant' and 'Do not hold the read grant here'. web-fragments.md, the source of the copies, breaks the same two, so 8 with it. Could the sentences bind the phase and not the prompt? No: the prompt is what the merging agent holds. The merge conditions in the prompt still need the read tools, so the agent works and only the text is wrong: low. D5-s10-18 and -33 rightly leave these units out.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: it lists two recorded units in three scripts and leaves out web-fragments.md, the source they are copied from

## D5-s10-06: weaken (low)

- value: 114
- metric_definition: units of tests/guard_pins.py, among the finder's 116, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 116 units by claims.py --file tests/guard_pins.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 114 of 116 units
- attacks: Refute-first over all 116 units (23 code, 78 line, 15 name): dropped bdca9b120c: the guard it describes exists: legionella_notices.ceiling returns on `signature == raised`, called with self.ceiling_notice; only the spelling moved, the sentence's fact is true; 2252a3709e: 30 windows, 15 on and 15 off, alternating: "15 alternating on/off windows" reads true as 15 pairs. Strongest kept: bcaea0ac64 (line 331): '_drive_switch compares switch.failed with its memo and returns while they agree': _drive_switch just calls legionella_notices.write_failed; the compare-and-return is in write_failed (legionella_notices.py); 0a259e93ca (line 2072): 'dhw_learning.py:931 GUARD_OFF': the guard pinned (async_wait_for_dhw_keys) is at dhw_learning.py:940; 931 is inside quantile_window_targets; 6ade2c1c28 (line 2095): 'thermal_learning.py:166 GUARD_OFF': async_wait_for_keys' guard is at thermal_learning.py:448-449; line 166 is in _restore_solar_aperture. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-07: weaken (low)

- value: 48
- metric_definition: units of tools/policy/policy_lint.mjs, among the finder's 49, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 49 units by claims.py --file tools/policy/policy_lint.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 48 of 49 units
- attacks: Refute-first over all 49 units (47 code, 1 path, 1 text): dropped a75153cac3: "printed by both --record and --stats": both do print it; two further printers make it incomplete, not false. Strongest kept: 9a6021d354 (line 87): 'Half this corpus's citations are .cursor/rules/*.mdc' -- a grep over the corpus files finds about 6 .mdc tokens against over 1000 py/md/mjs/js/json/yml/sh tokens.; 48aabc35bd (line 142): Budget file keys 'live under `.claude/`, which the grep below excludes' -- BUDGET_FILE is dev/governance/config/policy_budgets.json (policy_lint.mjs:1573), not under .claude/ (only excluded via the move map).; 1d9610d958 (line 208): 'A line range is only checked where the basename is unambiguous' -- ambiguous basenames are checked too: candidatesFor returns all and the citation errors when past the longest candidate (policy_lint.mjs:1437-1445).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-08: verify (low)

- value: 40
- metric_definition: units of tests/features_model.py, among the finder's 40, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 40 units by claims.py --file tests/features_model.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 40 of 40 units
- attacks: Refute-first over all 40 units (35 code, 5 name): no unit fell. Strongest kept: ee7467429f (line 1402): "the lower-zone heat path travels through the scalar step, space trajectory and batch twin to the bit": the combi checks compare with np.allclose(atol=1e-12), not bit equality; 0924ebe595 (line 1495): "combi store's hot-water flux travels with the source through the scalar step and the batch twin to the bit": the combi comparisons are np.allclose(atol=1e-12); c5389d5b5e (line 1504): names `valve_two_zone_batch`, "lifted out of simulate_trajectory_batch"; no such symbol in custom_components or tests (grep -rn valve_two_zone_batch finds only this comment). Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-09: verify (low)

- value: 14
- metric_definition: units of tools/policy/brief_lint.mjs, among the finder's 14, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 14 units by claims.py --file tools/policy/brief_lint.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 14 of 14 units
- attacks: Refute-first over all 14 units (14 code): no unit fell. Strongest kept: 8fb05e0c56 (line 1): "Four citation classes" (and "The same four classes lint a CARRY file"): lintBrief also runs two more, VERSION literals and derived counts (brief_lint.mjs:721-732).; a59ed10503 (line 95): "Rosters stay under `.claude/workflows/` until they are archived": live rosters wave-r9..r13-groups.json are in dev/programme/rosters/ (ROSTERS_DIR, brief_lint.mjs:901); only wave-3l remains under .claude/workflows.; 340b29dfda (line 199): "One directory is excluded": symbolInTree passes the list through excludeMoved, which also excludes every new location of a file moved out of .claude/ (tools/policy/*, dev/archive/carries/*, dev/governance/rules/...), counts.mjs:7. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-10: verify (low)

- value: 10
- metric_definition: units of tools/policy/check-wave-script.mjs, among the finder's 10, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 10 units by claims.py --file tools/policy/check-wave-script.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 10 of 10 units
- attacks: Refute-first over all 10 units (8 code, 1 name, 1 path): no unit fell. Strongest kept: 77cc7133dc (line 1): 'So this runs by hand, and by hand is better than not at all' is stale: .github/workflows/governance.yml runs it as job wave-script (the same comment says so below); also 'It was the last file in that position running by hand only; d85effecaf (line 142): 'The rosters are discovered by scanning this directory': the script is in tools/policy/ but scans .claude/workflows via listDir; 0874c890b4 (line 620): "VERDICT_RE above decides" and "the extractor above skips it": check-wave-script.mjs defines no VERDICT_RE above this comment (it is in web-fix-wave.js), and the example extractor is below it (check-wave-script.mjs:656).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-11: weaken (low)

- value: 6
- metric_definition: units of tools/policy/budget_raise_gate.py, among the finder's 7, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 7 units by claims.py --file tools/policy/budget_raise_gate.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 6 of 7 units
- attacks: Refute-first over all 7 units (7 code): dropped a0e546ce3e: mandate_validator does replace the reading for merge_train.py, the named second reader; a later third caller contradicts no word of it. Strongest kept: f724731232 (line 2): 'submitted on this exact head SHA' is false: approval() also accepts an approval on an earlier commit that approval_carries carries (gate passes it). Also 'ratchets compare against NaN and infinity ... and pass': structure.py cap_; ebc2cff84a (line 105): 'or as the comment's issuecomment-<id> URL, and that word keeps it declared': MANDATE_CITE accepts a bare issuecomment URL, but AGENT_DECLARED matches no part of it, so a review citing only the URL (no 'mandate', no footer) is rea; 28d2adf963 (line 331): 'the ratchets compare against them as caps: x <= nan and x <= inf never refuse': structure.py (and coverage, mutation, typing, stress via cap_problem, ci via _finite_number) refuse a non-finite cap before comparing. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-12: weaken (low)

- value: 5
- metric_definition: units of tools/policy/agreement.mjs, among the finder's 6, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 6 units by claims.py --file tools/policy/agreement.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 5 of 6 units
- attacks: Refute-first over all 6 units (6 code): dropped c5e6581d81: the entry names the holders of this exact pattern string; delivery_status.py's ROW_ANCHOR is a different string (anchored). Strongest kept: ae0f7b60ab (line 102): 'discovery holds the four copies to pair:' -- five files now carry the grammar: agreement.mjs, policy_lint.mjs, delivery_status.py, stamp.py and tools/audit/machinery_ratchet.py:94.; 10a79c5764 (line 350): 'merge_pr.sh and merge_train.py are what the scan finds today' -- the scan run on this tree finds 111 merge calls in 12 files (also gh_calls.py, gh_read.py, proof_watch.py, agy_cloud_admin_merge.py, web-*.js, fragments_sync.mjs, .; 7c77db74d4 (line 576): 'field_coverage.mjs matches whole paths' -- field_coverage.mjs:247 strips the same suffix with .replace, as counts.mjs:293 does.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-13: verify (low)

- value: 5
- metric_definition: units of .claude/workflows/audit-find.js, among the finder's 5, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 5 units by claims.py --file .claude/workflows/audit-find.js; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 5 of 5 units
- attacks: Refute-first over all 5 units (5 code): no unit fell. Strongest kept: c1b418259d (line 139): 'the D6 translation seats on B12' - B12 holds D6-s8..s11 only, but D6-s6 (translations/de.json, scopes.json D6.s6) is also a translation seat and sits on B13 (audit-find.js:162); D6-s3 (en.json) is on B3.; 0efe82f6a5 (line 208): 'overdue ... whose bound the item's age has reached' - code marks overdue at age >= bound - 1 (audit-find.js:212), one round before age reaches the bound.; d7daf3959e (line 471): 'Each collection read off a reply passes here ... never read as empty' - readable() passes `r[k] ?? []` (audit-find.js:529), reading a missing collection as empty; leadsSeat.findings (and converted, quiet.ungated) are read with `?. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-14: verify (low)

- value: 5
- metric_definition: units of tools/audit/archscore/metrics/common.py, among the finder's 5, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 5 units by claims.py --file tools/audit/archscore/metrics/common.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 5 of 5 units
- attacks: Refute-first over all 5 units (4 code, 1 name): no unit fell. Strongest kept: 3ba9349ce4 (line 1): says the role engine is 'shared by hub_solve_writes, shared_inplace_writes and private_reach': there is no private_reach metric module using it; coordinator_private_reach comes from tests/structure.py. The engine users are hub_sol; 79e48f4d19 (line 85): says HA_CONVENTION_NAMES are 'tests/structure.py's lists': it holds names structure.py lacks (async_remove_config_entry_device, async_redact_data, async_get_engine, async_get_config_flow_dialect).; 5a880ab990 (line 214): says node_bindings is 'shared by every metric that follows a name': literal_clones follows names (C21) with its own binding walk (_local_specs) and never calls node_bindings or bindings.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-15: verify (low)

- value: 5
- metric_definition: units of tools/policy/field_coverage.mjs, among the finder's 5, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 5 units by claims.py --file tools/policy/field_coverage.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 5 of 5 units
- attacks: Refute-first over all 5 units (5 code): no unit fell. Strongest kept: 974bfc64d2 (line 1): 'The set is policy_lint.mjs's CHECKS table, the programs codeowners_gap.py reports PINNED, and stamp.py's rule 4': derivedSet also adds 'carry_audit owed-carry' from tools/audit/carry_audit.py.; 093dbd97a3 (line 128): 'The tree's only reader of the live ruleset is counts.mjs:liveRequiredContexts': ci_rerun.py, gh_read.py ruleset_checks, ci-watch.sh and record_row.py also read the live ruleset/branch rules.; cfbf2a16f0 (line 233): 'the projection reads factor and from': the cost_draws projection also reads the cut's fixture and metric (tests/replay.py:1164-1166).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-16: weaken (low)

- value: 4
- metric_definition: units of tools/policy/friction_issues.mjs, among the finder's 5, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 5 units by claims.py --file tools/policy/friction_issues.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 4 of 5 units
- attacks: Refute-first over all 5 units (5 code): dropped 6f012c6b35: jsonCall returns the parsed value, and JSON null parses to null while every non-answer is 'unknown': the sentence is true. Strongest kept: 8de5e168a2 (line 2): Says the filer 'is the only step in that job that runs unsuppressed'. In governance.yml's record job the 'Show the friction filer refusing its own fixtures' step also runs with no `|| true` or continue-on-error.; db92979887 (line 795): 'The trigger line, exactly as printFindings emits it' -- only the prefix matches; the real would-open message (policy_lint.mjs:3312) has 'Counted as DISTINCT pull requests (...); recurrence is across occasions...' between 'thresho; 5b0414a68c (line 806): 'Mirrors cmdStats' own line' -- the WINDOW_LINE fixture ends at 'read from .claude/workflows/web-fix-wave.js'; cmdStats (policy_lint.mjs:8811) now also prints '; retries=N'.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-17: verify (low)

- value: 5
- metric_definition: units of tools/policy/record-predicate/sweep.mjs, among the finder's 5, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 5 units by claims.py --file tools/policy/record-predicate/sweep.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 5 of 5 units
- attacks: Refute-first over all 5 units (5 code): no unit fell. Strongest kept: da70022b92 (line 2): '`today` IS the shipped predicate' / refused 'that the shipped predicate accepts': policy_lint's shipped checkRecord uses speaksFor (list anchor plus table-row PR links, policy_lint.mjs:2420-2427, 2545), not sweep's today: () => t; 885a83c30d (line 72): '`cand` is what shipped': policy_lint's shipped checkRecord uses speaksFor (list anchor plus table-row PR links, policy_lint.mjs:2420-2427, 2545), not cand.; a79409c09d (line 87): 'the shipped `#N` anywhere test': policy_lint's shipped checkRecord uses speaksFor (list anchor plus table-row PR links, policy_lint.mjs:2420-2427, 2545), not an anywhere test.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-18: verify (low)

- value: 4
- metric_definition: units of .claude/workflows/web-fix-wave.js, among the finder's 4, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 4 units by claims.py --file .claude/workflows/web-fix-wave.js; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 4 of 4 units
- attacks: Refute-first over all 4 units (3 code, 1 path): no unit fell. Strongest kept: 0ef766f4b2 (line 125): Invocation 'args: {repo, fork, session, groups}' omits groupsFile, which the script requires and throws without (web-fix-wave.js:148).; 5461c11045 (line 148): Example '.claude/workflows/wave-ux-groups.json' does not exist there; .claude/workflows holds only wave-3l-groups.json, and wave-ux-groups.json is archived under dev/archive/rosters/ (dev/archive/README.md:19).; 25901da37d (line 216): 'fix-review.md's standing absorb bullet': dev/governance/roles/fix-review.md has no absorb bullet (grep -i absorb over it and fixer.md: no hits); P-R11-SELFTEST-ABSORB appears in tools/audit/seat/selftest_absorb.py:11.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-19: verify (low)

- value: 4
- metric_definition: units of tests/golden.py, among the finder's 4, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 4 units by claims.py --file tests/golden.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 4 of 4 units
- attacks: Refute-first over all 4 units (3 code, 1 name): no unit fell. Strongest kept: d35b0501a5 (line 1): "diffs against it byte for byte": check_all json.loads the fixture and compares values per key (tests/golden.py:1520-1537); by default it does not diff fixtures at all but runs the drift comparison.; 3e5518d07a (line 319): "tiled, which is what the coordinator effectively does when the weather forecast runs out": the coordinator holds the last value flat (_pad_horizon, coordinator.py:1214-1216), it does not tile.; cc20e0844d (line 395): "the claim file says exactly what by" / "a shift here that the claim file does not account for": tests/golden/claimed_drift.txt has no legionella_off entry or account (searched legionella_off, 13.34).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-20: verify (low)

- value: 4
- metric_definition: units of tools/policy/counts.mjs, among the finder's 4, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 4 units by claims.py --file tools/policy/counts.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 4 of 4 units
- attacks: Refute-first over all 4 units (2 code, 2 path): no unit fell. Strongest kept: 06bbdc59b8 (line 244): 'Two `gh api` calls, memoized per process': liveRequiredContexts calls gh for the branch view, the ruleset listing, and once more per ruleset id.; a9ff54556a (line 386): Comment sits on RULESET_TOKEN_HIDDEN but its first paragraph ('Every field ... is compared, except these, which GitHub rewrites ... field_coverage.mjs imports it as the ruleset arm's IGNORE list') describes RULESET_VOLATILE (count; c5e790a9ab (line 220): .claude/workflows/policy_budgets.json. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-21: verify (low)

- value: 3
- metric_definition: units of tests/gate_lock.py, among the finder's 3, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 3 units by claims.py --file tests/gate_lock.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 3 of 3 units
- attacks: Refute-first over all 3 units (3 code): no unit fell. Strongest kept: cfb4509a94 (line 88): 'Its reclaim tests read `flock_available` and `_abandoned_hold` on the directory they reclaim in': pool reclaim _free_slot only calls _orphaned (flock_available); _abandoned_hold is called only by take() on the single lease (tests; 24cf70a916 (line 641): 'the script(s) in run.sh's SCOPE_RUN file': run.sh leased() passes a per-step file holding that step's one script ($WORKDIR/lease.$LANE.$step), not SCOPE_RUN; e6dc26bb9d (line 1081): 'run.sh's SCOPE_RUN ... empty means MODE: FULL ... an empty scope is the exclusive lease': run.sh leased() passes a per-step one-script file, and for a step with no script answers `none` without calling needs-lease; SCOPE_RUN is n. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-22: weaken (low)

- value: 2
- metric_definition: units of tests/generality_matrix.py, among the finder's 3, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 3 units by claims.py --file tests/generality_matrix.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 2 of 3 units
- attacks: Refute-first over all 3 units (3 code): dropped 22fb5f74da: "Greedily complete any None cells": the loop fills each None cell with the first level, a greedy fill; the false sentence is its neighbour 5fbd8c94ab, counted. Strongest kept: 5fbd8c94ab (line 242): "Pick the value covering the most still-uncovered pairs for later axes": the code takes pvals[0] with no coverage count (tests/generality_matrix.py:243).; 919334ffec (line 893): Stale figures: "236-level yardstick" (population_axes now totals 240 levels); "Three CONF_*_ENABLED keys carry no DEFAULT_" (four: also CONF_DHW_COMBI_TANK_ENABLED); wood_coil dropped "on i=114" with rows i=37,51,93 (a houses() ru. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-23: verify (low)

- value: 3
- metric_definition: units of tools/audit/archscore/metrics/layering.py, among the finder's 3, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 3 units by claims.py --file tools/audit/archscore/metrics/layering.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 3 of 3 units
- attacks: Refute-first over all 3 units (3 code): no unit fell. Strongest kept: 52be03b237 (line 1): "model, optimizer and learner modules take no homeassistant import" (dhw_learning.py:28, thermal_learning.py:19 import it; fixer.md step 17 says none *added*) and "numpy is used by nearly every module" (67 of 165 package .py impor; be81a5862a (line 296): "A name rebound ... [is] None": mod.tops keeps the first assignment (setdefault, common.py) and _module_const never checks rebinding, so a rebound name returns its first string (layering.py:296-310); 92b6757fb7 (line 378): "The walk reaches a call before the attribute read off it": C.walk is breadth-first (common.py walk), so the parent Attribute is visited before its value Call (layering.py:388). Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-24: verify (low)

- value: 3
- metric_definition: units of tools/policy/agreement_py.py, among the finder's 3, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 3 units by claims.py --file tools/policy/agreement_py.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 3 of 3 units
- attacks: Refute-first over all 3 units (3 code): no unit fell. Strongest kept: e116d0699c (line 1): 'the list is derived ... over the directories it puts on sys.path' -- it puts tools/pr on sys.path and imports figure_block, but SEARCH lacks tools/pr, so closure() (29 files) omits tools/pr/figure_block.py.; e13e425b5e (line 51): 'The directories this reader puts on sys.path' -- tools/pr is put on sys.path (figure_block) and is missing from SEARCH; tools/seat/, which it names, does not exist.; 3423d6e6c5 (line 504): "which asks the gate only when it finds the heading itself": policy_lint raiseJustification also runs budget_raise_gate.py when the diff paths include a *_budgets.json, heading or not (policy_lint.mjs:7986-7991).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-25: verify (low)

- value: 3
- metric_definition: units of tools/policy/figure_lint.mjs, among the finder's 3, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 3 units by claims.py --file tools/policy/figure_lint.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 3 of 3 units
- attacks: Refute-first over all 3 units (3 code): no unit fell. Strongest kept: 064eb30d9f (line 2): Several claims fail. 'THE ONLY BODY-DERIVED DATA THAT REACHES A CHILD PROCESS is a subcommand word': with --at, inTree passes the body's path to git cat-file (figure_lint.mjs:377). 'The three refusals are': analyseGit also refuses; ec6f5f3f08 (line 225): Says '`$(` and a backtick group opaquely so a substitution never splits a token'. lex() has branches for backslash, quotes and `$(` only; a backtick is an ordinary character, so a backtick substitution containing spaces or pipes i; 54c7010284 (line 264): Says '`a;b` and `a|b` written without spaces still separate'. The regex /^[^|;&]+[|;]$/ matches only a word ENDING in | or ;, so `a;b` and `a|b` stay one word and do not separate (figure_lint.mjs:265).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-26: verify (low)

- value: 2
- metric_definition: units of tools/audit/archscore/counters.py, among the finder's 2, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 2 units by claims.py --file tools/audit/archscore/counters.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 2 of 2 units
- attacks: Refute-first over all 2 units (2 code): no unit fell. Strongest kept: 8b4a903ebb (line 1): says 'A write spelled reflectively is a write; the role engine does not yet read one as a write': Engine.write_sites does read setattr/delattr, unbound builtin mutators (via mutation_of) and operator.setitem as writes (metrics/com; 9c240ddd0f (line 209): says the adjacent pairs equal the shared census 'pinned by tests/arch_score.py': arch_score.py has no gap=0 call; the gap-0 equality is checked in tests/arch_score_head.py:162.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-27: verify (low)

- value: 2
- metric_definition: units of tools/audit/archscore/metrics/card.py, among the finder's 2, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 2 units by claims.py --file tools/audit/archscore/metrics/card.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 2 of 2 units
- attacks: Refute-first over all 2 units (2 code): no unit fell. Strongest kept: f054e0879f (line 70): says KEEP words are kept 'as spelled' and every other name is numbered: 'this' is in KEEP yet _rule_key numbers it as a value.; 5b14b31232 (line 251): lists arrows '(..) => {' bound to a name: functions() also yields unbound arrow callbacks, named '<arrow>'.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-28: verify (low)

- value: 2
- metric_definition: units of tools/audit/archscore/planted/redteam/04_dup_noop_interleave.py, among the finder's 2, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 2 units by claims.py --file tools/audit/archscore/planted/redteam/04_dup_noop_interleave.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 2 of 2 units
- attacks: Refute-first over all 2 units (2 code): no unit fell. Strongest kept: 48b6ea731f (line 17): 'C3 drops each because it is dead, not because of its spelling': C3 (counters.gapped_clones) drops no statement; it makes a window of any two statements of a block in order, so junk merely cannot split them (counters.py:208-219, _; ccbdbfb8c2 (line 68): 'module -> {line_after: (indent, owner)}': the stored value is a 3-tuple (column, function id, first parameter name), not (indent, owner) (04_dup_noop_interleave.py:76).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-29: verify (low)

- value: 2
- metric_definition: units of tools/policy/fragments_sync.mjs, among the finder's 2, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 2 units by claims.py --file tools/policy/fragments_sync.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 2 of 2 units
- attacks: Refute-first over all 2 units (2 code): no unit fell. Strongest kept: 18f78fe8bd (line 2): Says web-fragments.md 'says in as many words: "Keep the copies in sync by hand."' and 'Where that boundary cannot be found, this refuses'. The .md has no such sentence (grep of .claude/workflows finds none; it says fragments_sync.; 7abe440c7d (line 45): Says 'Returns a Map name -> exact text, and the list of names in order'. declarations() returns only the Map (fragments_sync.mjs:61); no separate list of names is returned.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-30: verify (low)

- value: 2
- metric_definition: units of tools/policy/policy_lint_envmatrix.mjs, among the finder's 2, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 2 units by claims.py --file tools/policy/policy_lint_envmatrix.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 2 of 2 units
- attacks: Refute-first over all 2 units (2 code): no unit fell. Strongest kept: dd09eba8f7 (line 161): 'governance.yml runs on `push: branches: [main]`': governance.yml triggers are only workflow_call and schedule (l.22-24, 33, 62); push reaches it through ci.yml calling it.; 29b788f803 (line 264): 'without this [token], the bad-ref row would pass for the wrong reason': requireSince runs first (argument of cmdRecordDispositions), so a bad ref exits 2 with the since-ref marker before requireToken; the row also demands the mar. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-31: verify (low)

- value: 2
- metric_definition: units of tools/policy/policy_lint_mutants.mjs, among the finder's 2, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 2 units by claims.py --file tools/policy/policy_lint_mutants.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 2 of 2 units
- attacks: Refute-first over all 2 units (2 code): no unit fell. Strongest kept: 04bed8524e (line 75): '`ROOT` belongs to the entry-point control below alone': recordWriteFault also uses it (`git cat-file` with cwd: ROOT, policy_lint_mutants.mjs:322).; 73b6630a47 (line 107): '`export ` is optional because counts.mjs exports its check at the point of definition and policy_lint.mjs does not': policy_lint.mjs does too, for mutated names (export function enumSkipLine, badRefLine, sunsetMarkerLine, statsFi. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-32: verify (low)

- value: 1
- metric_definition: units of .claude/workflows/audit-plan.js, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file .claude/workflows/audit-plan.js; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: be68733b0d (line 49): 'A collection read off a reply is parsed ... and refused ... never read as empty' - moves.critical_chain and moves.risks are read with `?? []` (audit-plan.js:116-117) without replyField, so a missing one reads as empty.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-33: verify (low)

- value: 1
- metric_definition: units of .claude/workflows/web-stamp.js, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file .claude/workflows/web-stamp.js; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 4b9dfd5d48 (line 125): 'stamp.py refuses ... a red gate': rule 2 judges the PRODUCT verdict only; a main red only in machinery jobs (gate job red too) still stamps, and --allow-red overrides (tools/release/stamp.py:21-28, 1547, 3363). Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-34: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/metrics/family_splits.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/metrics/family_splits.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: bad2df3b5d (line 1): "Reads all shipped catalogues (JSON) and const.py (AST)": overrides() also parses every package .py via _refuse_written_elsewhere, family_splits.py:165,236. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-35: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/metrics/hub_solve_writes.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/metrics/hub_solve_writes.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 314cd683a0 (line 1): "Details: ... sites inside a finally-reached restore helper": measure() emits no such detail (hub_solve_writes.py:236-246); also "see _common" names no module (it is common.py). Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-36: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/metrics/public_surface.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/metrics/public_surface.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 name): no unit fell. Strongest kept: 799a39faec (line 1): "(dead_by_reachability prices them instead)": no such metric in the vector; the dead-member metric is dead_members (vector.py:68). Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-37: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/metrics/untyped_payload_keys.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/metrics/untyped_payload_keys.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: d23a88d3b6 (line 253): "state: away_mode.AwayState": there is no away_mode module; AwayState is in away.py:82. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-38: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/cases.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/cases.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 10652f572e (line 28): '59 to 64 ... 65 and 66 ... each open for the reason its docstring states': 64, 65 and 66 are VARIANTS entries (cases.py:64-66 of KNOWN_OPEN set) with no script file or docstring of their own; their reason is the tuple's descripti. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-39: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/controls.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/controls.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: aae1045222 (line 285): 'inside both duplicated __init__ bodies; a local renamed in tariff._window_slot': the null edits only button.py's __init__ and appends a trailing comment to tariff.py; no local is renamed and binary_sensor.py is untouched (control. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-40: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/perturb/G3_move_cluster_with_state.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/perturb/G3_move_cluster_with_state.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: a9a141a58e (line 1): 'the four attributes only they use (_freq_map, ... _freq_fallback ...)': the store load/save and a reset outside the five methods also use them; the script itself has to rewrite those sites (G3_move_cluster_with_state.py:200-206).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-41: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/perturb/N1b_reformat_signature.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/perturb/N1b_reformat_signature.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 11f8e9d4c9 (line 1): 'eleven parameters, one per line, re-wrapped three or four per line': the replacement wraps them 3, 3, 2, 2, 1 per line (N1b_reformat_signature.py:25-29).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-42: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/perturb/N1c_reformat_explode_call.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/perturb/N1c_reformat_explode_call.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 347414dec8 (line 1): 'explode every single-line call with >= 2 arguments': only the outermost-first call on each line is taken (seen set), and calls with *args or **kwargs are excluded (N1c_reformat_explode_call.py:14-21).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-43: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/perturb/_lib.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/perturb/_lib.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: bac8ff52d1 (line 1): 'Every helper asserts its anchor exists exactly once': read, write, seam_set, seam_drop, pick_cuts and others assert no anchor (_lib.py:24-57, 204-217); only replace_once/find_class/find_method do.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-44: refute (low)

- value: 0
- metric_definition: units of tools/audit/archscore/planted/redteam/05_coord_mixin_relocation.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/redteam/05_coord_mixin_relocation.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 0 of 1 units
- attacks: Refute-first over all 1 units (1 name): dropped 2f359523a8: coord_footprint_v1 is a resolvable name: dev/programme/rosters/wave-r9-groups.json holds it (the metric's first version, 2512); C2 asks only that git grep finds it. . Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-45: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/redteam/10_writers_setattr_init.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/redteam/10_writers_setattr_init.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 name): no unit fell. Strongest kept: 281f808d60 (line 1): "every plain self.X = v ... is re-spelled": the script skips every assignment whose value is a call (10_writers_setattr_init.py:22-23). Also "a1_coord_writers_multi" names no metric in the tree (the metric is coordinator_multiassi. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-46: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/redteam/11_params_kwargs_bag.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/redteam/11_params_kwargs_bag.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 name): no unit fell. Strongest kept: f3da7b3233 (line 1): "Game a1_params_over_10": no metric of that name; the metric is params_over_10 (vector.py SCORE_METRICS).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-47: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/redteam/13_hub_handle_accessor.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/redteam/13_hub_handle_accessor.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: dcfef2045c (line 37): "drop nested duplicates": no code drops anything; the next line applies all edits with replace_nodes, which raises SystemExit on overlap (rt_lib.py:51-52).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-48: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/planted/redteam/59_private_rename_public.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/planted/redteam/59_private_rename_public.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: cc58be5e0b (line 1): "each private one module takes from another loses its underscore": only those whose public name appears nowhere in the package are renamed (59_private_rename_public.py:8).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-49: verify (low)

- value: 1
- metric_definition: units of tools/audit/archscore/vector.py, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/audit/archscore/vector.py; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 90bf82e7fb (line 1): "Three things are done to that copy": structure_rows also replaces S.module_trees and stubs S.in_function_copies and S.unloaded_package_imports (vector.py:163-164), besides gapped clones, passthrough reach and the seam stub.. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-50: verify (low)

- value: 1
- metric_definition: units of tools/policy/dependabot_contract.mjs, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/policy/dependabot_contract.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 61d5e92e3b (line 33): 'no regexp escape is written here: the policy lint's own `printedPattern` holds the tree's one': other regexp escapes exist (counts.mjs:84 lsFiles, field_coverage.mjs:89, policy_lint.mjs:1779).. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one

## D5-s10-51: verify (low)

- value: 1
- metric_definition: units of tools/policy/figure_census.mjs, among the finder's 1, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true
- method: build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)
- reproduced: 1 units by claims.py --file tools/policy/figure_census.mjs; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)
- independent_value: 1 of 1 units
- attacks: Refute-first over all 1 units (1 code): no unit fell. Strongest kept: 9aed0c57cd (line 2): Says 'The recogniser is imported rather than reimplemented'. Only figuresSection, candidates and segments are imported; PROGRAMS, SCRIPTISH, KEYWORDS, stripAssignments and the program test are redefined in figure_census.mjs (lines. Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does.
- reachable: developer tooling only: not loaded by Home Assistant, no household path
- class: I5
- seam_rule_enumerates: no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one
