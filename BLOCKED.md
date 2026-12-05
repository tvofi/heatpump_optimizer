# BLOCKED: body_push.sh REFUSED CARRY-LANDED (rc 4)

Seat fixer-r11-d12-no-indoor-house. Carry 0 is built: code head 36851e27d48e29855e3a8699227879ff8f6f3cdb is on refs/heads/handoff/r11-d12-no-indoor-house; `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` at that head: code lane clean but for the body's carry item (rc 1, 2400s), then `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1` on the repaired body: `PRE-PR: 36851e27d4... rc=0`. The refused body is kept at handoff-wip/r11-d12-no-indoor-house-body de450459.

Carry 1's line keeps the ruled text (`Carry 1: carried to R11-D12-no-indoor-learners`) and adds one D12 gap found while enumerating the arbiter's readers of the house (`grep -n "room_temperature" custom_components/heatpump_optimizer/pump_arbiter.py custom_components/heatpump_optimizer/boost.py`): `pump_arbiter._report_write`'s duty-switch context computes the learner's space `target_demand` from `state.room_temperature`, not `ArbiterInputs.room_c`, so on a no-indoor install it reads house_level's stand-in as a room. It is a learner input, outside this group's Carry 0 rails, and R11-D12-no-indoor-learners' brief does not name it; this seat may not write the roster. The relay lands it on that group and re-runs body_push.sh.

Command: `bash tools/audit/seat/body_push.sh r11-d12-no-indoor-house BODY.md`

```
fill-red: `## Red checks` already names mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-D12-no-indoor-house at 36851e27d48e, 2 live, 2 dispatched carries, 0 refused
CARRY-STATUS R11-D12-no-indoor-house body item bb1d93cc: a status line on its own carry, lands nothing: "- Carry 0: this group's entry in `dev/programme/rosters/wave-r11-groups.json` (branch `handoff/audit"
CARRY-MISSING R11-D12-no-indoor-learners body item 978065f9: not in its brief or carries: '- Carry 1: carried to R11-D12-no-indoor-learners, roster 8553d4a9; its seam includes `pump_arbiter._'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-no-indoor-house-body de450459598f1dec0e99081ad75c5d5defdc8b79
rc=4
```
