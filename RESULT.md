Design done: 24c18eb1230040fb2eb8ee78b2547f48344b1612

Group R13-THERMOSTAT, job design-r13-thermostat-2. Decision asked: yes, it can be built on the timed wish, so R13-NZONE-ACTUATION can start on it. Note: `design.md` on refs/heads/design/r13-thermostat; prototype, scripts and base: `spike/`; outputs: `measured/`.
Base: the built timed wish b4f0b04e7c44 (its own result is still INCOMPLETE) joined with R13-SOLVE-INPUTS d5d752131fcc, R13-SEAM-SOLVE-RECORD 393ba9020ca8 and R13-HONEST-SAVING 8a39e42e0e38. All seven rules round 1 had only on paper are now in the prototype.

Measured
- Nothing asked: plan, action and notices the same to the byte in 36 of 36 houses (one zone, two zones, rooms; valve none, by hand, written; tank; second source), also with v12.0.0's stored values; base against itself 36 of 36. Golden 56 of 56.
- Update: 10 disks written by v12.0.0, 40 readings: same plan, pump, notices in 40. Only the thermostat's own figure changes.
- F7, the finder's harness: 0.003 K, now 1.595 K; perturbed 1.58 at both ends.
- Presses: two numbers per room are stored, no time; neither is in the download.
- Architecture score dS -0.019, one rise (`coord_footprint`).
- R13-PAUSE and R13-HOT-WATER-WISH: section of its own; each ran as its row alone.

Notes
- With an unlimited solve one house gives a different plan at every run of the base alone; nulls were run at a fixed budget. Carry: R13-SEAM-OBJECTIVE
- One water loop: with a small radiator in the bath, 22.5 for the house puts the living room at 26.3 over its 25; that house reaches 25.9 with nothing asked. Carry: R13-NZONE-ACTUATION
- A room thermostat's 12 is stored as asked; reading it uncut, and its floor, is one line and that group's. Carry: R13-NZONE-ACTUATION
- Five structure rows over after the payments tried (class 22 and 5, module 59, inherited 19, name 1); the next payments are named, not measured; the rest is the owner's before the push. Carry: R13-THERMOSTAT
- The roster's file list for the group lacks 16 files, named in the note. Carry: R13-THERMOSTAT
- Night carries F1 to F14: F1 to F4, F6, F8 to F13 in the prototype or the note, F5 a named exception, F7 gone with the one record, F14 with the card's pull request. Carry: R13-THERMOSTAT
- The answer no longer goes to the quick solve. Carry: dismissed: it comes with the whole solve
- Not run: a real Home Assistant, mypy, the card on the new attributes, `tests/entities.py`; `features_plan.py` not to its end; second source with a turn down or one room's wish not read or cut short. Carry: R13-THERMOSTAT
- The note is about four pages, over the contract's two. Carry: dismissed: matrix, carries and inheritance were asked for
