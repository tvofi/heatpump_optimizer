R11-OWNER-LEGAL-PACKAGING (owner order 2026-12-03). The installed copy now carries the licence text, and the Pages site carries mermaid's. `release.yml` step "Build the integration ZIP" adds the root `LICENSE` and `NOTICE`, read from `${GITHUB_SHA}`, at the archive root beside `manifest.json`. Step "Check the integration ZIP" refuses a ZIP missing either. `pages.yml` step "Render the documentation sub-pages" copies `tools/site/node_modules/mermaid/LICENSE` to `_site/site/mermaid/LICENSE`; a package without one fails the `cp` under `set -e`, and so the run.

Route: copies inside `custom_components/` were refused by `tests/closure.py selftest` (r11-owner-legal-risk, items 5600af67). Adding the files at build time keeps one copy of each licence in the tree, with no closure entry. `mermaid@12.3.0`'s tarball holds `LICENSE`: `npm pack mermaid@12.3.0 --dry-run --json` lists `LICENSE` and `dist/mermaid.min.js`.

## Head

a0eaf66d270a96cdf916609a43be148cc3760792, measured against origin/main fe7c7b1689a04af32e960d6a7f3dd0c1ecf8efa8 at 2026-12-03T16:30Z.

## Mutation proof

`mutant_run.py --list --diff $(git merge-base origin/main HEAD)...HEAD` draws nothing (the production lines are YAML), so each mutant was applied by hand to a copy of the workflow. Each copy was then run through the head's own `_rel_zip_defects` and `_pg_render_defects` from `tests/entities.py`:
- M1, the check's predicate `if legal not in names:` -> `if False:`: red, "the check step passes a ZIP without LICENSE", "... without NOTICE".
- M2, the build's `zip -q -X` line deleted: red, "the ZIP does not carry the root LICENSE at its root", "... NOTICE ...", and "the check step refuses a correct ZIP".
- M3, pages.yml's `cp .../mermaid/LICENSE` line deleted: red, "with the package's LICENSE: rc=0, the site holds LICENSE=False beside the bundle" and "a package without a LICENSE is published (rc=0)".

## Null control

The same two functions over origin/main's `release.yml` and `pages.yml` (`git show origin/main:<path>`) return the defects: the ZIP carries neither LICENSE nor NOTICE, and the check passes a ZIP without each. The site holds no LICENSE beside the bundle, and a package without one is published, rc=0. At the head both return none. In-tree null controls: the release check rebuilds the good ZIP without each licence file and requires the check step to refuse it. The Pages check re-runs the render step with its licence line removed and requires both defects.

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run`: tests/doc_claims.py, tests/entities.py, tests/harness_headers.py.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: rc 0 at the head. `tests/doc_claims.py`: rc 0. At the first commit it was rc 1, refused by the comment ratchet (long units 405 -> 406), and the comments were split. `tests/harness_headers.py`: rc 0. `tests/structure.py`: rc 0.

## Red checks

none

## Forward-carry

none

## Friction

none
