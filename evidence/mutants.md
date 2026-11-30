Targeted mutants on the delta's production lines, at head fc4d57c55aaeeb63e5baf052224b1cf41d55b783, run: PYTHONPATH=tests/hastub OPENBLAS_CORETYPE=Haswell python3 tests/features_surface.py
M1 arbiter_record.persist_record: save_held(...) replaced by try: await store.async_save({...}) except Exception: pass  -> KILLED (D1-s3-05 census FAIL, 1 of 50 failed) features_surface-M1-swallow.txt
M2 pump_arbiter._persist: owner coord.entry -> None  -> SURVIVED (ALL 50 PASSED) features_surface-M2-owner-none.txt
Baseline at head: ALL 50 FEATURE CHECKS (surface) PASSED features_surface-head.txt
Each file restored with git checkout; worktree clean after.
