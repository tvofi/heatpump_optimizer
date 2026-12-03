R11-OWNER-LEGAL-RISK: the owner asked for a liability and legal-risk review of the repository's user-facing texts, with every gap fixed, and for the project to be presented as an experimental hobby project. Text only: no production code, no string, no workflow. `LICENSE` is unchanged.

Gaps fixed, each with where it was read:

1. **No experimental-hobby statement anywhere.** One wording now opens `README.md` (a warning block under the badges), `README.md#disclaimer`, `DISCLAIMER.md`, the hero and footer of `docs/index.html` (quoted from `DISCLAIMER.md` by `data-src`) and its meta description, and the shared footer `tools/site/build_docs.mjs` renders. `SECURITY.md` said "The supported line is the latest tag", which contradicted "no support obligation"; it now says fixes land only on top of the latest tag and promises no response time.
2. **The README's disclaimer was its second-last section.** The warning block at the top states no warranty, own risk and not a safety device, and links `DISCLAIMER.md`; the summary section now carries the liability exclusion.
3. **"guaranteed", "safe", "mold-safe" and "supported" were unqualified** in `README.md`, `docs/configuration.md`, `docs/how-it-works.md` and the setup strings. `DISCLAIMER.md` and the README summary now say what the words mean. The words stay: they are pinned to `strings.json` and quoted by the product page.
4. **Guards a user could rely on were not disclaimed by name.** `DISCLAIMER.md`: frost hold, comfort floor, mold guard, peak guard and main-fuse advisor are planning aids; the fuse and peak guards are not overcurrent protection.
5. **Hot-water storage temperature and scalding were not addressed.** `DISCLAIMER.md`: new paragraph.
6. **Installer-commissioned settings and professional advice.** `DISCLAIMER.md`: two sentences.
7. **Non-affiliation list incomplete, absent from the README.** `DISCLAIMER.md` names every third party the documentation names and adds a trademark sentence; the README summary carries a short form.
8. **Nothing said a donation buys nothing.** `DISCLAIMER.md` and the README summary. The links are kept.
9. **No privacy statement.** `README.md#data-and-privacy`, read off the integration's outbound calls (`config_flow.py`, `price_model.py`, `open_meteo.py`), `notifier.py` and `diagnostics.py`'s `TO_REDACT`.
10. **No inbound licence for contributions.** `docs/CONTRIBUTING.md`: a contribution comes in under the MIT licence. This changes what a contributor must do, so it waits on the owner's approving review.
11. **`NOTICE` listed no third-party component.** It now names the two OFL fonts under `docs/site/fonts/`, the vendored markdown-it and the Mermaid bundle the site build serves. `docs/site/fonts/OFL-SourceSans3.txt` does not carry the font's copyright statement; `NOTICE` now does.

## Head

74fd3df0fc2320bb6e6a2b6ecff7fff48de059e2, cut from origin/main 2bccf085c1.

## Mutation proof

n/a: no production line and no check changes. The one pin the diff has to satisfy was seen red: with the hero note's link text inside the `data-src` element, `tests/doc_claims.py` failed `every data-src claim is in its section of the reader documents` naming `'read the disclaimer'`; moved under `data-copy`, it passes.

## Null control

`tests/doc_claims.py` at the merge base passes without the new text; the product page's new quotes are refused by that same check when `DISCLAIMER.md` does not carry them, which is how the red above arose.

## Figures

none

The diff also carries `dev/audit/rounds/round4/D6/claims.json` and `claims.md`, re-emitted by `dev/audit/rounds/round4/D6/claims.py`: `tests/harness_headers.py` refused the head (`the executed harnesses leave their committed output byte-identical`) until its relative-link count over `README.md` and `docs/*.md` was re-recorded.

## Red checks

none

## Forward-carry

- The installed copy carries no licence text: `.github/workflows/release.yml` step "Build the integration ZIP" archives `custom_components/heatpump_optimizer` alone, and `LICENSE` and `NOTICE` are at the root. Copies inside the folder were tried and withdrawn: `tests/closure.py selftest` refuses an `INERT` path under `custom_components/` (three shrink pins red, green at the merge base), so they need a measured closure. Proposed group R11-OWNER-LEGAL-PACKAGING, pending the orchestrator's dispatch. Carry: R11-OWNER-LEGAL-PACKAGING
- `.github/workflows/pages.yml` copies Mermaid's minified bundle into the site with no licence file beside it. Proposed group R11-OWNER-LEGAL-PACKAGING, pending the orchestrator's dispatch. Carry: R11-OWNER-LEGAL-PACKAGING
- The first setup screen (`strings.json`, config step `user`) shows no notice; the legionella help texts state health facts in the product's voice; the hot-water strings say "guarantees". Proposed group R11-OWNER-LEGAL-STRINGS, pending the orchestrator's dispatch. Carry: R11-OWNER-LEGAL-STRINGS
- HACS and the Marketplace show the GitHub repository description, which no tracked file sets; setting it is a repository setting, pending the owner's ruling. Carry: dismissed: owner repository setting, raised with the owner directly

## Friction

none
