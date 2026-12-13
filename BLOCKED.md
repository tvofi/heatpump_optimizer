# BLOCKED: r11-ci-nightly-ha-typed-c0 (fixer-r11-ci-nightly-ha-typed-c0)

The carry is already built and killed on main. Per-PR task step 1: "If it is already killed on main, stop with BLOCKED.md naming the commit and the killing test."

- Carry: #4138 body item eeb88ae7, the hand mutant `_resolve` dropping `f"{stem}/__init__.py"` from the import-candidate tuple (tools/ci/nightly_gate.py).
- Killing commit: 951cffc663c2acb8366b61a851be732ffbe283ab ("ci(nightly-ha): refuse a typing pin behind the stable release; pin homeassistant 2026.12.2"), on origin/main via #4250 (merge ec99a2d6cf). Its message: "Also pins #4138's carried survivor: the gate's derivation tree gains an `import pkg2` whose __init__.py is the only route to the module it imports."
- Killing test: tests/entities.py, check "the gate's read derivation follows each rule it states, scanning each module once per tree" (the `_ngd_files` tree: `run.py` does `import pkg2`, `pkg2/__init__.py` does `import via_init`; the expected read set holds `pkg2/__init__.py` and `via_init.py`).

Measured at origin/main 884ac91c80b41cb9b7d40d73830bf97e43f94684 (the dispatch head), 2026-12-13 UTC:

- Null control, tree unmutated: `python3 dev/audit/harnesses/r11_nightly_gate_block.py gate` -> rc=0, 6 PASS, 0 FAIL.
- Mutant applied (`sed` dropping `f"{stem}/__init__.py", ` from tools/ci/nightly_gate.py's `_resolve`), same command -> rc=1, one FAIL:
  `FAIL the gate's read derivation follows each rule it states, scanning each module once per tree ... -> [False, True, 7, True, (...)]`
  where the read set lacks `pkg2/__init__.py` and `via_init.py`, and the scan count drops from 9 to 7.

No code is handed off: there is nothing to build, so no handoff/ or handoff-body/ ref is pushed (a code ref at origin/main would open an empty PR).
Carry: dismissed: built and pinned by #4250 (951cffc663), killed at 884ac91c.
