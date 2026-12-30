INCOMPLETE

Review of the joined tree at 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d, base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b. The verdict will be `changes needed`; the last runs are under way.

Found so far, details to follow:
1. `tests/features.py` stops with a traceback at line 9239 of 105279 (`thermal_learning.py:802`, new in 3321d46ddb; the test's stand-in hands out a plain dict). The product itself always hands out an EntryConfig.
2. A buffer standing-loss rate the owner set by hand is thrown away at the first start of an unchanged house (`thermal_learning.py`, `_buffer_load_key`, 382a0517a3).
3. The cap on the power-feedback loop (33) can be removed and no test turns red: the new pin's loop never runs.
4. `env_drift.py --all`: six unclaimed drifts, texts only (f00b78feaf).
