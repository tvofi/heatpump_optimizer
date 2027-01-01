INCOMPLETE

Round 2. One certain block, published at once; the gate, the mutants and the other points follow. The verdict will be `request_changes c858fbcd068bab17e868144367ff993ae87b0d10 class-open`.

**F1 is open in a second shape: a v12.0.0 zone-group record learned from daily zone use alone is still read in the wrong unit.** `emitter_learning.py`, `_old_law` and its call in `_load_learner`. The law is taken at `excess_sum / excess_weight`, and only a closed store window adds to those. v12.0.0 counts day samples without one, so such a record has 0 there, `_old_law` returns 1 and nothing is converted. Without a heat meter the store window is dropped while the pump runs (`_skip_unmetered_store`), so a house whose pump runs without a stop writes it. Through a coordinator's own `_load_folds` (`rev2_days_load.py`), modelled over true heat, water 30 degC:

| days per group, truth | v12.0.0 | f47d9c04 | c858fbcd |
|---|---|---|---|
| 10, as the nameplate | 0.163 | 1.340 | 1.340 |
| 100, as the nameplate | 0.483 | 1.422 | 1.422 |
| 10, half of it | 0.389 | 1.475 | 1.475 |
| 100, half of it | 0.948 | 1.440 | 1.440 |
Carry: R13-HOTFIX-LIVE-1
