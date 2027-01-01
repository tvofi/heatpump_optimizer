Fix review: merge d162a52a6ae45f8774d5795d4018bd75d8fc53a0

The joined head of pull request 5792. What each part rests on:

- #5540 (#5065, #5079): its review, merge fcb785fcfb on that pull request. 6e0756b6259f adds only re-recorded closures.
- Valve (#5138): merge 99502b7ddf on `probe/pre-t-review-r13-hotfix-two-floor-valve`, made with #5540 already in its base.
- Set-point (#5064): my verdict on b6a4f5f041, the parent commit of this file, with its figures, known rows and release note.

Checked for this head by reading, and by the runs named last:

1. From f7caa76e9c: 32 pin files, one survivor's triage, the 0.3 K case with its two texts, and two closure lines. Nothing
   under `custom_components` differs from b6a4f5f041. The triage is true: at `pump_arbiter.py:834` the line after the removed
   return gives the same value, and the two calls before it only read. Only a target of exactly 0 degC with a lowest value
   below 0 would differ, and no water set-point is that.
2. Valve files, 99502b7ddf to the head: one reworded docstring in `tests/features_model.py` and five closure lines.
3. #5540's files, 6e0756b6259f to the head: of production only `pump_arbiter.py`, and that is the set-point's change, the same
   as at 33e8cc9f0a. The rest is the other two parts' tests, docs, pins, closures and one budget, which went down.
4. One production file is changed by two parts: `pump_arbiter.py`, by #5540 and the set-point. So they do meet, in heating on a
   step planned at 0 kW. #5540 asks for the lowest level where a minimum leg keeps the heating (`flow_anchor.asked_kw`);
   `_unplanned_heat_c` then takes the lower of that and the last planned value, so it never goes above #5540's. The set-point
   rows were measured on top of #5540. `valve_store.py` is the valve's alone; `optimizer.py`, which #5540 changed, calls it, and
   the valve's review measured the two together. The valve and the set-point share no production file.

Run at this head: structure and no-copies pass; `ci_predict.py --only mutation` predicts no red; no site of the six operators
used here is unpinned; `features_actuation.py` passes in full, 764 checks. The merge with main 080843615d has no conflict.
