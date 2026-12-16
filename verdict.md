Fix review: blocked ed94ab1ad3b723f8797ac800fd058f836266da12 class-open: settlement span refuses gaps over HOUSE_LOSS_MAX_SAMPLE_HOURS that the settlement still pairs, so a 100-120 min cycle gap books unpriced hybrid hours and locks the month not_counted

bus-nonce: f912b67ec0be5616e7202ca7a1aea0c3

Round: 3 (delta over reviewed head 22e34a8a6be641447278d393af11df094dd1ad3b; `review_carry.py 22e34a8a ed94ab1a` prints FRESH-REVIEW: 10 branch-own commits, 501e64923..fad7d3b7a plus main merges)

## Block

Both round-2 defects are resolved at this head (see Evidence), but the repair's own predicate leaves a seam of the same class open. `_settlement_span` (`custom_components/heatpump_optimizer/coordinator.py`, `not 0.0 < dt_h <= HOUSE_LOSS_MAX_SAMPLE_HOURS`, 1.5 h) returns `None` for a span the settlement itself still pairs (`_record_accuracy`'s `pairs_interval(elapsed)`). The fabric interval is `None` for the same span. So `settled` is `None`, and `hybrid_source.settled_snapshot` books `fuel: {hybrid: [None, cost]}`, which writes `hybrid_unpriced_hours` and locks the month at `savings_sek=None`, `saving_hybrid_cost=not_counted` for the rest of the month. This is the defect round 1 and round 2 blocked on (one unpriced tick poisons the month), reached through a cycle gap instead of a DHW, short or unmetered interval.

The probe is ev/gap.py: the real `_update_current_state()` plus `_record_accuracy()` cycle from the round-1 probe, hybrid priced and available, two clean cycles, then one cycle after a gap, then two clean cycles. Output is in ev/gap_ed94ab1a.log:
- gap 45, 60 and 90 min: replayed, `estimated` (90 min is a fabric-closed interval).
- `[H_gap=100min_then_2clean] ... savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 1.6666666666666667, 'count': 1}`
- `[H_gap=120min_then_2clean] ... savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 2.0, 'count': 1}`
- gap 180 and 360 min: not paired by the settlement, so the month stays `estimated`.

So the unguarded domain is (1.5 h, the settlement's pairing bound]. Measured inside it: 100 and 120 min. A slow or stalled cycle on a Pi-class host, or a host suspend, reaches it on a valid configuration. The body's D12 table says "every interval kind replayed (arms A1-D)". The arms do not include a gap past the learners' window, and no check drives one. The predicate takes the learners' window, not the settlement's.

Remedy shape (the fixer's call): bound the span by the settlement's own pairing window rather than `HOUSE_LOSS_MAX_SAMPLE_HOURS`, or make a `None` replay on a priced, available opening not book unpriced hours. Add a real-cycle check for a gap inside (1.5 h, pairing bound], with its mutant. The same unpriced lock also follows any `_hybrid_replayed` exception (its `except` arm returns `None`). Include that path in the same rule.

## Findings

- Survivor: `hybrid_source.take_settled`'s clear-after-read (`observe(coord, settled=None)` replaced by `pass`) survives `tests/features_surface.py` (ev/mutants_ed94ab1a.log, K3). It is unreachable through the production cycle as read: `_record_accuracy` runs only after `_update_current_state`, whose `_async_learn_interval` overwrites `settled` every cycle. It is observable only by a second settlement with no learning step between (ev/gaps_K3mutant.log vs ev/gaps_ed94ab1a.log, `G_double_settle`). Pin it or record it under survivor_triage. Carry: #4001
- Survivor: `_settlement_span`'s power, `_planned_split(...)[0]` replaced by the space-plus-DHW sum, survives `tests/features_surface.py` (K5). The body names the commanded space power as a taken payment, and no check tells it from the total on a DHW-carrying interval. Carry: #4001

## Evidence

- Prior findings, round-1 probe (ev/repro_probes.py, unchanged) at both heads: ev/repro_probes_noassert_22e34a8a.log vs ev/repro_probes_noassert_ed94ab1a.log. Defect 1 resolved: A2, A3, B2, C1-C4 and D now read `saving_hybrid_cost=estimated`, `unpriced_hrs=None` (A3 `fuel_sek={'hybrid': 16.32} savings_sek=-13.7`). Defect 2 resolved: `cold_start_18C predicted_savings=94.7428 (exceeds_baseline=False)` (was 152.9923), `matched_start_21C 94.1433` (was 109.9223). Defect 2B resolved: `dhw_cap_at_space_boiler_0.05=3.1273 SEK` equals `dhw_uncap=3.1273` (was 0.1160). The asserting probe fails at the head on the round-1 assertion (ev/repro_probes_22e34a8a.log holds the prior head's passing run).
- Consecutive DHW intervals (n=1..16) and unmetered intervals (n=1..6) book about 2.72 SEK per 15 min, linearly, with no double booking and no lock (ev/cons_ed94ab1a.log, ev/cons.py).
- Mutation proof at this head (ev/mut.py driver, ev/mutants_ed94ab1a.log). Killing checks are `tests/features_surface.py` (SURF) and `tests/case_select.py run tests/features_plan.py` on the two HYBRID-SOURCE spans (PLAN). Both are green unmutated: SURF 696 checks, PLAN 18 checks. Killed: the 8 line reverts `vacuous_probe.py` lists as rule C UNMEASURED (coordinator 3593, 5812, 10068; optimizer 3308/3309, 5840, 6102, 6542). Those are the body's PROOF lines at pre-merge line numbers, re-measured here. Also killed: K1 (house-share guard off, prior 2B), K2 (settled replay not booked, prior 1) and K4 (`_settlement_span` returns None). Survived: K3 and K5 (Findings).
- `env_drift.py --all` at the head: `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE` (ev/env_drift_tail.log). VERSION, the manifest, RELEASE_NOTES.md and both claim files are untouched in `git diff 7c4763c024...ed94ab1a`.
- `git merge-tree --write-tree origin/main ed94ab1a` rc 0 (main is 7c4763c024, the head's merge base).
- Structure: `tests/structure.py` at the head reads class_excess_loc 16607, max_class_loc 7484, module_excess_loc 21624 and seam_cut_total 416, each equal to its budget. The raise is under mandate 7761231887 with `Architecture score: dS -0.0058 WORSENS`. `budget-raise-gate` is red: "REFUSED: no decisive review by tvofi". No payment was judged this round beyond the block.
- CI: `merge_train.py classify ed94ab1a --pr 4295` printed `WAIT ed94ab1ad3b723f8797ac800fd058f836266da12 pending: gate red: none` (rc 3, ev/classify.log). On the check-runs API, `tests / mutation` is red with "MUTATION TABLE REFUSED -- 478 unpinned site(s) against 461 ... 17 of them added by this diff", answered in the body's `## Red checks` as predicted. `mutation-pins (2-4)` were in progress. `tests / replay` is red on `synthetic-dhw-only.json: cycle_cost cpu_ratio 2.407 over its budget 2.38`; it is outside the owed-reds set, so it is neither answered nor a block.
- RESULT verdict=blocked head=ed94ab1ad3b723f8797ac800fd058f836266da12 round=3 prior_defects_resolved=3/3 new_seam=settlement-span-window mutants_killed=10/12
