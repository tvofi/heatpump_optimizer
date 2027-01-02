Design done: e680d237d2afec86ae7735df026cb478e3f598d4

R13-ONE-RECORD. Note: `design.md` on `design/r13-one-record`, prototype and trials beside it in `spike/`. Base `main` 33fe6194ce.

A job is one entry in one queue (branch `jobs`, written by the lead) and one record (branch `job/<id>`, written by the seat that holds it). Claim, signs of life, result and verdict are commits of that record. Closing is one push: out of the queue, into the archive `refs/jobs/done/<id>`, and a design review's verdict onto `design-verdict/<group>`. A fix verdict that is not signed and posted cannot be closed.

Measured
- Approved design reviews needed 32 to 265 min to reach `design-verdict/` (8 designs). 23 of 127 review results start with a line no tool reads.
- On the base a reviewer on a machine that did not ask for the review is refused. By the record the same verdict arrives.
- Scratch origin: 60 jobs and two seats, none held twice; 60 of 60 messages kept with two writers; closing one of two returned reviews leaves the other owed.
- 250 real jobs of the round, on the prototype before the objections: 796 branches became 1 branch and 250 archived records, no commit lost, no result changed. The close delivered 13 design verdicts and refused 4 reviews whose first line no tool reads. On a later state 60 real jobs ran, none a review, with the same outcome. Four changes came after that and are tried on a scratch origin alone.
- The live reviewer's 23 objections, 9 of them blocking, are answered in the note: all taken, one of them in part. Eight are tried in the prototype; the rest is designed, not built.
- Size: about 1,950 lines of `main` go and about 770 come, 453 more go from dispatch branches. Counted by line ranges: no cut was made.
- `brief_lint.mjs` on the note: 0 errors, 0 warnings. `custom_components/` is untouched: a home sees nothing.

Decided in the owner's place
1. No database now. Of 19 known cases a database would have refused 4, which is 21 % and just over the line of 20 %. The new shape refuses the same 4, so a database beside it adds none. I alone put the cases in their classes. New cases are counted after the third part, as the ruling asks.
2. Three pull requests in place of one. Each can stand alone.
3. The round's present branches stay as they are. Only new jobs use the new way.
4. The queue of plan edits (`roster_queue.py`) stays: it holds edits, not jobs, and has one writer.
5. A seat counts as silent after 30 min; 15 of 11,545 gaps were longer.
6. Jobs already asked finish with the old tools. No code is written for the change-over.
7. A seat that ends a short job may take the next one, but never the review of its own work.

Needed: three parts in the plan, and an edge from R13-RECORDS-ONE-READER to part 2; `job/r13-*` on the courier's list; the owner's approving review, since role texts change.

Open, designed but not built or measured: `confirm` from the record, finding the pull request by topic, `Asked:`, `wait`, the derived stage of a group, and the builder's list in the note. No push of the new names to the real origin was tried; the cut is an estimate; the note has about 3250 words, more than the two pages asked; three finding texts were not found (D14-s1-74, D14-s2-71, D14-s2-73).
