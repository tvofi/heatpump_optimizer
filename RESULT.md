Design review: revise 3d48b7b055d69738c840e0251c490fb5abb3c493 class-open

Group R13-PLAN-one-date, note 3 of 3. Base dfbf802919299ce411797f86236c64797bddbb83, still main's head.
The direction is right: a list, no date, one producer. All four points and both notes of the last review are answered. Two lines of the block say something untrue about round 12, though, and the page published today comes from code that is not in the tree, so the note's list of places is not the real one. No fourth full note is needed: the cut below is what to build.

## What is cut out and built alone

- `closing_facts` in `replan.py`, read through `show_roster`, and `closing_block` in `plan_page.py`, with the lines of point 1.
- The rewording to "the schedule ends", after point 2 is ruled.
- Left out of this part: `resume.checked` and its line (question 5), and the hand-set estimate (point 4). `roster_edit.py` and `plan_phases.py` then do not change.

## Revise points

1. **Two lines mislead, and the round's last step is missing** (`architecture-unsound`; design.md:23-24, facts.py `closing_facts`). On roster 073e388475fb:
   - "25 moved out of the round": all 25 are still in round 12's roster, placed after the closing stamp. 20 of them have a merge commit.
   - "242 unmarked carries on batches that read carries-open": 12 belong to the 14 listed batches. The other 230 are on 21 batches after the stamp.
   - Nothing tells the reader that 27 open entries stand after the closing point: the stamp itself and 26 batches.
   - `R12-STAMP-ROUND-MAJOR` is not started and not in the list. It is an `owner-step` whose next step starts "after the round 12 closeout", which `POST_CLOSE_STEP_RE` matches. The note's fixture has no such stamp, so its test shows the stamp in the list. An empty list would read "0: none" with the stamp still to come.

   Wanted: "put after the closing stamp" for "moved out of the round" where that is what happened; carries counted for the listed batches only; one line "After the closing stamp" with its batches and carries; the closing stamp always named as the last step; a fixture with an `owner-step` stamp worded as in round 12.
   Carry: R13-PLAN-one-date (item after-the-stamp)
2. **A second producer states a closing date, with a chance, on the published page** (`class-open`; design.md table, first two rows). The state ref's PLAN.html of 30 December 20:55 UTC opens with "Sat 02 Jan 13:42, v12.0.0, most likely" and "Sun 03 Jan 18:51, v12.0.0, 80 % chance by then". These words first appear at 15:55 UTC. Before that the tiles read "projected close (P50)" and "conservative close (P80)". Neither wording is in `plan_page.py` at main, and "chance by then" is in no branch's `tools/`. The planned-stamps table carries the P80 as well. The note drew its page with main's code, so it did not see this. Built as written, the group changes tiles that the published page does not use.
   Wanted: name the code that draws the published page, and make the table from that page. See the decision below.
   Carry: R13-PLAN-one-date (item page-producer)
3. **The test for leftover dates fails on the design's own page** (`harness`; design.md evidence plan item 2). It allows no "close" or "closure" within 80 characters of a date, but the stamp table keeps the kind `round-close`: 38 characters after the date for v13.0.0. After the note's rewording I still count 15 such places in the visible text of the published page, among them the batch names CLASS-CLOSE-GOV and CLASS-CLOSE-PRODUCT and an owner ruling in a batch description.
   Wanted: test named places, not all text: the tiles, the capacity notes, the chart label, the slots note and the next-round pane, each with its exact new words.
   Carry: R13-PLAN-one-date (item leftover-date-test)
4. **The hand-set estimate is open to too many hands and stands against the sentence above it** (`architecture-unsound`; design.md:28-30). Any of 18 files in `roles/` would do as `by`, `COMMON` and the retired seats included. Free words let a name through. The page prints the time it was made, not its age. And the block would say "No closing date is given." and then give one.
   Wanted: leave it out of this part. If it is added later, use the form in question 4.
   Carry: R13-PLAN-one-date (item hand-estimate)

## Decision, not a revise point

- decision: orchestrator. The published page now gives a most likely date and an 80 % date, while this group was told to build "no date". Which one stands in round 13? I recommend removing the two dates when this group lands. Today the most likely date moved between 2 January 11:22 and 23:35 within three hours. The last review found that such dates could not be relied on in rounds 10 and 11. This method itself has no score that I could find. If they stay, their code comes into the tree and is scored at the v12.0.0 tag first.
  Carry: R13-PLAN-one-date (item date-or-no-date)

## The six questions

**1. Do the scripts and figures reproduce?** Yes.

| check | result |
|---|---|
| `facts.py --self-test`, derived-done's reader | 15 of 15 ok |
| the same under main's reader | 6 fail, as stated |
| `facts.py --mutants` | 7 of 7 refused |
| `facts.py --now` on 073e388475fb | same block as facts.txt |
| own reader (raw JSON and git, no import) | 14 open before the stamp, 15 with the stamp itself; 36 newly done; 51 and 242 unmarked carries |

The counting is right; what two of the lines say about it is not (point 1).

