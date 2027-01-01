# D6-s5, round 13: documentation claims of the governance, instrument and development documents

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Counts only; no timing is claimed.

## Result

4225 units in 198 files: 2868 true, 268 false, 19 stale, 264 unverifiable, 806 without a claim. 77 findings, 20 non-findings.

## Method

`units.tsv` is the enumerator's output for the seat. `checks/*.jsonl` holds one read-only command per claim and the pattern its output must show; `run_checks.py` runs them all and writes `LEDGER.tsv`. A command that does not show its pattern is rowed unverifiable, never decided. Helpers proposed the commands. The seat read every contradiction with its deciding line. Of the true rows it read all in the product modules, steward, web-fragments, most rule files and the first part of setup.md, and about a third in the handover, the rulings, dev/README.md and about forty instrument pages; the true rows of the other instrument pages, tests/README.md, INSTRUMENTS.md, sweep_template.md and archscore's ABOUT.md rest on their executed command and a helper's reading. It overruled contradictions that were only strict readings (`checks/zz_judge.jsonl`). The product modules' messages were judged by the seat alone.

Part 2 took up the claims part 1 left undecided: it read Claude Code's published documentation (`DOCS.txt`) and Home Assistant's published packages (`HA_FACTS.txt`) and gh 2.98's source (`GH_FLAGS.txt`), tried the host-tool facts, ran every documented self-test under the repository's offline spy (`SELFTESTS.tsv`) and ran the archscore case part 1 stopped until it ran out of memory, twice (`HUB_NOFILTER.jsonl`). Findings 01 to 77 keep their ids.

## Findings

### D6-s5-01 — Every flow meter logs that no reader converts its unit, while the same read converts it to kg/s

inputs.InputReader.read_flow_kg_s logs 'reports unit %r, which no reader converts; adopting the raw state value' for all 8 flow units it converts to kg/s in the same call.

- severity low, bug, class guess I5
- value: 8 flow units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/message_probes.py`
- perturbation: message_probes.py --perturb: the log's unit test also knows FLOW_UNIT_TO_KG_S → 0
- fix: _value_in_model_units: do not log a unit a caller's own table converts (pass the table, or log in the caller once the conversion failed).

read() runs _value_in_model_units first; its log tests only temperature, energy and POWER_UNIT_TO_KW, and read_flow_kg_s converts the kept raw value right after with FLOW_UNIT_TO_KG_S. At DEBUG a correct flow meter reads as one with a wrong unit. Resembles open D6-s6-14 (log strings of coordinator.py); other file, other mechanism.

### D6-s5-02 — Heat-curve log says the day's write limit was reached when one write is still held back

heat_curve._write_persistent_target logs 'N writes a day reached, refused until tomorrow' when the day's record holds N-1 writes, at each budget tried (4, 8, 12).

- severity low, bug, class guess I5
- value: 1 writes overstated
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/message_probes.py`
- perturbation: message_probes.py --perturb: '+ 2 > budget' becomes '+ 1 > budget' → 0
- fix: Say that the last write is kept for the restore, or print the writes made.

The refusal is writes_today + 2 > budget: one write is kept for the restore. The line prints the configured budget as reached. Resembles open D6-s6-14; other file, other mechanism.

### D6-s5-03 — Two factory-reset reasons in entry_config.py state an effect the shipped default does not have

entry_config._WIRING says a default main fuse arms the fuse guard and the default solar source leaves an assigned radiation sensor unread; EntryConfig.fuse_kw is None at the default and the coordinator reads the sensor whatever the source is.

- severity low, hygiene, class guess I5
- value: 0 fuse guards armed by the default
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/fuse_default.py`
- perturbation: fuse_default.py --perturb: const.DEFAULT_MAIN_FUSE_A 0 -> 16 → 1
- fix: Reword both reasons, or drop them if the reset need not keep the keys.

const.DEFAULT_MAIN_FUSE_A is 0, which fuse_kw maps to None; coordinator.py:4310 reads CONF_SOLAR_RADIATION_ENTITY every cycle. Both strings are the recorded reason a reset keeps the key.

### D6-s5-04 — The documented lease command answers wrongly for more than half of the gate scripts

`python3 tests/gate_lock.py needs-lease <script>`, the command dev/README.md gives for finding a script's lease, answers other than the gate's own call for 25 of the 47 gate scripts.

- severity low, bug, class guess I4
- value: 25 scripts
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/needs_lease_arg.py`
- perturbation: needs_lease_arg.py --perturb: needs_lease takes the script's name itself → 0
- fix: Let needs-lease accept a script path, or document the file argument.

The argument is run.sh's SCOPE_RUN file, a list of script names; given a script, the command reads that script's own words as names, so an unknown word joins the slots and tests/entities.py answers 'lease'. It never errors. gate-scoping.md names the command without its argument.

### D6-s5-05 — .claude/skills/steward/SKILL.md: 1 statement the tree contradicts

.claude/skills/steward/SKILL.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file .claude/skills/steward/SKILL.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file .claude/skills/steward/SKILL.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 64 (`1df355cdb5`, false): gate grades only REQUIRED[event class] (gate.py:213): the kernel-points unit is never required and arch-score is not required on a PR outside custom_components (gate.py:101-105), so gate is not red whenever a unit is

### D6-s5-06 — .claude/workflows/web-fragments.md: 3 statements the tree contradicts

.claude/workflows/web-fragments.md states 3 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 3 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file .claude/workflows/web-fragments.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file .claude/workflows/web-fragments.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`cb80f63d60`, false): .claude/workflows/ holds 3 web-*.js (web-fix-wave.js, web-stamp.js, web-triage.js), not 4
- line 10 (`28fa0376e8`, false): The block says MODE: FULL prints ZERO selected scripts; the FULL arm prints no count at all, only the SCOPED arm does (tests/closure.py:3435-3440)
- line 149 (`aa1b680fc8`, false): The worktree root is not a parameter of the scripts: web-fix-wave.js:80-112 hard-code /home/user/wt/ and its args (line 141) carry no root

### D6-s5-07 — .github/PULL_REQUEST_TEMPLATE.md: 1 statement the tree contradicts

.github/PULL_REQUEST_TEMPLATE.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file .github/PULL_REQUEST_TEMPLATE.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file .github/PULL_REQUEST_TEMPLATE.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 20 (`5432553c6f`, false): the heading is '## Raise justification' (tools/policy/budget_raise_gate.py:158); tools/policy/policy_lint.mjs:7203 REQUIRED_H2 has no '## Architecture score' heading

### D6-s5-08 — CLAUDE.md: 6 statements the tree contradicts

CLAUDE.md states 6 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 6 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file CLAUDE.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file CLAUDE.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 11 (`14a1d7af54`, false): MODE: FULL line (tests/closure.py:3436) prints no script count; only MODE: SCOPED (tests/closure.py:3439) prints a count, so FULL does not print zero
- line 88 (`2df22548cc`, false): A stated count that matches the tree is accepted: tools/policy/counts.mjs:562 skips got === want, so only a wrong count (or any structure-metric literal, brief_lint.mjs:718) is an error; brief-citations.md says 'stated tree counts must match'.
- line 101 (`a6d7dcd665`, false): checkPrBody (tools/policy/policy_lint.mjs:8146) also requires '## Approval' (POLICY_H2, :7204) on a policy diff; the template has no such heading, and the contract is code in policy_lint.mjs, not the template file.
- line 121 (`f01a6eec44`, false): plan-review.md's last paragraph: after two revise rounds the plan goes to the owner with the open points, so approve is not the only way to the owner (dev/governance/roles/plan-review.md).
- line 136 (`75ca6a2b45`, false): Not all briefs are in the owner's words: D16.md says its wording was drafted by the seat under mandate, and D17.md is worded as D16's is (dev/governance/dimensions/D16.md, D17.md).
- line 188 (`ac7cde8747`, stale): The Delivery-status table is frozen (dev/programme/plan-2026-09-open-issues.md:154) and holds merge rows; a filed issue does not enter it. It needs a disposition under delivery-status-tracking.md, not a table entry.

### D6-s5-09 — dev/README.md: 15 statements the tree contradicts

