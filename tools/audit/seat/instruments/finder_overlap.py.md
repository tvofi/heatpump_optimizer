# `finder_overlap.py`

- `finder_overlap.py` — the two-finder overlap estimate and round-13+ area pairing
  instrument (tvofi 2026-12-26; decision 0018 section 5). No seat is scored on it.
  Product-dimension areas in `dev/audit/config/scopes.json` pair two independent
  finders who never see each other's work (distinct models, or automatic
  `brief_order: "reversed"` in `PAIR.json` when `--model-a == --model-b`); `D5`, `D6`, `D11`, `D13` carry
  `finder_pairs: false` and keep one finder unless `--prior-estimate` (with
  `ask_two: true`) or `--ask-pair` requests two; `owner_only: true` dimensions
  are never paired. Its rules and null controls are in the script's docstring:
  - **Seat one pair or all areas before `audit-find.js`'s Finders phase:**

        python3 -I tools/audit/seat/finder_overlap.py seat --scopes dev/audit/config/scopes.json \
          --seat <D<k>-s<n>> --model-a <seat A's model> --model-b <the twin's model> \
          --round <N> --out ../audit-r<N>-overlap.json

        python3 -I tools/audit/seat/finder_overlap.py seat --all --scopes dev/audit/config/scopes.json \
          --model-a <model A> --model-b <model B> --round <N> --out ../audit-r<N>-overlap.json \
          [--ask-pair D5,D6] [--prior-estimate ../audit-r<N-1>-overlap-est.json]

    Seat A runs as `audit-find.js` dispatches it; twin finding ids start at 71,
    reports go under `<dim>/<key>-twin/REPORT.json`, and `scopes.json` stays
    untouched so seats remain disjoint.
  - **Join findings for the judge (optional isolation step):**

        python3 -I tools/audit/seat/finder_overlap.py join --scopes dev/audit/config/scopes.json \
          --pair ../audit-r<N>-overlap.json (--reports-dir <dir> | --report-a ... --report-b ...) --out ../audit-r<N>-joined.json

  - **Estimate, after the judge (single pair or full `--all` plan):**

        python3 -I tools/audit/seat/finder_overlap.py estimate --scopes dev/audit/config/scopes.json \
          --pair ../audit-r<N>-overlap.json --report-a ... --report-b ... \
          --judge dev/audit/rounds/round<N>/JUDGE.json [--out-json ../audit-r<N>-overlap-est.json]

    Prints per-area and per-dimension `n1`, `n2`, `m`, Lincoln-Petersen estimate
    `(n1 + 1)(n2 + 1)/(m + 1) - 1`, unseen bug estimate, named unseen bugs
    (seen by only one finder, sorted), and `ask_two` hints for single-finder
    dimensions; prints `biased low` when models match, or `overlap unread (<why>)`
    when reports or judge verdicts are missing.
  - **Ledger impact (seats + round-12 tokens with/without pairing):**

        python3 -I tools/audit/seat/finder_overlap.py ledger --scopes dev/audit/config/scopes.json \
          --tokens "$HPO_STATE_DIR/scorecard/tokens.tsv" [--since <ISO-ts>]

    Prints seats with/without pairing from `scopes.json` and measured finder tokens
    with/without pairing (printing `unread`, never fabricated, when ledger lacks
    finder/dimension tokens).
  - **Owner-only dimensions are never twinned.** `seat` (single or `--all --ask-pair`),
    `join` and `estimate` all refuse any `owner_only: true` seat (`REFUSED`,
    never printing paths or counts). `--self-test` covers seating, same-model
    brief reordering, `D5/D6/D11/D13` single-finder defaults + `ask_two`, judge
    `join`, per-area/per-dim `estimate` + unseen bugs, `ledger` `unread`/measured
    arms, `owner_only` canary arms, null controls, and 33 mutants.
