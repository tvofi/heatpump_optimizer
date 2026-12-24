Fix review: merge 6c85489f0f6a29b28f30d09db3a8a6150b16d582

bus-nonce: f6bef249723a4881cd8298b4b2f104d0

pending-ci: gate

A delta from 7958a613ee02, which another reviewer gave merge (`probe/pre-4885-7958a613-local`). That verdict stands for the change itself; I did not review it again. Nothing blocks on code, tests or harness.

## The delta

One commit, one file: `dev/audit/harnesses/r12_4645_review_domain.py` now builds its two throwaway repositories with `tests/throwaway_git.py` instead of a raw `git init` and `git clone`, and its `git()` runner uses that helper's environment, which carries the identity and the settings the dropped `-c` options gave.

| at | `throwaway_git.py --check` | the harness's nine RESULT lines |
|---|---|---|
| 7958a613ee02 | 2 raw sites, exit 1 | every owed figure 0; stale_main and current_main REFUSED, unowned_path ADMITTED |
| 6c85489f0f6a | 0 raw sites, exit 0 | the same nine, line for line |

Both corpora (10500 and 5400 cases) and both null controls read as their header says they must. The head merges with main without a conflict.

Not run: the full self-test that also failed in CI over a clone of the head (the fixer reports its three cases pass at 6c85489f0f6a), `tests/entities.py`, the closure derivation, the full gate.

## Notes

- Note: the earlier verdict's notes and their carries stand unchanged. Carry: dismissed: already carried by the verdict on 7958a613ee02
