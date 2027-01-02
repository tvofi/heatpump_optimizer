# State of design r13-one-record

Base `main` 33fe6194ce, `plan/r13` c789cdac7b.

Done
- Read: the brief, the round's proposals, rulings, neighbour groups, today's tools.
- Prototype `spike/jobs.py` on `design/r13-one-record-wip`, with its trials (`spike/trials.txt`). All pass.
- Red on the base: a reviewer's verdict is refused on a machine that did not ask for it.
- First full draft of `design.md` on the same branch.

Running
- A replay of 250 real jobs of the round through the prototype: two figures of the note wait for it.

Next
- Put the figures in, lint the note's paths, publish `design/r13-one-record` and RESULT.md.

Ruled out
- One archive branch that merges all jobs: a merge at each close, nothing gained.
- The archive in the queue's own history: every clone would fetch it.
- A database, one more relay arm, a tag per job: see the note, "Refused".
