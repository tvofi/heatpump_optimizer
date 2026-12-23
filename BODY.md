The `jinja2` environment that renders the notifications blueprint in `tests/entities.py` now states how it escapes. That clears code-scanning alert 85 (`py/jinja2/autoescape-false`, at `tests/entities.py:14955` on `main`), which pull request bodies have to name while it is open.

- The change: `autoescape=select_autoescape(default_for_string=False)`. The messages are plain text and Home Assistant renders them without HTML escaping. The test keeps doing that, and now says so.
- Two lines of `tests/entities.py`. No production file changes.
- Other forms tried: `autoescape=True` and a bare `select_autoescape()` pass as well, but they turn `Mum's <attic>` into `Mum&#39;s &lt;attic&gt;`, which Home Assistant does not do.

## Head

`12a2b8068f2619b927ecb92795606c08ee7ac563`, based on main `6df3e8c1f8f201efe03a0ff954c7e231290290c3`.

## Mutation proof

The change is in the test itself and no production line moves, so no mutant of the integration applies. The forms the block was run with are listed above.

## Null control

With jinja2 3.1.6, every text the block compares is the same as before the change.

## Figures

- The block's 5 checks pass with jinja2 3.1.6, in the author's local run. The CI environment has no `jinja2`, so the block is skipped there.
- That the alert closes is shown by the CodeQL run on this pull request.

## Red checks

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: open on `main` at `tests/entities.py:14955`; this pull request is its fix. No cheaper detector exists here: the alert is CodeQL's own.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
