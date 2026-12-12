# `corpus_mirror.py`

- `corpus_mirror.py` — reads every published source of the repository once
  into `<private root>/corpus/` for an owner-only dimension's seats, which
  call nothing themselves. Its scope is the present published state, no
  GitHub history (owner order, 2026-12-09): main's tip, one depth-1 fetch, into
  a bare mirror, open issues and pull requests with their
  comments, reviews and review comments as stored pages and GraphQL batches,
  releases and their assets, the published site, the open alert lists,
  labels and milestones. Workflow runs, logs, check runs and artifacts
  are not read. Started by
  `owner_only.py launch`; by hand:

        python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3 [--own-identity] [--only S2,S3,S4,S5] 3< <token file>
        python3 -I tools/audit/seat/corpus_mirror.py cost --private-root <dir>

  - **The read budget is `gh_read.py`'s**, its constants `BATCH`, `MIN_GAP_S`,
    `FLOOR_SHARED` and `FLOOR_OWN`: one serial stream, a `rate_limit` read
    before every batch, and a batch only while core and graphql keep the
    floor. Below it, or on a rate-limit answer, it writes its cursor, prints
    `paused` and exits 0; the next run resumes there. Every page is cached
    with its ETag and re-read with `If-None-Match`. It issues no search and no
    write, or stops.
  - **The scope** (owner order, 2026-12-09) is the only one; there is no
    window. S2 is one `git fetch --depth=1` of main, with no other ref,
    no `ls-remote` and no force-push activity list, then `git gc --prune=now`, so an
    earlier pass's tip keeps no object. S3 lists `issues?state=open` and asks GraphQL,
    per batch of open items, for their comments, reviews and review comments;
    a new pass asks every batch again, as GraphQL serves no ETag. S4 reads
    releases (a zip asset is extracted, not stored whole; one no longer listed is dropped
    with its files, and only after a releases list read whole: a failed list drops none), the site, the open alert lists,
    labels and milestones, and the wiki at depth 1, pruned as S2 is. S5 reads nothing.
    Each source carries one `current state:` not_reached line naming what the scope
    leaves out and its enumerator. A cursor written under the old window
    (no `scope` key) starts a new pass on a cleared corpus, printing one line
    that says so; a list that shrank counts no stored page past its end.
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
  the floor, hostile and unreadable archives, the
  re-read of a unit that answered an error or that this host failed on, the
  scope (a closed issue and a past run are not read, one depth-1 fetch of
  main, open alerts, one `current state:` line per source, an old-window
  cursor cleared with one line, a shrunk list, every open item asked again),
  and one
  mutant per predicate.
