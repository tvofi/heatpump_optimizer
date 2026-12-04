# R11-RECUT-drawmap-band: blocked on the owner's download

Question: Can the owner supply the diagnostics download (debug week on) from a set-point install whose pump held several distinct written flow set-points strictly between gate and ceiling in heat mode, to a seat that can read it, or rule that #3106's band measurement closes without it?

Base measured: 2747609a02559596d4f494996e26a029c49b7190 (origin/main at dispatch).

Step (1), the instrument, is already on main: PR #4047 merged as b7083dd4a9 (head ea4b3c7bde, an ancestor of the base). Re-run at the base:
`PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r10_cop_gate_band.py --self-test`, exit 0:
- control `synthetic-download steps=4 distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0`
- null `synthetic-wrapper steps=0 REFUSED=no-replay-half`
- `synthetic-linear steps=4 distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0`

Step (2), the measurement, has no input: no diagnostics download is in the tree, on any ref of origin matching the topic, or on issue #3106 (last comment 2026-11-14T21:21:39Z, derived numbers only). The decision rule needs the replay half's fit: residual above `AGREE_TOLERANCE` (0.15, custom_components/heatpump_optimizer/draw_range.py) times the fitted draw at the ceiling is a new design group; at or below, a recorded refusal with the number. Neither branch can be taken from this seat, and no code change is owed.

Once the download is reachable, the instrument is the command above with the download's path in place of `--self-test`; a flat-price download must print no fit.
