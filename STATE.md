# State of design r13-one-record

Base `main` 33fe6194ce, `plan/r13` c789cdac7b.

Done
- Read: the brief, the round's proposals, rulings, neighbour groups, today's tools.
- Prototype `spike/jobs.py`, its trials and a run over 250 real jobs (`spike/trials.txt`). All pass.
- Red on the base: a reviewer's verdict is refused on a machine that did not ask for it.
- The note, complete, at 633491665801 on `design/r13-one-record`. Its paths pass `brief_lint.mjs`.

Next
- Read the live reviewer's objections at 01:15Z and 01:35Z, answer each in the note, publish it and RESULT.md.

Ruled out
- One archive branch that merges all jobs: a merge at each close, nothing gained.
- The archive in the queue's own history: every clone would fetch it.
- A database, one more relay arm, a tag per job: see the note, "Refused".
