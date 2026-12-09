Question: tests / fast (3.14) shard 3/4 is red on `DRIFT confidence_margins: 18 leaves moved` (1e-6 float leaves), and the drift is this diff's under the SkylakeX OpenBLAS kernel only. Which repair is authorised: a `MAY_DRIFT_ALLOWED` entry for `confidence_margins` in `tests/env_drift.py` (owner directive), a name claim accepted as STALE on non-SkylakeX runners, or a cause-level change to `_solve_space`?

Seat fixer-r11-nightly-slow-lane-4183-mut, PR #4183, code head on handoff/r11-nightly-slow-lane-4183-mut.

Refusing command:
  bash tools/audit/seat/cloud-setup.sh --kernels bash <script running `python3 tests/env_drift.py --all 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`, red when `DRIFT confidence_margins` prints>
Last lines:
  DRIFT confidence_margins: 18 leaves moved vs 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe
  cloud-setup kernels: SkylakeX exit 1
  ok    confidence_margins is byte-identical to 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe here   (Haswell, Sandybridge, Nehalem)
  cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on SkylakeX; not run none

Why no repair from this seat:
- A name claim goes STALE (exit 1, stale_is_ours) on Haswell, Sandybridge and Nehalem.
- Unclaimed, it fails on SkylakeX.
- A `shape:` claim excludes value leaves (claim-files.md).
- The #996 tree's step 2 is an issue comment, outside this seat.

Done at this head: the tests / mutation red. The CMP_BOUND site gets a killing check, and three killed_by rows are recorded; see the PR body on handoff-body/r11-nightly-slow-lane-4183-mut.