**2. Does any other place still state a closing date?**
- The published page itself: point 2.
- `round_metrics.py:351-352`, `slip_line`: "round start to closure N days (forecast)". The note names only the parser at `:145`. It goes to the metrics report, not to a page.
- `plan_table.py:134-147`: "total N days from wave-1 start". A length of work, not a date; it may stay.
- The beat, `state_docs.py`, `stamp.py`, `closeout.py`, `docs/`, README and the handover: none found. The beat has no forecast line in the tree.
- Old triage notes and decision 0015 quote past dates as history. They stay.

**3. Does anything appear on the public page that must not?** No host path was found in the published page. In the block, only the estimate's free words could carry a name. The smallest guard is to have no free words: store a date instead of a text. No list of names exists in the tree, and none should be made for this. The owner's login already stands 29 times in the published page, so this group neither causes nor cures that.

**4. Who may set the estimate, and does the page say it is one?** The page would say "estimate", the role and the time, but not the age. If it is added later: only the orchestrator sets it; the fields are `{date, at, facts}`; the page prints "The orchestrator's own estimate, made N days ago: <date>"; it disappears after 72 hours; and the first sentence reads "No program gives a closing date."

**5. "N of N batches unchecked": keep or drop?** Drop, with the field `resume.checked`. Nobody is named to write it, no roster of rounds 10 to 12 holds it (last review), and "14 of 14" reads like a fault that somebody must repair. It can come back with a seat that writes it.

**6. Order of landing with derived-done.** Derived-done first: the list depends on its `show_roster`. As written, both change `roster_edit.py` and its guide, in different places (derived-done in `write_roster` and its self-test; this note at `RESUME_FIELDS` and with a new command). With the cut above they share no file.

## The block as the owner would see it

As designed, for today's roster (the list of names shortened here):

> **What is left before the round can close**
> No closing date is given.
> Open batches: 14: R12-SEAM-solver-tank-credit (in-progress), R12-OWNER-MERGE-METHODS (carries-open), ...
> Longest chain: 5: R12-SEAM-solver-tank-credit → R12-SIMPLIFY-P08 → R12-OWNER-SETUP-TESTS → R12-OWNER-ROUND-PLAYBOOK → R12-CLOSEOUT-CLEANUP
> Last 72 hours: 73 open then, 14 now (-59): 2 came in, 36 finished, 25 moved out of the round
> Unmarked carries: 51 on closed batches, 242 on batches that read carries-open
> Open batches with no recorded check against main: 14 of 14
> Roster: 073e388475fb, written 0.0 h before it was read (Wed 30 Dec 20:04 UTC)

He would not understand it without help: "carries-open", "unmarked carries" and "14 of 14" need explaining, and 242 looks like a mountain of work before the close when 12 is the true number. He would also not learn that 26 batches were put behind the closing stamp, which is why the list shrank as fast as it did.

With point 1 and plain words:

> **What is left before round 12 can close**
> No closing date is given. The list holds what is known today; new work can still be added.
> Still open: 14 batches. 7 are being worked on: (names). 7 are merged but have follow-ups without a decision, 12 in all: (names).
> Last step after these: the closing stamp, v12.0.0, not started.
> Longest row of batches that wait for each other: 5: (names)
> Last 72 hours: 73 open then, 14 now. 36 finished, 25 were put after the closing stamp, 2 were added.
> After the closing stamp: 26 batches, 21 of them merged, with 230 follow-ups without a decision.
> Finished batches that still have follow-ups without a decision: 51 follow-ups.
> Read from the roster of Wed 30 Dec 20:04 UTC.

A short list is no sign of the last day either. In round 11 the list first fell to 14 or fewer about 102 hours before the tag, to 10 or fewer about 89 hours before, and to 5 or fewer about 31 hours before (states read at least 6 hours apart).

## Notes for the fixer

- `round_metrics.py:351-352` gets the new words too, together with its self-test lines.
  Carry: R13-PLAN-one-date (item slip-line)
- From round 13, derived-done reads a `done` batch without `files` as `carries-open`. If it also has no commit (finder and record batches; 8 in round 12), it would stand in this list for good. The last review gave derived-done the rule; its branch at fef53619c5 does not have it yet.
  Carry: R13-derived-done (item done-without-files)
- Unknown top-level roster keys do survive a merge: `roster_sync.py` writes the whole roster back. This was read in the code, not run; it matters only if the estimate returns.
  Carry: dismissed: the estimate is left out

## Limits

- "In no branch" rests on a search of `tools/` in every fetched branch of origin for "chance by then". The published page's code was not seen.
- The 15 places of point 3 were counted after replacing the note's old words in the published page, not on a page drawn by new code.
- Round 10's history on main has too few roster states near its end (three in the last 200 hours) to add to the round 11 figures.
- The other open designs were not compared again; the last review did that for three of them.
- Not run: archscore, the structure ratchet, the gate. The design has no production code.
- Seat token count: not reported by the harness.

Files: `check/own.py` (own reader), `check/q.py` (the after-the-stamp figures and the round histories, output in `check/q.txt`), `check/page.py` and `check/last.py` (the published page), `check/facts-rerun.txt`. Each script names its arguments in its first lines and runs from the root of a full clone. `ev/HEAD.txt`: the head reviewed.