dev/README.md states 15 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 16 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/README.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/README.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 13 (`123890f7b6`, false): tests/doc_claims.py drops every non-mermaid fence before resolving (_units and named_element_findings, _FENCE.sub) and reads only mermaid fences, so paths in dev/README.md's ```text blocks (the layout tree, the harness command) are never resolved; bare .json/.yaml/.toml names in prose are skipped too (file_and_args)
- line 77 (`9746edc013`, false): not every brief is in the owner's words: D16.md:3-6 says its wording was drafted by the seat under mandate, and D17.md is worded the same way
- line 96 (`a70d1ee92b`, false): not one finder per scope: from round 13 product-dimension seats run an independent twin (.claude/workflows/audit-find.js:430); a null control is owed only for cost, gain or time claims (COMMON.md:56; finding.schema.json requires it only for cpu/wall)
- line 112 (`223595aa19`, false): only a head whose OWN diff moved is blocked (head-moved); a verdict carries to a later head whose own diff is unchanged (fix-review.md:76,87)
- line 115 (`b35ce5f1c8`, false): merge_train.py has no pitch (0 hits); the pitch is record_row.py:341's pacing of record pull requests (stop-at-first-refusal holds by default)
- line 136 (`3a655cc683`, false): needs-lease takes run.sh's SCOPE_RUN file (a list of script names), not a script: given a script path it reads that file's words as names (tests/gate_lock.py:1080-1102,1366)
- line 266 (`1899c03352`, stale): figure names roster branch handoff/audit-r11-roster and state branch handoff/audit-r11-plan; the code derives both from the newest roster, now round 13 (roster_lib.py:351-355, state_docs.py:118)
- line 406 (`9b700053cd`, false): Two orchestrator (person) rows cite a script, not a contract or instrument guide: cloud_dispatch.py and cloud_relay.sh (dev/README.md:357,363); the heartbeat row cites a guide line saying the owner, not the orchestrator, schedules it
- line 458 (`e62ff3e749`, false): The figure draws four beat jobs, not three: roster-drain, plan-beat, opener and postmerge-drain (jobs --> post, dev/README.md; beat_jobs.py:451), and postmerge writes the drawn ledger
- line 458 (`044d3bd183`, false): The churn beat job runs churn_guard.py scan, which on a CHURN-CP line at a merge verdict runs train.sh add --front (merge_train.py add) (churn_guard.py:280; beat_jobs.py:750)
- line 466 (`4fcba52d33`, false): cloud_dispatch.py records through bus.sh only for role reviewer (`if role == "reviewer": ... _bus_dispatch`); a fixer or designer dispatch publishes the ref with no bus.sh record (cloud_dispatch.py dispatch_group)
- line 497 (`79ab2d4919`, stale): the roster branch is derived from the newest roster round (roster_lib.round_branch), which is wave-r13 here: handoff/audit-r13-roster, not the round-10 name
- line 517 (`3aa943979b`, false): Opening the PR does not open reviewer-fire: the only opener is the relay's job_tail after it UPDATES an existing PR (cloud_relay.sh:757; a body-only run returns first), and open_pr.sh/open_driver.py never write it; so 'Note over RL,M: handoff-no-pr closes, reviewer-fire opens' is wrong for a newly opened PR
- line 555 (`04517af0b5`, false): fix-review.md step 12 says re-read the head and state which numbers survive or were re-taken, a merge verdict carries to a later head whose own diff is unchanged, and head-moved blocks when the own diff moved (fix-review.md:74-87), not merely the SHA
- line 565 (`e1ac8c1e9f`, false): cloud_dispatch.py does not write the dispatch record: bus.sh appends $S/dispatched, and cloud_dispatch calls it only for reviewer seats; for the fixer's group assignment it writes the dispatch ref
- line 585 (`4fa5bcbc30`, false): not each: r10_gate_stale_jobs/tally.py's header is one line with no way to run it, and harnesses/emitter_evidence_p1.py's header states no run command (tally.py:2, emitter_evidence_p1.py:1)

### D6-s5-10 — dev/audit/README.md: 11 statements the tree contradicts

dev/audit/README.md states 11 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 11 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/audit/README.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/audit/README.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 13 (`e9debae297`, false): not every tools/audit/seat instrument carries --self-test: row_position.py, plan_phases.py, wt_sync.sh, remerge_main.sh have none
- line 78 (`13cdd8ffe6`, false): PRODUCTION_SLOTS is defined in tools/audit/seat/pr_cap.py:73, not in tools/plan/replan.py (only DEFAULT_CAPS is, replan.py:162)
- line 91 (`70e0f14cd1`, false): decision 0016 says nothing about deferral; it rules the major version (dev/governance/decisions/0016-a-major-version-is-a-closed-audit-round.md:1). The no-deferral ruling is dev/programme/RULINGS.md:434
- line 140 (`bfeeb35349`, false): tests/harness.py inserts absolute paths anchored on __file__, not relative ones (tests/harness.py:24-31); only golden.py's tests/golden is relative (tests/golden.py:58)
- line 164 (`6820c3b1c4`, false): the exclusive lease also serialises tests/harness_headers.py, not stress.py alone (tests/gate_lock.py:119); multi-minute scripts share four slots (tests/run.sh:377-382)
- line 182 (`d407b35c76`, false): coordinator_scenarios() returns 6 topologies, including coord_pv_forecast_sensor (tests/golden.py:930), not 5
- line 187 (`34d5911124`, false): sweep_combinations() yields 55 combinations, not 51 (tests/stress.py:3783)
- line 208 (`939ed70096`, stale): the SLOW_GATED comment no longer places a run.sh-gating assertion in entities.py: it says entities.py excludes SLOW_GATED from its full-plan list (tests/closure.py:264), which exists (tests/entities.py:46220)
- line 210 (`2a553acdaa`, false): the scrub is installed by HeatPumpOptimizerEntity.__init_subclass__ (custom_components/heatpump_optimizer/entity.py:344), covering native temperatures too; HeatPumpOptimizerSensorBase has none
- line 213 (`9f5c1e7863`, false): _multi_start_minimize has no sleep(0.002) between starts: it calls _gil_yield() = sleep(0) inside each objective evaluation (optimizer.py:1623,1658); sleep(0.002) remains only at 1526 and 5502
- line 244 (`83010500c7`, false): the sweep has 55 scenarios, not 51 (tests/stress.py:3783)

Open D6-s5-01 names other sentences of this file.

### D6-s5-11 — rules/brief-citations.md: 1 statement the tree contradicts

dev/governance/rules/brief-citations.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/brief-citations.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/brief-citations.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 36 (`e09e481f37`, false): The GOOD example says the phrase is still at tests/entities.py:7305; it is now only at tests/entities.py:28379.

Open D6-s5-03 names other sentences of this file.

### D6-s5-12 — rules/ci-autofix.md: 2 statements the tree contradicts

dev/governance/rules/ci-autofix.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/ci-autofix.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/ci-autofix.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 23 (`10eac2a8b9`, false): mutation-autofix goes red WITH a pushed bot commit when status is changed and survivors remain (tests/closure.py AUTOFIX_SURVIVOR_GRADED/autofix_report); the file says so itself a paragraph later.
- line 56 (`3ab8acea00`, false): It also fires after an INERT READS UNDER-APPROXIMATED report: the guard passes on either heading and stale_scripts includes the INERT entries (tests/closure.py).

### D6-s5-13 — rules/claim-files.md: 1 statement the tree contradicts

dev/governance/rules/claim-files.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/claim-files.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/claim-files.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 1 (`0f377c62eb`, false): Conflicts are not only prevented: GitHub has no driver, PRs turn DIRTY and merge-main.yml repairs them after the fact (.github/workflows/merge-main.yml).

### D6-s5-14 — rules/delivery-status-tracking.md: 3 statements the tree contradicts

