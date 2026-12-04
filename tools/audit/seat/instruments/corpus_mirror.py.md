# `corpus_mirror.py`

- `corpus_mirror.py` — reads every published source of the repository once
  into `<private root>/corpus/` for an owner-only dimension's seats, which
  call nothing themselves: refs and history into a bare mirror, GitHub's text
  as stored pages and GraphQL batches, releases, the published site, alert
  lists, and each workflow run's logs, check runs and artifacts. Started by
  `owner_only.py launch`; by hand:

        python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3 [--own-identity] [--only S2,S3,S4,S5] [--since <ISO UTC> | --full] 3< <token file>
        python3 -I tools/audit/seat/corpus_mirror.py cost --private-root <dir>

  - **The read budget is `gh_read.py`'s**, its constants `BATCH`, `MIN_GAP_S`,
    `FLOOR_SHARED` and `FLOOR_OWN`: one serial stream, a `rate_limit` read
    before every batch, and a batch only while core and graphql keep the
    floor. Below it, or on a rate-limit answer, it writes its cursor, prints
    `paused` and exits 0; the next run resumes there. Every page is cached
    with its ETag and re-read with `If-None-Match`. It issues no search and no
    write, or stops.
  - **The window** (owner order, 2026-12-04): by default a pass reads S3, S4's
    releases and S5 from the last `WINDOW_DAYS` (30) days before it starts;
    `--since` names the cutoff, `--full` reads every row. S3's issue and
    comment lists ask `since=`, so GraphQL reads only the window's issues and
    pull requests; the newest-first issue events list stops after its first
    page ending before the cutoff. S5 asks `created=>=`, reads artifacts of
    the window's runs only, and inside the window skips the logs and check
    runs of a successful run (`SUCCESS_SCOPE`). S2, the site, the plan page
    and the alert lists are read whole. Each skip is a `window:` not_reached
    line per source (and per skipped kind) naming the cutoff and an
    enumerator. The cursor keeps the window and its cutoff: a resume keeps
    them; a run under another window resumes nothing, starts a new pass and
    prints `nothing is resumed`.
  - **GraphQL is paced by cost.** Each query asks `rateLimit{cost remaining
    limit resetAt}`; after one of cost c the next waits c*3600/limit s (at
    most the hourly limit an hour). When the last cost would take what
    remains under the floor it sleeps until `resetAt`, and pauses only when
    that is `RESET_WAIT_CAP_S` or more away. `GRAPHQL_BATCH` items per query,
    at most `QUERY_COST_CAP` points by `formula_cost` (GitHub's documented
    formula). A secondary limit naming a `Retry-After` up to
    `SECONDARY_WAIT_CAP_S` is waited out and the query asked once more; a
    longer one, a second one, or a spent bucket pauses. REST is unchanged.
  - **`MANIFEST.json`** holds each source's denominator (enumerator,
    universe, examined, not_reached with a reason) and the scan's state. A
    ref namespace outside heads, tags and pull is a `not_reached` line and a
    non-zero exit. An archive that traverses, links, passes a size or
    ratio cap, names its own directory as a file, holds a path that is both
    a file and a directory, a name past the length cap, or a member that
    cannot be read, is refused whole, in `refused.json`. Whatever reading
    an archive's bytes raises is the archive's (`read_archive`); whatever
    this host's file system raises is this host's, is no answer, and is
    never a refusal (`Mirror.each`). A per-item read that answers an
    error, or that this host failed on, is `not_reached` in its pass and
    is read again by the next; a kept answer that is not `ok` (gone,
    refused) is `not_reached` in every pass and read once.
  - `cost` prints the scan's own calls per bucket and the GraphQL costs the
    API answered (last, max); `gh_calls.py --top --since <scan start>`
    prints the shim's.
  - Not yet run against GitHub: the self-test stubs `gh`, `git` and HTTPS. An
    endpoint that does not serve what the script expects becomes a
    `not_reached` line, never a dropped row.
  `--self-test`: pause and exact resume under a secondary limit and a spent
  bucket, GraphQL pacing proportional to cost, the sleep to a reset under an
  hour and the pause past it, the one secondary-limit retry, the cost cap,
  the floor, the namespace assertion, hostile and unreadable archives, the
  re-read of a unit that answered an error or that this host failed on, the
  window (an old issue dropped, runs filtered by created date, a successful
  run's logs skipped and counted, artifacts read whatever the conclusion, the
  not_reached line naming the cutoff, `--full` reading everything, no resume
  across windows), and one mutant per predicate.
