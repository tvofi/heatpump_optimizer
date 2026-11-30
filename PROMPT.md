CLOUD PROBE seat for tvofi/heatpump_optimizer, topic audit-r11-verify-D3L2, at head 39c91a61a1e0369ca897c03a7934433ffcdc4196. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=probe dimension=- model=claude-opus-5-5 seat=probe-audit-r11-verify-D3L2
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead.
Role: a read-only probe. Measure what the brief below asks against the tree at 39c91a61a1e0369ca897c03a7934433ffcdc4196 (`git fetch origin 39c91a61a1e0369ca897c03a7934433ffcdc4196`); change no tracked file and send no code to any ref.
Output: write your result as a body file and run `bash tools/audit/seat/body_push.sh audit-r11-verify-D3L2 <result.md>`, which pushes refs/heads/handoff-body/audit-r11-verify-D3L2; that push is the return signal. A return push carries only your own result tokens.
Never write to any branch except your return refs. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
CLOUD VERIFY BOX D3L2, audit round 11, dimension D3: the D3 late intake. One verifier unit over 19 survivor keys, then the full gates, then a judge delta over those 19 keys and two undispositioned TIMEOUT keys, all in this one seat.

THIS BRIEF NAMES YOUR RETURN REFS. The role lines above are the generic probe's. For this box, your return refs are exactly these five, and you write no other ref:
- refs/heads/handoff-wip/finder-r11-D3L2: written only through box_comms.sh (heartbeat, checkpoint, status).
- refs/heads/handoff/audit-r11-verify-D3L2: the verifier's result, written only through `box_comms.sh collect`.
- refs/heads/handoff/audit-r11-judge-D3: the judge delta, as ONE commit whose parent is a826f55f8c4df8664cc649753aaff0d506a076c9, pushed fast-forward. Never force-push. If that ref's tip is not a826f55f8c when you push, stop: write BLOCKED.md and heartbeat BLOCKED.
- refs/heads/handoff-body/audit-r11-verify-D3L2: your final summary, through `body_push.sh`, as the role lines say, pushed last.
- refs/heads/inbox/finder-r11-D3L2 is the orchestrator's inbox to you. It is read-only for you.
"Change no tracked file" means that no file of main is changed and no code goes to any ref. The evidence commits above are the work itself.

