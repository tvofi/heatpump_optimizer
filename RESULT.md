Fix review: merge 7b9efb1e1efaad17b5d13b6e8643762a050389b1

Round 3 of the records, a delta on `44167c0840`. The branch's own diff is three records under `dev/programme/`: `HANDOVER.md`, `RULINGS.md` and `triage/r12-roundend.md`. No code, test or harness is touched, so under C5 every finding is a note.
The earlier review's corrections are made, and the verdict counts are what the entries hold. Notes 1 and 2 are the ones worth a correction before a fixer builds from P884 or P885.
The brief gives no bus nonce, so there is no `bus-nonce:` line.

## Notes

1. Note: triage: P885's control is wrong as written: "#4870's head reads red and its parent green". The head `d9d013efae` has two parents: `7160106b84`, its own branch, reads red (1 violation), and `0bd38e01a5`, from main, reads green. The green parent the Cause line means is the merge's first parent, `9e8d9ab5f8`. A fixer who takes the head's first parent as the null control gets a red one. Name `9e8d9ab5f8`. The cause itself reproduces: head and merge are red with their own `tests/entities.py` and read 0 violations with that parent's copy.
   Carry: R12-CLASS-CLOSE-GOV
2. Note: triage: P884's figures for the third part are too low, and "far from the register's first pair" does not hold for that pair's second figure. With each file split once and the lines kept, `p2_fact_twice.py` took 9.3 and 9.1 s against 35.7 and 40.0 s as it is, output identical: about 76 % less. That is the register's "10 to 11 s"; only its 104 s is not reproduced. Python's `ast._splitlines_no_ff` is called with a different `maxlines` for each node, so a cache keyed on its arguments mostly misses: mine did at first, and gave 41.6 and 35.3 s against 49.2 and 39.5 s. That may explain the entry's 31 %; I did not see its script. The verdict and the binding ("lines are split once per file") stand.
   Carry: R13-OWNER-CI-TIME
3. Note: record: HANDOVER says #5048 is "reviewed merge at `bafd9cb66c`". That is true of that commit, but the pull request's head has been `52fc2a7f85`, a merge of main, since 15:15Z, before this commit was made. `review_carry.py bafd9cb66c 52fc2a7f85` answers `FRESH-REVIEW`: the branch's own diff differs. A reader would take the pull request as reviewed.
   Carry: R13-HA-DEPS
4. Note: record: the entry on the improvement cards ends "the rest later". The rest is 18 of 41 cards, and `calm-releases` is one of them. The entry just above it, on releases, rules on the same subject (minor bumps in a round, hotfixes at once, a beta channel). If that was the answer to the card, "later" is untrue for it; the two entries should say which holds. The 23 names listed all exist in `CARDS.json`.
   Carry: R13-ARCHITECT-PLAN
5. Note: record: the lead without a proposal on the dead-member census still says that it "keys classes by name". `_member_and_field_maps` in `tests/structure.py` keys by module, class and member. This is note 9 of the earlier review, unchanged.
   Carry: dismissed: a lead that is not ruled on, and nothing is built from it

## The earlier review's nine notes

- 1, P883: now DEFER, with what would change it, in the table, the entry and the totals; P888, which leans on it, follows.
- 2, P886: now LOG, with the change count and what would change it.
- 3, P884: the owner's directive is named as the ground, the existing store and the count for `p2_fact_twice.py` are added. The new figures: note 2 above.
- 4, P885: the cause is stated and the binding runs the check before the restore step, with the pull request's own checker. The control: note 1 above.
- 5, D15: the exception is named in the parentheses, as the orchestrator's reading. The quote is unchanged.
- 6, the path of `mutation_block_share.py`: corrected, and its line 3 is as cited.
- 7, the table: both places now say it is held in the orchestrator's local register.
- 8, HANDOVER: #5037, #5041 and the blocked first build are in. #5044's merge as `3080188d92` is right.
- 9: not changed, see note 5.

## The points the brief names

- **Quotes.** Owner's words are in quotation marks; every reading beside them is marked as the orchestrator's. The first framework answer and the card answers have no quoted words and are marked "as recorded". I could not compare any quote with an original; the section says there is no second copy. The author asks for the third framework answer's reading to be confirmed, and I could not do that either.
- **No opinion of a person**, no security or privacy finding, and no path of a machine in the added lines. `$HPO_STATE_DIR/...` is a variable, not a path. The ref cited for the cards says that a point for the owner exists and does not describe it.
- **Verdict counts**, added from the entries' source lists: ACCEPT 4, DEFER 68, LOG 21 (19 files and 2 names), REJECT 18, together 111. Entries: 2, 12, 4, 2, together 20. As stated.

## What I checked

- Change counts since v11.0.0 on main's first parent, at `112bd310b5`: `fold_ledger.py` 4, `governance.yml` 9, `p2_fact_twice.py` 5, `content_guard.py` 3 (#4899, #4916, #4963), `policy_lint.mjs` 7, `prepr.sh` 6, `cloud_relay.sh` 4. All as stated.
- `prepr.sh:1752-1779` holds the `prepr-ancestry` store with an hour's default; `policy_lint.mjs` does not name it.
- `governance.yml`: `tests/entities.py` is in the restore step's list, the register check runs after that step, and its comment gives the #1847 reason.
- GitHub: #5037, #5039, #5041 and #5044 are merged at the commits named; #5042 is open at `8c190ab5ae`; #5048 is open.
- The branch merges with main at `3080188d92` without a conflict. Joining main at `112bd310b5` changed nothing in the three records.
- `policy_lint.mjs`: 0 errors; `--budgets` exit 0; `brief_lint.mjs` exit 0, all at the head.
- `tests/entities.py`: 3498 checks passed, exit 0, at the head.

Not verified: the figures the entries take from the local register, since its files are not on origin; the two job results P885 cites, which the earlier review read. The red history was not read here (boxlint).
No mutation proof or finder's harness applies: the diff changes no behaviour. The timing script of note 2 is mine: it replaces `ast._splitlines_no_ff` by one that splits a source once and returns the first `maxlines` lines, two runs each way, side by side.
