# ciproxy-pins-a0fcecb3-store1241: result

head=a0fcecb386756d1ebf08e13d0d79550722095b0c
site=custom_components/heatpump_optimizer/store.py:1241 BOOLOP
anchor=custom_components/heatpump_optimizer/store.py:QuarantiningStore.async_peek BOOLOP b750e168
driver=tests/finite_boundary.py
per-driver timeout floor=3600 (--timeout 3600; PYTHONPATH=tests/hastub)
outcome=NOT MEASURED: the driver timed out again; tests/mutation_table.py refused the table (1 mutant timed out, nothing measured)
killed_by=none recorded (no tests/mutation_ledger/killed_by file written)
seconds=not recorded (the run's own wall clock is not reported by the driver)
null control: store.py:67 NULL_COMMENT survived every driver in play

VERDICT: NOT RUN
Planned: single-anchor drive of the site with the longer floor. Ran: that drive (rc=1). Not run: none beyond it.
