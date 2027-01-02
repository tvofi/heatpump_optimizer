Fix review: merge 6a407a5f0d3ff32e03dae940ebb25a958358d17a
Delta e93b801c1f to this head. B1, B2 and the five further windows are repaired; no blocking finding. Two notes. Probes: `python3 probes/<name>.py <absolute tree>`.

## The earlier reviewer's own harnesses, e93b801c1f then here (clock set back 3 h, unstepped in brackets)
- B1, f_unread.py: one start with the store unread took the notice away for good; here it is up at both starts. Null, store read: up at both heads.
- B2, f_fault.py: 9 writes to the pump, notice gone, an ignored one shown again; here 0 writes, notice up, ignored stays ignored. f_clock7.py: hold let go 160 minutes, here 0.
- Ignored write sent again 185, here 6 (5). Hot-water stretch 271, here 92 (91). Lost switch told 210, here 31 (30).
- Frequency: f_rest.py reads 185 at both heads, as the account says: it evaluates the old comparison itself. Through the writer: 6 (5) by the new check; with the line put back, 185. Twelve-hour bound, by the new check: 13 h (12); line put back, 15.

## My own steps (e_step.py, e_fault.py, e_latch.py)
- Forward 5 h and back 1.5 h in a standing fault, whole cycles: 0 writes, notice up, ignored stays ignored. At e93b801c1f the step back gives 3 writes and shows the ignored notice again. Forward 3 h and put right again: hold let go 160 minutes before, 0 here; it ends at once when the alarm clears. A step forward ends the other limits early, the same at both heads.
- All three latch notices stay over a start that reads neither store, and go at the next that reads them with no latch stored; also with frequency control taken off meanwhile.

## Notes
- Note: body: "one look longer than unstepped" is not said there, and it holds only for a step soon after the stamp. A step back shorter than the time already run still lasts the step longer, as at e93b801c1f: hot-water stretch back 54 minutes at minute 72 ends at 145 (91), the cycle bound back 2 h at hour 9.6 ends at 14 h (12). A longer step starts the limit again: 163. Never more than about twice the limit. So "are counted from now after the clock is set back" should read: "start again at the first look after the clock is set back past their start; a smaller step back lengthens them by the step, so none lasts more than about twice its limit". Carry: dismissed: body sentence only, the lead puts it in when the pull request is opened
- Note: tests: the new unread-store check marks both stores unread together, so `accuracy_drift` asking the learning store instead of its own survives. The code asks the right one. Carry: dismissed: code correct, a wiring slip only

## Checked
- Mutants of the repaired lines: 9 of 9 reverts killed; the tenth is the note above. Whole here: features_surface.py 1525, features_dhw.py 228, structure.py, all rc 0. VERSION, manifest, notes and goldens untouched by the delta; merges clean with main 307d9a2dff.
- Null control, f_null.py, eight houses, three cycles: equal but the fault log's start time.
- Test bench refs/heads/probe/agy-bench-notices: not on origin when I ended, so the whole gate and the pins at this head are not confirmed by me; read its TABLE.tsv before the merge. Red history not read.
- Docs: none beyond the fault notice, now true after a step back | clock, set back, five minutes, 12 hours, until it clears | none
