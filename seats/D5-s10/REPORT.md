# D5-s10, audit round 13

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Cells: .claude/workflows/*.js, tools/policy/**, tests/g*, tests/features_m*, tools/audit/archscore/**.

## Method

Every unit the enumerator prints has a ledger row. Full unit texts come from text_ledger.units_of (dump.py), because the units command cuts text at 200 characters. Readers compared each unit with its code and gave code anchors; the seat ruled on each proposed contradiction. claims.py re-tests the accepted ones against the live tree and anchors.py the true rows. Five behaviours were driven (drive.py).

## Coverage

| step | universe | examined |
|---|---|---|
| D5.M1 | 0 | 0 |
| D5.M2 | 0 | 0 |
| D5.M3 | 8129 | 8129 |
| D5.M4 | 4403 | 4403 |

The seat holds no document: the command prints 0 rows (for D5-s1 it prints 495, so the command works). Redispatched items name docs/ or other seats' cells.

ledger_m3.tsv, text_ledger.py check --dim D6 --plant exit 0: 8129 rows, 0 unrowed. Strings of 14 words or more were read beside the code; the shorter ones had the path and length check only.

ledger_m4.tsv, text_ledger.py check --dim D5 --plant exit 0: 4403 rows, 0 unrowed. anchors.py re-tests every true row, claims.py every false one. Known open met here: D5-s8-01, D5-s8-06, D5-s8-07, D5-s10-08.

## Findings

### D5-s10-01 (medium, bug) features_model.py: the trajectory ceiling-law check sits after a return and never runs

The R.check at tests/features_model.py:7632, which its comment calls the bit-for-bit proof that the ceiling law is skipped only where it refuses nothing, is unreachable: it stands in _ct_uncertified after that function's return.

`_ct_uncertified` is at module level between the loop header block and the loop's own tail, so lines 7621-7638 became its dead tail. The loop above only builds models. Put back into the loop, the check runs 6 times and passes 6 times at the baseline: coverage is missing, no defect is hidden.

Value 1 checks: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/dead_check.py`. Perturbation: in memory, move the two lines of _ct_uncertified above the loop so that the block after them is the loop body -> 0.

### D5-s10-02 (medium, bug) guard_pins.py: 7 named pins cannot fail: a literal True, or a hasattr guard on a name production lacks

Seven pins in tests/guard_pins.py report ok without touching the code they name: one is assigned True, six guard a production name that does not exist and take True (or the test's own literals) instead.

`getattr(vs, "wood_valve_position", None)` and `hasattr(dl, "_draw_table")` fall to the other branch when the function is absent, so a rename or removal turns the pin green for good. Missing: valve_store.wood_valve_position, dhw_learning._draw_table, topology.kind_word, away.margin_to_floor, external_heat.wood_tank_margin, comfort_floor.comfort_floor_series; zone_solver._comfort_band is a bare True.

Value 7 pins: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/vacuous_pins.py`. Perturbation: in memory, give each missing production name and drop the literal True assignment -> 0.

### D5-s10-03 (medium, bug) CI lints no live wave roster: brief_lint's default run reads .claude/workflows, the rosters moved

The no-argument brief_lint run, the only one CI makes (tests.yml job briefs), names none of the 5 rosters in dev/programme/rosters/, while its comments say it lints the same files rosterIssues reads and reports their parse errors.

`files = defaultRun ? workflowFiles(ROSTER_FILE_RE) : args` scans .claude/workflows/, and rosterIssues reads ROSTERS_DIR. Linted by name, the rosters hold 4 errors that do not depend on the clone's refs (3 stale path:line pins in wave-r10, 1 missing carry file in wave-r11); 22 more rest on cited refs this clone lacks and are not counted.

Value 5 files: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/roster_lint.py --repo <git repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Perturbation: in a temporary worktree, put the rosters in the directory the default run scans -> 0.

### D5-s10-04 (low, bug) features_model.py: two checks are named for a case no call receives (space_flow=0, every layout)

_r3_2z_parity never reads space_flow_val, and the dividing-line loop never passes its layout on, so the checks named for space_flow=0 and for every layout repeat one case.

The parity helper builds the same plant for 0.0 and 1.0; the four layouts only label the failure list, and one of them (three_way) is no topology key.

Value 2 cases: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/drive.py`. Perturbation: in memory, make each unused case variable reach a call -> 0.

### D5-s10-05 (low, hygiene) web-*.js: mergePrompt hands one agent three grants whose own texts forbid holding them together

In web-fix-wave.js, web-stamp.js and web-triage.js GH_WRITE says never together with the merge grant and GH_MERGE says do not hold the read grant here, yet mergePrompt opens with all three.

The prompt interpolates ${GH_READ} ${GH_WRITE} ${GH_MERGE}, so the merging agent reads two orders it breaks by being dispatched.

Value 6 units (3 files; 2 in each): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --kind code --file .claude/workflows/web-fix-wave.js`. Perturbation: claims.py --perturb: take the forbidding words out of the grant texts in memory -> 0.

### D5-s10-06 (low, hygiene) guard_pins.py: 116 comment or message units the code contradicts (C1/C2)

116 units of tests/guard_pins.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

78 units cite a line number more than 5 lines from the code they describe or past the end of the file (valve_store.py, thermal_model.py and dhw_charges.py shrank); 15 name a function that exists nowhere; 23 misstate a behaviour or value. For example bdca9b120c at line 297: 'Without the `if signature == self.ceiling_notice` guard': no such guard; check_ceiling delegates to legionella_notices.ceiling, whose guard is `if signature == raised:`; bcaea0ac64 at line 331: '_drive_switch compares switch.failed with its memo and returns while they agree': _drive_switch just calls legionella_notices.write_failed; the compare-and-return is in write_failed (legionella_notices.py); 0a259e93ca at line 2072: 'dhw_learning.py:931 GUARD_OFF': the guard pinned (async_wait_for_dhw_keys) is at dhw_learning.py:940; 931 is inside quantile_window_targets

Value 116 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tests/guard_pins.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-07 (low, hygiene) policy_lint.mjs: 49 comment or message units the code contradicts (C1/C2)

49 units of tools/policy/policy_lint.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

9a6021d354 at line 87: 'Half this corpus's citations are .cursor/rules/*.mdc' -- a grep over the corpus files finds about 6 .mdc tokens against over 1000 py/md/mjs/js/json/yml/sh tokens.; 48aabc35bd at line 142: Budget file keys 'live under `.claude/`, which the grep below excludes' -- BUDGET_FILE is dev/governance/config/policy_budgets.json (policy_lint.mjs:1573), not under .claude/ (only excluded via the move map).; 1d9610d958 at line 208: 'A line range is only checked where the basename is unambiguous' -- ambiguous basenames are checked too: candidatesFor returns all and the citation errors when past the longest candidate (policy_lint.mjs:1437-1445).

Value 49 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/policy_lint.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-08 (low, hygiene) features_model.py: 40 comment or message units the code contradicts (C1/C2)

40 units of tests/features_model.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

ee7467429f at line 1402: "the lower-zone heat path travels through the scalar step, space trajectory and batch twin to the bit": the combi checks compare with np.allclose(atol=1e-12), not bit equality; 0924ebe595 at line 1495: "combi store's hot-water flux travels with the source through the scalar step and the batch twin to the bit": the combi comparisons are np.allclose(atol=1e-12); c5389d5b5e at line 1504: names `valve_two_zone_batch`, "lifted out of simulate_trajectory_batch"; no such symbol in custom_components or tests (grep -rn valve_two_zone_batch finds only this comment)

Value 40 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tests/features_model.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-09 (low, hygiene) brief_lint.mjs: 14 comment or message units the code contradicts (C1/C2)

14 units of tools/policy/brief_lint.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

8fb05e0c56 at line 1: "Four citation classes" (and "The same four classes lint a CARRY file"): lintBrief also runs two more, VERSION literals and derived counts (brief_lint.mjs:721-732).; a59ed10503 at line 95: "Rosters stay under `.claude/workflows/` until they are archived": live rosters wave-r9..r13-groups.json are in dev/programme/rosters/ (ROSTERS_DIR, brief_lint.mjs:901); only wave-3l remains under .claude/workflows.; 340b29dfda at line 199: "One directory is excluded": symbolInTree passes the list through excludeMoved, which also excludes every new location of a file moved out of .claude/ (tools/policy/*, dev/archive/carries/*, dev/governance/rules/...), counts.mjs:71-77.

Value 14 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/brief_lint.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-10 (low, hygiene) check-wave-script.mjs: 10 comment or message units the code contradicts (C1/C2)

10 units of tools/policy/check-wave-script.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

77cc7133dc at line 1: 'So this runs by hand, and by hand is better than not at all' is stale: .github/workflows/governance.yml runs it as job wave-script (the same comment says so below); also 'It was the last file in that position running by hand only' is history; d85effecaf at line 142: 'The rosters are discovered by scanning this directory': the script is in tools/policy/ but scans .claude/workflows via listDir; 0874c890b4 at line 620: "VERDICT_RE above decides" and "the extractor above skips it": check-wave-script.mjs defines no VERDICT_RE above this comment (it is in web-fix-wave.js), and the example extractor is below it (check-wave-script.mjs:656).

Value 10 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/check-wave-script.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-11 (low, hygiene) budget_raise_gate.py: 7 comment or message units the code contradicts (C1/C2)

7 units of tools/policy/budget_raise_gate.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

f724731232 at line 2: 'submitted on this exact head SHA' is false: approval() also accepts an approval on an earlier commit that approval_carries carries (gate passes it). Also 'ratchets compare against NaN and infinity ... and pass': structure.py cap_problem refuses non-finite; and codeowners_gap.py exists only under dev/audit/rounds, not as a live ; ebc2cff84a at line 105: 'or as the comment's issuecomment-<id> URL, and that word keeps it declared': MANDATE_CITE accepts a bare issuecomment URL, but AGENT_DECLARED matches no part of it, so a review citing only the URL (no 'mandate', no footer) is read as the owner's own; 28d2adf963 at line 331: 'the ratchets compare against them as caps: x <= nan and x <= inf never refuse': structure.py (and coverage, mutation, typing, stress via cap_problem, ci via _finite_number) refuse a non-finite cap before comparing

Value 7 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/budget_raise_gate.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-12 (low, hygiene) agreement.mjs: 6 comment or message units the code contradicts (C1/C2)

6 units of tools/policy/agreement.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

ae0f7b60ab at line 102: 'discovery holds the four copies to pair:' -- five files now carry the grammar: agreement.mjs, policy_lint.mjs, delivery_status.py, stamp.py and tools/audit/machinery_ratchet.py:94.; 10a79c5764 at line 350: 'merge_pr.sh and merge_train.py are what the scan finds today' -- the scan run on this tree finds 111 merge calls in 12 files (also gh_calls.py, gh_read.py, proof_watch.py, agy_cloud_admin_merge.py, web-*.js, fragments_sync.mjs, ...).; 7c77db74d4 at line 576: 'field_coverage.mjs matches whole paths' -- field_coverage.mjs:247 strips the same suffix with .replace, as counts.mjs:293 does.

Value 6 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/agreement.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-13 (low, hygiene) audit-find.js: 5 comment or message units the code contradicts (C1/C2)

5 units of .claude/workflows/audit-find.js fail D5-criteria C1 or C2: the code each sits on says otherwise.

c1b418259d at line 139: 'the D6 translation seats on B12' - B12 holds D6-s8..s11 only, but D6-s6 (translations/de.json, scopes.json D6.s6) is also a translation seat and sits on B13 (audit-find.js:162); D6-s3 (en.json) is on B3.; 0efe82f6a5 at line 208: 'overdue ... whose bound the item's age has reached' - code marks overdue at age >= bound - 1 (audit-find.js:212), one round before age reaches the bound.; d7daf3959e at line 471: 'Each collection read off a reply passes here ... never read as empty' - readable() passes `r[k] ?? []` (audit-find.js:529), reading a missing collection as empty; leadsSeat.findings (and converted, quiet.ungated) are read with `?? []` and never pass replyField.

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file .claude/workflows/audit-find.js`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-14 (low, hygiene) common.py: 5 comment or message units the code contradicts (C1/C2)

5 units of tools/audit/archscore/metrics/common.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

3ba9349ce4 at line 1: says the role engine is 'shared by hub_solve_writes, shared_inplace_writes and private_reach': there is no private_reach metric module using it; coordinator_private_reach comes from tests/structure.py. The engine users are hub_solve_writes, shared_inplace_writes, footprint and untyped_payload_keys.; 79e48f4d19 at line 85: says HA_CONVENTION_NAMES are 'tests/structure.py's lists': it holds names structure.py lacks (async_remove_config_entry_device, async_redact_data, async_get_engine, async_get_config_flow_dialect).; 5a880ab990 at line 214: says node_bindings is 'shared by every metric that follows a name': literal_clones follows names (C21) with its own binding walk (_local_specs) and never calls node_bindings or bindings.

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/metrics/common.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-15 (low, hygiene) field_coverage.mjs: 5 comment or message units the code contradicts (C1/C2)

5 units of tools/policy/field_coverage.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

974bfc64d2 at line 1: 'The set is policy_lint.mjs's CHECKS table, the programs codeowners_gap.py reports PINNED, and stamp.py's rule 4': derivedSet also adds 'carry_audit owed-carry' from tools/audit/carry_audit.py.; 093dbd97a3 at line 128: 'The tree's only reader of the live ruleset is counts.mjs:liveRequiredContexts': ci_rerun.py, gh_read.py ruleset_checks, ci-watch.sh and record_row.py also read the live ruleset/branch rules.; cfbf2a16f0 at line 233: 'the projection reads factor and from': the cost_draws projection also reads the cut's fixture and metric (tests/replay.py:1164-1166).

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/field_coverage.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-16 (low, hygiene) friction_issues.mjs: 5 comment or message units the code contradicts (C1/C2)

5 units of tools/policy/friction_issues.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

8de5e168a2 at line 2: Says the filer 'is the only step in that job that runs unsuppressed'. In governance.yml's record job the 'Show the friction filer refusing its own fixtures' step also runs with no `|| true` or continue-on-error.; 6f012c6b35 at line 324: Says '`null` is a POSITIVE statement that the call answered'. jsonCall never returns null as an answered marker: it returns JSON.parse of stdout (the parsed value) or 'unknown' (friction_issues.mjs, jsonCall).; db92979887 at line 795: 'The trigger line, exactly as printFindings emits it' -- only the prefix matches; the real would-open message (policy_lint.mjs:3312) has 'Counted as DISTINCT pull requests (...); recurrence is across occasions...' between 'threshold N.' and 'Not opened here', which the LINE fixture omits.

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/friction_issues.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-17 (low, hygiene) sweep.mjs: 5 comment or message units the code contradicts (C1/C2)

5 units of tools/policy/record-predicate/sweep.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

da70022b92 at line 2: '`today` IS the shipped predicate' / refused 'that the shipped predicate accepts': policy_lint's shipped checkRecord uses speaksFor (list anchor plus table-row PR links, policy_lint.mjs:2420-2427, 2545), not sweep's today: () => true.; 885a83c30d at line 72: '`cand` is what shipped': policy_lint's shipped checkRecord uses speaksFor (list anchor plus table-row PR links, policy_lint.mjs:2420-2427, 2545), not cand.; a79409c09d at line 87: 'the shipped `#N` anywhere test': policy_lint's shipped checkRecord uses speaksFor (list anchor plus table-row PR links, policy_lint.mjs:2420-2427, 2545), not an anywhere test.

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/record-predicate/sweep.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-18 (low, hygiene) web-fix-wave.js: 4 comment or message units the code contradicts (C1/C2)

4 units of .claude/workflows/web-fix-wave.js fail D5-criteria C1 or C2: the code each sits on says otherwise.

0ef766f4b2 at line 125: Invocation 'args: {repo, fork, session, groups}' omits groupsFile, which the script requires and throws without (web-fix-wave.js:148).; 5461c11045 at line 148: Example '.claude/workflows/wave-ux-groups.json' does not exist there; .claude/workflows holds only wave-3l-groups.json, and wave-ux-groups.json is archived under dev/archive/rosters/ (dev/archive/README.md:19).; 25901da37d at line 216: 'fix-review.md's standing absorb bullet': dev/governance/roles/fix-review.md has no absorb bullet (grep -i absorb over it and fixer.md: no hits); P-R11-SELFTEST-ABSORB appears in tools/audit/seat/selftest_absorb.py:11.

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file .claude/workflows/web-fix-wave.js`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-19 (low, hygiene) golden.py: 4 comment or message units the code contradicts (C1/C2)

4 units of tests/golden.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

d35b0501a5 at line 1: "diffs against it byte for byte": check_all json.loads the fixture and compares values per key (tests/golden.py:1520-1537); by default it does not diff fixtures at all but runs the drift comparison.; 3e5518d07a at line 319: "tiled, which is what the coordinator effectively does when the weather forecast runs out": the coordinator holds the last value flat (_pad_horizon, coordinator.py:1214-1216), it does not tile.; cc20e0844d at line 395: "the claim file says exactly what by" / "a shift here that the claim file does not account for": tests/golden/claimed_drift.txt has no legionella_off entry or account (searched legionella_off, 13.34).

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tests/golden.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-20 (low, hygiene) counts.mjs: 4 comment or message units the code contradicts (C1/C2)

4 units of tools/policy/counts.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

06bbdc59b8 at line 244: 'Two `gh api` calls, memoized per process': liveRequiredContexts calls gh for the branch view, the ruleset listing, and once more per ruleset id.; a9ff54556a at line 386: Comment sits on RULESET_TOKEN_HIDDEN but its first paragraph ('Every field ... is compared, except these, which GitHub rewrites ... field_coverage.mjs imports it as the ruleset arm's IGNORE list') describes RULESET_VOLATILE (counts.mjs:402); bypass_actors is not rewritten nor the IGNORE list.; c5e790a9ab at line 220: names .claude/workflows/policy_budgets.json

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/counts.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-21 (low, hygiene) gate_lock.py: 3 comment or message units the code contradicts (C1/C2)

3 units of tests/gate_lock.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

cfb4509a94 at line 88: 'Its reclaim tests read `flock_available` and `_abandoned_hold` on the directory they reclaim in': pool reclaim _free_slot only calls _orphaned (flock_available); _abandoned_hold is called only by take() on the single lease (tests/gate_lock.py); 24cf70a916 at line 641: 'the script(s) in run.sh's SCOPE_RUN file': run.sh leased() passes a per-step file holding that step's one script ($WORKDIR/lease.$LANE.$step), not SCOPE_RUN; e6dc26bb9d at line 1081: 'run.sh's SCOPE_RUN ... empty means MODE: FULL ... an empty scope is the exclusive lease': run.sh leased() passes a per-step one-script file, and for a step with no script answers `none` without calling needs-lease; SCOPE_RUN is never passed

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tests/gate_lock.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-22 (low, hygiene) generality_matrix.py: 3 comment or message units the code contradicts (C1/C2)

3 units of tests/generality_matrix.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

22fb5f74da at line 235: "Greedily complete any None cells": nothing is chosen greedily; None cells get the first level, vals[0] / pvals[0] (tests/generality_matrix.py:237-243).; 5fbd8c94ab at line 242: "Pick the value covering the most still-uncovered pairs for later axes": the code takes pvals[0] with no coverage count (tests/generality_matrix.py:243).; 919334ffec at line 893: Stale figures: "236-level yardstick" (population_axes now totals 240 levels); "Three CONF_*_ENABLED keys carry no DEFAULT_" (four: also CONF_DHW_COMBI_TANK_ENABLED); wood_coil dropped "on i=114" with rows i=37,51,93 (a houses() run drops it on i=128 and 158, and those rows are not combi+wood_coil).

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tests/generality_matrix.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-23 (low, hygiene) layering.py: 3 comment or message units the code contradicts (C1/C2)

3 units of tools/audit/archscore/metrics/layering.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

52be03b237 at line 1: "model, optimizer and learner modules take no homeassistant import" (dhw_learning.py:28, thermal_learning.py:19 import it; fixer.md step 17 says none *added*) and "numpy is used by nearly every module" (67 of 165 package .py import it); be81a5862a at line 296: "A name rebound ... [is] None": mod.tops keeps the first assignment (setdefault, common.py) and _module_const never checks rebinding, so a rebound name returns its first string (layering.py:296-310); 92b6757fb7 at line 378: "The walk reaches a call before the attribute read off it": C.walk is breadth-first (common.py walk), so the parent Attribute is visited before its value Call (layering.py:388)

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/metrics/layering.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-24 (low, hygiene) agreement_py.py: 3 comment or message units the code contradicts (C1/C2)

3 units of tools/policy/agreement_py.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

e116d0699c at line 1: 'the list is derived ... over the directories it puts on sys.path' -- it puts tools/pr on sys.path and imports figure_block, but SEARCH lacks tools/pr, so closure() (29 files) omits tools/pr/figure_block.py.; e13e425b5e at line 51: 'The directories this reader puts on sys.path' -- tools/pr is put on sys.path (figure_block) and is missing from SEARCH; tools/seat/, which it names, does not exist.; 3423d6e6c5 at line 504: "which asks the gate only when it finds the heading itself": policy_lint raiseJustification also runs budget_raise_gate.py when the diff paths include a *_budgets.json, heading or not (policy_lint.mjs:7986-7991).

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/agreement_py.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-25 (low, hygiene) figure_lint.mjs: 3 comment or message units the code contradicts (C1/C2)

3 units of tools/policy/figure_lint.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

064eb30d9f at line 2: Several claims fail. 'THE ONLY BODY-DERIVED DATA THAT REACHES A CHILD PROCESS is a subcommand word': with --at, inTree passes the body's path to git cat-file (figure_lint.mjs:377). 'The three refusals are': analyseGit also refuses an unknown git subcommand, and unreachable gh/git inventories are errors (352-358, 397). 'the check; ec6f5f3f08 at line 225: Says '`$(` and a backtick group opaquely so a substitution never splits a token'. lex() has branches for backslash, quotes and `$(` only; a backtick is an ordinary character, so a backtick substitution containing spaces or pipes is split (figure_lint.mjs:229-252).; 54c7010284 at line 264: Says '`a;b` and `a|b` written without spaces still separate'. The regex /^[^|;&]+[|;]$/ matches only a word ENDING in | or ;, so `a;b` and `a|b` stay one word and do not separate (figure_lint.mjs:265).

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/figure_lint.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-26 (low, hygiene) counters.py: 2 comment or message units the code contradicts (C1/C2)

2 units of tools/audit/archscore/counters.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

8b4a903ebb at line 1: says 'A write spelled reflectively is a write; the role engine does not yet read one as a write': Engine.write_sites does read setattr/delattr, unbound builtin mutators (via mutation_of) and operator.setitem as writes (metrics/common.py write_sites), used by hub_solve_writes.; 9c240ddd0f at line 209: says the adjacent pairs equal the shared census 'pinned by tests/arch_score.py': arch_score.py has no gap=0 call; the gap-0 equality is checked in tests/arch_score_head.py:162.

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/counters.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-27 (low, hygiene) card.py: 2 comment or message units the code contradicts (C1/C2)

2 units of tools/audit/archscore/metrics/card.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

f054e0879f at line 70: says KEEP words are kept 'as spelled' and every other name is numbered: 'this' is in KEEP yet _rule_key numbers it as a value.; 5b14b31232 at line 251: lists arrows '(..) => {' bound to a name: functions() also yields unbound arrow callbacks, named '<arrow>'.

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/metrics/card.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-28 (low, hygiene) 04_dup_noop_interleave.py: 2 comment or message units the code contradicts (C1/C2)

2 units of tools/audit/archscore/planted/redteam/04_dup_noop_interleave.py fail D5-criteria C1 or C2: the code each sits on says otherwise.

48b6ea731f at line 17: 'C3 drops each because it is dead, not because of its spelling': C3 (counters.gapped_clones) drops no statement; it makes a window of any two statements of a block in order, so junk merely cannot split them (counters.py:208-219, _windows).; ccbdbfb8c2 at line 68: 'module -> {line_after: (indent, owner)}': the stored value is a 3-tuple (column, function id, first parameter name), not (indent, owner) (04_dup_noop_interleave.py:76).

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/redteam/04_dup_noop_interleave.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-29 (low, hygiene) fragments_sync.mjs: 2 comment or message units the code contradicts (C1/C2)

2 units of tools/policy/fragments_sync.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

18f78fe8bd at line 2: Says web-fragments.md 'says in as many words: "Keep the copies in sync by hand."' and 'Where that boundary cannot be found, this refuses'. The .md has no such sentence (grep of .claude/workflows finds none; it says fragments_sync.mjs refuses a differing copy), and declarations() just flushes at end of input with no boundary refu; 7abe440c7d at line 45: Says 'Returns a Map name -> exact text, and the list of names in order'. declarations() returns only the Map (fragments_sync.mjs:61); no separate list of names is returned.

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/fragments_sync.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-30 (low, hygiene) policy_lint_envmatrix.mjs: 2 comment or message units the code contradicts (C1/C2)

2 units of tools/policy/policy_lint_envmatrix.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

dd09eba8f7 at line 161: 'governance.yml runs on `push: branches: [main]`': governance.yml triggers are only workflow_call and schedule (l.22-24, 33, 62); push reaches it through ci.yml calling it.; 29b788f803 at line 264: 'without this [token], the bad-ref row would pass for the wrong reason': requireSince runs first (argument of cmdRecordDispositions), so a bad ref exits 2 with the since-ref marker before requireToken; the row also demands the marker. Only the null control needs the token.

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/policy_lint_envmatrix.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-31 (low, hygiene) policy_lint_mutants.mjs: 2 comment or message units the code contradicts (C1/C2)

2 units of tools/policy/policy_lint_mutants.mjs fail D5-criteria C1 or C2: the code each sits on says otherwise.

04bed8524e at line 75: '`ROOT` belongs to the entry-point control below alone': recordWriteFault also uses it (`git cat-file` with cwd: ROOT, policy_lint_mutants.mjs:322).; 73b6630a47 at line 107: '`export ` is optional because counts.mjs exports its check at the point of definition and policy_lint.mjs does not': policy_lint.mjs does too, for mutated names (export function enumSkipLine, badRefLine, sunsetMarkerLine, statsFindings).

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/policy_lint_mutants.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-32 (low, hygiene) audit-plan.js: 1 comment or message unit the code contradicts (C1/C2)

1 unit of .claude/workflows/audit-plan.js fails D5-criteria C1 or C2: the code each sits on says otherwise.

be68733b0d at line 49: 'A collection read off a reply is parsed ... and refused ... never read as empty' - moves.critical_chain and moves.risks are read with `?? []` (audit-plan.js:116-117) without replyField, so a missing one reads as empty.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file .claude/workflows/audit-plan.js`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-33 (low, hygiene) web-stamp.js: 1 comment or message unit the code contradicts (C1/C2)

1 unit of .claude/workflows/web-stamp.js fails D5-criteria C1 or C2: the code each sits on says otherwise.

4b9dfd5d48 at line 125: 'stamp.py refuses ... a red gate': rule 2 judges the PRODUCT verdict only; a main red only in machinery jobs (gate job red too) still stamps, and --allow-red overrides (tools/release/stamp.py:21-28, 1547, 3363)

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file .claude/workflows/web-stamp.js`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-34 (low, hygiene) family_splits.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/metrics/family_splits.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

bad2df3b5d at line 1: "Reads all shipped catalogues (JSON) and const.py (AST)": overrides() also parses every package .py via _refuse_written_elsewhere, family_splits.py:165,236

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/metrics/family_splits.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-35 (low, hygiene) hub_solve_writes.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/metrics/hub_solve_writes.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

314cd683a0 at line 1: "Details: ... sites inside a finally-reached restore helper": measure() emits no such detail (hub_solve_writes.py:236-246); also "see _common" names no module (it is common.py)

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/metrics/hub_solve_writes.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-36 (low, hygiene) public_surface.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/metrics/public_surface.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

799a39faec at line 1: "(dead_by_reachability prices them instead)": no such metric in the vector; the dead-member metric is dead_members (vector.py:68)

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/metrics/public_surface.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-37 (low, hygiene) untyped_payload_keys.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/metrics/untyped_payload_keys.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

d23a88d3b6 at line 253: "state: away_mode.AwayState": there is no away_mode module; AwayState is in away.py:82

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/metrics/untyped_payload_keys.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-38 (low, hygiene) cases.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/cases.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

10652f572e at line 28: '59 to 64 ... 65 and 66 ... each open for the reason its docstring states': 64, 65 and 66 are VARIANTS entries (cases.py:64-66 of KNOWN_OPEN set) with no script file or docstring of their own; their reason is the tuple's description string.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/cases.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-39 (low, hygiene) controls.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/controls.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

aae1045222 at line 285: 'inside both duplicated __init__ bodies; a local renamed in tariff._window_slot': the null edits only button.py's __init__ and appends a trailing comment to tariff.py; no local is renamed and binary_sensor.py is untouched (controls.py:285-288).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/controls.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-40 (low, hygiene) G3_move_cluster_with_state.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/perturb/G3_move_cluster_with_state.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

a9a141a58e at line 1: 'the four attributes only they use (_freq_map, ... _freq_fallback ...)': the store load/save and a reset outside the five methods also use them; the script itself has to rewrite those sites (G3_move_cluster_with_state.py:200-206).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/perturb/G3_move_cluster_with_state.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-41 (low, hygiene) N1b_reformat_signature.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/perturb/N1b_reformat_signature.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

11f8e9d4c9 at line 1: 'eleven parameters, one per line, re-wrapped three or four per line': the replacement wraps them 3, 3, 2, 2, 1 per line (N1b_reformat_signature.py:25-29).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/perturb/N1b_reformat_signature.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-42 (low, hygiene) N1c_reformat_explode_call.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/perturb/N1c_reformat_explode_call.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

347414dec8 at line 1: 'explode every single-line call with >= 2 arguments': only the outermost-first call on each line is taken (seen set), and calls with *args or **kwargs are excluded (N1c_reformat_explode_call.py:14-21).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/perturb/N1c_reformat_explode_call.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-43 (low, hygiene) _lib.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/perturb/_lib.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

bac8ff52d1 at line 1: 'Every helper asserts its anchor exists exactly once': read, write, seam_set, seam_drop, pick_cuts and others assert no anchor (_lib.py:24-57, 204-217); only replace_once/find_class/find_method do.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/perturb/_lib.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-44 (low, hygiene) 05_coord_mixin_relocation.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/redteam/05_coord_mixin_relocation.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

2f359523a8 at line 1: "Game coord_footprint_v1": no metric of that name; the metric is coord_footprint (vector.py SCORE_METRICS); searched tools/ and tests/ for coord_footprint_v1, only this docstring.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/redteam/05_coord_mixin_relocation.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-45 (low, hygiene) 10_writers_setattr_init.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/redteam/10_writers_setattr_init.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

281f808d60 at line 1: "every plain self.X = v ... is re-spelled": the script skips every assignment whose value is a call (10_writers_setattr_init.py:22-23). Also "a1_coord_writers_multi" names no metric in the tree (the metric is coordinator_multiassigned_attrs).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/redteam/10_writers_setattr_init.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-46 (low, hygiene) 11_params_kwargs_bag.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/redteam/11_params_kwargs_bag.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

f3da7b3233 at line 1: "Game a1_params_over_10": no metric of that name; the metric is params_over_10 (vector.py SCORE_METRICS).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/redteam/11_params_kwargs_bag.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-47 (low, hygiene) 13_hub_handle_accessor.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/redteam/13_hub_handle_accessor.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

dcfef2045c at line 37: "drop nested duplicates": no code drops anything; the next line applies all edits with replace_nodes, which raises SystemExit on overlap (rt_lib.py:51-52).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/redteam/13_hub_handle_accessor.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-48 (low, hygiene) 59_private_rename_public.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/planted/redteam/59_private_rename_public.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

cc58be5e0b at line 1: "each private one module takes from another loses its underscore": only those whose public name appears nowhere in the package are renamed (59_private_rename_public.py:8).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/redteam/59_private_rename_public.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-49 (low, hygiene) vector.py: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/audit/archscore/vector.py fails D5-criteria C1 or C2: the code each sits on says otherwise.

90bf82e7fb at line 1: "Three things are done to that copy": structure_rows also replaces S.module_trees and stubs S.in_function_copies and S.unloaded_package_imports (vector.py:163-164), besides gapped clones, passthrough reach and the seam stub.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/vector.py`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-50 (low, hygiene) dependabot_contract.mjs: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/policy/dependabot_contract.mjs fails D5-criteria C1 or C2: the code each sits on says otherwise.

61d5e92e3b at line 33: 'no regexp escape is written here: the policy lint's own `printedPattern` holds the tree's one': other regexp escapes exist (counts.mjs:84 lsFiles, field_coverage.mjs:89, policy_lint.mjs:1779).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/dependabot_contract.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

### D5-s10-51 (low, hygiene) figure_census.mjs: 1 comment or message unit the code contradicts (C1/C2)

1 unit of tools/policy/figure_census.mjs fails D5-criteria C1 or C2: the code each sits on says otherwise.

9aed0c57cd at line 2: Says 'The recogniser is imported rather than reimplemented'. Only figuresSection, candidates and segments are imported; PROGRAMS, SCRIPTISH, KEYWORDS, stripAssignments and the program test are redefined in figure_census.mjs (lines 48-66, 78-88).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/policy/figure_census.mjs`. Perturbation: claims.py --perturb: correct the wording of each unit in memory -> 0.

## Non-findings

- known open D5-s10-08 and D5-s8-06 still reproduce: comment units with a sentence over 40 words in the seat's cells: 179 units in 56 files (full text; the units command cuts text at 200 characters and would show 0) (`python3 dev/audit/rounds/round13/D5/s10/mech.py <dump.jsonl>`)
- known open D5-s8-01 still reproduces: policy_lint.mjs names .claude/workflows/corpus_excluded.json and docs/delivery/<N>.md: units 3267228509 and e97c20b538, rowed false and left out of this seat's findings (`python3 dev/audit/rounds/round13/D5/s10/mech.py <dump.jsonl>`)
- known open D5-s8-07: the ledger tool's line numbers differ from the unit's real line: 58 of 4403 units (`python3 dev/audit/rounds/round13/D5/s10/dump.py --seat D5-s10 --dim D5`)
- The unreachable ceiling-law check hides no failure: revived_runs=6, revived_failures=0 (`python3 dev/audit/rounds/round13/D5/s10/dead_check.py`)
- No other check of tests/ or tools/ Python stands after an unconditional return or raise: 1 site, tests/features_model.py:7619 (`AST walk as in dead_check.py over tests/*.py and tools/**/*.py`)
- agreement_py.py's restore list omits tools/pr, but the job restores tools/pr/*.py by glob, so figure_block.py is the base's copy: restored; only the comment and SEARCH are wrong (`read of .github/workflows/governance.yml:2180`)
- Old learner method names in tests/features_model.py comments resolve: 10 units judged not contradictions (`tests/harness.py:1020-1045 alias table`)
- Units rowed true keep their code anchors: 5400 units of the same number (`python3 dev/audit/rounds/round13/D5/s10/anchors.py`)
- Few comments only restate their statement (C3) or only recount history (C4): 13 and 2 candidates of 4400 units (`python3 dev/audit/rounds/round13/D5/s10/concise.py <dump.jsonl>`)

## Harnesses

- dev/audit/rounds/round13/D5/s10/dump.py
- dev/audit/rounds/round13/D5/s10/mech.py
- dev/audit/rounds/round13/D5/s10/linecite.py
- dev/audit/rounds/round13/D5/s10/claims.py
- dev/audit/rounds/round13/D5/s10/anchors.py
- dev/audit/rounds/round13/D5/s10/concise.py
- dev/audit/rounds/round13/D5/s10/dead_check.py
- dev/audit/rounds/round13/D5/s10/vacuous_pins.py
- dev/audit/rounds/round13/D5/s10/roster_lint.py
- dev/audit/rounds/round13/D5/s10/drive.py

## Unfinished

- D5.M3: Strings under 14 words were checked for paths and length only, not read beside the code.
- D5.M4: A true row was read once and holds by one to three code anchors. A blind second reading of 120 true rows found 0 the code contradicts (118 confirmed, 2 judged history or outside fact; 3 more describe a pinned older tree the reader could not open), so a similar share of the other true rows may be wrong.
- D5.M4: C3 (restatement) and C4 (history) were not judged unit by unit: a rule proposed 13 and 2 candidates (concise.py), read by the seat; most are section labels. C5's undefined-term half has no executed check.
- D5.M4: 66 stale rows: readers report a wrong line citation, but the code described is within 5 lines or their anchor was the cited line, so claims.py does not count them. Issue numbers were not resolved (no GitHub).

## Leads

- unknown: dev/programme/rosters/wave-r10-groups.json R10-RELAY-NOBODY-STALL: three stale path:line pins (cloud_relay.sh:765 and :808, ledger.py:609) that CI never lints
- unknown: dev/programme/rosters/wave-r11-groups.json R12-D0-CONTINUATION-GUARD: cites dev/programme/carries/carry-3881.json, absent from the tree
- unknown: tools/policy/brief_lint.mjs LEGACY_CONTROL_CAP: the cap is 14 and the set holds 11, so a set said only to shrink can grow by three

## Exposure

Read: the task list of known open findings, COMMON.md, D5.md, D5-criteria.md, dev/audit/README.md. Comments cite earlier finding ids; none was looked up. No GitHub. Helper agents read the units beside the code and proposed verdicts; the seat ruled on every proposed contradiction and ran every harness.
