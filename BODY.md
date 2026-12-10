R11-PLAN-PAGE-TWO-TAB: a Gantt accept now lapses after the slip it accepted, the plan beat reads its own liveness evidence, and the plan page reads replan's liveness. Built to the approved design at 99d74ea20b (revision 2).

- **(A) Accept expiry, carry 1.** `sweep_gantt.py` owns the accept rule. An accept names the forecast it accepts: `<ISO> <KEY> accept value=<ISO>`. `accept_holds(value, forecast)` is true while forecast <= value. `rebaseline` folds only holding accepts, into a copy of the baseline. The silence check is "live act/defer, or a holding accept". A forecast past the value prints the slip against the last folded baseline. GANTT-BASELINE prints each fold's size. An accept with no `value=`, or on `IDLE:g`, prints `GANTT-ACK-STALE` and holds nothing. The GANTT-SLIP hint pre-fills `accept value=<forecast>`. `gantt_drift.py` calls the same predicate and the same STALE line through `sweep_gantt`, and keeps no second copy. The beat's gantt row filter passes `GANTT-ACK-STALE`.
- **(B) Running groups, carries 6 and 7.** `plan_page.build_rows` marks a group live by `plan.groups[g].live`, not by the stage word. A group live by evidence with no live stage word is labelled `running (open PR or work ref)`. A group in `generated.demoted_live` gets `, stage word <s> has no ref or PR`. The lede names refs only when `generated.liveness == "evidence"`.
- **(C) Plan-beat evidence, carry 7.** `beat_jobs.plan_evidence` runs `git ls-remote --heads origin` and `gh pr list ... --json number,headRefOid,headRefName,isDraft` into `state/plan-beat/`, and passes `--live-refs` and `--in-flight`. An overlay key overrides its read. A failed read drops that flag and writes `plan-beat: liveness by stage word: <read> rc=<n>: <last stderr line>`.
- **(D) Carry 0's mutation proof.** `dev/audit/harnesses/r10_plan_page_mutants.py` gains these arms: live-by-stage-word, demoted-suffix, lede-refs-unconditional, page-round-exclusion, page-round-issues and plan-round-exclusion. It also repairs its `phases-drawn` and `phases-shared-axis` arms. At base those two named text `plan_page.py` no longer holds, so the harness aborted before reaching its later arms.

Carries, by number:
- Carry 0: built. The next-round exclusion now has a mutation proof (D), and the null control is the current-tab equality check (killed by page-round-issues and plan-round-exclusion).
- Carry 1: built (A).
- Carry 2: implemented at 44bcd60824 (roster key pp2-m2). Re-measured at base: `plan_page.py --self-test` gave 163 checks, 0 failed. Its mutation proof is in (D).
- Carry 3: implemented at 44bcd60824 (pp2-m3). The second tab and its preliminary Gantt are pinned by the self-test's tabbed-page checks, re-run green at base and head.
- Carry 4: implemented at 44bcd60824 (pp2-m4). The orchestrator accepted it as built.
- Carry 5: implemented at 44bcd60824 (pp2-m5). The numbered-list descriptions, the part-merged strip and the lede's open-group figures are pinned by the self-test, re-run green at base and head.
- Carry 6: running groups shown as not started is built (B). The closure counting next-round groups is carry 2's. The serial after-edge priced as a sum is dismissed with 0 instances by construction (design §1: an after-edge is merge-gated, and independent groups run in parallel under the slot cap).
- Carry 7: built (C). The local render-timeout raise is out of tree (Forward-carry). The PLAN-CAP3 refusal after a stamp is by design, as the carry says.

Alternatives that lost (design §4). Folding each accept once by its timestamp would re-hide the 44 h slip on the upgrade run. Fixing gantt_drift.py only would change nothing on the live path, because it has no runner. Printing STALE on stderr would not reach the record, because the row drops stderr on rc 0. An evidence badge beside the stage word would give two liveness rules on one row. An unconditional lede clause would break the byte-identical no-evidence page. Refusing without overlay keys would let the page go stale over a gap that two reads close.

## Head

