INCOMPLETE

# review-late-text-4965-4968-4974 (interim; main 5f85c2f1743f)

## Review coverage on origin (all 1202 probe/pre-*, probe/rev-*, review/*, verdict/* refs searched for the member shas)

| member | verdict on origin | counts? |
|---|---|---|
| #4965 joined head 40e45671a7 | `probe/rev-4965-07fabdfe`: blocked, three stale claims in docs/configuration.md | not for the merged head 4c383a50 |
| R12-TEXT-product-strings 8fa82d2dd2 | none found | no |
| R12-TEXT-docs-setup 920181f25f | none found | no |
| R12-TEXT-docs-mechanics c7a4891f8d | none found | no |
| R12-TEXT-verify-comments-pre 3f9e9cb71b | none found | no |
| R12-TEXT-card-and-comments-tests 72bc5a644e | `probe/pre-text-comments-tests-9082a648-local`: merge at the parent 9082a648 | yes, bar the last commit (4 files, 9 lines) |
| R12-TEXT-dev-docs 73d03f00fd | `pre-text-dev-docs-081f855e-local`: blocked on a merge conflict only | text read there; 2 lines moved after |

## Behaviour

11 production Python files: AST with docstrings removed identical at both ends of #4968. The 7 string catalogues of #4965: same keys, same order, same placeholders.

The sentence table follows.