dev/governance/rules/delivery-status-tracking.md states 3 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 3 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/delivery-status-tracking.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/delivery-status-tracking.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 13 (`4a8f52d260`, false): tools/audit/seat/open_pr.sh:205 commits a per-PR dev/programme/delivery/<N>.md row for every PR it opens, and update_pr.sh:146 adds a missing one (delivery_row.sh ROW_DIR)
- line 13 (`9c0f7ce9db`, false): the rows are still read (tools/release/stamp.py DISPOSITION_GATE_SCRIPT, flush_before_tag), but the named retirer R10-FLY-STAMP-FLUSH-COST is already done (wave-r10-groups.json, #3296) and retired neither
- line 14 (`acfa14c8a0`, stale): live rosters and their resume fields are dev/programme/rosters/wave-r<N>-groups.json (tools/audit/seat/roster_lib.py roster_path); .claude/workflows holds only the frozen wave-3l file

### D6-s5-15 — rules/finding-propagation.md: 1 statement the tree contradicts

dev/governance/rules/finding-propagation.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/finding-propagation.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/finding-propagation.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 98 (`330031a673`, false): tools/policy/brief_lint.mjs only lints the roster and carry files present (no expected write or diff input), so a scripted edit that matched nothing, or a carry file never created, still passes

### D6-s5-16 — rules/ratchet-budgets.md: 1 statement the tree contradicts

dev/governance/rules/ratchet-budgets.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/ratchet-budgets.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/ratchet-budgets.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 8 (`517d649be9`, stale): tools/audit/README.md is gone from the tree; tests/layout.json:654 records it moved to dev/audit/README.md

### D6-s5-17 — rules/writing-for-agents.md: 1 statement the tree contradicts

dev/governance/rules/writing-for-agents.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/writing-for-agents.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/writing-for-agents.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 45 (`59234e3a93`, false): The per-merge record is one #3394 line and no PR (dev/governance/rules/delivery-status-tracking.md:16), and tests/entities.py:21984 requires updated-for to be a commit already on origin/main, so a PR cannot name its own merge

Open D6-s5-04 names other sentences of this file.

### D6-s5-18 — dev/programme/RULINGS.md: 2 statements the tree contradicts

dev/programme/RULINGS.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/programme/RULINGS.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/programme/RULINGS.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 248 (`8520779987`, false): the record job approves and merges record/autofix on its own guard once required checks pass; it waits only for a live train hold or pitch, not for a stamp batch (.github/workflows/nightly.yml:1354-1510)
- line 411 (`4864a79d04.2`, false): only the P837 shadow row is built (tools/audit/seat/bus.sh:1007-1014); the P835 early ci-red return is not: first_owed_red (tools/audit/seat/merge_train.py:742) is called only by its self-test

The open entries D6-s5-13 count 1 sentences in this file without naming them, so at least 1 of the 2 are new.

### D6-s5-19 — docs/setup.md: 21 statements the tree contradicts

docs/setup.md states 21 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 21 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file docs/setup.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file docs/setup.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`be1fc284e9`, false): docs/img/setup holds 8 PNGs; the flow also shows price_tibber/price_sensor, scenario_savings, building, building_describe, building_extras/thermal, zones, dhw, weather_sensitivity and the assistant screens (config_flow.py:2865,3142-3362; assistant_flow.py:693,730), none pictured
- line 9 (`997363620a`, false): configuration.md does not follow menu order: UI has Away, Room thermometers, Hot water (config_flow.py:1513-1515) before Grid pages; the document puts Grid peak tariff before Away and Room thermometers far after; its setup part also puts Quick setup before the device pre-fill page that the UI shows first
- line 13 (`df4d38c7a1`, false): the only renderer in the tree draws 01 and 03 alone, from en.json plus a hand-written FIELDS/MENU list, not the form definitions (docs/img/setup/render_first_screen.mjs:26-38); the other six PNGs have no generator
- line 14 (`33d0a6ed10`, false): 04-quick-setup.png shows old texts (says the next screen offers the device pre-fill; says a throttling valve is needed for wood), but en.json now says 'No throttling mixing valve is required' and quick setup follows the device page; 02's on/off switch help also lacks the turned-back-on sentence
- line 15 (`57737901c0`, false): 04-quick-setup.png shows old texts (says the next screen offers the device pre-fill; says a throttling valve is needed for wood), but en.json now says 'No throttling mixing valve is required' and quick setup follows the device page; 02's on/off switch help also lacks the turned-back-on sentence
- line 39 (`b493ee1ef5`, false): the weather forecast is not the one required input: the price token or price sensor is also vol.Required (config_flow.py:2861), and a failed forecast does not stop planning (coordinator.py:4623)
- line 80 (`ac3dbca034`, false): table says learned correction works without an indoor sensor; the bias only moves via track_comfort, which returns False with no indoor sensor and no whole room list (thermal_learning.py:747-749, thermal_model.py:1701-1704)
- line 82 (`84195109a7`, false): Also needs is '—', but control writes only from the kW-per-Hz map, which is fed only when a heat-pump power meter reads (coordinator.py:7723-7725, 4299); with no meter recommend() returns None and nothing is written (freq_control.py:266-268)
- line 91 (`3f26ab0f6b`, false): says an indoor sensor is needed; on a single-zone house with a room list and no indoor sensor the plan starts from the rooms' mean (coordinator.py:1762-1770, 4255; rooms.py:95-118)
- line 92 (`5d5e559c13`, false): says an indoor sensor is needed; the house learner is not frozen when a whole room list stands in (learner_room_unread returns None, thermal_model.py:1701-1705; coordinator.py:6673)
- line 93 (`4d60b330a4`, false): Two zones column says yes, but on a two-zone house without zone groups no room lifts the comfort floor: gate returns 'two_zone' (rooms.py:262-282, coordinator.py:4081)
- line 97 (`b694e45bea`, false): the check publishes a plan on 22 chosen installs (E, F, F minus/E plus each axis, E at each control level), not on every one of the 1280 the table enumerates (tools/audit/enumerate.py:958-965, tests/doc_claims.py:6179)
- line 125 (`d62a73cf35`, false): README's Quick start diagram has the order wrong: it draws Quick setup then the device page (README.md:404-405), but the code shows the device page first, then the questions (config_flow.py:3084-3086, 2996); it also omits the optional scenario_savings step (scenario_offer.py:724-726)
- line 197 (`d67697d905`, false): Quick setup is the third page of the System overview & setup menu, after setup_overview and setup_check (config_flow.py:1504-1508, display order per :1482-1483), not the second
- line 263 (`1a75b8a2f8`, false): The device page runs BEFORE the Quick setup questions page (config_flow.py:3083-3085); submitting that page goes to the finish menu (or a late-suggestion offer only), not to the device read as the next step
- line 278 (`619dc2fe51`, false): This section is the Quick setup path, where after the device page the wizard goes to the house questions, not the menu (config_flow.py:2996); only the non-quick path goes to the menu
- line 282 (`7c800ac934`, false): Shown with ASCII '->' inside the step description, which renders above the form fields (device_prefill.py:349, en.json:388; see 06-prefill-result.png), not as a list under the form
- line 312 (`836bfb72bf`, false): The bullet is about the quick path, where an empty pick goes to the Quick setup questions, not the menu (config_flow.py:2955-2956, 2996)
- line 321 (`0a95e4f4f2`, false): the page has eight sliders, not seven: 'Allowed drop below the minimum at night' is missing from alt text and screenshot (config_flow.py:1737, 3127)
- line 326 (`23b33f2061`, false): the option is 'Describe my building', not a 'Quick setup questionnaire'; Quick setup is a separate finish-menu path (config_flow.py:3158, 3043)
- line 356 (`b79095d9c9`, false): Configure has no page for the entry name, price source, weather entity or Tibber token the wizard asks (config_flow.py:1634-1636, step 'user' only; reached by Reconfigure)

### D6-s5-20 — tools/audit/archscore/ABOUT.md: 25 statements the tree contradicts

