# `cloud_dispatch.py`

- `cloud_dispatch.py` — renders the whole cloud-runner trigger payload
  (`job_config.ccr`: `environment_id`, `session_context` with `allowed_tools`,
  `model` and `sources`, and one user-message event) for a `reviewer`,
  `fixer` or `probe` seat from the PR, the 40-hex head, the bus nonce and an
  optional brief file. The environment id, model and repository come from a
  flag, an overlay JSON (`--overlay` / `$HPO_CLOUD_OVERLAY`) or `HPO_CLOUD_*`,
  never from the tree. `--role R --group G --model M` is the one-call path
  (`dispatch_group()` for a host such as the beat): the brief, topic and
  repository come from the roster at `--roster-ref` (the brief is the group's
  brief, then `After:` its predecessors, then each carry verbatim as
  `Carry <i>:`, `<i>` its 0-based roster index; default the round's roster
  branch, `roster_lib.default_roster_ref`); the head is `--head`, else
  `origin/main`'s tip, never the roster ref's (a reviewer must pass its PR
  head); a `--model` outside the family the roster rules for the role (the
  group's `model.fixer` / `model.reviewer`, else `fixerModel` /
  `reviewerModel`) refuses in one line, and a role it rules nothing for passes;
  the environment is the overlay / `HPO_CLOUD_ENV_ID`; a flag it does
  not consume (`--topic`, `--brief`, `--repo`, `--env-id`, `--design`, `--out`,
  `--publish`) refuses; it renders through the same `publish_seat` as the flag
  path's `--publish` (the payload is that path's byte for byte), publishes
  PAYLOAD.json and PROMPT.md on origin as `dispatch/<role>-<topic>`
  (fast-forwarded, an identical tree adds nothing, a render refusal pushes
  nothing) and prints that ref name, the one line a standing trigger is fired
  with. A published payload's event is a stub, not the prompt (the runner
  echoes the event into the orchestrator): the role's block, then the seat line,
  and PROMPT.md at the commit that holds it, pinned by SHA and never
  by the moving ref (PROMPT.md is committed alone, PAYLOAD.json on top; it holds
  the seat's own text below the marker, its first line the keyed seat line);
  `--publish`
  on the flag path publishes to `dispatch/<role>-<topic>`, else
  `dispatch/<role>-rev-<PR>`, the same way; `dev/audit/harnesses/r10_flow_dispatch_mutants.py`
  re-runs its mutants. When: dispatching a seat to the cloud runner;
  paste the printed JSON as the trigger update, or fire the standing trigger
  with the printed ref. The measured shape of a cloud seat:
  every trigger update resends the full ccr and then `run`s it, never a
  patch; the brief is snapshotted at `run`, so it is inlined at render time
  (into the event, or into PROMPT.md at the pinned commit), an edit afterwards
  reaches no running seat, and overlapping runs are fine;
  the toolchain (`PATH` with `/opt/hpo/venv-ci/bin`,
  `HPO_TYPING_PYTHON`, `OPENBLAS_CORETYPE`) comes from the environment's
  variables, not from a profile the seat sources, so the prompt says only
  that it is on `PATH`, and the setup line runs `cloud-setup.sh --check`
  and stops the seat on its REFUSE; the seat starts off `main` in a shallow clone
  (`git fetch --unshallow --tags origin` first); the return signal is a
  pushed ref: `probe/rev-<pr>-<nonce first 8>` for a reviewer (see
  `cloud_relay.sh`: a cloud reviewer never runs `bus.sh`, whose dispatch record
  lives on the orchestrator's machine and refuses "unknown nonce" anywhere
  else, and a seat may not write a record it did not mint), `handoff/<topic>`
  plus `handoff-body/<topic>` for a fixer (which pushes each verified step,
  fast-forward only, to `handoff-wip/<topic>`, a prefix neither
  `cloud_relay.sh`'s handoff arm nor `bus.sh orphans` lists, hands off at its
  first clean `prepr.sh` head, merges `origin/main` and reruns only when
  `git merge-tree --write-tree origin/main HEAD` conflicts (tvofi, 2026-11-07),
  and deletes the step
  ref once `body_push.sh` succeeds; a seat that dies leaves that one ref),
  `handoff-body/<topic>` for a probe; a fixer or probe pins the noreply seat
  identity before its first commit,
  and a return push carries only the seat's own result tokens: a push
  carrying system-file dumps is refused; the session is reachable one way,
  by `SendMessage` to it, and nothing comes back on that channel. Refusal: a
  head that is not 40 lowercase hex, a reviewer without a nonce or `--pr`, a
  fixer or probe without `--topic`, a missing environment id, model or
  repository, and any home-directory path in the rendered text
  (`ref_privacy.HOME_DIR`, brief included). `--self-test` grades each
  refusal against a rendering that passes, offline.
  Two measured traps when driving the runner: an update and a run fired in
  parallel start the run on the PREVIOUS config, so a launch is update, wait
  for it, then run, sequentially; and a `BASH_ENV` in the environment's
  variables, which no seat's Bash call reads, runs the profile ahead of every
  nested bash: a profile that overwrote a caller's variable reached each
  test's child (a stub's `PATH`, #2835; `RUNNER_TEMP`, three
  `tests/entities.py` checks, `dev/audit/rca/R10-RCA-CLOUD-ENTITIES-ENV.md`).
  Until a session's setup script writes the profile that sets nothing a caller
  set, a cloud seat runs `tests/entities.py` with `env -u BASH_ENV`.

