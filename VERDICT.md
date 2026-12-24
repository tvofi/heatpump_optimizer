Fix review: merge a1cc022c825fbf509ddfb42d6d30196a20a37f2e

bus-nonce: a7f10d9c4af8be0ca2e717057d94cc20
pending-ci: gate

Carried from 0a7b4538 (`probe/pre-4892-0a7b4538-local2`) to the live head, which is one merge of it into the pull request branch and has the same tree. It merges with main 9b062fa4 without a conflict. In the text below, "this head" means 0a7b4538.

Delta review of e463a13b970d..0a7b4538e5e2: one merge of main d46b45d3 and one commit that changes one word. The signed verdict at e463a13b (`probe/rev-4892-8eb653d9`, another review seat's review carried there) stands for the rest.

- The repair: the self-test in `token_ledger.py` names its fixture commit "first" instead of "init", which `throwaway_git.py --check` read as a raw `git init`. The check refuses that one line at e463a13b and at the merge, and refuses none at this head (`ev/throwaway-check.txt`). Nothing reads the message.
- The merge is exactly git's automatic merge, and the pull request's own patch before the repair is unchanged (same patch-id).
- It merges with main without a conflict.
- The body (c63f3c88) answers both red steps and the inherited code-scanning alert 85 with their causes.

## Not run

- `token_ledger.py --self-test` did not finish within 90 s on this loaded machine, so it is not a pass here. pending-ci: gate
- The gate and the other self-tests at this head.

## Findings

- Note: self-check-red: corrected. The first edition of this verdict blamed `_fold_worker` in `tools/ci/selftest_scope.py` for the red step "Show the pre-PR self-check refusing its own fixtures". That was wrong. Both failures of the step are the raw-git check's null control meeting the fixture line this head repairs, so the one word should clear both red steps. The step itself was not run here. Carry: dismissed: repaired at this head
