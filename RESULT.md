Fix review: merge 8c27a7144c298472fe2866159a76d8fc2b703068

Round 1. The diff is `dev/programme/HANDOVER.md` and `dev/programme/RULINGS.md` only, so C5 applies: every finding is a note. Nothing in code, tests or harness is touched.
Notes 1 to 3 are statements a new orchestrator would act on. They are cheapest to correct in the next records pull request; correcting them here moves the head and needs a delta review.
The brief gives no bus nonce, so there is no `bus-nonce:` line.

## Notes

1. Note: record: HANDOVER's `R13-HA-DEPS` bullet is out of date. It says `handoff-wip/r13-ha-deps-pr2` was blocked at `0774e1613628` and still needs a merge verdict at its present head. That head is fb51262cbed2f7413317d38fb6cb98457ffbe910, and `probe/pre-t-review-r13-ha-deps-4` gave it `Fix review: merge` on 2026-12-31T06:36Z, before this head was committed (11:18Z). A reader would order a review that exists. `handoff-wip/r13-ha-deps-pr2-open` (8c190ab5ae), the same work joined with main, has no verdict that names it.
   Carry: R13-HA-DEPS
2. Note: record: the same bullet names two changes. RULINGS makes "the three Home Assistant dependency changes on `main`" a condition for starting the finders. The third is `handoff-wip/r13-ha-deps-pr3`; its build report (`probe/pre-t-build-r13-ha-deps-pr3`) reads INCOMPLETE. The roster brief also says "two pull requests".
   Carry: R13-HA-DEPS
3. Note: record: "Card design is at `r13/card-polish/house/`" does not resolve. The path is not in this tree, not in the refs fetched for this review, and in no commit of the fetched history. HANDOVER does not say which machine or ref holds it. The roster note has the same path.
   Carry: R13-CARD-HOUSE
4. Note: record: HANDOVER lists `design/r13-help-page-v2` as prepared work without its state. `probe/pre-t-review-r13-help-page-v2` ruled it `revise` on 2026-12-31T10:52Z, before this head; v4 (1670858cb9) was approved at 12:02Z, after it.
   Carry: R13-HELP-PAGE
5. Note: record: in the RULINGS entry on starting the finders, the list after "The case:" is not in quotation marks and not marked as the orchestrator's wording, which the file's own preamble asks for. The owner's quoted word is "Yes".
   Carry: dismissed: wording only, and the quoted answer is kept apart from it
6. Note: record: the answer on settling carries is quoted as "2. Yes, [...]". The cut may hold a condition, and the entry does not say what was left out or where the whole answer is. I could not check it.
   Carry: R13-ARCHITECT-PLAN
7. Note: record: the Round 13 section names no source for its quotes. The 30 December section says its entries come from the lead's session with no second copy; this one does not. None of these quotes is in the #3394 comments since 2026-12-30T00:00Z, so I verified no quote against an original.
   Carry: dismissed: provenance line only, no ruling changes by it
8. Note: record: retirement is uneven. The three close-of-round decisions move to the closing list as spent with v12.0.0, but "The big batch stays in round 12 [...]" and "Dont take the batch over [...]" stay among the rulings in force, though #5033 is merged and v12.0.0 is out.
   Carry: dismissed: spent entries bind nobody now, for the next records pull request

## What I checked

- Release: tag `v12.0.0` is d04c3bef186f3f4df0bc8d4eead12773a32b869c, published 2026-12-31T10:07:01Z, and is an ancestor of the head. `VERSION` is untouched.
- `updated-for:` 718a1296a75310becb712074a1a93a5ffbb8ff2e is main's tip and an ancestor of the head. The head merges cleanly into main.
- Every product branch the Round 13 section names is on origin at the SHA the old index gave, so dropping those SHAs loses nothing. PR 1's merge verdict at b1b9164b92 is real.
- `check_scopes.py --round 13` fails at this head on exactly one gap, the missing start evaluation, as HANDOVER says.
- The stand-in floor keeps all six checks. The tools it names exist.
- `handoff/audit-r13-roster` exists. Its roster differs from the head's by 6 added and 2 removed lines, consistent with being maintained there.
- The retired ruling's full question text is in #3394 comment 8241494719, which the closing entry cites.
- RULINGS against policy: I found no policy file that already states a new entry. HANDOVER's "Anything over about 60 seconds runs detached" overlaps "run long scripts in the background"; HANDOVER is not policy.
- "What the repository may carry": I found no private data, no named household or installation, and no opinion on anything but the product and the work. I have no security or privacy point for the owner.
- Body: `policy_lint --pr-body` gives 0 errors. The red history was not read here (boxlint).
- `policy_lint.mjs` gives 0 errors; `--budgets` is within the caps and their band.
- `brief_lint.mjs`: exit 0.
- `tests/entities.py`: 3498 checks passed, exit 0, at this head.

No mutation proof, null control or finder's harness applies: the diff changes no behaviour and claims no figure.