tools/audit/archscore/ABOUT.md states 25 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 25 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/archscore/ABOUT.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/archscore/ABOUT.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 91 (`c375076a4e`, false): Only controls.py sub asserts one occurrence (planted/controls.py:25); red-team scripts such as 09 and 02 rewrite by AST with no assert, and 09 matching nothing just prints 'gutted 0' (planted/redteam/09_delete_away_setback.py)
- line 120 (`cd0ac947f6`, false): Discarded results are not roots, but a local bound to the result IS followed: event_roots evaluates each argument in the local environment (metrics/hub_solve_writes.py eng._local_env / eng.ev); 'w = _pw(self._on_ev); sub(w)' measures 1 site, 'w = _pw(...)' alone 0
- line 120 (`19a93db838`, false): Today's tree reads 0, not 41: no scheduled-cycle hub writer is listed or allowed (tests/arch_score_head.py CYCLE_HUB_WRITERS = {}); vector.measure on the tree gives hub_solve_writes 0 with and without C16b
- line 120 (`f9cf48f854`, false): A log argument is indeed a root (metrics/hub_solve_writes.py event_roots), but today's base is 0 hub sites (tests/arch_score_head.py CYCLE_HUB_WRITERS = {}), so '41 -> 48' no longer holds
- line 136 (`26ef1da996`, false): It counts (module, layer) pairs, not modules: one module reaching two higher layers counts twice (metrics/layering.py:527-528)
- line 174 (`1c8523724f`, false): Not every name-following metric reads node_bindings: literal_clones (_local_specs, _module_constants) and layering (_aliases) walk Assign/AnnAssign with their own code (metrics/literal_clones.py _local_specs; metrics/layering.py:195)
- line 174 (`1258ed9dd7`, false): payload_corpus (the #4679 product) has no null control; hub, override, boundary and private-global corpora do (tests/arch_score.py:2514)
- line 174 (`94b675f836`, false): Readings are keyed (parameter, callable), plus ('several', callable), () and _PARTIAL, so the bound is parameters x callables + callables + 2, more than parameters x callables (metrics/common.py _reading)
- line 202 (`7cd8f98336`, false): Not any use: unread_private_globals ignores mutation receivers (_X.append, list.append(_X,..), _X[k]=v), discarded expressions and self-rebinding (counters.py _unread_ids)
- line 202 (`23be167d04`, false): True only for unread_private_globals (package-wide loaded set); unused_boundary_imports reads only the importing module's own tree (metrics/layering.py unused_boundary_imports)
- line 352 (`6ce35d815a`, false): The two Domain bounds are in store_schema.py:146 and :310, not store.py, which names neither
- line 369 (`b5d6431c6e`, false): Both routes are still unfolded (literal_clones.py:104-117, no expression evaluation), but literal_clone_copies reads 97 on this tree, not 186 (-> 182)
- line 369 (`ecfc771e55`, false): Not a lower bound: equal-valued constants fold to one spec, so two different declarations (store_schema.py:146 and :310) are counted as copies; the census can over-count
- line 392 (`910b0929df`, false): 9 rise, 35 are flat and one falls (ca711b56 69 -> 68, calibration/corpus_vectors.json), so it is not flat on all the rest
- line 398 (`1d5fb926c9`, false): on the pin not every private crossing is two to four statements at the window: price_model._raw_value has 7 top-level statements (13 in all), and away._parse_return_time's largest two-statement window is 26 nodes, under DUP_MIN_NODES 30 (tests/structure.py:295). (Attempt 45 itself is refused by duplication_copies, also with C23 off.)
- line 398 (`88da370821`, false): planted on the pin: away._parse_return_time copied into datetime.py under new names lowers the scored private_cross_module 8 -> 7 with duplication_copies unchanged (83); only the gate-only shape_copies rises (87 -> 89). So a scored metric can be paid with a copy below the window (metrics/layering.py counts the crossing; tests/structure.py:295 DUP_MIN_NODES=30)
- line 420 (`ab2215d89b`, false): the scorer's footprint reads 2068 on this tree, not 2566 (tools/audit/archscore/metrics/footprint.py:192)
- line 435 (`b71370c7c6`, false): the known-open row it points to names six unfollowed spellings (__call__, cast, lambda, tuple unpack, partial, table); each, applied to 29be5a78 with the current counters, reads 2533: six, not four (metrics/common.py Pkg.bound_function follows none)
- line 435 (`90e05b236f`, false): on the study's tree (29be5a78) Engine(indirect=True) charges seven functions the default does not, none handed the coordinator (drift x2, room_source x2, services handlers x3; services.py:1441-1480 take hass, call), under the a9e40007d1, 58caf326bc and current scorers: seven, not six
- line 442 (`08925452fb`, stale): 24.32 and 10.62 reproduce with the 58caf326bc counters (v10.0.0 to v11.0.0 to 29be5a78); the current scorer reads 22.21 and 12.62 (dead_members and private reach changed later); the first-built a9e40007d1 counters read 25.32 for round 11
- line 499 (`03296484fb`, false): the stored vectors read duplication_copies 60 on both sides of ca937daa, not 43 (tools/audit/archscore/calibration/corpus_vectors.json)
- line 524 (`899bce728a`, false): tests/structure_budgets.json:12 records duplication_copies 0, not 1 shared copy (the gap census now reads 3); the superset/adjacent-pairs part holds (tests/arch_score_head.py:162)
- line 532 (`65eee19a48`, false): 12 shared ordered pairs hold, but the adjacent census did not lose 'its only window': the two learners shared two adjacent windows on the pin (the try body's unpack+simulate_step, and the delta_t if + try), both gone after G2
- line 532 (`2452f1f8b8`, false): --measure-corpus re-measures every sha of corpus.tsv, 87 at 67657b2c90 (calibrate.py measure_corpus); 81 is the number of vectors whose duplication_copies changed. No corpus verdict or sensitivity moved
- line 540 (`a5ca2c54c1`, stale): +12.63 was the reading when written (9e3bcffe12); the current scorer reads +13.70 on the pin (still IMPROVES, admissible, KNOWN-OPEN)

The open entries D6-s5-08, D6-s5-15 count 10 sentences in this file without naming them, so at least 15 of the 25 are new.

### D6-s5-21 — tools/audit/seat/INSTRUMENTS.md: 9 statements the tree contradicts

tools/audit/seat/INSTRUMENTS.md states 9 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 9 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/INSTRUMENTS.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/INSTRUMENTS.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`b643da128e`, false): five self-tests call the real gh client or reach for the network, by offline_spy.py's count, the repository's own measure of offline: cloud_relay.sh 38 calls, merge_train.py 20, prepr.sh 10 (by the spy's 600 s limit), pulse.py 4, ci_probe.py 3 (SELFTESTS.tsv); all but prepr.sh, which ran out of time, pass because a refused call is tolerated
- line 9 (`b2c8f6a88f`, false): fixer contract step 18 puts only a harness in dev/audit/harnesses/; a rerunnable driver or env recipe goes to tools/audit/seat/ (dev/governance/roles/fixer.md:253)
- line 44 (`cdf13de714`, false): for an open PR the order is the reverse: the body is set and read back first, then pushed (tools/pr/push.sh:285-299, body_then_push); push-then-attach only when no PR exists
- line 75 (`12e3e21ee3`, false): about 10 seat python scripts import gh_read, over 20 call gh without it (e.g. tools/audit/seat/resume_doc.py, pr_cap.py, ci_rerun.py, beat_jobs.py): direct calls are the majority, not 'some'
- line 99 (`62a9a57750`, false): it POSTs rerun-failed-jobs, which reruns every failed job of the run, non-required ones too, once any required job failed or none is listed (tools/audit/seat/ci_rerun.py:115-122,179); the cap of 6 holds
- line 104 (`ec1784f170`, false): not offline: its admission reads call the GitHub API through gh (tools/audit/seat/queue_pre_flight.py:183-213); it runs before the train and pushes nothing
- line 110 (`201d27f964`, false): the sweep's EVENTS include workflow_dispatch, so dispatched (non-PR-event) runs at a superseded head are cancelled (tools/pr/cancel_superseded.py:106,437); the live-head, main, bot-head and ghost parts hold
- line 129 (`ec1bd5d6af`, false): with --plan (which the plan-beat uses) the commit also writes PLAN.html beside the four docs (tools/audit/seat/state_docs.py:624-625); not exactly their outputs
- line 160 (`a720d26f7c`, false): not every worktree: the list drops the main checkout (grep -vxF "$R", tools/audit/seat/wt_sync.sh), so its unpushed or dirty state is never snapshotted

The open entries D6-s5-06, D6-s5-16 count 6 sentences in this file without naming them, so at least 3 of the 9 are new.

### D6-s5-22 — instruments/app_approve.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/app_approve.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/app_approve.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/app_approve.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`cb33d3a11f`, false): --carry answers CARRY: yes or no and exits; the approval is a separate run of the script (tools/pr/app_approve.sh:834)

### D6-s5-23 — instruments/batch_build.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/batch_build.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/batch_build.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/batch_build.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`59e9cbb8ee`, false): check runs a job it lists: the mutation gate is in the job list (batch_build.py:79) and check runs it on Track B heads (batch_build.py:906-916)

### D6-s5-24 — instruments/cancel_superseded.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/cancel_superseded.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cancel_superseded.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cancel_superseded.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`97318313ce`, false): the sweep is not run per orchestrator pass: the beat's cancel-sweep row runs it every 600 s (beat_jobs.py:91,611); step 4e only says to act on its failure lines (sweep_template.md:84)
- line 16 (`29fce2d0be`, false): with --head-sha (the push arm) the listing is repeated up to MAIN_POLLS=6 times per workflow until the push's run is listed, not one listing (cancel_superseded.py:110,527-534)

### D6-s5-25 — instruments/churn_guard.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/churn_guard.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/churn_guard.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/churn_guard.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`160085d446`, false): CHURN-ACT lines carry no ep=<k> (churn_guard.py actor: "CHURN-ACT #<n> front <head8> rc=<rc> <first line>")
- line 3 (`7de5777d43`, false): not every rate-limited gh read: the ruleset read inside merge_train.py owed-reds comes back as rc 2 REFUSE, so churn prints "UNREADABLE owed-reds rc=2", no "rate limited" line and no not_before (churn_guard.py read_world; merge_train.py owed_reds)

### D6-s5-26 — instruments/ci_priority.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/ci_priority.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/ci_priority.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/ci_priority.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`7fd484fcbc`, false): tier() returns only tier1, cp-hotfix or instrument, never main-push; main-push is not a tier it puts a pull request in (ci_priority.py:115-123)

### D6-s5-27 — instruments/ci_rerun.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/ci_rerun.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/ci_rerun.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/ci_rerun.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`1c605c5935`, false): also reruns when no failed job is listed at all (bad empty), so not only where a required job failed (tools/audit/seat/ci_rerun.py:132-136)

### D6-s5-28 — instruments/ci_supersede.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/ci_supersede.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/ci_supersede.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/ci_supersede.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`d10894b7f9`, false): DRY=1 is read only by the no-argument arm; `DRY=1 ci_supersede.sh --loop` runs sweep "" live and cancels (tools/audit/seat/ci_supersede.sh:41,78-80)

### D6-s5-29 — instruments/cloud-setup.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/cloud-setup.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cloud-setup.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cloud-setup.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`2dee1bf16e`, false): the toolchain does not reach a seat only through environment variables: session-start.sh appends the --variables exports to CLAUDE_ENV_FILE when unset (.claude/hooks/session-start.sh:66-89)

### D6-s5-30 — instruments/cloud_dispatch.py.md: 5 statements the tree contradicts

tools/audit/seat/instruments/cloud_dispatch.py.md states 5 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 5 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cloud_dispatch.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cloud_dispatch.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`6b1786059e`, false): on the --group path the repository and model come from the roster in the tree, ahead of flag/overlay/env (tools/audit/seat/cloud_dispatch.py:1113,1192)
- line 3 (`ea1c61a842`, false): prompt does not say only that the toolchain is on PATH: it tells the seat to check the toolchain line and on REFUSE eval session-start.sh --env-lines (tools/audit/seat/cloud_dispatch.py:269-271)
- line 3 (`1a9e8cb03e`, false): a reviewer without --pr is accepted when --topic is given (tools/audit/seat/cloud_dispatch.py:495-498)
- line 96 (`0ab2952bca`, false): neither design role is limited to its design ref alone: both may also push the telemetry ref (tools/audit/seat/cloud_dispatch.py:253,440,455)
- line 96 (`705ef1f461`, false): when the approved design has a parts block the split is the design's, not by carry index, and the design line says so (tools/audit/seat/cloud_dispatch.py:933-935,1153)

The open entries D6-s5-22 count 2 sentences in this file without naming them, so at least 3 of the 5 are new.

### D6-s5-31 — instruments/cloud_relay.sh.md: 7 statements the tree contradicts

tools/audit/seat/instruments/cloud_relay.sh.md states 7 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 7 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cloud_relay.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/cloud_relay.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`1126788461`, false): the only 'no ev/' text is the refusal itself (cloud_relay.sh:266); self_test (from :1258) has no row for a missing ev/
- line 3 (`0279bf2ebb`, false): the open-PR listing is taken before the freshness check, stale or not (cloud_relay.sh:1250-1251); carry_fold_arm runs between handoff and stuck (:1252-1253)
- line 3 (`d7353304c2`, false): a head holding its handoff can still be owed: a body-only handoff held or lacking Code: is owed handoff-body-unapplied (cloud_relay.sh:646,829,879), and a failed body-only update handoff-update (:745)
- line 3 (`25502aabdc`, false): the seed only records contained topics; handoffs ahead of their head still update in that pass (cloud_relay.sh:819-822). A contained body with no Code: line that is newer than the head is owed, not recorded (:877-879)
- line 3 (`8086f6d23a`, false): a newer commit on a split-family sibling (<base>-p<N> or <base>) also counts as a return, so the topic is not printed (cloud_relay.sh:1075-1082)
- line 249 (`090a400f38`, false): only a non-0, non-2 review_carry result is HELD-STALE and refused; rc 2 (range unreadable) and an unreadable PR head retry next pass (cloud_relay.sh:479-490)
- line 249 (`035499f7e8`, false): a reviewer session with no return ref is not reported when the PR head moved or cannot be read (cloud_relay.sh:1049-1051)

