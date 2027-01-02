# `roster_edit.py`

- `roster_edit.py` — the safe roster edit: every op loads the whole roster,
  validates, and dumps with the file's own formatting; ops `set-stage`
  (with `--at-sha`), `wire-issue [--field fixes|issues]`, `unwire-issue <group> <N> [--field
  fixes|issues]` (refuses an absent N), `append-group`, `edit-brief`,
  `append-carry`, `drop-carry <group> <index|--match TEXT>` (0-based index,
  or the one entry containing TEXT; the last drop leaves `"carry": []`, the
  key kept), `set-size <group> <size> [--cite <ref>@<sha>]` (size must be in
  the durations model; old size and cite go to `resume.note`),
  `set-files <group> [--add <path>...] [--set-files <p,p|->] [--set-hot <p,p|->]
  [--set-new <p,p|->] [--cite <ref>@<sha>]` (a new path must be in the tree at
  origin/main or at the cited sha, unless `--set-new` lists it as still to be
  written, which is what `brief_lint.mjs` asks of a path the tree lacks; a hot token a basename of the group's files or a known hot token;
  a value already held writes nothing),
  `set-after <group> <G1,G2,...|->` (replaces the after-edges whole, `-` for
  none), `set-source <group> <outside|->` (a word of `roster_lib.SOURCES`, or
  `-` to drop the key; queue-only, like `set-after`; the plan's top tier reads
  `outside` through `roster_lib.is_outside`), `set-field <group> <field> <value>`
  (the P268 mapping fields, and the convergence record `loop_ledger.py` reads:
  `found_by`, `owned_by`, `caused_by`, `family`, `cm_kind`, `parent`,
  `follows`, each refused outside `roster_lib.convergence_why`'s vocabulary),
  and `set-resume <group> --field
  <stage|commit|branch|last_step|next_step|note>` for the resume free-text
  fields a session restarts from. When: any roster change — never a string
  splice, which unbalanced the file twice. Refusals: the lint gate (run from
  a fresh origin/main checkout — a stale `--lint-cwd` is refused itself), an
  unknown group, a duplicate issue or carry, for `set-after` an unknown
  after-group, a self-edge, a repeated edge and a cycle in the resulting
  after-graph, for `drop-carry` an absent carry, an out-of-range index, no
  match and an ambiguous match, and for `set-resume` an empty
  value on the non-null fields (`stage`, `branch`) or a non-sha on
  `--field commit`, `--field stage absorbed` (`set-stage --into` does that, and
  refuses a host that does not wait for what the absorbed group waits for); an empty value on a nullable field clears it to null.
  `--roster-ref` defaults to `main` and `--branch` to the round's
  `handoff/audit-r<N>-roster`, never main itself; `--roster-path` overrides
  the newest roster.
  A no-op edit reproduces the roster's bytes exactly and reports `no change`
  instead of an empty commit — the round-trip the self-test pins, because a
  dump that misses the file's formatting rewrites all 7503 lines on any edit.
  The edit is committed in a detached worktree and pushed as
  `<sha>:refs/heads/<branch>`, never by a local branch name another run of
  the same `--checkout` can reset. A push lost to a rival re-applies the op
  on the new tip, at most `PUSH_ATTEMPTS` times, then refuses with rc 2; a
  `--worktree` whose HEAD is on no origin ref is not reused.

  Lane: `wire-issue`, `unwire-issue`, `edit-brief`, `append-carry`, `set-after` and
  `drop-carry` refuse a caller without `HPO_ROSTER_LANE=queue-runner` in its
  environment (`lane_refusal`), which `roster_queue.py` sets, naming the runner and
  the group before anything is read or written. `set-stage`, `append-group`,
  `set-resume` and `mark-carry` stay directly callable. Setting the variable by
  hand forges the lane and is out of scope.

## The done check at the push

Every write of a roster from round 13 on re-derives each `done` stage (`roster_lib.derive_done`) before the commit: an unproven one is written `carries-open` and printed with its reason. A clone that is shallow or has no `origin/main` refuses the write instead. `record-commit <group> <sha>` and `mark-carry` over a mark that does not prove its group, because its sha is not on main or is on main but touches none of the group's `files`, are the repairs (`roster_lib.py.md`).
