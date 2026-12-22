# Round 12 Intake Re-verification: R12V-D12-1

- Seat: `R12V-D12-1`
- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Counts: `STILL_OPEN=5` `FIXED=0` `HARNESS_BROKEN=0`
- Issues: #4585 (`STILL_OPEN`), #4586 (`STILL_OPEN`), #4587 (`STILL_OPEN`), #4588 (`STILL_OPEN`), #4589 (`STILL_OPEN`)
- Note: `m2_setup.py` (#4589) hits removed `const.PLATFORMS` (`0fb23b7499` / #4674) unmodified; in-memory shim to `heatpump_optimizer.PLATFORM_LIST` and unmodified `k3_B_ecl_attrs.py` both confirm #4589 remains `STILL_OPEN`.