### D6-s5-32 — instruments/corpus_mirror.py.md: 4 statements the tree contradicts

tools/audit/seat/instruments/corpus_mirror.py.md states 4 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 4 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/corpus_mirror.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/corpus_mirror.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 37 (`65aee60008`, false): A Retry-After of 45 s or less is also retried inside gh_read.retry (4 tries) before and after the secondary wait: a repeated secondary answer with Retry-After 10 is asked 8 times before pausing (tools/audit/seat/corpus_mirror.py:420-424, gh_read.py:retry)
- line 46 (`3dcf4f1675`, stale): S2 fetches only refs/heads/main and lists no refs; no namespace check exists, the only non-zero path is a failed fetch (tools/audit/seat/corpus_mirror.py:526-529)
- line 46 (`62afbf901b`, false): A site page answering any non-200 (e.g. 502) is stored as 'gone', never read again, and not listed in later passes (tools/audit/seat/corpus_mirror.py crawl)
- line 62 (`8ccd3e21fd`, false): A 200 answer of the wrong shape (an object where a list is expected) yields [] with no not_reached line (tools/audit/seat/corpus_mirror.py _page)

### D6-s5-33 — instruments/depgraph.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/depgraph.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/depgraph.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/depgraph.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`f4bca87561`, false): A failed alerts read leaves alerts=None: it prints 'alerts: unread' and then, with an equal SBOM, 'OK: the graph equals the tree' and exits 0 (tools/pr/depgraph.py check)

### D6-s5-34 — instruments/enumerate.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/enumerate.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/enumerate.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/enumerate.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`516d1f45d5`, false): D3's brief already cites d3-sites, so D3 is missing from the list and d3-sites is not awaiting a citing brief (dev/governance/dimensions/D3.md:13)
- line 3 (`3a0fa4c10e`, false): --self-test leaves out d12-installs; its arms run only with --self-test --production (tools/audit/enumerate.py:1178,1401,1416)

### D6-s5-35 — instruments/failure_logs.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/failure_logs.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/failure_logs.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/failure_logs.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`fd64047149`, false): The jq filters to failing conclusions before group_by, so a red followed by a newer green of the same name is still reported as a failure (tools/audit/seat/failure_logs.sh check-runs query)

### D6-s5-36 — instruments/finder_overlap.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/finder_overlap.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/finder_overlap.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/finder_overlap.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`f67c916017`, false): The docstring states the rules but no null controls; they are r[...] cases in the self-test (tools/audit/seat/finder_overlap.py docstring, cases())
- line 48 (`e81f354171`, false): MUTANTS holds 37 entries, not 33 (tools/audit/seat/finder_overlap.py)

### D6-s5-37 — instruments/gh_read.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/gh_read.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/gh_read.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/gh_read.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`83f92b6119`, false): conditional_get is not the only ETag-conditional read of one page: gh_read.read_conditional does the same with If-None-Match and corpus_mirror.py calls it (tools/audit/seat/gh_read.py read_conditional, corpus_mirror.py:400)

### D6-s5-38 — instruments/gh_read_run.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/gh_read_run.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/gh_read_run.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/gh_read_run.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`1adcdf4691`, false): a non-transient failure on the first read writes stderr with no attempt count (why is "" when n == 1, gh_read.py retry); gh_read_run.py self-test pins the bare 404 line

### D6-s5-39 — instruments/handoff_push.sh.md: 2 statements the tree contradicts

tools/audit/seat/instruments/handoff_push.sh.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/handoff_push.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/handoff_push.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`aa6ca335ec`, false): tools/audit/seat/handoff_push.sh:4 'No delivery row is written'; the file never calls delivery_row.sh, so no own row and no update-path row
- line 3 (`f0b2105522`, false): self-test checks only the open and update push paths (handoff_push.sh:80,86; comment :16-17); no row push exists (handoff_push.sh:4); delivery_row.sh is not run

### D6-s5-40 — instruments/head_ready.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/head_ready.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/head_ready.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/head_ready.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`82d77172e1`, false): tools/audit/seat/head_ready.py:59-60 waives inherited-named at review and verdict; it refuses only at train and merge (head_ready.py:20-21 says the same)

### D6-s5-41 — instruments/heartbeat.sh.md: 2 statements the tree contradicts

tools/audit/seat/instruments/heartbeat.sh.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/heartbeat.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/heartbeat.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`390e1dbede`, false): the pass line tick_loop.sh pushes is TICK-PASS <utc> relay= tick= code= behind=, two fields more than the sentence gives (tools/audit/seat/tick_loop.sh:248)
- line 3 (`80cefb2722`, false): tick_loop.sh:248 still calls heartbeat.sh --once; the call is not retired and beatd.jobs.json has no heartbeat job (grep empty)

### D6-s5-42 — instruments/loop_ledger.py.md: 5 statements the tree contradicts

tools/audit/seat/instruments/loop_ledger.py.md states 5 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 5 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/loop_ledger.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/loop_ledger.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`62d8ff0246`, false): not report-only with --require-recorded: prints REFUSED lines and returns 2 (tools/audit/seat/loop_ledger.py main)
- line 3 (`71e9fa58bd`, false): append-group also writes these fields and does not check the vocabulary (op_append_group, tools/audit/seat/roster_edit.py:434); only set-field calls convergence_why (:568)
- line 30 (`88fc87a291`, false): the self-test history has three commits, not two: the loop commits fx[:3], fx, and wave-r10 (tools/audit/seat/loop_ledger.py, self_test)
- line 69 (`19b4d10823`, false): group["bugs"] is also written by append-group, which stores it unvalidated, not only by set-bug/set-bugs (tools/audit/seat/roster_edit.py:434)
- line 90 (`9f44f8129d`, false): an escape group's issue is owed only when the group holds no findings, and only from round 12 (tools/audit/seat/loop_ledger.py owed_bugs)

### D6-s5-43 — instruments/merge_train.py.md: 18 statements the tree contradicts

tools/audit/seat/instruments/merge_train.py.md states 18 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 18 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/merge_train.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/merge_train.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`7301be6ec4`, false): A github-actions tip stops the train only while no approved pull_request run exists for it (tools/audit/seat/merge_train.py:3077 returns None when runs_approved); such a head can have a run.
- line 3 (`df4773ba75`, false): Only a budget raise (or fork) head returns 'owner'. A code-owned non-raise head with the owner's approval at it still gets an agent approval posted under --mandate, or stops without one (tools/audit/seat/merge_train.py:4133-4147); only an existing approver-App approval short-circuits (4105).
- line 3 (`b07def0903`, false): The job-log subcommand does a gh api GET through the raw Train._run, not under gh_read's read rule (tools/audit/seat/merge_train.py:1494-1496, main's job-log arm).
- line 3 (`df6ca640f9`, false): A one-car serial entry that merges without recarry takes its merge base as rb, so when origin/main is ahead of that base grade_merge does grade the merge tree (tools/audit/seat/merge_train.py:4394, 5629-5656).
- line 3 (`9a7bd56495`, stale): Mutants M4, M5 and M15 of the harness replace spans that no longer occur in merge_train.py (wait cap and strict_update code changed), so those arms have no live mutant.
- line 3 (`733cf3b44c`, false): Between batches the spool can be drained into two batches, not one: blast-conflicting entries become a further batch (tools/audit/seat/merge_train.py:6048-6054, 6153-6155).
- line 3 (`4b51b0b9f9`, false): Not any failed read: a failed roster read just gives 0 dependents and a failed carry classification reads 'open', with no BLAST unread and the blast order still applied (tools/audit/seat/merge_train.py:6111-6112, 6130-6131).
- line 3 (`0e1da0713d`, false): An unread pull request raises Stop('outside', ...) with no OUTSIDE class, so it is not parked [OUTSIDE] and names no fork (tools/audit/seat/merge_train.py:3800-3801); a stale copy names the file, not the fork (3834).
- line 3 (`39cb9b6fbf`, false): A fork head lacking main parks only when merges_as_is is False; with no up-to-date requirement and a clean merge it goes on unrecarried to merge, and contains_main fetches before any park (tools/audit/seat/merge_train.py:3042, 4311-4317, 4389).
- line 3 (`39962f9c63`, false): A moved skipped head readmits at the same verdict for any skip class, not only READMIT_ON_GREEN (tools/audit/seat/merge_train.py:2539-2541), and add applies an extra readmit_refusal gate the drain does not (2767-2768).
- line 3 (`ebd14aea9b`, stale): Mutants M1-M5 and M13 replace spans that no longer occur in merge_train.py, so the harness holds no live mutant for those arms.
- line 3 (`8595c479d9`, false): --front does not guarantee first place: front shares the top tier with --priority/hotfix entries and the blast keys reorder inside it (tools/audit/seat/merge_train.py:6029-6033).
- line 3 (`8b38dbc2ce`, stale): Mutants M7 and M12 replace spans that no longer occur in merge_train.py, so those arms have no live mutant.
- line 3 (`3cc9499399`, stale): Mutant P6 replaces a span that no longer occurs, so that arm has no live mutant.
- line 3 (`7e3f931e65`, stale): Mutants M5, M11 and M13 replace spans that no longer occur in merge_train.py, so those arms have no live mutant.
- line 3 (`b3a2f4ad2e`, false): gate is not judged on its latest run: latest_runs takes the worst state over all gate check suites, so an older suite's red or pending gate overrides a newer green (tools/audit/seat/merge_train.py:423-425).
- line 3 (`a9dd33ac2b`, stale): PR_ONLY is now empty, so --main drops nothing from the required set (tools/audit/seat/merge_train.py:1724, 5323).
- line 3 (`21c1321be2`, false): The ciproxy receipt waives the rc 2 only for a self-test job that concluded cancelled (tools/audit/seat/merge_train.py:1125-1136, readiness facts); an unreadable listing or job, startup_failure or a red job with no red step still stops, and plain classify has no waiver.