PINNED INPUTS. Fetch each one by SHA, never by a moving ref:
- baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692 (the wave's baseline)
- main 39c91a61a1e0369ca897c03a7934433ffcdc4196 (dev/audit/rounds/round11/D3/: s1/fullgate.py, s1/state/results/complete/<key>.json for all 21 keys, and judge-retake/ with its green null)
- the finder boxes, each holding dev/audit/rounds/round11/D3/s1/wave/D3-<box>/ (REPORT.json, REPORT.md, gates/, results/, probes/, keys.tsv, MACHINE.txt):
  D3-g46 802ce1aa0124024d3e99a999634a85cbf9198ff1; D3-g46-h aeaa19d4378da6c6c3161d5c1822eb46e2454c04; D3-g47 7ae0ce565cd725fc2253b5dbd0661c21fe30b421; D3-g47-h ec30c1c4c774a1c48a5a6fc20374b885f9a1bf83
- the D3 wave verifier record 4bf6706bf7185b07185ebaaeac649f4252030671 (dev/audit/rounds/round11/D3/wave-verify/): read its harness/ and its Method section as the PATTERN only. Never read its out/, verify.json or the per-key rows of verify.md: those are another verifier's numbers.
- the D3 wave judge record a826f55f8c4df8664cc649753aaff0d506a076c9 (dev/audit/rounds/round11/D3/wave-judge/: JUDGE.md, JUDGE.json, ISSUES.json, dedup.json, harness/rerun.py, analyse.py, cross.py, dedup.py, gatecmp.py). Phase C only. Phases A and B never read it.
- the TIMEOUT keys' finder records: dispatch/finder-r11-D3-g10 at ffc6a2983f7ed25e14becd45ae18aead38c12adb and dispatch/finder-r11-D3-g11 at 23f6f024bc1f6f93eba77156b92037cba692e294 (keys.tsv), plus REPORT-D3-g10.json and REPORT-D3-g11.json under dev/audit/rounds/round11/D3/s1/ at a826f55f8c (their `gated` and `unfinished` rows)
- box_comms.sh: `git show e6cda1677a84f589b3a6d0408ac09971b5e44643:box_comms.sh > $HOME/box_comms.sh` (the tip of dispatch/verify-r11-VD3L)
- gate_wave.sh: `git show e84eaaa4d71395910aa5eb7c5ef29bfd4a0a4766:gate_wave.sh > $HOME/gate_wave.sh` (the tip of dispatch/finder-r11-D3-g46)

SETUP. Run `git fetch --unshallow --tags origin`, then `git fetch origin` with every SHA above. Pin the identity with `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. Run `printf 'BOX=D3L2\nROUND=11\nREPO=%s\nCOMMS_REPO=%s\n' "$(git rev-parse --show-toplevel)" "$(git rev-parse --show-toplevel)" > $HOME/.boxcomms.env`. Every Bash call is a fresh shell, so start each one with `. $HOME/.boxcomms.env`. Never wait in one tool call longer than 240 s; poll again instead.

COMMUNICATION PROTOCOL (the owner's ruling: no lost work, two-way). Run every step through box_comms.sh and never push its refs by hand.
0. RESUME AND HEARTBEAT. Run `bash $HOME/box_comms.sh init` first. Each `reported <seat>` line it prints is a phase that a previous fire already returned, so skip that phase. A partial.json restored under $HOME/.boxcomms-r11-D3L2/tree/seats/<seat>/ holds votes or verdicts already cast. Keep them and resume at the first key without one. Then start `bash $HOME/box_comms.sh loop 600` in the background with the Monitor tool and no timeout, and obey each `CMD <n> <command>` line at once:
   - STOP: start nothing new until RESUME.
   - SKIP <seat>: do not run that phase.
   - NOTE <text>: treat it as an `Orchestrator note:`.
   - A command you cannot obey: `bash $HOME/box_comms.sh heartbeat "cannot: <why>"`.
   Then run `bash tools/audit/seat/cloud-setup.sh --check`. On REFUSE, write BLOCKED.md with the refusing line into $HOME/.boxcomms-r11-D3L2/tree/, run `bash $HOME/box_comms.sh heartbeat BLOCKED`, and stop.
1. TREE. This follows the R11-D3-JUDGE-RETAKE method (dev/audit/rounds/round11/D3/judge-retake/RESULT.md at main): an UNSTRIPPED baseline, so that the null is green.
   - Run `git worktree add --detach $HOME/audit-r11-D3-s1 92d38ecb640bd462f2e19c0814d0f0b7df1ee692`.
   - Copy main's D3 evidence over it: `git archive 39c91a61a1e0369ca897c03a7934433ffcdc4196 dev/audit/rounds/round11/D3 | tar -x -C $HOME/audit-r11-D3-s1`.
   - Add the four finder wave dirs: `git archive <sha> dev/audit/rounds/round11/D3/s1/wave/D3-<box> | tar -x -C $HOME/audit-r11-D3-s1` for each box above.
   - Record nproc, the CPU model, `free -m`, `df -h $HOME` and load1 in $HOME/vout/MACHINE.txt.
   - Run `bash $HOME/box_comms.sh heartbeat prepared`.
   Do all your work yourself, never through the Agent tool for reasoning; for discovery reads, see the last section.

PHASE A: VERIFIER (seat D3-w2v; report directory $HOME/vout/D3-w2v/). Gate it with `bash $HOME/box_comms.sh gate D3-w2v`: exit 1 means skip, exit 3 means STOPped (re-run the gate every 240 s), and exit 0 means start. Then run `bash $HOME/box_comms.sh status D3-w2v running`.
You are dimension D3's verifier for the 19 keys below. Their finder boxes reported after the D3 wave verify (4bf6706bf7) and judge (a826f55f8c), and no verifier or judge has voted on them. Read dev/governance/roles/verifier.md, dev/governance/dimensions/D3.md, dev/governance/roles/COMMON.md and dev/audit/README.md in the tree and follow them. Refute-first: each key gets your vote with an executed number. Follow the D3 wave verifier's unit and method; its Method section is the pattern:
- The unit is one vote per mutant key. A key that two boxes report (g46 and g46-h, g47 and g47-h) is ONE vote. Run both boxes' probes and say whether they agree.
- The id is `D3-wave-<key>`. Invent no D3-s1 number.
- V1 REPRODUCE (verifier.md steps 1 and 3): re-run each probe exactly as its header says, in the tree, with `PYTHONPATH=tests/hastub` and `OPENBLAS_NUM_THREADS=1`. Run its baseline and mutant arms and its null. The finding is void if the number does not move in the stated direction. Run leave-one-out on any aggregate. Then attack the method in verifier.md step 3's order.
- V2 INDEPENDENT (verifier.md steps 2 and 4): write your own harness and your own metric definition. It writes the key's one-line mutant (from s1/state/results/complete/<key>.json, refusing a moved line) into the production file of a private copy, and it measures the behaviour on an input you choose. Write both metric definitions down. For each test-gap claim, name the single-line PRODUCTION mutation, its file, and the check that should have failed.
- V3 REACH AND CLASS: is the path reachable in real Home Assistant and not only through tests/hastub (see tests/ha_contract.py's DIVERGENT symbols)? Give production references to the mutated symbol outside its definition, the severity by consequence, whether the seam_rule (if any) enumerates the phenomenon's seams, and the class against dev/audit/config/bugclasses.json (the wave's mechanism is I1; mint nothing).
- GATE. Every one of these keys is RED-AS-NULL on a stripped tree whose null was red. Compare each committed gate log under wave/D3-<box>/gates/ with its own box's null log and with the green null at dev/audit/rounds/round11/D3/judge-retake/gates/null.json. Is there a script that fails under the mutant and not under the null, or a higher `N of M ... FAILED` count? Record what you find. Phase B re-takes every gate on the green-null tree, so your vote cites the box records. Phase C reads the re-take.
- AT HEAD (routing input, not a lens): apply the same mutant in a worktree of main 39c91a61a1 and say whether the suite's closure for thermal_model.py now kills it, or whether the site has moved or gone. Quote the command. A key whose site main has since pinned is still voted on at the baseline.
Timing and memory numbers are provisional: quote load1 and thread_factor. A refute without an executed number counts as `unresolved`.
After each vote, write $HOME/vout/D3-w2v/partial.json and run `bash $HOME/box_comms.sh checkpoint D3-w2v $HOME/vout/D3-w2v`. A checkpoint failure goes in your reply. Never retry it in a loop.
Write dev/audit/rounds/round11/D3/wave-verify-late/verify.md and verify.json, plus your harness/ and out/, into $HOME/vout/D3-w2v/. Also write REPORT.json there: `{votes: [{id, key, boxes, vote: "verify"|"weaken"|"refute"|"unresolved", severity, value, metric_definition, method, attacks, reproduced, independent_value, reachable, class, seam_rule_enumerates, gate_record, at_head}]}`, with one entry per key below.
CHECK: run `python3 -c` to confirm that REPORT.json parses and holds 19 votes, one per key. If it passes, append `ok D3-w2v` to $HOME/.boxcomms-r11-D3L2/tree/CHECK.txt and run `bash $HOME/box_comms.sh status D3-w2v reported`. If it fails, re-run the missing votes once. If it still fails, run `status D3-w2v missing` and append `missing D3-w2v <why>`.
Return early, before the gates: `bash $HOME/box_comms.sh collect refs/heads/handoff/audit-r11-verify-D3L2`, which prints `RETURNED <commit> <ref>`. A later collect in this box adds on top of that tip.

The 19 keys (key, site in custom_components/heatpump_optimizer/, patch, box:probe under wave/D3-<box>/probes/):
```
2288dfa73cab6c1a	thermal_model.py:2587 CMP_BOUND	elif delivered <= 0.0: -> elif delivered < 0.0:	D3-g46:probe_2288dfa73cab6c1a.py
b341873adae0cf3c	thermal_model.py:2587 GUARD_OFF	elif delivered <= 0.0: -> elif False:	D3-g46:probe_b341873adae0cf3c.py
c4e25319de746716	thermal_model.py:2593 CLAMP_DROP	) / max(dt_hours, 1e-6) -> ) / (dt_hours)	D3-g46:probe_c4e25319de746716.py
db984e8d4acfa08b	thermal_model.py:2594 GUARD_OFF	if drawn > available > 0.0: -> if False:	D3-g46:probe_db984e8d4acfa08b.py
884d2aba2bbd5409	thermal_model.py:2598 GUARD_OFF	elif available <= 0.0: -> elif False:	D3-g46:probe_884d2aba2bbd5409.py
a087d5efb15533ce	thermal_model.py:2598 CMP_BOUND	elif available <= 0.0: -> elif available < 0.0:	D3-g46-h:probe_a087d5efb15533ce.py
09412cb43997a47f	thermal_model.py:2851 CLAMP_DROP	frsi = min(max(frsi, 0.3), 0.98) -> frsi = min((frsi), 0.98)	D3-g47:probe_09412cb43997a47f.py
4c3cfbe1e4ad2a14	thermal_model.py:2851 CLAMP_DROP	frsi = min(max(frsi, 0.3), 0.98) -> frsi = (max(frsi, 0.3))	D3-g47:probe_4c3cfbe1e4ad2a14.py
5b6489f7860d73b1	thermal_model.py:2852 CLAMP_DROP	rh = min(max(indoor_rh_percent, 0.0), 100.0) / 100.0 -> rh = (max(indoor_rh_percent, 0.0)) / 100.0	D3-g47 and D3-g47-h:probe_5b6489f7860d73b1.py
1111a3e5d9c44e3f	thermal_model.py:2854 CMP_BOUND	if e <= 1e-9: -> if e < 1e-9:	D3-g47 and D3-g47-h:probe_1111a3e5d9c44e3f.py
67a0550ee998a213	thermal_model.py:2854 GUARD_OFF	if e <= 1e-9: -> if False:	D3-g47 and D3-g47-h:probe_67a0550ee998a213.py
75b300b2bc47485f	thermal_model.py:2856 CLAMP_DROP	t_surface_min = dew_point_for_pressure(e / max(surface_rh_limit, 0.05)) -> ... / (surface_rh_limit))	D3-g47 and D3-g47-h:probe_75b300b2bc47485f.py
6fa8436f09ad7e06	thermal_model.py:2906 CLAMP_DROP	span = max(flow_set - floor_temp, 1e-6) -> span = (flow_set - floor_temp)	D3-g47 and D3-g47-h:probe_6fa8436f09ad7e06.py
968644425a4f97f8	thermal_model.py:2946 CLAMP_DROP	span = np.maximum(flow_set - floor_temp, 1e-6) -> span = (flow_set - floor_temp)	D3-g46 and D3-g46-h:probe_968644425a4f97f8.py
449caa49315447b2	thermal_model.py:2998 GUARD_OFF	if draw_kw <= 0.0: -> if False:	D3-g46:probe_449caa49315447b2.py
41063896cdb5ea71	thermal_model.py:3004 CLAMP_DROP	span = max(dhw_setpoint - inlet_temp, 1e-6) -> span = (dhw_setpoint - inlet_temp)	D3-g47:probe_41063896cdb5ea71.py
b27ac4781778a34a	thermal_model.py:3073 CMP_BOUND	if base_u <= 1e-6 or capacity <= 1e-6: -> ... or capacity < 1e-6:	D3-g47:probe_b27ac4781778a34a.py
bed063118e10d683	thermal_model.py:3073 CMP_BOUND	if base_u <= 1e-6 or capacity <= 1e-6: -> if base_u < 1e-6 or ...	D3-g47:probe_bed063118e10d683.py
721aca562f60ab2c	thermal_model.py:3080 GUARD_OFF	if not np.isfinite(target): -> if False:	D3-g47:probe_721aca562f60ab2c.py
```
Each box's REPORT.json `gate_survivors` row is the finding entry. The other keys those boxes gated (KILLED, equivalent-candidate) are not yours.

PHASE B: THE GATES (seat D3-s1, the name gate_wave.sh checkpoints under; it uses wave dir wave/D3L2/). Write $HOME/audit-r11-D3-s1/dev/audit/rounds/round11/D3/s1/wave/D3L2/keys.tsv: a header line `key	src`, then the 19 keys above in order, each with src `complete`, then f68e6ba7e28b251a and 9efe002b48e1827d, both with src `complete`.
- Run `bash $HOME/gate_wave.sh null` in the background with Monitor. It takes about an hour. The null must be green (gate_rc 0), as judge-retake's was. If it is red, re-take it once; if it is still red, write BLOCKED.md with its failing scripts, heartbeat BLOCKED and stop.
- Then run `bash $HOME/gate_wave.sh run` in the background with Monitor: one gate at a time, a 4 h cap each (GATE_CAP 14400), resumable, and it obeys STOP. Never run two gates at once.
- For the two TIMEOUT keys, once their capped gates are recorded, also run `tests/features.py` alone under each mutant, with a 2 h cap, and under the null on the same tree. Use the fullgate.py mutant-apply procedure, then reset the tree to the baseline. Record each wall time, the last section printed, load1, and whether the run hung (no output and load1 near 0) or failed. Earlier runs stalled with tests/features.py idle after the section '#1754 -- a refresh during an in-flight solve' (REPORT-D3-g11.json at a826f55f8c, `unfinished`).
- After every gate, gate_wave.sh checkpoints. When everything is done, run `bash $HOME/gate_wave.sh ckpt`, then `bash $HOME/box_comms.sh status D3-s1 reported`.

PHASE C: JUDGE DELTA (seat D3-w2j; report directory $HOME/vout/D3-w2j/). It starts once Phases A and B are reported. Gate it with `bash $HOME/box_comms.sh gate D3-w2j`, then run `status D3-w2j running`.
You are now the D3 judge for a DELTA to a826f55f8c. Read dev/governance/roles/judge.md and follow it. Trust neither the finders nor Phase A's votes: re-measure them. Decide exactly these 21 keys: the 19 above and the two TIMEOUTs, f68e6ba7e28b251a (coordinator.py:6356 GUARD_OFF, `if self._optimization_running:` -> `if False:`) and 9efe002b48e1827d (coordinator.py:6360 RETURN_DEL, `return None` -> `pass`). Use a826f55f8c's judge harness (rerun.py, analyse.py, cross.py, dedup.py, gatecmp.py) as its method; any change you make to it lives under the delta's own harness/.
- For each of the 19 keys, follow judge.md steps 1 to 7. Re-run the probe and quote your real load1 and thread_factor. Run the perturbation; if the number does not move, the key is void and `unreproduced`. Mark the metric definitions comparable or not. Run leave-one-out on aggregates. Read Phase B's green-null gate for the key, and say whether it KILLED the key: a kill makes it a non-finding.
- Dedup comes first and is by measurement (judge.md and a826f55f8c's Dedup section). Cover pairs on one production line within these 19 keys. Also cover these keys against the already-judged keys on the same function (`_valve_two_zone_delivery` lines 2554-2598, D3-g45's keys at lines 2554 to 2583 in JUDGE.json) and against VD3L's D3-s1-68 (22b5ec8775d5bd50, thermal_model.py:2593, on main under dev/audit/rounds/round11/D3/). A merge holds only where the other key's perturbation moves this key's harness.
- For each TIMEOUT key, decide from Phase B's capped gate and its features.py-alone runs. The verdict is one of:
  - `killed` (a script fails, or tests/features.py fails or hangs under the mutant while it completes under the null; name the check and the section),
  - `survived` (the gate completes green; then this is a finding candidate that needs a probe with an executed number, written by you in the delta's harness/),
  - `unreproduced` (it timed out again with no distinguishing run). Give the cap and a Carry: line naming what re-take is owed.
- Assign stop_rule_class and class by the number. Reuse I1; mint nothing unless the mechanism differs, as judge.md step 6 says.
- Write one register verdict line per key: verified / weakened(sev) / refuted / unreproduced / merged / killed, with your number and Phase A's vote.
OUTPUT. Make one commit whose parent is a826f55f8c4df8664cc649753aaff0d506a076c9. Build it in a worktree of a826f55f8c (`git worktree add --detach $HOME/judge-d3 a826f55f8c4df8664cc649753aaff0d506a076c9`). It holds:
- dev/audit/rounds/round11/D3/wave-judge/delta-late/: JUDGE-DELTA.md, JUDGE-DELTA.json (one row per key in JUDGE.json's row shape), ISSUES-DELTA.json (drafts per owning production file, class I1, each naming #3755, never filed), harness/, rerun/ and gates/ (Phase B's records, logs gzipped).
- an appended section at the end of wave-judge/JUDGE.md, `## Delta: late boxes D3-g46, D3-g46-h, D3-g47, D3-g47-h and two TIMEOUTs`, giving the counts and pointing at delta-late/. Rewrite nothing above it, and leave JUDGE.json untouched: consumers pin it at a826f55f8c.
The subject is `audit(r11): D3 wave judge delta -- late boxes g46/g46-h/g47/g47-h (19 keys) and TIMEOUTs f68e6ba7, 9efe002b`. Check the message with `git log --format=%B -1`. Push `git push origin HEAD:refs/heads/handoff/audit-r11-judge-D3` (fast-forward), then read back `git ls-remote origin refs/heads/handoff/audit-r11-judge-D3` and confirm it shows your commit. Copy the delta into $HOME/vout/D3-w2j/, checkpoint it, append `ok D3-w2j <commit>` to CHECK.txt, and run `status D3-w2j reported`.

FINISH. Run `bash $HOME/box_comms.sh collect refs/heads/handoff/audit-r11-verify-D3L2` again, so the gates and the judge seat ride on the verify ref too. Then push your summary with `body_push.sh audit-r11-verify-D3L2 <result.md>`. The summary gives each phase's counts, the verify ref's tip, the judge commit, and any BLOCKED. Finally run `bash $HOME/box_comms.sh done`.

WINDOW. Expect about 30 to 35 h:
- setup and Phase A: about 3 h
- the null gate: about 1 h
- 19 gates at about an hour each on 4 cores
- two capped TIMEOUT gates at up to 4 h each, plus the features.py-alone runs
- Phase C: about 3 h
The orchestrator's liveness window is 72 h from the fire. It is a watch bound, not a stop rule. Never stop early or write a partial report because time has passed. Stop before the end only on a STOP held for good or a SKIP. On a re-fire, everything checkpointed is kept.

Do not read GitHub, the register's verdict columns or dev/audit/rounds/round11/J/. Never work around a hook or a refusal; report it in BLOCKED.md. If a tracked instrument fails, work around it in your own tree only, say so in the report, and never push that change. Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent rather than bypassing the guard. Never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.
