INCOMPLETE

Head 820242c65b, base a5b4956115, `tests/features.py`. Interim; the two whole runs are still going.

No product fault shown so far. Judged so far as TEST:
- heat balances (6 checks): the loss is charged at the temperature at the start of the step. Taken over the step they close to 1e-13 kWh at the head.
- D2-s2-01 hold: the drift halves with the step length (first order in dt), so the cap itself is right.
- flat fee: the null control is a draw also on the base (price noise of 2e-6 moves the base's day energy 42.74 to 44.95 kWh).
- combi card: the check passes `one_store`, which is no config key; with `combi_store: layered` the cycle is off as before.
- the crash: three stubs still carry `exo_kw`.
