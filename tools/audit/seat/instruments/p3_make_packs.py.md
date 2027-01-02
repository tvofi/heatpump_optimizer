# `p3/make_packs.py`

- `p3/make_packs.py` — splits a round's judged register (`--register JUDGE.json`, or legacy `--table TABLE.tsv`) into one TSV pack per seam for P3 survey seats, and provides `make_packs.py find --register JUDGE.json <id> ...` so seats look up single records instead of opening the whole register. Refusal: doubled or lost finding id, or unknown finding id in `find`; `--self-test` is run in `governance.yml` step `p3-move-ledger-and`.
