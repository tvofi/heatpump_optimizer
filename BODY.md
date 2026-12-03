Step (1) of R11-RECUT-drawmap-band (#3106): `dev/audit/harnesses/r10_cop_gate_band.py` read `entry`/`states` at the document's top level, so a diagnostics download or a bare debug bundle read `steps=0 fit=none`, the same line as a replay half with no in-band step. It now unwraps through `tools/replay/debug_ingest.py`'s `unwrap_download` (and reads `.gz` through its `read_download`), reads the bundle's `replay`, and prints `steps=0 REFUSED=<reason>` for a wrapper with no readable replay half (`no-replay-half`, `bundle-not-inline`, `not-a-bundle`). The existing unwrapper was reused rather than a fifth copy of the `data.debug` read the harness directory already holds.

Step (2), the band measurement on the owner's download with the debug week on, is not taken here: no such download is in the tree or reachable from this seat, and the decision rule (`AGREE_TOLERANCE` times the fitted draw at the ceiling) needs its replay half. #3106 stays open; this PR refers to it and does not close it.

Carry 0 (item 6fb1f5b0, the harness reading the bundle's wrapper): built here. The harness now reads a download's or bundle's replay half and refuses a wrapper without one by name; the carry's owner-bundle figures (`steps=0` on the wrapper, `steps=13 distinct_c=10` on the replay half) are not re-taken, the owner's bundle being outside the tree and this seat's reach.

Carry 1 (items f2abf2d0, e97e01d8): open, on #3106. The band measurement and its decision rule (a fit residual above `AGREE_TOLERANCE` times the fitted draw at the ceiling goes to a new design, at or below is a recorded refusal) and the flat-price null need the owner's download with the debug week on, holding several distinct set-points strictly inside the band; this harness, run on that download itself, is the instrument.

Refs #3106

## Head

ea4b3c7bde583ed79b32b61d980c2420c6cb47b5 (merge base 2bccf085c19e7ea56403f848fe6a77a41edd8a39, origin/main at 2bccf085c19e7ea56403f848fe6a77a41edd8a39, 2026-12-03T11:15Z).

## Mutation proof

Run with `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r10_cop_gate_band.py --self-test`, restored after each:
- `bundle = _ingest().unwrap_download(doc)` replaced by `bundle = doc`: `FAIL: synthetic-download steps=0 REFUSED=not-a-bundle`, `FAIL: synthetic-wrapper steps=0 REFUSED=not-a-bundle`, exit 1.
- the replay-half predicate `if isinstance(replay, dict) and "entry" in replay and "states" in replay:` replaced by `if True:`: `FAIL: synthetic-wrapper steps=0 REFUSED=None`.
No line lies outside `dev/`, so `prepr.sh`'s diff mutants draw none; both sites were mutated by hand.

## Null control

At the merge base the harness, given `controls()["synthetic-download"]` written to a file (the four-step 0.1 kW/K synthetic replay half nested under `data.debug.replay`), printed `steps=0 distinct_c=0 fit=none`, and the empty wrapper `controls()["synthetic-wrapper"]` printed the same line: the defect. At the head the first reads `steps=4 distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0` (the control, equal to the unwrapped `synthetic-linear`) and the second `steps=0 REFUSED=no-replay-half` (the null). The committed fixtures read the same at both ends (`owner-2026-10-30-away.json` `steps=1 distinct_c=1 fit=none`, `synthetic-dhw-only.json` `steps=0 distinct_c=0 fit=none`): replay documents take the unchanged path.

## Figures

- self-test, three control lines all `ok`, exit 0: `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r10_cop_gate_band.py --self-test`
- per-fixture lines above: `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r10_cop_gate_band.py --synthetic`
- gate scope `MODE: SCOPED -- 0 script(s) run, 38 scoped out`: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D`
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`

## Red checks

none

## Forward-carry

none

## Friction

none