`937ec3b771b8f2c8ca3cfb521ab20798f940537f`: the reviewed head `ffd46c1c9b68f01ca34606e6df4ce89300508336` plus one commit repairing `tools/audit/seat/sweep_template.md`'s (4b) plan-beat line, which cited a bare `git ls-remote`; it now cites `git -C {{orch_checkout}} ls-remote --heads origin`, the call `beat_jobs.plan_evidence` makes. No other file moved: `git diff --stat ffd46c1c9b..937ec3b771` lists that one file.

## Mutation proof

`mutant_run.py --probe --diff 44bcd608243a2333aecde2f6be61460c67f2bc58...HEAD`, each line drawn by `--list` as `LINE_REVERT`:

- `PROOF tools/audit/seat/sweep_gantt.py:218 LINE_REVERT: killed by tools/audit/seat/sweep_gantt.py, which the diff changed; green on the head and on an inert edit`. This is the silence check: reverted to `key in live or key in accepted`, the lapse replay goes silent.
- `PROOF tools/audit/seat/sweep_gantt.py:148 LINE_REVERT: killed by tools/audit/seat/sweep_gantt.py, which the diff changed; green on the head and on an inert edit`. This is the LATE fold guard. It first SURVIVED because `rebaseline` mutated its caller's baseline in place and one arm's fold hid the next arm's slip. `rebaseline` now folds into a copy.
- `PROOF tools/audit/seat/gantt_drift.py:102 LINE_REVERT: killed by tools/audit/seat/gantt_drift.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/beat_jobs.py:555 LINE_REVERT: killed by tools/audit/seat/beat_jobs.py, which the diff changed; green on the head and on an inert edit`. This is the gantt filter: reverted to `(?:SLIP|BASELINE)`, the STALE arm goes red.
- `PROOF tools/audit/seat/beat_jobs.py:470 LINE_REVERT: killed by tools/audit/seat/beat_jobs.py, which the diff changed; green on the head and on an inert edit`. This is the replan-failure line keeping the liveness line. It first SURVIVED; the arm "a replan failure still says which liveness read failed" was added for it.
- `PROOF tools/audit/seat/plan_page.py:283 LINE_REVERT: killed by tools/audit/seat/plan_page.py, which the diff changed; green on the head and on an inert edit`. This reverts the line to the stage-word test.

In-file mutant sets:
- `gantt_drift.py --self-test` adds `accept-holds-dropped` and `accept-stale-dropped`, both killed.
- `beat_jobs.py --self-test` adds `gantt_stale_filtered`, `plan_own_reads_dropped`, `plan_failed_read_passed`, `plan_liveness_line_dropped`, `plan_overlay_read_anyway` and `plan_replan_fail_liveness_dropped`, each killed by its named case.
- `python3 dev/audit/harnesses/r10_plan_page_mutants.py`: 71 arms killed, M0 null (rc=0 fails=0), `RESULT survived=0`; the new arms live-by-stage-word, demoted-suffix and lede-refs-unconditional are each killed by the self-test case named for them, page-round-issues by the current-tab equality check and plan-round-exclusion by 5 FAIL lines.

`page-round-exclusion` is killed through the fixture-arms check. With the whole roster, `build_rows` reads a next-round group the plan never scheduled. `page-round-issues` is the same exclusion's non-crashing arm, killed by the current-tab equality check.

## Null control

- Accept, at the head. An accept at `value=` equal to the live forecast (2026-11-16T11:12:00Z) folds and prints no GANTT-SLIP: `GANTT-BASELINE re-baselined (accepted: CLOSURE closure 2026-11-14T14:51Z -> 2026-11-16T11:12Z (+44.4 h))`. In the self-tests, forecasts at and before the value stay silent and fold. The same holds for LATE.
- Page. A stage-word plan (`generated.liveness == "stage word"`, `demoted_live` empty) renders no refs clause. Its rows keep their stage-word status. The self-test arm compares the same roster rendered from p0 and from the evidence plan.
- Plan beat. With both overlay keys set, neither read runs and the overlay's paths are passed. With both reads succeeding, the digest gets no line.
- Gantt row. Sweep_gantt output without a STALE line writes exactly the record it writes at base. The case compares the STALE record to the base record plus that one line.
- Harness: M0 rc=0 fails=0.

## Figures

