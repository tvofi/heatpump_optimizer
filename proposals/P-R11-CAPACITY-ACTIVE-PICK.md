# P-R11-CAPACITY-ACTIVE-PICK (2026-12-16 14:25Z)

Defect: capacity_refresh.active_account_id chose the active account by newest reading alone. Account C
(Antigravity) is sampled mechanically every beat (agy-brain-tokens) and has read a flat 100% since
13:25Z; account B (the Claude account the orchestrator runs on) is sampled only by a manual get_usage
call (last 06:47Z, 1%). C therefore stayed "active", every other account was assumed spent, and the plan
page projected a pause from 2026-12-16T06:59Z to 12-19T02:00Z while B read 10% used (owner noticed 14:2xZ).

Overlay applied (r11/proto/capacity-dynamic/capacity_refresh.py, backup .bak-activepick-20261216):
an account read at >=100% is not eligible as active while another measured account is below 100%.
Self-test passes. B sampled at 10%, phantom past pause window 06:59-14:24Z removed from capacity.json
(backup capacity.json.bak-phantom-20261216).

Remaining gap (owner: "should already be calculated mechanically on each beat"): B and A have no
mechanical sampler; get_usage is an MCP tool of the desktop app, unreachable from beatd. Proposal: a
sampler the beat can run for Claude accounts, or the orchestrator samples B on every wake turn until
one exists (adopted now as the interim). Also: the refresh should refuse to project an all-spent pause
from a reading older than one beat for the account the orchestrator itself runs on.
