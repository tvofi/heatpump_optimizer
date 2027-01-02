**This changes policy**: what a seat must do. It needs the owner's approving review before merge.

Every fact has one owner, and a second copy is a defect. The rule gets a section of its own in `CLAUDE.md`, with what does not count as a copy and what to do with one that is found. Nineteen contracts then hold one short duty each, in their own words, with a pointer to the rule.

Main already held three texts from 31 December (#5061): `fixer.md` step 17, `D7.md` step 8 and `architect-planner.md` step 1. The rule they carried moves up to `CLAUDE.md`, and they keep their own duty.

What a seat does differently:

- A check that compares two hand-kept copies is the last resort. Step 17 used to allow it on equal terms with one place.
- A reviewer blocks a new second copy that `CLAUDE.md` does not allow, in code or policy text, as `architecture-unsound`, and names both places (`fix-review.md` step 15).
- A proposal for a list, or for a check beside a copy that can go, is rejected (`proposal-triage.md`).
- A stage's brief has one owner, its roster group. `finding-propagation.md` used to ask for the same text in two places.
- Where two copies disagree, the owner is right, never the newer text; a stale owner is corrected in place (`finding-propagation.md`). It used to be the newer text.
- A harness imports its defaults, limits and lists (`dev/audit/README.md`).

What a missing rule cost: `HOLD_MODULES` in `tools/audit/product_reads.py` is a list typed by hand, next to a self-test that reads the same set from the tree. #5825 adds one module and has to edit that list and the sets in `dev/audit/rounds/round4/D6/claims.json` by hand.

No cap is raised. Room was made by cutting text that another file already holds. Four recorded defects in `policy_known_bad.json` are repaired on the way: two mentions of a file that does not exist, and two sentences repeated word for word.

This branch also holds `handoff-wip/r13-full-universe-2` at `acd6c6020095`, which changes `COMMON.md`, `D7.md` and `corpus_excluded.json`. That part has its own review.

Not here: the test that compares the card with the Python code. It belongs to R13-ONE-FACT-ONE-OWNER.

## Head

`e2de6e8092e97be3f4bbdcdbe51a46435f61e5d9`

Merge base with `origin/main`: `307d9a2dff98b8aba4b1923a1c78984931011e71`.

## Mutation proof

n/a: policy wording only; no check pins these sentences and none is added.

## Null control

The same commands on the unmodified tree at `307d9a2dff98` are the control for every line under Red checks. There `policy_known_bad.json` lists five defects, and at the head it lists one.

## Approval

Pending: tvofi's approving review at the head. Ordered by tvofi on 2 January 2027: "I want to promote the one source of truth rule to high importance policy, written into every contract it applies to".

## Figures

- policy classes and recorded defects: `node tools/policy/policy_lint.mjs`
- sizes against caps, none raised: `node tools/policy/policy_lint.mjs --budgets`
- generated rules are current: `node tools/policy/rules_sync.mjs --check`
- citations: `node tools/policy/brief_lint.mjs`

## Red checks

- `tests/entities.py`, "the coverage job reuses only an entry main's push run saved": red at the head and at the merge base on the test server, with the same line. That step calls `python`, which the server does not have on its path. Every other entity check passes.
- `policy_lint.mjs`, `policy_lint.mjs --budgets`, `rules_sync.mjs --check`, `brief_lint.mjs` and `tests/doc_claims.py` pass at both. The required-contexts check was skipped, for want of a GitHub login there.

## Forward-carry

- `HOLD_MODULES` in `tools/audit/product_reads.py` can be read from the lines its own self-test already reads (`census.d16`), so the list and the check beside it can both go. Control: with a module added that has a `log_held` site, the self-test is red today and stays green once the set is derived. Carry: R13-AUDIT-UNIVERSE
- The brief of the test that compares the card with the Python code has to say why the card cannot read the value instead; only then is a check beside the copy allowed. Carry: R13-ONE-FACT-ONE-OWNER

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
