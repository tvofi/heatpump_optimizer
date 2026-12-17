# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Code head cf936ccf5637bc591d0ded8eaa72fc42d7e735af is on handoff/r11-outside-wood-masonry-heater-4301-rv1-1217; scoped prepr rc=0 at it. The two carries below land on the round roster, which this seat may not write; the relay folds them and re-runs body_push.sh with the body kept at handoff-wip/r11-outside-wood-masonry-heater-4301-rv1-1217-body a5ffd7df7e.

Command: bash tools/audit/seat/body_push.sh r11-outside-wood-masonry-heater-4301-rv1-1217 <BODY.md>

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at cf936ccf5637, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-WOOD-MASONRY-HEATER body item b7313840: not in its brief or carries: '- Review residual (`probe/rev-4301-75f256ff`): the check "active room source leaves external_heat_ac'
CARRY-MISSING R11-OUTSIDE-WOOD-MASONRY-HEATER body item 4ae91748: not in its brief or carries: '- Review residual: the freeze-row pins sit in `tests/features_inputs.py` on the stored "both" config'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-wood-masonry-heater-4301-rv1-1217-body a5ffd7df7e6dabfc17a418139f1e1f7a7ac542db
```
