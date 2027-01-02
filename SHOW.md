# One source of truth: what you are asked to approve

Nothing is merged. Branch `handoff-wip/r13-policy-one-source`, for your approving review.

## The rule, as it will stand in CLAUDE.md, right after the opening

## One source of truth (tvofi, 2027-01-02)

Every fact has **one owner**: a default, a limit, a list, a rule, a date, a
state, a sentence of policy. Everything else reads it, derives it or points to
it. **A second copy is a defect, not a convenience**, even while both agree.
Found one: delete it and derive; where that cannot be done, generate it from the
owner under a check that refuses drift. Comparing two hand-kept copies is the last
resort.

**Not a second copy:** two different facts equal today (would a change of one have to change the other?); a value a
test states independently to catch a wrong one; a golden or a dated record of what was measured, said or decided; an output generated
from the owner under such a check; a copy the platform requires, under a check that compares the two; a value a person chose, stored in a live installation.

## What stood there before

Three texts from your "Agree all 4" of 31 December are already on main (#5061): step 17 in `fixer.md`, step 8 in `D7.md` and step 1 in `architect-planner.md`. The rule itself stood only in the fixer's list. Now it stands once, in `CLAUDE.md`, and those three keep only their own duty.

The fourth point, a test that compares the card with the Python code, is not built and is not in this change. It belongs to the group R13-ONE-FACT-ONE-OWNER.

## Six things that will work differently

1. Keeping two copies with a check between them used to be as good as having one place. Now it is the last resort.
2. A reviewer stops a change that adds a second copy the rule does not allow, in code or in policy text, and names both places. An older copy is only a note. `strings.json` beside `translations/en.json` is allowed: Home Assistant requires both, and a test compares them.
3. A proposal for a new list, or for a check beside a copy, is refused when the copy can simply go.
4. A stage's instructions are written in one place, the group's entry in the roster. The old text asked for two.
5. Harnesses read limits and lists from the code. They no longer type them in.
6. When two copies disagree, the owner is right, not the newer text. An owner that is out of date is corrected in place.

## Each contract and its sentence

| contract | its sentence | before |
|---|---|---|
| `fixer.md` | one source of truth (`CLAUDE.md`): before adding a fact, find its owner and extend that; remove the second copy your change meets, or name it in the body with what keeps it; | changed: it said one place decides each fact, "or a named check compares them on every run" |
| `fix-review.md` | So is a new second copy `CLAUDE.md` does not allow, code or policy text: `<how>` names both places; an older one is a `Note:`. | new |
| `designer.md` | Name the owner of every new fact and how each reader gets it (`CLAUDE.md`, one source of truth). | new |
| `design-review.md` | A new fact with no owner, or two (`CLAUDE.md`), is `revise`. | new |
| `architect-planner.md` | A seam or a fact with two owners is a finding; for a fact (`CLAUDE.md`, one source of truth) a group plans the copy away, naming the owner kept. | the first half stood there; from "for a fact" it is new |
| `plan-review.md` | So is a new copy (`CLAUDE.md`), and a fact left with two owners unless deferred or refused with reason. | new |
| `orchestrator.md` | **State each fact once** (`CLAUDE.md`, one source of truth): a brief or a status links the owner of a date, a count or a state, or a tool renders it from there; a second one you replace by the link, not in a dated record or a quoted ruling. | new |
| `proposal-triage.md` | a list or a check beside a copy that can go (`CLAUDE.md`, one source of truth): REJECT. | new |
| `root-cause.md` | Where a second copy is the cause, it goes: no list or check beside it while it can (`CLAUDE.md`). | new |
| `COMMON.md` | A second copy (`CLAUDE.md`) is proven by the one fact both places state and an input where they differ, or an unrefused edit to one. | new |
| `verifier.md` | for a second copy, drive both places yourself, and refute what `CLAUDE.md` says is not one; | new |
| `D5.md` | a fact explained twice: name the owner the other should link to, `CLAUDE.md`) | new |
| `D6.md` | A code-owned figure no generator or `doc_claims.py` holds counts too (`CLAUDE.md`). | new |
| `D7.md` | 8. **One fact, two deciders** (`CLAUDE.md`, one source of truth), other code too: rules, defaults, bounds, rankings, texts; Python, card, services, strings. List them by a command and, per question the product answers for a user, every place that answers it. Drive all with the same probes; report each disagreement, and each agreeing pair no check compares; name one owner. | stood there; only the pointer now goes to `CLAUDE.md` |
| `D11.md` | One source of truth (`CLAUDE.md`), over the whole policy set every round, and over the mechanisms of step 1: each list, limit or path an instrument keeps by hand while the tree can print it is a finding. | changed: it told the rule again, for policy text only; lists kept by hand in our tools are new |
| `D14.md` | for a second copy, removal (`CLAUDE.md`). | new |
| `finding-propagation.md` | **Where two copies disagree, the owner is right, never the newer text.** Correct a stale owner in place; delete the other. | changed: the newer text was right |
| `writing-for-agents.md` | A fact another file owns is a pointer (`CLAUDE.md`). | new |
| `finding-propagation.md` | that stage's brief, which has one owner (`CLAUDE.md`): a live group's `brief` string in its roster, the round's under `dev/programme/rosters/` or a web-fix-wave `groupsFile` under `.claude/workflows/`. An out-of-tree brief a running session hands its seats points there; its seat is told of the change, not handed a second text. | changed: it asked for the brief to be written in two places |
| `dev/audit/README.md` | It imports every default, limit and list from the tree or runs its enumerator, never types one in, bar what `CLAUDE.md`, one source of truth, says is no copy. | new |

Every other contract was read and left alone; `TABLE.tsv` gives one line of reason for each.

## What was cut to make room

- **`CLAUDE.md`:** the table of rules repeated reasons and details that the rule files hold, and a line allowed a handed-out copy of the contracts. Both are gone.
- **The git command that tests for a conflict:** it stood in four files. It now stands in `claim-files.md`.
- **`orchestrator.md`:** a repeat of when you approve raises and policy, and the line about what wins if its section 8 and `CLAUDE.md` disagree. Only the pointer is left.
- **`D11.md`:** the rule about one mandate in one place, with its quote. The quote is still in `RULINGS.md`.
- **`D6.md` and `design-review.md`:** a sentence about rounds 10 and 11, and a note about round 10. Both are spent.
- **Smaller repeats** in the other files. Each cut, with the place that still holds the text, is a line in `TABLE.tsv`.
- **The list of known faults in the policy text (`policy_known_bad.json`):** four of its five entries are repaired and gone: a file that does not exist, named in two checks, and two sentences repeated word for word.
- **`RULINGS.md`:** the entry of 31 December said the texts were still to be merged. That is corrected.

## Raised limits

None. Every file fits under the limit it had.
