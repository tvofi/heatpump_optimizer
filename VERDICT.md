Fix review: merge 0914beb31d44c5b578baa79683c8477b7b651518

bus-nonce: 3d70605d
job: r12-post1500-w3-rev-batch-t-r3
reviewed-commit: 0914beb31d44c5b578baa79683c8477b7b651518
ref: origin/handoff/r12-batch-t-r3

## Summary

Batch T r3 (`8f3bbbc24f`, `b8896ba29f`, `0914beb31d`) resolves the Batch T r2 review findings cleanly:

- `solve_gate.py`: imports `replace` from `dataclasses`.
- `solve_pipeline.py:run_solve`: propagates `reason` from the immediate rerun `await self.run_solve()` so Optimize Now reports `None` when the shortened fallback succeeds.
- `tank_memory.py` & `pump_arbiter.py`: Option 1B `read_lower=False` isolation refuses buffer fallback for both `dhw` and `buffer` in `stand_in`, passes `buf_id=None` in `async_fallback`, and gates `duty_switch.note_charge` on `one_store and combi_read_lower_probe`.
- `tests/closures.json`: updated `features_dhw` and `features_plan` closures for `work.py`.
- `tests/mutation_ledger/`: dropped 17 stale pins (`b8896ba29f`: 15, `0914beb31d`: 2).

## Notes

Note: `tests/typing_ruler.py --mypy` refused to measure in this container because `homeassistant-stubs==2026.9.3` is not installed alongside `homeassistant` (see `evidence/typing_ruler.log`). Carry: ci-env
Note: `tests/worker_deadlines.py` and `dev/audit/harnesses/r12_slow_device_cycles.py` hit local invocation/env issues in this container (see `evidence/worker_deadlines.log` and `evidence/r12_slow_device_cycles.log`). Carry: ci-env
Note: The 272 `killed_by/` pins are running concurrently in s1..s3 and are outside this review's synchronous gate. Carry: s1..s3
