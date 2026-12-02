R11-ADVISOR-BRACKET-DAY (carry 0, from #3481 body item b4048305): `dev/audit/harnesses/r10_advisor_steady_bracket.py` gains a series priced from one recorded day-ahead day, so the ratio line the ruling asked for is read on a recording, not only on the synthetic `peaks` day. Audit harness and data only; no product code.

The day is `dev/audit/harnesses/r10_advisor_steady_bracket_day_SE4_2024-12-12.json` (commit 396ba28b1a, the owner's): SE4, delivery 2024-12-12, hourly, SEK/kWh spot as published by elprisetjustnu.se, fetched 2026-12-02T13:09Z, its `provenance` block naming source, area, date, unit and fetch time and no install detail. This seat's proxy refuses every price host (fee2ee037d's BLOCKED.md, retired here), so the file is not re-fetched: the check this seat can run is that the rows reproduce the provenance's stated spread (below). It is classified inert by the `dev/audit/` prefix of `INERT` in `tests/closure.py`; `ci_predict.py` predicts no closures red.

Series: `PRICES=recorded` prices each fixture hour at the recorded day's price for that local hour; `recorded_flat` (the null) sets every hour to that day's mean; `recorded_spread2` (the perturbation) doubles each hour's distance from that mean. The range the card shows does not depend on the ratio; the ratio is recorded as read.

## Head

222d91198af46ca9b114b9638e7fb679e3e281ae, base 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 (origin/main at measurement: 95e30c6d40, 2026-12-02T13:20Z).

## Mutation proof

No production line is added, so `MUTANT_CMD` draws nothing (`dev/` is outside its draw). By hand, on a `git archive HEAD` copy: the recorded repricing line in `_reprice` replaced by `pass`, then `PRICES=recorded PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r10_advisor_steady_bracket.py`: ratio mean-price / realised-price 1.138..1.283 (median 1.238), above 1.5 on 0 of 96, against 1.634..2.959 (median 2.712), 96 of 96 at the head. The mutant reads the fixture's sawtooth, so the recorded series is what moves the line.

## Null control

`PRICES=recorded_flat`: ratio 1.000..1.000, spread 0.00, the three pricings within 0.2 a month on 96 of 96, the card's two figures round apart on 0. The perturbation `PRICES=recorded_spread2` moves it: spread 13.87, ratio -29.478..97.680, range on 8 of 96 (the doubled day's hours fall below zero, mean 3.5737 minus twice its 2.4465 distance to the minimum).

## Figures

Each line: `PRICES=<series> PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r10_advisor_steady_bracket.py` at the head, outdoor flat, 96 schedule figures (hours 01..23 step 2, 8 asks), errors 0 each.

- recorded: figures against the ask 0; ratio mean-price / realised-price 1.634..2.959 (median 2.712), above 1.5 on 96 of 96; ratio mean-price / minimum-price 3.170; price spread 6.93; three pricings within 0.2 a month on 0 of 96; second figure is the realised pricing within 0.01 on 96 of 96, the two round apart on 96.
- recorded_flat: ratio 1.000..1.000, above 1.5 on 0 of 96; spread 0.00; within 0.2 on 96 of 96; round apart on 0.
- recorded_spread2: ratio -29.478..97.680 (median -3.279), above 1.5 on 8 of 96; minimum ratio -2.709; spread 13.87; round apart on 8.
- peaks (the synthetic day, for comparison): ratio 2.104..3.128 (median 2.759), above 1.5 on 96 of 96; spread 6.50; round apart on 96.
- The day's rows: `python3 -c "import json;d=json.load(open('dev/audit/harnesses/r10_advisor_steady_bracket_day_SE4_2024-12-12.json'));v=[r['SEK_per_kWh'] for r in d['rows']];print(len(v),min(v),max(v),round(max(v)-min(v),4),round(sum(v)/len(v),4))"` prints 24 1.1272 8.0599 6.9327 3.5737, equal to the provenance's `spread_sek_per_kwh`; `_recorded_by_hour` asserts the 24 local hours 0..23 each appear once.
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 0 script(s) run, 37 scoped out`, the two changed files in no measured closure. `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

## Red checks

- `governance / policy-docs`: inherited from main, not this diff: machinery_ratchet.py's target nonproduction_merges refuses at origin/main itself. Measured 2026-12-02T13:31Z, origin/main 95e30c6d40: `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head <h>` prints `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`, rc=1, for h = 222d91198af46ca9b114b9638e7fb679e3e281ae (the head), h = 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 (the base, no diff) and h = origin/main. Re-measured 2026-12-02, origin/main 5b5d86ff38, with `--pr 4010`: `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)`, rc=1, for h = the head and h = origin/main alike. The orchestrator's answer to this seat's question: PR #4012's re-anchor clears the target; this pull request takes no raise, no exemption and no rerouting.
- `tests / mutation`: inherited from main, not this diff: red at fa850004ba, a commit of PR #4009 that main carries since 95e30c6d40 (`git rev-list 6aee1e5b92..95e30c6d40`), on mutants of `sysid.py` killed but unpinned; that branch's autofix 6fdae36e03 (`ci: pin killed mutants`) pinned them before #4009 merged, the repair ci-autofix.md names. This diff changes no file mutants reads (prepr.sh: `mutants` skip). The cheaper detector exists and ran: prepr.sh's mutants step on #4009's own head.
- `sweep`: inherited from main, not this diff: red at 95e30c6d40, the merge of PR #4009, which this branch's range reaches only because its merge base 6aee1e5b92 predates it.
- `tests / nightly-status`: red at bd26890286, 6fdae36e03 and fa850004ba (PR #4009's commits, on main) and at this pull request's head 480e901951; outside the `owed-reds` set.

## Forward-carry

none

## Friction

none
