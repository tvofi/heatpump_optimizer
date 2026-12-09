# Design: R11-PLAN-PAGE-TWO-TAB

Base and code read at 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab (origin/main at dispatch; no predecessor, `after` none). Brief: PROMPT.md at 2c17481899. No custom_components/ or www/ path is touched, so the D12 matrix does not apply (no setup axis is reachable from tools/).

## 1. Re-measured at base: what is already built

Most of the carried page work landed before this group (R11-PRE-PLAN-RENDER #3622, R11-PRE-ACK-COMPLETION #3635). Each is dismissed with its pin; the fixer re-runs `python3 -I tools/audit/seat/plan_page.py --self-test` (163 checks, 0 failed at base) and dismisses again only if it still passes.

| carry | item | state at base | evidence |
|---|---|---|---|
| 2, 3, 0 | next-round groups off the current tab, own preliminary Gantt from this round's closure | built | replan.py:1678-1691 (round_roster before build_plan; next_round_preview); plan_page.py:725 next_round_pane; self-test checks at plan_page.py:1835, :1869, :1874, :1879, :1884 |
| 4 | build to the 2026-11-13 prototype | built to the rulings in carries 2 and 3 | the prototype script is in out-of-tree session scratch this seat cannot read; fidelity is judged against the two rulings, which the checks above pin |
| 5(1), 0 | numbered-list / heading descriptions render whole | built | roster_lib.py:863 one_line_brief strips the heading and list marker; checks at plan_page.py:1754, :1942 |
| 5(2) | strip "0 part merged" vs rows | built | check at plan_page.py:1928 (strip count equals part-merged rows) |
| 5(3) | critical-path note 46 vs 65 open | built | the note now names both figures (plan_page.py:1044-1046); check at :1936 |
| 6 | closure counts R11-PRE groups | built | as carry 2 |
| 6 | serial after-edge priced as a sum | dismissed, 0 instances by construction | an `after` edge is merge-gated by contract (finding-propagation.md: the dependent "starts from main once the predecessor merges"); replan.py:1390-1391 releases a group when every dep has a merge instant and :1300 runs independent groups in parallel under the slot cap. Work that may overlap must not carry the edge: a roster fact, not a model defect |
| 7 | render-timeout raise in beat_extras.sh retired | dismissed: out of tree | the file is under $HPO_STATE_DIR. In-tree plan-beat `timeout_s` is 900 s (tools/audit/seat/beatd.jobs.json:97), above the 420 s the raise set; retiring the local file is the orchestrator's. PLAN-CAP3 after a stamp is by design (carry text) |

**Still open at base**, and designed below: (A) the accept that never lapses (carry 1); (B) running groups drawn as not started (carries 6, 7); (C) the plan beat passes evidence only when two overlay keys are set (carry 7); (D) carry 0's null control has no mutation proof: no arm in dev/audit/harnesses/r10_plan_page_mutants.py or replan's self-test reverts the round exclusion (`grep -n "round_roster\|next_round" dev/audit/harnesses/r10_plan_page_mutants.py` prints nothing).

## 2. Owning seams

tests/seam_map.json maps coordinator methods only; ownership follows the module that holds the rule.

- **(A) sweep_gantt.py owns the accept rule.** The carry cites gantt_drift.py:95, but the line the 2026-11-12 sweep printed, "GANTT-BASELINE re-baselined (accepted: CLOSURE ...)", is sweep_gantt.py:167, and the gantt beat row runs sweep_gantt.py (beat_jobs.py:525). Nothing in tools/ or .github/ runs gantt_drift.py except its own self-test. The defect is two lines in sweep_gantt.py: `if key in live or key in accepted: continue` (:178) silences an accepted key forever, and `rebaseline` (:103) moves the whole baseline to the plan's closure each time it differs from `accepted_closure`, so the baseline tracks every later slip. gantt_drift.py:95 has the same shape. It calls the owner's predicate and does not get a second copy.
- **(B) replan.py owns liveness** (plan.json `groups[g].live`, from evidence when given, from the stage word otherwise, replan.py:1121-1138, :1530). plan_page.py is a caller. Today it re-derives liveness from the stage word (plan_page.py:282), which duplicates the rule and contradicts the plan whenever evidence is passed.
- **(C) beat_jobs.py owns the plan beat's argv** (plan_beat, :452).

These are three concerns with one owner each, not one concern split across owners.

## 3. Shape

**(A) An accept names the forecast it accepts.**
- Ack line grammar (sweep_gantt.py:31, sweep_template.md:55): `<ISO> <KEY> accept value=<ISO> <reason>`. `value` is the closure (CLOSURE) or the group's finish (LATE:g) being accepted. The GANTT-SLIP hint (:180) prints `accept value=<current forecast>` pre-filled, so a copied hint is a complete ack.
- One predicate in sweep_gantt.py, a function from (accept value, current forecast) to bool: holds while forecast <= value. `read_acks` returns accepted as {key: value or None}.
- `rebaseline` folds only holding accepts. The silence check at :178 becomes "live, or an accept that holds". A forecast past the value prints the slip against the last folded baseline.
- An accept with no `value` holds nothing. It prints `GANTT-ACK-STALE <key> accept carries no value=: not honoured` once per run, so the live acks.txt line 104 surfaces the hidden slip on the first run after merge, instead of being folded once more.
- GANTT-BASELINE prints the size of each fold (`closure X -> Y (+N h)`), so a fold is never silent about how far it moved.
- gantt_drift.py: an acks.json accept gains `"value": iso`, and apply_acks (:95) silences and re-baselines only when the owner's predicate holds. A missing value gets the same STALE line. The docstring (:17-25) and the instrument guide tools/audit/seat/instruments/gantt_drift.py.md state it. There is no in-tree writer of acks.json, so no caller breaks.
- IDLE accept: IDLE has no forecast to lapse on. An accept on IDLE:g is refused with the same STALE line in both modules; act/defer with until= already cover IDLE. This is the sibling of the same "silenced for good" shape (gantt_drift fixture :201 accepts IDLE:EDGE).

**(B) The page reads the plan's liveness.** In build_rows (plan_page.py:282), `st = "live"` when `pg.get("live")`, not when the stage word is in LIVE_STAGES. The label is the stage word when that is live, else `running (open PR or work ref)`. A group the plan demoted (stage word live, no evidence; plan `generated.demoted_live`) falls through to blocked/partial/ready, with `, stage word <s> has no ref or PR` appended. The lede (slots_note) names `generated.liveness` (`evidence` or `stage word`). The docstring at :40 follows. Without evidence, plan `live` equals the stage-word set (replan self-test "no-evidence reproduces the stage-word plan byte-for-byte"), so a page from a no-evidence plan is byte-identical.

**(C) The plan beat always gathers evidence.** plan_beat writes `refs.txt` (`git ls-remote --heads origin`) and `inflight.json` (`gh pr list --state open --json number,headRefOid,headRefName,isDraft`, the shape --in-flight reads, replan.py:4135) into its job dir and always passes `--live-refs` and `--in-flight`. The overlay keys `plan_live_refs` and `plan_in_flight` stay as overrides. If either fetch fails, replan runs without that flag and the job writes `plan-beat: liveness by stage word: <which fetch> rc=<n>`, never silently.

Flow after (C)+(B): plan_beat → [ls-remote, gh] → replan --live-refs --in-flight → plan.json groups[g].live → state_docs → plan_page build_rows reads live. sweep_gantt reads the same plan.json and acks.txt.

Invariants kept: the current tab's closure, lanes and rows are unchanged by next-round groups; a plan with no evidence renders byte-identically; act/defer semantics are unchanged; the baseline file schema only gains keys.

## 4. Alternatives that lost

- **Fold each accept once, keyed by its timestamp** (no new ack field). This lost because the upgrade run would fold line 104 once more and re-hide the 44 h slip. It also leaves the operator no way to say how far an accept reaches.
- **Fix gantt_drift.py only, as the carry's line cite reads.** This lost because gantt_drift.py has no runner. The printed defect is sweep_gantt.py's, so that fix would leave the live path unchanged.
- **Retire gantt_drift.py.** Deleting a working instrument is out of this brief's findings. The duplication goes to D7 (Carry line below).
- **(B) Keep the stage word and add an evidence badge.** This lost because two liveness rules would disagree on one row, the duplicated-shape class D7 item 8 names.
- **(C) Make the overlay keys mandatory (refuse without them).** This lost because a refusal leaves the page stale for a configuration gap the beat can close itself with two reads it already does for the gantt row (beat_jobs.py:518).

## 5. Sibling sites

- `grep -n '"accept"\|accepted' tools/audit/seat/sweep_gantt.py tools/audit/seat/gantt_drift.py`: read_acks, rebaseline, the silence check and the hint in sweep_gantt.py; apply_acks and the fixture in gantt_drift.py. All are covered.
- `grep -rn "LIVE_STAGES" tools/ --include=*.py`: replan.py:141 and :1121 (owner), plan_page.py:40 and :282 (covered in B), roster_lib.py:109 (a comment naming the tuple; unchanged). tools/audit/seat/plan_table.py reads no LIVE_STAGES (the grep finds none). The fixer reruns the grep and covers any new hit.
- The tail of the reused function: replan's `live` reads resume.stage, open-PR headRefName and the refs listing (replan.py:997-1019). The page reads only the boolean.
- bugclasses.json classes over tools/audit/seat: I1 (mutation kill miscounted) runs on each new arm, and N-silent-stop runs on plan_beat's new fetch path (a failed fetch writes a line).

## 6. Evidence, by file

- **sweep_gantt.py self-test, failing first.** (a) A replay of the hide: baseline closure C0, acks line `2026-11-05T06:31Z CLOSURE accept value=C0+24h`, then a plan at C0+68h prints `GANTT-SLIP CLOSURE` (at base it prints only GANTT-BASELINE). (b) Two runs: an accept with value X folds at forecast X (silent), and a forecast X+CLOSURE_H+1 h then prints CLOSURE. The brief's "X+1 h" is inside CLOSURE_H (2.0, :44) for any key, accepted or not, so the test steps past the threshold. Null controls: a forecast at exactly X, and one before X, stay silent and fold. The same pair for LATE:g. An accept with no value prints GANTT-ACK-STALE and silences nothing. One named check per arm, counted in its summary line.
- **gantt_drift.py.** In the self-test beside :200-205: accept value X, forecast X+1 h against the unchanged input baseline prints CLOSURE (this module does not fold between runs, so the brief's figure stands). Null: a forecast at X is silent. New MUTANTS arms: predicate `<=`→`<`, predicate dropped, the stale branch dropped.
- **plan_page.py.** Checks: a group with stage `ready` and plan live=True renders `live`/running; a group with stage `in-progress` and live=False renders not-live with the demoted suffix. Null: a no-evidence plan's page is byte-identical to base (assert on the rendered string). New arms in dev/audit/harnesses/r10_plan_page_mutants.py: revert to the stage-word test at :282; **revert the round exclusion in render** (plan_page.py:975); and in replan, the build_plan call on the round roster (replan.py:1687). Each must be killed by the checks at :1835 and :1869. This is carry 0's null control, unproven at base.
- **beat_jobs.py.** In tools/audit/seat/beat_jobs_selftest.py: with fake ls-remote/gh reads, replan's argv carries both flags. A failing gh drops `--in-flight` and writes the stage-word line. Null: overlay keys set means their paths are passed and no fetch runs.
- Goldens: none. These are tools under no golden fixture, so nothing is claimed.
- Gate: tests/closures.json lists plan_page.py and gantt_drift.py. Run `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <BODY>` and read the MODE line. The instrument-self-tests job (.github/workflows/governance.yml:1173, :1181) greps the plan_page and gantt_drift summary lines, and :1611-1612 greps sweep_gantt's. sweep_gantt.py is already in tools/ci/selftest_closures.json, so no new registration is owed, and each new arm must keep that summary line's form. Run the vacuous probe from the round note before handoff.

## 7. Hot files, serial position, carries

- Hot files: tools/audit/seat/sweep_gantt.py, gantt_drift.py, plan_page.py, beat_jobs.py, beat_jobs_selftest.py, dev/audit/harnesses/r10_plan_page_mutants.py, plus the two instrument guides and sweep_template.md.
- Measured at dispatch: no open PR touches any of these files (a files query over every open pull request). Serial position: first, no edge needed.
- The fixer pushes in one part. No pinned grader in a restoring job registers these files, so no p1/p2 split is needed.
- Owes, out of tree (orchestrator): retire $HPO_STATE_DIR/s14/beat_extras.sh's timeout raise; rewrite acks.txt line 104 with a `value=` or let it go stale. Carry: dismissed: out-of-tree state, not a tree change.
- Finding outside scope: sweep_gantt.py and gantt_drift.py are two implementations of gantt slip detection with different ack and baseline schemas, and only one has a runner. Carry: dismissed: routed to the D7 duplicated-shapes census (D7.md item 8) at the orchestrator's next round intake, not built here.