The open entries D6-s5-27 count 9 sentences in this file without naming them, so at least 9 of the 18 are new.

### D6-s5-44 — instruments/open_driver.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/open_driver.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/open_driver.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/open_driver.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`5086e15809`, false): A handoff whose tip moved is not dropped: the pass logs RETIP, takes origin's live tip and opens it (tools/audit/seat/open_driver.py run_pass); only a handoff ref that is gone is skipped `moved`.
- line 3 (`fb4e0b30e4`, false): Only while fewer than three runs have failed does a pass print OWED open-refused; after the third it prints STUCK instead (tools/audit/seat/open_driver.py run_pass).

### D6-s5-45 — instruments/open_pr.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/open_pr.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/open_pr.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/open_pr.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`e062922763`, false): ROWLESS is not printed only on a failed close: it is also printed for a host refusal (PR deliberately left open) and when origin cannot be read after a failed row push (tools/audit/seat/open_pr.sh op_close_unrowed, op_row_landed).

### D6-s5-46 — instruments/orchestrator_tick.py.md: 4 statements the tree contradicts

tools/audit/seat/instruments/orchestrator_tick.py.md states 4 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 4 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/orchestrator_tick.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/orchestrator_tick.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`48c1253284`, false): Not every failed lane gets a brief: briefs are capped at BRIEF_CAP = 5 per tick, superseded cancellations are excluded, and the held selftest drift red says to dispatch no fixer (tools/audit/seat/orchestrator_tick.py main/red_brief).
- line 3 (`d52abd8998`, false): MAIN reads api rate_limit under `if code == 0:` with no else, so a failed read prints nothing: a silent skip (tools/audit/seat/orchestrator_tick.py main).
- line 3 (`5ddd1ec89e`, false): Not every such head prints REVIEW OWED: the record branch, a head a merge verdict carries to, and a clean-recarry head (prints CARRY:) are excluded although no verdict names them and no dispatch record holds them (tools/audit/seat/ledger.py review_owed).
- line 3 (`2c01c7c774`, false): Not every pass for each: only the first CAP_ORPHANS = 20 stranded handoffs print, then HANDOFF LIST CAPPED (tools/audit/seat/orchestrator_tick.py orphans).

### D6-s5-47 — instruments/origin_scan.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/origin_scan.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/origin_scan.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/origin_scan.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`1011cdcd52`, false): `accept` refuses (origin_scan: REFUSE, exit 1) a ref that is not a standing finding or lacks --why, and the tool writes its state file (tools/audit/seat/origin_scan.py main).

### D6-s5-48 — instruments/owed_unactioned.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/owed_unactioned.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/owed_unactioned.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/owed_unactioned.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`ea1958f10b`, false): The family the code reads also holds RECORD-OWED:, which the sentence's "whole owed family" list omits (tools/audit/seat/owed_unactioned.py:67).

### D6-s5-49 — instruments/plan_audit.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/plan_audit.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/plan_audit.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/plan_audit.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 20 (`a32d23820a`, false): not every input is read at the SHA: --previous is read from the working-tree file (tools/audit/seat/plan_audit.py objective_check, prev = json.loads(Path(previous).read_text()))

### D6-s5-50 — instruments/plan_public.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/plan_public.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/plan_public.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/plan_public.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`d5e019b2f6`, false): url prints PLAN_URL, but the address is also spelled literally in .github/ISSUE_TEMPLATE/3-feature_design.yml:10, so it is not the one spelling

### D6-s5-51 — instruments/plan_table.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/plan_table.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/plan_table.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/plan_table.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`0775d46249`, false): it does refuse at render time: a non-object --live exits 2 and a missing roster ref is one REFUSED line, rc 2 (tools/audit/seat/plan_table.py main, run_refusing)

### D6-s5-52 — instruments/postmerge.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/postmerge.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/postmerge.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/postmerge.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`b1f9b10cc6`, false): a refused roster_sync queues `set-stage <group> done --at-sha` on the drain and prints `stage refused`/`stage QUEUED`; `set-stage owed` prints only when there is no group or the queue cannot be written (tools/audit/seat/postmerge.py postmerge(), stage arm)

### D6-s5-53 — instruments/pr_args.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/pr_args.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/pr_args.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/pr_args.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`018bcf1fd4`, false): pr_busy also exits 75 outside the lock: update_pr.sh:113 and :117 (unpushed commits, branch checked out elsewhere) call it (tools/audit/seat/pr_args.sh pr_busy)

### D6-s5-54 — instruments/pr_cap.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/pr_cap.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/pr_cap.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/pr_cap.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`34453071d6`, false): an open list gh cannot read IS gated under dispatch-gate --machinery: machinery_gate refuses (`machinery slots: unread`), tools/audit/seat/pr_cap.py machinery_gate; the machinery-slot refusal is also missing from the list

### D6-s5-55 — instruments/prepare_baseline.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/prepare_baseline.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/prepare_baseline.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/prepare_baseline.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`dfd616f2d2`, false): in a git-less git-archive copy recorded_at_unreachable finds no upstream ref and returns None, so the check passes (tests/structure.py:5125-5137); unsettled_caps also returns early (tests/structure.py:5330)

### D6-s5-56 — instruments/prepr.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/prepr.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/prepr.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/prepr.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`1d4c53c37d`, false): a read with runs and none pending is kept only if no remote ref points at the sha and its newest run completed over PREPR_ANCESTRY_SETTLE_S (3600 s) ago (tools/pr/prepr.sh:1777-1779)

### D6-s5-57 — instruments/probe_bridge.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/probe_bridge.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/probe_bridge.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/probe_bridge.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`b4843bb896`, false): the probe-bridge step runs only when the diff scope selects it and the job is skipped when selftests is 'none', not on every pull request (.github/workflows/governance.yml:291-294,501)

