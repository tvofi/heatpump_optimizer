# R12-FRICTION-UNTAUGHT: untaught block words after the fold (#3369)

Follows `R11-FRICTION-UNTAUGHT.md`. Measured at `origin/main` `771c3df737` with
`node tools/policy/policy_lint.mjs --stats --since v11.0.0`: 107 merged pull
requests in four days, 112 `merge` verdicts.

## 1. The count

`other (untaught)` is 6 pull requests, 6 entries. No red spelling and no conflict
spelling is among them, where round 11 had 58 and 17: the fold of #4822 holds.

| word | block |
|---|---|
| `regression` | #4807 |
| `test-failure` | #4808 |
| `fail-open` | #4824 |
| `logic-bug` | #4825 |
| `correctness` | #4848 |
| `double-fix` | #4887 |

## 2. Cause

Five of the six name a defect in the code under review, and the vocabulary had no
word for that. The sixth, `test-failure`, reports red checks that `ci-red` names.
Nothing asked at posting whether a word was taught, so each reviewer chose one.

## 3. Process state

(b): no step checked the word. #4822 repaired the readers only.

## 4. Countermeasure

Built with this record: `code-defect` is taught, `policy_lint.mjs --verdict-class`
answers for a word, both posters refuse an untaught one with the list, and a relayed
verdict is posted with its word named. The six words above are not made aliases: a
word refused at posting needs no fold, and the window that holds them is closed.

#3369 stays open until one weekly window after this change reads below three.