- The finding's replay, at both ends. Both files are copies of `tools/audit/seat/sweep_gantt.py` (`git show <rev>:tools/audit/seat/sweep_gantt.py`): base 44bcd60824 sha1 dd9182fa7cb34ebc210106f067244a1470c939a1, head 5e0805f153 sha1 d40030d1f14236b992e773cebc6d08853b5b06cb. Each copy runs over the 2026-11-12 shape: baseline closure 2026-11-14T14:51Z, live 2026-11-16T11:12Z, the 2026-11-05T06:31Z accept, `--now 2026-11-12T12:00:00Z`.
  - Base: `GANTT-BASELINE re-baselined (accepted: CLOSURE)`, and no slip, whether or not the accept carries a value.
  - Head, value-less accept (the acks.txt line 104 shape): `GANTT-ACK-STALE CLOSURE accept carries no value=: not honoured` and `GANTT-SLIP CLOSURE closure 2026-11-16T11:12Z, +44.4 h vs baseline 2026-11-14T14:51Z`.
  - Head, `value=2026-11-14T14:51:00Z`: the same GANTT-SLIP line.
- Self-tests at the head:
  - `python3 tools/audit/seat/sweep_gantt.py --self-test`: 25 checks, 0 failed (base: 18).
  - `python3 -I tools/audit/seat/gantt_drift.py --self-test`: 50 checks, 0 failed.
  - `python3 tools/audit/seat/beat_jobs.py --self-test`: 312 checks, 0 failed.
  - `python3 -I tools/audit/seat/plan_page.py --self-test`: 165 checks, 0 failed (base: 163).
- Sibling sites (design §5), each re-run at the head:
  - `git grep -n "GANTT-" -- tools/ .github/`: beat_jobs.py's filter, its two docstrings and instruments/beat_jobs.py.md now name ACK-STALE. instruments/sweep_gantt.py.md and sweep_template.md state the value rule. INSTRUMENTS.md's two one-liners and gantt_drift.py's own lines are unchanged in form.
  - `grep -rn "LIVE_STAGES" tools/ --include=*.py`: replan.py (owner), plan_page.py's label word (reads the stage word only for the label, never for the status) and docstring, roster_lib.py's comment.
  - `grep -n '"accept"\|accepted' tools/audit/seat/sweep_gantt.py tools/audit/seat/gantt_drift.py`: every hit goes through `accept_holds`.
- Predicate domain: `accept_holds(value, forecast)` is driven at value None (STALE), at an equal forecast, at an earlier one and at a later one (+3 h, +68 h, +44.4 h), for both CLOSURE and LATE.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints MODE: SCOPED -- 2 script(s) run; `tests/doc_claims.py` ALL 462 checks PASSED, `tests/entities.py` ALL 2933 ENTITY CHECKS PASSED

## Red checks

- `governance / instrument-self-tests`: introduced by this diff at `ffd46c1c9b` (run 48501982243, step "Render the sweep template, and the policy re-read predicate"), repaired at `937ec3b771`. `python3 -I tools/audit/seat/sweep_render.py --self-test` at `ffd46c1c9b` raised `Refused: git-cwd: rendered line 15 runs git without -C` (the (4b) line this diff rewrote); at `937ec3b771` it prints `sweep_render self-test: 39 checks, 0 failed`, and `policy_reread_check.py --self-test` prints `15 checks, 0 failed`. Cheaper detector: that self-test, 0.13 s wall-clock here (`date +%s.%N` around one run), already in the tree; the sweep-template step's scope selected it in CI, it was in no local path this seat ran before handoff (state b: the step existed and was not run). Countermeasure: none built — prepr's CI PREDICT is the existing local path, so the cost test prices only a firmer instruction. Carry: dismissed: the detector exists; the miss was not running it.

## Forward-carry

- Out of tree, owed by the orchestrator: retire the beat host's local render-timeout raise (150 to 420 s; in-tree plan-beat timeout_s is already 900 s). Rewrite the gantt acks file's 2026-11-05T06:31Z CLOSURE accept with `value=` once its GANTT-ACK-STALE line surfaces. Carry: dismissed: out-of-tree state, not a tree change.
- sweep_gantt.py and gantt_drift.py are two gantt-slip implementations with different ack and baseline schemas, and only one has a runner. This diff shares the accept rule between them, and the duplication stays. Carry: dismissed: routed to the D7 duplicated-shapes census (D7.md item 8) at the next round intake, not built here.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

