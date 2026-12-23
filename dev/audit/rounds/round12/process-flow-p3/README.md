# Process view, part 3: rendered evidence

Synthetic data only. `HPO_PROCESS_MATRIX_OUT=<dir> node tests/card_browser.mjs`
writes the sheets and `manifest.json`; the row ids are that file's `ROWS`.

| file | shows |
|---|---|
| `sheet_<theme>_<width>.jpg` | every matrix row and state after the change, at 1280 and 375 px |
| `before-after_<theme>_<width>.jpg` | main (top row) and this change (bottom row) on M14 separate tanks with wood, M23 combi tank, M05 no hot water |
| `candidates.jpg` | the two candidate directions on the same three setups: filled vessels (top), instrument (bottom, chosen) |
| `volume-and-unwatched-pump.jpg` | M25: two 750 L tanks, with the circulation pump metered (left) and unwatched (right) |
