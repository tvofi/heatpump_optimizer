Fix review: merge e9eec3488b7c083f0fdf8bdd520a486bad69feb7

bus-nonce: 85893efa5fda06382caacea2d538982b
pending-ci: gate

## Evidence

Round 1 (first round; full review, no reviewed head). Reviewed from a detached worktree at e9eec3488b7c083f0fdf8bdd520a486bad69feb7; merge base 025e1231ea06937cd3ccfc1f6f82264e136f9465; roles diff to origin/main empty (role pack current). No path under custom_components/ or www/ is touched, so the D12 matrix, the kernel sweep and env_drift are not reached; VERSION, manifest, RELEASE_NOTES.md and both claim files are untouched (ev/structure_closure.txt).

- RESULT merge-tree: git merge-tree --write-tree origin/main e9eec3488b7c083f0fdf8bdd520a486bad69feb7 exits 0; the head is 0 commits behind origin/main.
- RESULT vacuous-probe: VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (ev/vacuous_probe.txt).
- RESULT self-tests at head: sweep_gantt 25 checks 0 failed; gantt_drift 50 checks 0 failed; beat_jobs 312 checks 0 failed; plan_page 165 checks 0 failed. These match the body.
- RESULT mutation proof (my own hand mutants, ev/mutants.txt; each applied to the head worktree, the file's self-test run, then restored): 17 of 18 killed by the checks the body names, each failing for the reason it states. sg218 (silence check reverted to key in accepted) is killed by the end-to-end lapse replay; sg148 (LATE fold guard without accept_holds) by the LATE lapse arm; gd102 by "an accept lapses past its value" and the STALE arm; bj555 by the GANTT-ACK-STALE digest arm; bj470 by "a replan failure still says which liveness read failed"; pp283 (back to the stage word) by the evidence-liveness arm. My extra mutants are killed too: <= to <, the stale print dropped, the IDLE stale branch dropped, the CLOSURE fold guard, the success-path liveness line, the overlay override, the failed-read continue, evidence dropped from replan, the demoted suffix, the lede clause made unconditional and the running label word. One survivor, sg-copy, is under Findings.
- RESULT finder's harness: none is committed under that name (packet: "Finder's harness: none named"). I rebuilt the body's 2026-11-12 replay as my own instrument, from the body's stated shape (ev/replay_run.sh, ev/replay_2026-11-12.txt). The copies hash to the body's figures (base dd9182fa…, head d40030d1…). Base: GANTT-BASELINE re-baselined (accepted: CLOSURE) with no slip, whether the accept has no value, value=2026-11-14T14:51Z or value=2026-11-16T11:12Z. Head, value-less: GANTT-ACK-STALE plus GANTT-SLIP CLOSURE +44.4 h. Head, value=2026-11-14T14:51Z: the same GANTT-SLIP. Head null control, value equal to the forecast: a fold with +44.4 h and no slip. All of these match the body.
- RESULT r10_plan_page_mutants.py (the subset this PR adds or repairs, ev/r10_plan_page_mutants_subset.txt): M0 rc=0 fails=0 null; live, live-by-stage-word, demoted-suffix, page-round-exclusion, page-round-issues, plan-round-exclusion, lede-refs-unconditional, phases-drawn and phases-shared-axis are all killed; RESULT survived=0. I confirmed that the base plan_page.py lacks the old phases-drawn anchor text (0 occurrences), so the body's "aborted at base" stands. I did not re-run the full 71-arm table (heavy run, owned by CI).
- RESULT class enumeration (ev/class_enum.txt): the body's sibling greps re-run at head. LIVE_STAGES is read for status only by replan.py:1121 (the owner); plan_page.py:286 reads it for the label word only. Every GANTT- filter and doc site names ACK-STALE. No seam is left open.
- RESULT structure: STRUCTURE RATCHET PASSED. closure select: MODE: SCOPED -- 2 script(s) run (doc_claims.py, entities.py); I cite CI for those and did not re-run them.
- RESULT figures: body counts re-derived (25/50/312/165, 18 at base for sweep_gantt per the body; not re-taken at base). Mutation-proof line numbers 218, 148, 102, 555, 470 and 283 resolve to the named lines at head.
- RESULT CI: classify still printed `WAIT e9eec3488b7c083f0fdf8bdd520a486bad69feb7 pending: gate red: none` after about 30 minutes of polling, so this verdict carries pending-ci: gate. No owed-red context is red at this head (ev/check_runs.txt). `tests / nightly-status` is completed failure, but it is not in the owed-reds set, so it is neither answered nor a block. The body's Red checks answer is "none".
- RESULT forward-carry: both items carry a dismissed: route with a reason; carry_audit at head: 2 routed, 0 unrouted.
- Note: stale-doc: tools/audit/seat/sweep_template.md:55 (the gantt_acks row) still documents `accept [until=<ISO>]` without value=. Under this head, an accept written that way holds nothing and prints GANTT-ACK-STALE. The same file's line 78 and instruments/sweep_gantt.py.md state the value rule correctly.
- Note: stale-doc: tools/audit/seat/plan_page.py:40's docstring still says a row is live when "resume.stage in replan.LIVE_STAGES"; at head it is plan.groups[g].live (line 283).

## Findings

- Residual: the hand mutant sg-copy (rebaseline's `base, folds = json.loads(json.dumps(base)), []` reverted to `base, folds = base, []`) survives sweep_gantt --self-test. It is equivalent on every caller: the only production call, sweep_gantt.py:204, rebinds base to the return value, and no other module calls rebaseline (gantt_drift imports only accept_holds, forecast_of and stale_acks). The copy isolates the self-test's arms. Carry: dismissed: equivalent mutant, unobservable to every caller in the tree.

## Friction

none
