# Design: R11-PLAN-PAGE-TWO-TAB (revision 2)

Base 44bcd608243a2333aecde2f6be61460c67f2bc58 (this payload's head; no predecessor, `after` none). Revision 1 was 4f93c5fbf6 at 84b68dc994. `git diff 84b68dc994 44bcd608 --` over sweep_gantt.py, gantt_drift.py, plan_page.py, beat_jobs.py, beat_jobs_selftest.py, tools/plan/replan.py, roster_lib.py, dev/audit/harnesses/r10_plan_page_mutants.py, tools/audit/seat/beatd.jobs.json and .github/workflows/governance.yml prints nothing, so every cite below holds at both SHAs. Verdict answered: design-verdict/r11-plan-page-two-tab at 1c6b91ed3e. No custom_components/ or www/ path is touched, so the D12 matrix does not apply.

## 0. Answers to the verdict

- **Point 1 (class-open, STALE line dropped on the live path).** Accepted. The gantt row filter at beat_jobs.py:530 is the line's only consumer on the live path. It is now named in §3(A), §5 and §7. The filter widens to `^GANTT-(?:SLIP|BASELINE|ACK-STALE) `, and beat_jobs_selftest.py gains the arm and the null control in §6.
- **Point 2 (lede vs byte-identical null).** Accepted, by the first remedy offered. The lede names liveness only when `generated.liveness == "evidence"` (§3(B)). replan writes `demoted_live` empty without evidence (tools/plan/replan.py:1123, filled only in the evidence branch at :1135), so the demoted suffix also cannot fire. The byte-identical null control in §6 then holds as written.
- **N1 (the :518 cite).** Corrected in §3(C) and §4. The gantt row's ref read is a for-each-ref over refs/gantt/ (beat_jobs.py:515), and its gh read (:518-519) asks for `number,title` only. Both plan-beat fetches are new reads. Each failure writes a line (§3(C)), and N-silent-stop runs on both (§5).
- **N2 (sibling designs share files).** Recorded in §7 as a rebase order, not an edge.
- **Decision (carry 4 fidelity).** Left to the orchestrator, as the verdict says. §1 still judges it against carries 2 and 3.

## 1. Re-measured at base: what is already built

The fixer re-runs `python3 -I tools/audit/seat/plan_page.py --self-test` and dismisses each row again only if it still passes.

| carry | item | state at base | evidence |
|---|---|---|---|
| 2, 3, 0 | next-round groups off the current tab, own preliminary Gantt from this round's closure | built | replan.py:1678-1691 (round_roster before build_plan; next_round_preview); plan_page.py:725 next_round_pane; checks at plan_page.py:1835, :1869, :1874, :1879, :1884 |
| 4 | build to the 2026-11-13 prototype | built to the rulings in carries 2 and 3 | the prototype script is out-of-tree session scratch; fidelity is the orchestrator's call (verdict decision line) |
| 5(1), 0 | numbered-list / heading descriptions render whole | built | roster_lib.py:863 one_line_brief; checks at plan_page.py:1754, :1942 |
| 5(2) | strip "0 part merged" vs rows | built | check at plan_page.py:1928 |
| 5(3) | critical-path note 46 vs 65 open | built | the lede states scheduled open groups beside the table's not-merged rows (plan_page.py:1044-1046); check at :1936 |
| 6 | closure counts R11-PRE groups | built | as carry 2 |
| 6 | serial after-edge priced as a sum | dismissed, 0 instances by construction | an `after` edge is merge-gated by contract (finding-propagation.md); replan.py:1390-1391 releases a group when every dep has a merge instant, and :1300 runs independent groups in parallel under the slot cap |
| 7 | render-timeout raise in beat_extras.sh retired | dismissed: out of tree | the file is under $HPO_STATE_DIR. In-tree plan-beat `timeout_s` is 900 s (beatd.jobs.json:97), above the 420 s the raise set |

**Still open at base**, designed below: (A) the accept that never lapses (carry 1); (B) running groups drawn as not started (carries 6, 7); (C) the plan beat passes evidence only when two overlay keys are set (carry 7); (D) carry 0's null control has no mutation proof (`grep -n "round_roster\|next_round" dev/audit/harnesses/r10_plan_page_mutants.py` prints nothing).

## 2. Owning seams

- **(A) sweep_gantt.py owns the accept rule.** The printed defect line is sweep_gantt.py:167. The silence check at :178 (`if key in live or key in accepted: continue`) silences an accepted key forever. `rebaseline` (:103) re-folds whenever the forecast differs from `accepted_closure`. The gantt beat row is its only runner (beat_jobs.py:497-530), and that row's filter at :530 is the only live consumer of its lines. gantt_drift.py:95 has the same shape, has no runner, and calls the owner's predicate rather than carrying a second copy.
- **(B) tools/plan/replan.py owns liveness** (`groups[g].live`, :1121-1138, written at :1530; `generated.liveness` and `demoted_live` at :1598-1599). plan_page.py is a caller and today re-derives liveness from the stage word (plan_page.py:282).
- **(C) beat_jobs.py owns the plan beat's argv** (plan_beat, :452-466).

These are three concerns with one owner each.

## 3. Shape

**(A) An accept names the forecast it accepts.**
- Ack grammar (sweep_gantt.py:31, sweep_template.md:55): `<ISO> <KEY> accept value=<ISO> <reason>`. `value` is the CLOSURE or LATE:g forecast being accepted. The GANTT-SLIP hint (:180) pre-fills `accept value=<current forecast>`.
- One predicate in sweep_gantt.py, (accept value, forecast) to bool: holds while forecast <= value. `read_acks` returns {key: value or None}.
- `rebaseline` folds only holding accepts. The silence check becomes "live, or an accept that holds". A forecast past the value prints the slip against the last folded baseline. GANTT-BASELINE prints each fold's size (`closure X -> Y (+N h)`).
- An accept with no `value` holds nothing and prints `GANTT-ACK-STALE <key> accept carries no value=: not honoured` once per run. An accept on IDLE:g (no forecast to lapse on) is refused with the same line; act/defer with until= cover IDLE.
- **Consumer:** the gantt row filter at beat_jobs.py:530 widens to `^GANTT-(?:SLIP|BASELINE|ACK-STALE) `, so the STALE line reaches the gantt job record and digest. The row's docstrings (beat_jobs.py:80, :497) and tools/audit/seat/instruments/beat_jobs.py.md:18-19 name the third line kind. sweep_template.md's (4b) paragraph says a `GANTT-ACK-STALE` line is owed a rewritten ack with `value=`.
- gantt_drift.py: an acks.json accept gains `"value": iso`, and apply_acks (:95) silences and re-baselines only when the owner's predicate holds, with the same STALE line. Its docstring (:17-25) and tools/audit/seat/instruments/gantt_drift.py.md state it. No in-tree writer of acks.json exists.

**(B) The page reads the plan's liveness.** In build_rows (plan_page.py:282), `st = "live"` when `pg.get("live")`, not when the stage word is in LIVE_STAGES. The label is the stage word when that word is live, else `running (open PR or work ref)`. A group in `generated.demoted_live` falls through to blocked/partial/ready, with `, stage word <s> has no ref or PR` appended. The lede (slots_note, plan_page.py:1043) gains one clause **only when `generated.liveness == "evidence"`**: `Running groups are read from refs and open pull requests.` With `"stage word"` the lede is unchanged. Without evidence, plan `live` equals the stage-word set (replan self-test "no-evidence reproduces the stage-word plan byte-for-byte", replan.py:3265) and `demoted_live` is empty. So both new branches are unreachable, and a no-evidence page is byte-identical to base.

**(C) The plan beat always gathers evidence.** Two new reads, none shared with the gantt row: `git ls-remote --heads origin` into `refs.txt`, and `gh pr list --repo <repo> --state open --limit 100 --json number,headRefOid,headRefName,isDraft` (the shape --in-flight reads, replan.py:4135) into `inflight.json`, both in the job's state dir. plan_beat then passes `--live-refs` and `--in-flight`. The overlay keys `plan_live_refs` and `plan_in_flight` stay as overrides, and when set their fetch is skipped. On a failed fetch, replan runs without that flag and the job writes `plan-beat: liveness by stage word: <ls-remote|gh pr list> rc=<n>: <last stderr line>`. The page then reads `"stage word"` and its lede says nothing about refs. sweep_template.md:78's "(plus ... when the overlay names those files)" becomes "always, from the beat's own reads; the overlay keys override".

Flow after: plan_beat → [ls-remote, gh] → replan --live-refs --in-flight → plan.json `live`/`liveness` → state_docs → plan_page build_rows and lede. The gantt row's sweep_gantt then reads the same plan.json plus acks.txt, and its filter (:530) passes SLIP, BASELINE and ACK-STALE.

Invariants kept: next-round groups do not move the current tab's closure, lanes or rows. A no-evidence plan renders byte-identically. act/defer are unchanged. The baseline file only gains keys. A gantt run with no STALE line writes exactly the record it writes at base.

## 4. Alternatives that lost

- **Fold each accept once, keyed by its timestamp.** The upgrade run would fold acks.txt line 104 once more and re-hide the 44 h slip. It also gives no way to say how far an accept reaches.
- **Fix gantt_drift.py only.** It has no runner, so the live path stays unchanged.
- **Retire gantt_drift.py.** Out of this brief's findings; the duplication goes to D7 (§7).
- **(A) Print STALE on stderr instead of widening the filter.** The row discards stderr on rc 0 (:529-530), so the line would still never reach the record.
- **(B) Keep the stage word and add an evidence badge.** Two liveness rules would disagree on one row (D7 item 8's duplicated-shape class).
- **(B) Name liveness in the lede unconditionally.** replan writes `generated.liveness` on every plan (:1598), so every no-evidence page would change, and the byte-identical null control would be lost.
- **(C) Refuse without the overlay keys.** The page goes stale over a configuration gap that two reads close. The reads are new (N1), so they carry their own failure line rather than a refusal.

## 5. Sibling sites

- `grep -n '"accept"\|accepted' tools/audit/seat/sweep_gantt.py tools/audit/seat/gantt_drift.py`: read_acks, rebaseline, the silence check and the hint; apply_acks and its fixture. All are covered.
- `git grep -n "GANTT-" -- tools/ .github/`: consumers of sweep_gantt's lines are beat_jobs.py:530 (the filter, widened), beat_jobs.py:80 and :497 (docstrings), instruments/beat_jobs.py.md:18-19, instruments/sweep_gantt.py.md:4, sweep_template.md:78, and the governance.yml:1611-1612 summary-line grep (form unchanged). Every hit outside dev/ is covered; dev/ hits are records. The fixer reruns the grep.
- `grep -rn "LIVE_STAGES" tools/ --include=*.py`: replan.py:141 and :1121 (owner), plan_page.py:40 and :282 (B), roster_lib.py:109 (a comment). The fixer reruns it.
- The tail of the reused function: replan's `live` reads resume.stage, open-PR headRefName and the refs listing (replan.py:997-1019). The page reads only the boolean and the two `generated` keys.
- bugclasses.json over tools/audit/seat: I1 on each new mutant arm; N-silent-stop on both plan-beat fetches (each failure writes a line, §6) and on the STALE path (its arm proves it reaches the record).

## 6. Evidence, by file

- **sweep_gantt.py self-test, failing first.** (a) Replay of the hide: baseline closure C0, ack `CLOSURE accept value=C0+24h`, plan at C0+68h prints `GANTT-SLIP CLOSURE` (at base, only GANTT-BASELINE). (b) Two runs: accept value X folds at forecast X (silent), then X+CLOSURE_H+1 h prints CLOSURE. CLOSURE_H is 2.0 (:44), so the brief's "X+1 h" stays silent for any key and the test steps past it. Nulls: forecasts at X and before X stay silent and fold. The same pair for LATE:g. A value-less accept prints GANTT-ACK-STALE and silences nothing; an IDLE accept prints STALE. One named check per arm, inside the existing summary line.
- **gantt_drift.py** self-test beside :200-205: accept value X, forecast X+1 h against the unchanged input baseline prints CLOSURE (no fold between runs, so the brief's figure stands). Null: forecast at X is silent. New MUTANTS arms: `<=`→`<`, predicate dropped, stale branch dropped.
- **beat_jobs_selftest.py** (gantt, beside :660-681): fake sweep_gantt output `noise\n<SLIP>\nGANTT-ACK-STALE CLOSURE accept carries no value=: not honoured\n` writes a record holding both lines and not `noise`. Null: the same output without the STALE line writes exactly what base writes for it (the existing :667 check's digest, compared as a string). New MUTANTS entry beside `gantt_filter_dropped` (:1424): the regex reverted to `(?:SLIP|BASELINE)` must be killed by the STALE arm.
- **beat_jobs_selftest.py** (plan-beat, beside :351-367): with fake ls-remote and gh answers, replan's argv carries `--live-refs` and `--in-flight` with job-dir paths. A failing gh drops `--in-flight` and writes `plan-beat: liveness by stage word: gh pr list rc=1: ...`; the same for ls-remote. Null: overlay keys set means their paths are passed and neither fetch runs. The existing null "both succeed, nothing written" (:354) keeps holding once its fakes answer the two reads. MUTANTS: each failure line dropped; the flag passed on a failed fetch.
- **plan_page.py.** A group with stage `ready` and plan live=True renders live and running; a group with stage `in-progress` in `demoted_live` renders not-live with the suffix. Lede: an evidence plan's page contains the refs clause; a `"stage word"` plan's does not. Null: a no-evidence plan's rendered string equals base's (§3(B)). New arms in dev/audit/harnesses/r10_plan_page_mutants.py: the stage-word test restored at :282; the lede clause made unconditional (killed by the null); the round exclusion in render reverted (plan_page.py:975); and replan's build_plan on the full roster (replan.py:1687). Each is killed by the checks at :1835 and :1869 or the null. This is carry 0's mutation proof.
- Goldens: none (tools only), so nothing is claimed.
- Gate: run `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <BODY>` in the background and read the MODE line. instrument-self-tests greps the plan_page and gantt_drift summary lines (governance.yml:1173, :1181) and sweep_gantt's (:1611-1612). Each arm keeps that form. Run the round note's vacuous probe before handoff.

## 7. Hot files, serial position, carries

- Hot files: tools/audit/seat/sweep_gantt.py, gantt_drift.py, plan_page.py, beat_jobs.py (plan_beat and the gantt filter at :530), beat_jobs_selftest.py, dev/audit/harnesses/r10_plan_page_mutants.py, instruments/{sweep_gantt,gantt_drift,beat_jobs}.py.md, sweep_template.md.
- Serial position: first, no `after` edge. Sibling designs share files, not a seam: design/R11-CARRY-TICK-OWED edits sweep_gantt.recent_fired, and design/r11-churn-guard and design/r11-train-throughput add beat_jobs.py rows. The fixer rebases onto whichever lands first and re-runs §5's greps. Carry: R11-PLAN-PAGE-TWO-TAB
- One part. No pinned grader in a restoring job registers these files, so no p1/p2 split.
- Owes, out of tree (orchestrator): retire $HPO_STATE_DIR/s14/beat_extras.sh's timeout raise; rewrite acks.txt line 104 with `value=` once the STALE line surfaces it. Carry: dismissed: out-of-tree state, not a tree change.
- Outside scope: sweep_gantt.py and gantt_drift.py are two gantt-slip implementations with different ack and baseline schemas, and only one has a runner. Carry: dismissed: routed to the D7 duplicated-shapes census (D7.md item 8) at the next round intake, not built here.
