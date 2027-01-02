Fix done: 2c7cf89e37b1da0f786e519eb965253f9bc09b3c

Round 2, on review 783cac0828a3: the sentence ends step 11 again and gives the command its arguments, word for word from the verdict. One file, `fix-review.md`; rules_sync generates nothing from it.
Delta: git diff 7b828bab1118c8b156f076648f1a4ec73e5d7751 2c7cf89e37b1da0f786e519eb965253f9bc09b3c
Base: handoff-wip/r13-policy-standin at e6bae18a88a236ef08bd2b391d5e840cd86543ac (it touches fix-review.md).
Code: refs/heads/handoff-wip/r13-bug-cause-review

Checks at the head:
policy_lint.mjs rc=0 | TOTAL: 0 error(s) across 58 policy file(s)
policy_lint.mjs --budgets rc=0 | dev/governance/roles/fix-review.md 139 of 140 lines, 2676 of 2775 tokens
rules_sync.mjs --check rc=0
brief_lint.mjs rc=0 | TOTAL: 0 error(s) across 42 file(s)
policy_lint.mjs --pr-body BODY.md rc=0 | PR-BODY: 0 error(s)
