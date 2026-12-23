Fix review: merge e5bc927d6319c5377c6349de002bbdc888c9a68b

bus-nonce: 16cd35fad28ea073d002d0bb8570c835
pending-ci: gate

First review, full scope. The pull request is one changed line in `tools/policy/field_coverage.mjs` (f0694383) and its own delivery row. It lands before #4885.

## What was checked and holds

- **The defect is real and the line repairs it.** #4885 gives `tests/structure.py` an owner, so the file leaves the pinned set and main's copy of the program calls its declaration dead. Four runs by this reviewer (`ev/registry.txt`): main's copy refuses #4885's handoff head 5cbf1d0e, rc 1; this copy prints the entry as pending, rc 0.
- **It silences nothing today.** On main, both copies give the same reading, 40 declarations and none dead. While the file is still pinned, the entry is graded as before.
- **The key is an existing one.** The program's self-test already holds its three sides: absent is printed, present is graded, an empty reason is refused.
- The merge base is main d92805c8, so the head needs no merge of main. It also merges cleanly with #4858's head 84c8c3bf, which edits the same file.
- No budget, `VERSION`, manifest version, notes heading or claim file is touched.
- GitHub's checks at this head: none has concluded red. The four shown as failed are cancelled runs.

## Cloud test

`ciproxy/4900-e5bc927d`, this head with main d92805c8 already in it: **PASS**. The scoped gate is rc 0 with 1 script run and 43 scoped out; `tests/structure.py`, `policy_lint`, `brief_lint` and `closure.py no-copies` are rc 0. Its log holds FAIL lines although the gate is rc 0. Most name planted values, so they read as the script's own negative controls; neither that run nor this reviewer confirmed it line by line.

## Findings

- Note: conflict-with-4885: #4885 deletes the line this pull request changes, so its merge of main will conflict there. The deletion is the right resolution; this pull request's body says so. Carry: #4885

## Not run

- `field_coverage.mjs --self-test` at this head, `tests/entities.py` and the full gate: not run by this reviewer. pending-ci: gate
