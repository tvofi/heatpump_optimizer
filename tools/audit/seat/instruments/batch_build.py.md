# `batch_build.py`

- `batch_build.py` — plans, builds and checks a batch of reviewed heads where
  that takes no judgement. When: a batch is due, or a built one is handed on.
  `plan` takes every head whose item's newest verdict is a merge, that is not
  in the base and in no other batch, tries the merges in memory with this
  repository's merge drivers, and prints the largest set that joins without a
  conflict (`MEMBER`) and what each other head collides with, by file and
  member, or waits for (`LEFT`). It prints the roster it read (`ROSTER`).
  Before a round's roster is on main, give
  `--roster-ref origin/handoff/audit-r<N>-roster`: without it an older round's
  roster, or one that knows no candidate, is refused. A member marked `no roster group found` may be
  a closed pull request's: decide it, then name the heads. `--member SHA[=NAME]` names the heads instead;
  `--keep-colliding` leaves none of them out, for a build a seat resolves.
  `build --plan FILE`, on a branch at the plan's base, makes one merge per
  member with its head, roster group (`Group: <group>` when known) and verdict
  in the message. At a conflict it exits 3
  with both sides' hunks and verdicts and resolves nothing: commit the
  resolution, run the same command again. `check` reads the joined head:
  every member in it with its verdict; each commit of the batch's own as
  `MECHANICAL` (the machine makes the same merge), `REVIEWED by <ref>` or
  `NEEDS-REVIEW`, an edit inside a clean merge included. A verdict judges its
  item's own change, so a commit that stands on a member is cleared only by the
  verdict on the join: name its item with `--join` (`batch-b` of
  `probe/pre-batch-b-<sha8>`), once for each joined batch inside. `UNLISTED`
  names a reviewed head that is neither a member nor the join. For a batch
  already in main give `--main <base>`. It also prints the budget rows
  several members moved; the scripts by box; the box plan, one real start of
  Home Assistant in it (`--box-plan FILE`, held against the box script's own
  required steps with `--whole FILE`); the body's member table (including each
  member's roster group), and with
  `--body FILE` whether the body names every head, roster group and verdict.
  Refusal: a member without a merge verdict on that very head, or with
  evidence that names another; a member missing from the head; committed
  conflict markers. A `check` that passes says nothing about a `NEEDS-REVIEW`
  line: a reviewer owes that commit. It runs none of the jobs it lists.
  An uninstalled merge driver, an unclean checkout for `build` or an open
  merge exits 2. Reads refs only; pushes nothing.
  Round 13 routing (`tools/ci/prelude.py`): `plan` partitions candidates into
  Track A (coverage stood down) vs Track B (production, `.github/`, `tests/`,
  `tools/coverage/`), refusing cross-track mixing unless `--track A|B` or
  `--allow-mixed` is passed; auto-excludes Track S heads (`*_budgets.json` cap
  raises, `.github/CODEOWNERS` paths, `tests/golden/*claimed_drift.txt`) with
  `SERIAL <sha> <reason>`; and enforces `--max-prod-files` (default `45`) and
  `--max-prod-loc` (default `3500`) on Track B plans. `check --body FILE`
  refuses omitted constituent closing references (`Fixes #<N>` / `Closes #<N>`)
  from the active roster (`fixes`/`issues`) and member `handoff-body/*` refs;
  on Track B heads, `check` also enforces `tests/mutation_table.py --scope
  changed --base <base> --max 0` unless `--skip-mutation-gate` is given for
  offline unit tests.
  `--self-test` (`batch_build_selftest.py`) drives each in throwaway repositories.