The prompt cache (R11-PROMPT-CACHE, tvofi 2026-12-09): a cached prefix is shared
only while the request text is byte-identical from its start, so every event, whole
prompt or stub, opens with `_role_block(role)`, which reads no seat input: the
footer ban, the setup line with the seat identity and the `role_pack.py` pack read
first, the role file, the role's standing lines, then the `SEAT_MARKER` line; the
seat line with its key, PR, head, nonce, topic and the brief or its pointer follow.
Two seats of one role whose checkouts are at one main sha therefore share the event
and the pack they render. `--self-test` checks that two seats of every role share
every byte through the marker and first differ in the seat line, and that editing
one role's constant line moves the prefix of every seat of that role and of no other.
`dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>` prints the shared
prefix of two reviewers and two fixers at any revision. **A fire batch goes out
within the cache lifetime of its first fire**: the seats of one role are fired back to
back, all within 5 min of the first (the cache lifetime `WAIT_LINE` stays under), so
each later seat reads the block and the pack from the cache the first fire wrote; the
pacer admits `FIRES_PER_WINDOW` fires at once and so never spreads a batch, and a
batch larger than that is held by the pacer and starts a new cache lifetime.

Design roles (decision 0014): `--role designer` and `--role design-reviewer`
take the roster group id as the topic (`dispatch/designer-<group>`,
`dispatch/design-reviewer-<group>`); L and XL groups are accepted, as are smaller groups given `--design-requested <handoff-wip ref>` whose `BLOCKED.md` carries a `Design departure:` line. The
designer may push only `design/<group>` (through `bus.sh push-design`) and
opens no pull request; the design reviewer may push only
`design-verdict/<group>` and is pinned to the `design/<group>` tip read from
origin at the dispatch (`--design` on the flag path). Each role's text says so.
A designer payload pins the latest `design-verdict/<group>` commit and its first line when that ref exists.
A `fixer` dispatch for an L or XL group is refused unless
`design-verdict/<group>` reads `Design review: approve <sha>` at the current
design tip, or `--design-exempt <reason>` names an approved design, pre-study
or prototype already on record. The tick board's `DESIGN OWED:` line lists the
groups whose designer is due. A fixer dispatched on an approved design is given
it in one generated line, `Approved design (decision 0014): design.md at <sha>,
the design/<group> tip`, with the fetch command; a design-exempt dispatch gets none.
`--role reviewer --topic <t> --head <handoff tip>` with no `--pr` renders a reviewer at the
handoff: it reads `handoff-body/<t>`, renders no packet, waits on no CI and returns
`probe/revt-<t>-<nonce8>` (subject `verdict <t> <head>`). With `--group`, an omitted `--model`
is read from the roster (`model.<role>`, `<role>Model`) and the field is printed;
`--carry-only` and `--record-pr` run a reviewer on sonnet. A fixer's brief ends with the live
consumer groups (the only valid `Carry:` targets) and the group's `enumeration` command,
from `roster_lib.brief_lines`.
A `fixer` for a group holding more than five pending carries (`roster_lib.pending_carries`)
is refused, and the refusal prints the split: index-ordered fives, a remainder of one or two
folded into the last part. `--part <k>` dispatches part k under topic `<topic>-p<k>` (k over 1)
with one generated line naming its carries; dispatch each part at the previous part's handoff.
The split is by carry index and an approved design's parts are by seam, so a part's design
line adds that the design's parts are not the part line's: the part line is what the seat
builds, in the shape the design gives it.
Every reviewer stop path, a setup refusal and a bounded CI wait included, pushes a verdict to
its probe ref and reads it back.

The fire pacer (R11-CI-RATE-BUDGET): every mint, `--group` and the flag path's
`--publish`, reads `gh api rate_limit` once (free; `gh_read.budget`) and refuses
in one `PACED:` line, naming core remaining, the floor and the reset UTC, when
core remaining is below `core_floor(limit)`: the refusers' 20 % of the limit,
the train's reserve over one window (`TRAIN_RESERVE_CALLS`) and
`FIRES_PER_WINDOW` seats' start-up cost (`SEAT_CORE_CALLS`); the derivation of
each is beside the constant. An unreadable answer is below the floor
(`gh_read.below_floor`). It also refuses while `$HPO_STATE_DIR/cloud_fires.log`
holds `FIRES_PER_WINDOW` fires younger than `PACE_WINDOW_S`; with no
`HPO_STATE_DIR` (a cloud seat) the window is said on stderr and not refused on.
The orchestrator fires the trigger outside the tree, so it runs, immediately
before each fire:

    python3 -I tools/audit/seat/cloud_dispatch.py pace --record dispatch/<role>-<topic>

exit 0 `pace: fire <UTC>` with the fire's `<epoch> <label>` line appended to the
log (fire now), or exit 3 `pace: hold: <why>; earliest fire <UTC>` with nothing
written (fire at or after that time, and run `pace` again first). Without
`--record` it only reads. `--self-test` drives the floor, the window and both
exits against a stubbed `rate_limit`, offline.