### D6-s5-58 — instruments/prune_refs.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/prune_refs.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/prune_refs.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/prune_refs.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`4f21c1cb9c`, false): ci-probe/* refs are deleted with no archive tag (tools/audit/seat/prune_refs.py:520-524), as are --prepr-receipts refs; so tips can be dropped unarchived
- line 18 (`e9ba39bc4f`, false): a dispatch ref matches only when T (with optional -rN) ends its name at the start or after '-', not dispatch/*T* (tools/audit/seat/prune_refs.py:768-773); handoff* families such as handoff-wip also match

### D6-s5-59 — instruments/pulse.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/pulse.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/pulse.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/pulse.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`9a3231712b`, false): step (1b) runs pulse.py once, with one repeated --seat-alive flag per entry (tools/audit/seat/sweep_template.md:49,70)

### D6-s5-60 — instruments/push.sh.md: 3 statements the tree contradicts

tools/audit/seat/instruments/push.sh.md states 3 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 3 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/push.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/push.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`5298905ba0`, false): when a pull request already exists the body is set first and the branch pushed afterwards (tools/pr/push.sh body_then_push:282-296); push-then-attach holds only with no PR
- line 3 (`80fe6a9e06`, false): push.sh refuses (exit 2) when the gh identity is tvofi or app/hpo-author; it is for other identities (tools/pr/push.sh:645-650)
- line 3 (`61ad054257`, false): the check does run first, but a title/subject policy: disagreement only WARNs and the push goes on, so pr-contract can still go red on the head (tools/pr/push.sh:664-666)

### D6-s5-61 — instruments/queue_pre_flight.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/queue_pre_flight.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/queue_pre_flight.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/queue_pre_flight.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`997694fc94`, false): the reads are not offline: it calls gh pr view / gh api and fetches the head from origin (tools/audit/seat/queue_pre_flight.py entry)
- line 3 (`182fcb365b`, false): exit 1 unless all pass holds, but row_stale, worktree_holder and findings_gate (carry_audit) are the pre-flight's own checks; merge_train.py has no row-stale or findings check (queue_pre_flight.py)

### D6-s5-62 — instruments/record_row.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/record_row.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/record_row.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/record_row.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`ddd8ca0f6e`, false): a one-line status rewrite of an existing row (modified file, open to merged) also passes the guard (tools/audit/seat/record_row.py automerge_refusals)

### D6-s5-63 — instruments/regret_oracle.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/regret_oracle.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/regret_oracle.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/regret_oracle.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`52affa1ef3`, false): the NO-READ reason comes from debugger.py's SECTION_VERSIONS and a constant string; replay_doc.py is not read (tools/audit/regret_oracle.py:332-344)
- line 3 (`5e6ee36347`, false): the self-test runs in governance.yml's instrument-self-tests job (line 1047); tests.yml does not mention regret_oracle

### D6-s5-64 — instruments/role_pack.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/role_pack.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/role_pack.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/role_pack.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`23294571f4`, false): check() has no size rule (tools/policy/role_pack.py:234-277): it rejects duplicate, missing, altered or stray content, but a pack larger than the files it frames (e.g. an oversized header line) passes

### D6-s5-65 — instruments/roster_edit.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/roster_edit.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/roster_edit.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/roster_edit.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`c2bf88607a`, false): set-resume --field also accepts pr: RESUME_FIELDS is stage, commit, branch, last_step, next_step, note, pr (tools/audit/seat/roster_edit.py:284-285)
- line 3 (`d9b2c72264`, false): the newest roster, dev/programme/rosters/wave-r13-groups.json, is 5484 lines, not 7503 (the figure is an old roster's)

### D6-s5-66 — instruments/round_metrics.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/round_metrics.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/round_metrics.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/round_metrics.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`ac991a51b7`, false): round_metrics.py's docstring states no null control; it is in round_metrics_selftest.py:1
- line 12 (`50bf9b4ca0`, false): the carry is applied only for round 12 (`if n == 12`), not wherever a round holds sweep_coverage.json (tools/audit/seat/round_metrics.py:454-455)

### D6-s5-67 — instruments/scorecard.py.md: 2 statements the tree contradicts

tools/audit/seat/instruments/scorecard.py.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/scorecard.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/scorecard.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 8 (`1c0d323d26`, false): a non-success run WITH a cached listing that has no `gate` job also reads unread (round_metrics.py:229-231, scorecard.py:132)
- line 36 (`352f7a9a6a`, false): digest can also hear `scorecard: UNREADABLE token_ledger rc=..` and `.. produce rc=..`, and a token_ledger collect runs before the producer (beat_jobs.py:780-788)

The open entries D6-s5-37 count 1 sentences in this file without naming them, so at least 1 of the 2 are new.

### D6-s5-68 — instruments/selftest_absorb.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/selftest_absorb.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/selftest_absorb.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/selftest_absorb.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`889c05e4e7`, false): `clean` is only a successful step without the artifact; any other conclusion returns None, no measurement (selftest_absorb.py state())

### D6-s5-69 — instruments/selftest_wiring.py.md: 1 statement the tree contradicts

tools/audit/seat/instruments/selftest_wiring.py.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/selftest_wiring.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/selftest_wiring.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`0829cc3b83`, false): `--check` is not a self-test: only `self-test` after the path wires it; a `--check` line leaves the file unwired (selftest_wiring.py wired() and its self-test case)

### D6-s5-70 — instruments/shims_seat-gh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/shims_seat-gh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/shims_seat-gh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/shims_seat-gh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`dfec0cd4a3`, false): another checkout's tools/pr/gh_comment.py (tracked and unmodified against HEAD) is also admitted, not only the tree's own (shims/seat-gh gate block)

### D6-s5-71 — instruments/sweep_template.md.md: 1 statement the tree contradicts

tools/audit/seat/instruments/sweep_template.md.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/sweep_template.md.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/sweep_template.md.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`06b17854e3`, false): not every step does both: step 8 (and 4b, 4c, 4e) cites no rule file and step 7 names no instrument (tools/audit/seat/sweep_template.md:78,80,84,92,94)

### D6-s5-72 — instruments/tick_loop.sh.md: 2 statements the tree contradicts

tools/audit/seat/instruments/tick_loop.sh.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/tick_loop.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/tick_loop.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`43c078ad6b`, false): the TICK-PASS line also carries a trailing out=<file> field the quoted format omits (tools/audit/seat/tick_loop.sh:245)
- line 3 (`3522ed6432`, false): the poison names are grepped from tick_loop.sh, heartbeat.sh, throwaway_git.sh, ref_privacy.py and offline_spy.py only; pr_args.sh, which the rows entry sources, is not scanned, so its names (e.g. PR_SELFTEST_SECONDS) are not exported (tools/audit/seat/tick_loop.sh:516, pr_args.sh:449)

### D6-s5-73 — instruments/train.sh.md: 3 statements the tree contradicts

tools/audit/seat/instruments/train.sh.md states 3 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 3 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/train.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/train.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`50b07a7e9d`, false): a pidfile with a dead pid needs no removal: train.sh prints 'stale pidfile, taking over' and overwrites it; only a live pid refuses (tools/audit/seat/train.sh:512)
- line 3 (`f32491cf35`, false): the self-test asserts a bare launch's argv carries all six recommended flags, not no flag (tools/audit/seat/train.sh:294-307)
- line 3 (`6abf0ff5aa`, false): admit_add also refuses with rules `verdict` and `readiness`, absent from the listed set (tools/audit/seat/merge_train.py:6221,6224)

### D6-s5-74 — instruments/verdict_audit.py.md: 3 statements the tree contradicts

tools/audit/seat/instruments/verdict_audit.py.md states 3 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 3 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/verdict_audit.py.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/verdict_audit.py.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`f18ce20931`, false): verdict_audit.py:63-65: any merge verdict not queued and not fired is UNHELD; head vs verdict sha is never compared, so 'only main-merged since' is not a condition
- line 3 (`b63ee74c8c`, false): verdict_audit.py:53: held is the fire ledger only; the train log is consulted only for merge verdicts (line 64), so a queued blocked or verdict-less PR is still UNHELD
- line 3 (`3d9facb3b6`, false): verdict_audit.py:131-139: the repair-fixer state has no held null control; the only blocked-PR null control uses refs2, the handoff-moved (update_pr) state

### D6-s5-75 — instruments/worktree_gc.sh.md: 2 statements the tree contradicts

tools/audit/seat/instruments/worktree_gc.sh.md states 2 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 2 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/worktree_gc.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/worktree_gc.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`c344a6d925`, false): worktree_gc.sh:108-129,769: besides cwd-inside/cwd-unread, an on-remote worktree is also kept for argv-inside, open-file or a live pidfile
- line 3 (`8887cc58f3`, false): worktree_gc.sh class C (orphaned seat, ~1035-1105) removes the seat and its wt/ with rm -rf and never calls cwd_free

### D6-s5-76 — instruments/wt_sync.sh.md: 1 statement the tree contradicts

tools/audit/seat/instruments/wt_sync.sh.md states 1 fact that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 1 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/wt_sync.sh.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/wt_sync.sh.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`ea0aaf0e0d`, false): wt_sync.sh:22,28-41: the scratch directory is only archived to --saves on local disk, never pushed to origin/wip-sync; the main checkout is also excluded (line 71)

### D6-s5-77 — tools/audit/seat/sweep_template.md: 14 statements the tree contradicts

tools/audit/seat/sweep_template.md states 14 facts that the deciding code, configuration or file contradicts.

- severity low, hygiene, class guess I5
- value: 14 contradicted units
- command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/sweep_template.md`
- perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/sweep_template.md --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too → 0
- fix: Correct or cut the listed sentences; no code change.

- line 3 (`a10bbbb034`, false): sweep_template.md steps (4b), (4c), (4d), (4e), (5) and (8) cite no rule or role file (e.g. line 84 CI capacity, line 94 Disk)
- line 16 (`d00d9b2584`, false): sweep_render.py:132-134,214: the overlay may omit seat_alives, launch_ledger, plan_coordinator_cap, sweep_record and train_state; it need not hold every placeholder
- line 16 (`037f2c4789`, false): sweep_render.py:165-167,214: the five optional flag placeholders left unfilled (omitted or empty) are not refused; the flag is just left out
- line 38 (`197b291183`, false): sweep_render.py:157-161: an empty value for plan_live_refs is refused as unfilled; only the five OPTIONAL_FLAGS may be empty
- line 39 (`e64fcc6c7f`, false): sweep_render.py:157-161: an empty value for plan_in_flight is refused as unfilled
- line 56 (`08a44599a0`, false): sweep_render.py:155-161: a list or empty string for claude_projects is refused as unfilled (only beat_jobs.py:799-806 would accept them)
- line 57 (`7f8812bca4`, false): owed_watch.py:200-201,261: cp-owed counts any fire line stamped after the event, with no 12 h window (12 h applies to gantt and verdict-audit)
- line 59 (`31dd10e948`, false): verdict_audit.py:53,64: a train log holds only a merge-verdict PR; queued blocked or verdict-less PRs are still reported
- line 72 (`c6fd221b86`, false): tools/pr/prepr.sh:2182 and update_pr.sh upd_push: the default scoped push (PREPR_SKIP_CODE=1) takes no heavy slot, so not each push does
- line 74 (`5de7bab68f`, false): merge_train.py:5362 with merge_fastpath.py:60-72: serial classes are workflow, claim, grader, budget (and bot tip); there is no policy class, so a policy head (CLAUDE.md, dev/governance) joins the batch after an early policy_gate (merge_train.py:5400)
- line 80 (`acd8ed6523`, false): verdict_audit.py:59-72: a blocked verdict whose PR head has since moved (head != blocked sha) or an unparsed verdict prints no UNHELD line, so not every unheld PR is listed
- line 82 (`efbf86c2bc`, false): roster_lib.py:1248-1262 dispatch_rank (train, opener, gate-lease order) has only hotfix / outside-or-critical / other; the production and 12 h savings split exists only in replan.py:513-541, not in the train, review or CI queues
- line 82 (`08f1048d85`, false): roster_lib.py:850-866: critical_path() computes the longest after-edge chain; the roster's `critical` list is read by critical_path_read/critical_path_groups (roster_lib.py:1309-1354)
- line 86 (`1ccb659430`, false): owed_unactioned.py:258-265: sweeps count distinct boards (provenance time), not runs; a re-run over the same board adds nothing

The open entries D6-s5-39 count 6 sentences in this file without naming them, so at least 8 of the 14 are new.

## Non-findings

- known open D6-s5-09 still reproduces: dev/governance/rules/defect-root-cause.md holds contradicted sentences (the entries name 2 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/governance/rules/defect-root-cause.md` → 1 contradicted units: 4477bd83e1
- known open D6-s5-07 and D6-s5-12 still reproduces: dev/programme/HANDOVER.md holds contradicted sentences (the entries name 55 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/programme/HANDOVER.md` → 28 contradicted units: 7dfc51d58e, 668fd0996d, 15779f765f, 8a021d8587, 825a9f9b1c, a3e09cdce8, dd526ac08e, 2500756b44, dca7972b84, 5d22a31c7a, e9007f5ee6, 5261af3082, e9560c91d1, 986a30adae, 219b65cda9, 001faaa175, 373aad9e51, c014be1597, 3624119800, b06e99ffb0, 7213223560, f505cef0f4, 4d9a72d3d9, 75e486c499, b8ff8a7632, b0079a8168, 49210c98db, 0f4c12bb0b
- known open D6-s5-05 and D6-s5-14 and D6-s5-81 still reproduces: tests/README.md holds contradicted sentences (the entries name 25 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tests/README.md` → 12 contradicted units: 9ec1e2b183, 12ec3c3502, 283de39670, edaf804a5b, 337c932a04, 7d637c0be9, 7b4ef6bd16, 4680661ddb, 9879ff5c9e, 900dab09ac, faa5fd258c, d940e0c98c
- known open D6-s5-18 still reproduces: tools/audit/seat/instruments/beat_jobs.py.md holds contradicted sentences (the entries name 2 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/beat_jobs.py.md` → 2 contradicted units: e9c458d461, 4d6c224801
- known open D6-s5-19 still reproduces: tools/audit/seat/instruments/body_push.sh.md holds contradicted sentences (the entries name 2 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/body_push.sh.md` → 2 contradicted units: 81307a1478, 47d7b83000
- known open D6-s5-20 still reproduces: tools/audit/seat/instruments/bus.sh.md holds contradicted sentences (the entries name 4 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/bus.sh.md` → 4 contradicted units: 3b70c17d7a, dccdc0ae97, 1099218be7, 89eb4c379b
- known open D6-s5-21 still reproduces: tools/audit/seat/instruments/ci_probe.py.md holds contradicted sentences (the entries name 1 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/ci_probe.py.md` → 1 contradicted units: fa6d13dccd
- known open D6-s5-28 still reproduces: tools/audit/seat/instruments/mutant_run.py.md holds contradicted sentences (the entries name 1 in all and not which, so none here is claimed as new): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/mutant_run.py.md` → 1 contradicted units: 9ac914a27a
- every unit of the seat's cells is rowed, and a planted sentence is refused: `python3 tools/audit/text_ledger.py check --dim D6 dev/audit/rounds/round13/D6/s5/LEDGER.tsv --plant --seat D6-s5 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` → RESULT units=4225; RESULT rows=4225; RESULT claims=3419; RESULT false=268; RESULT stale=19; RESULT true=2868; RESULT unverifiable=264; RESULT unrowed=0; RESULT orphan=0; RESULT malformed=0; RESULT plant_refused=1 planted_units=1 in .claude/skills/steward/SKILL.md
- claims that held: each row's command prints the deciding line: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py` → 2868 true units, 0 undecided checks
- relative links and #anchors of the seat's documents resolve: `python3 dev/audit/rounds/round13/D6/s5/links.py` → 0 dead of 176
- install-dependent setup.md claims hold on the deciding levels of --population that the code branches on (two_zone_mode, mixing_valve_mode, tank sizes): `python3 tools/audit/check_scopes.py --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --population` → read from the deciding branches, not run on every level
- archscore's recorded calibration verdicts, which ABOUT.md reports, all reproduce at the baseline: `python3 tools/audit/archscore/calibrate.py --jobs 3 (in a clone with history)` → rc 0, 'calibration pinned'; 108/137 labelled cases, red team 114/114 (pins/calibrate.log)
- owner quotes of RULINGS.md stand in a second record of the tree or main's commit messages: `HPO_GIT=<clone> python3 dev/audit/rounds/round13/D6/s5/quotes.py` → 72 of 305 units; no contradicting copy was met
- documented instruments whose --self-test makes no network or remote-git call; the exceptions are tools/audit/seat/ci_probe.py, tools/audit/seat/cloud_relay.sh, tools/audit/seat/merge_train.py, tools/audit/seat/pulse.py, tools/pr/prepr.sh: `python3 dev/audit/rounds/round13/D6/s5/selftests_offline.py --out <tsv>` → 126 of 131 files
- host-tool facts of HANDOVER.md hold: a stash, a config key and a branch made in one worktree show in another; a pgrep loop matches itself: `python3 dev/audit/rounds/round13/D6/s5/part2_probes.py` → stash_shared=1 bool; config_shared=1 bool; refs_shared=1 bool; pgrep_self=1 bool
- Home Assistant facts of HANDOVER.md and setup.md hold in the published packages: the _2 suffix, a section field's only label path, a new state stamped now: `python3 dev/audit/rounds/round13/D6/s5/ha_facts.py --ha <wheel> --fe <wheel>` → entity_id_suffix_2=1 bool; new_state_stamps_now=1 bool; met_hourly=1 bool; config_flow_label_paths=14 builds; label_without_step_fallback=1 bool
- ABOUT.md line 239: hub_solve_writes with Engine._fits as shipped and keeping every value (seconds provisional): `python3 dev/audit/rounds/round13/D6/s5/hub_nofilter.py --out <jsonl> --tree <baseline without ._*.py>` → shipped: reading 0, 26.2 s; every_value: reading none, killed out of memory twice, the second time running alone, over 3061 s
- the gh commands, flags and JSON fields web-fragments.md maps to are registered in gh 2.98's source: `python3 dev/audit/rounds/round13/D6/s5/gh_flags.py --src <module zip>` → 15 of 15 groups
- the plan page's layout change dropped only the external font link: `python3 dev/audit/harnesses/r11_plan_page_inventory.py before.html after.html (PLANPAGE.txt says how each is rendered)` → missing=1, the font link

## Not finished

- D6.M2: 264 claims stay undecided after a concrete attempt. Owner quotes: quotes.py searched every tracked file and every commit message of main for a second copy and found none; the source is an issue comment or a session, which this dimension may not read. The others were tried against main's full git history and need GitHub's state, a person's act, a third-party product or a host that is not here. Each is named in not_reached with its reason in LEDGER.tsv.
- D6.M2: host blocked (developer.tibber.com): the HEAD check of each external link to these hosts; the orchestrator's note says the lead's request answered 200
- D6.M2: host blocked (github.com): SECURITY.md's advisory form answers 403 without a login, so that one link is unread
- D6.M2: How far a true row reaches: most rest on a grep of the deciding line, not on running it. Helpers proposed the commands. The seat read every contradiction with its deciding line. Of the true rows it read all in the product modules, steward, web-fragments, most rule files and the first part of setup.md, and about a third in the handover, the rulings, dev/README.md and about forty instrument pages; the true rows of the other instrument pages, tests/README.md, INSTRUMENTS.md, sweep_template.md and archscore's ABOUT.md rest on their executed command and a helper's reading.
- D6.M2: No claim was checked in a live Home Assistant or a browser, and install-dependent claims were read on the deciding branches rather than run on every level of --population.
- D6.M2: host blocked (docs.github.com): the names do not resolve under this box's network policy, so the claims on GitHub's behaviour have no published text to be read against
- D6.M2: Objects named only on origin (11 round-13 branch heads, 757e164, study branch 624787ea) are absent from the local clone; fetching them is reading GitHub, which COMMON.md bars for D6. The orchestrator was asked and had not answered when this was written.
- D6.M2: Four instrument sentences carry no verdict here: part of each falls under COMMON.md's owner-only rule (LEDGER.tsv names them).
- D6.M2: The export holds 5 macOS sidecar files (custom_components/heatpump_optimizer/._*.py) that the baseline commit does not; tools that parse every .py stop on them, so the archscore run read a copy without them.
- D6.M1: Redispatched items on en.json, the other translations, the card, the plan record and other modules lie outside this seat's cells and were not measured.

## Exposure

The task's list of known open D6 findings; dev/programme/HANDOVER.md, RULINGS.md and the other documents in the cells, which cite issues and earlier findings. No earlier round's report was opened, and GitHub was not read beyond one HEAD request.

## Harnesses

- `dev/audit/rounds/round13/D6/s5/run_checks.py`
- `dev/audit/rounds/round13/D6/s5/message_probes.py`
- `dev/audit/rounds/round13/D6/s5/fuse_default.py`
- `dev/audit/rounds/round13/D6/s5/needs_lease_arg.py`
- `dev/audit/rounds/round13/D6/s5/links.py`
- `dev/audit/rounds/round13/D6/s5/quotes.py`
- `dev/audit/rounds/round13/D6/s5/part2_probes.py`
- `dev/audit/rounds/round13/D6/s5/selftests_offline.py`
- `dev/audit/rounds/round13/D6/s5/ha_facts.py`
- `dev/audit/rounds/round13/D6/s5/hub_nofilter.py`
- `dev/audit/rounds/round13/D6/s5/nocopies_time.py`
- `dev/audit/rounds/round13/D6/s5/gh_flags.py`
- `dev/audit/rounds/round13/D6/s5/build_report.py`
