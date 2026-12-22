Seat: `R12V-D10-1`
Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
Total: 17
Counts: `STILL_OPEN=13` `FIXED=0` `HARNESS_BROKEN=4`

- `STILL_OPEN` (13): #4462, #4463, #4464, #4465, #4466, #4467, #4468, #4469, #4470, #4475, #4476, #4477, #4505
- `FIXED` (0): none
- `HARNESS_BROKEN` (4): #4471, #4472, #4473, #4474 (`AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS'` at `harnesses/g3_enum.py:77`; removed in `0fb23b7499` / #4674; in-memory shim to `__init__.PLATFORM_LIST` still reproduces all 4 defects)

Report ref: `refs/heads/handoff/audit-r12-reverify-r12v-d10-1` (`REVERIFY-REPORT.json`, `REVERIFY-REPORT.md`).
