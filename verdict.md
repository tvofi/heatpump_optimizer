Fix review: merge ea9f52cb1c7e313eb499221595ceb0de757918df

Scope: the delta from ad4e0112e61e90985185ad0ee8f0bc5923ad07df (10 files, +36/-15), which I had blocked, against its four asked repairs, plus the Danish, Finnish and Norwegian texts of the whole change. The rest of the diff was read for the blocked verdict and is unchanged.

## The repairs

| Asked | At this head |
|---|---|
| `quick_setup._shown` shared its name with a test function | renamed `_configure_baseline`; `python3 tests/closure.py no-copies` rc 0 |
| Quick setup switched off a running wood furnace that was never answered | `suggested_answers` takes the furnace from `wood_fuel.wood_furnace_on`. My case `ev/wf.py`: tank probe stored, furnace never answered, area changed: the page shows the furnace on and it still runs after saving. Stored on: still runs. Tank volume alone, or nothing stored: off before and after. Three new cases in `tests/config_flow_steps.py`, and the furnace is now compared in every case there |
| No way named to take a newer row of the same DSO product | one sentence in all six languages and in `docs/configuration.md`, naming the option by the label each language's list shows; a new check walks none, save, product again |
| The body names both release-note items | not yet, see note 1 |

- `ev/qsx.py`, stored settings against changes on the Quick setup page: 13824 cases, no counterexample.
- Danish, Finnish and Norwegian: the price pages, the comfort and buffer-tank help, the DSO help and the frequency error say what the English says.

## Not run here

pending-ci: gate. Not run at this head: `tests/config_flow_steps.py` (1278 checks passed at cf89928abad4), `tests/structure.py`, `tests/entities.py`, `tests/features.py`, `tests/doc_claims.py`, `tests/card.mjs`, the mutation job.

## Notes, none blocks

1. The published body is still the one for ad4e0112e61e. Before the pull request opens it needs this head, and two items for the release notes: a chosen DSO product no longer rewrites its values on every save, and an entry whose lowest compressor frequency is equal to or above its highest is refused at the next save of that page. Carry: dismissed: the body, renewed at the opening
2. #3783 is not claimed by the change and was not measured here. Carry: dismissed: outside this change
