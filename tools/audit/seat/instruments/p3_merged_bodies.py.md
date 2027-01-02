# `p3/merged_bodies.py`

- `p3/merged_bodies.py` — writes one stand-in body file per merged group from last round's roster (`stage == "done"`, or `carries-open` with a PR or commit) for `plan_audit.py settle --bodies`. Refusal: empty merged group list; `--self-test` is run in `governance.yml` step `p3-move-ledger-and`.
