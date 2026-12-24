Fix review: merge 4623d0edbece451292d3d31bd79af3880a78a15b

pending-ci: gate

Batch B with main in it. My verdict on f452357c7f3f (`probe/pre-batch-b-f452357c-local`) stands for everything it covers, and this head adds two merges. I read both as a delta.

1. 0931764eac merges batch A's new head a0fcecb38675, which is the reviewed 324ee832aae8 with main 4230235afbe0 (#4899) in it.
2. 4623d0edbece merges scope-relief e7e0fafda0ed, merge at `probe/pre-scope-relief-e7e0fafd-local`. It changes `dev/audit/config/scopes.json` alone.

## What I checked

- **No product file differs from f452357c7f3f.** Nothing under `custom_components/`, `docs/`, `README.md` or `hacs.json` changed, and under `tests/` only `closure.py` and `closures.json`.
- **No hand resolution.** `git show --remerge-diff` is empty for both merges with main and for the scope merge.
- **Every other changed file is main's own change**, compared patch by patch (`git patch-id --verbatim`).
- **`tests/closures.json`, joined by the merge driver, is right.** I rebuilt it entry by entry from the merge base, main and the batch: each entry is the exact union, with none lost, doubled or added. Against f452357c7f3f four entries grow, the read sets of `tests/class_ratchet.py` and `tests/entities.py`, by `content_guard.py` and `origin_scan.py`, the two tools #4899 adds.
- **The audit scopes.** #4899 brings new text to seats the scope change had just filled, so I ran `check_scopes.py` at this head: it passes. The nearest seats against the cap of 4,500 text units: D5 s7 4,472, s5 4,202, s9 4,198, s6 4,098, s4 4,041; D6 s11 4,487, so 13 units are left there.
- It merges with main 4230235afb without a conflict. No version, manifest or golden file is touched.

## Notes

- The carries of the verdict on f452357c7f3f still stand and are not repeated here.
  Carry: dismissed: routed there

## Not run by me

Every feature script, `tests/entities.py`, `tests/closure.py`, the self-tests of the tools #4899 changes, the mutants and the gate.
