Fix review: merge 16244bd2e58cb22459e3d782e7685e5c1f673dd6

bus-nonce: be0d7621cbe6b175877b786313dc43c5

Review of #4904. One line in `dev/audit/config/bugclasses.json`: a `barrier_refusal` for `N-instrument-locator`. No code, test or budget changes.

**The red.** Run by me at main d46b45d39808 and at this head:

- `python3 tools/audit/fold_ledger.py check`: rc 1 on main, one violation (`UNRECORDED-BARRIER: N-instrument-locator has an rca ... while tests/entities.py name it`); rc 0 at this head, 0 violations.
- `fold_ledger.py --self-test`: rc 0 at both.
- `python3 tools/audit/classes/n_instrument_locator.py`: rc 0, `mislocated=0`.
- The head merges into that main without a conflict; the file parses.

**Refusal or barrier.** A refusal is the truthful record. `dev/audit/rca/R11-N-instrument-locator.md` says "Decision: no class barrier", its cost table ends in "fails: standing cost is 1.4x the expected benefit" (15 s against 11 s per release), and the class is any audit instrument that reports a wrong location. The enumerator checks one instrument, `text_ledger.py`'s `scan_c_like`, over the tracked JavaScript and shell files. `class_ratchet.json` holds it at 0 and `tests/run.sh` runs `tests/class_ratchet.py`. Each of these is what the new text says, and it leaves the class open. Recording a `barrier` would have claimed cover for instruments nothing reads.

The red shows in `governance / wave-script`, which runs that same `check` command on the head's register. The body's description, null control and cause match what I read.

pending-ci: gate. Not run by me: `tests/entities.py`, the rest of the gate, and `tests/class_ratchet.py`, which did not finish within the time I gave it.
