| scenario | tree | n | CPU ms | ratio to reference | evals | batches | rows | ms/batch | batch ms | rest ms |
|---|---|---|---|---|---|---|---|---|---|---|
| shoulder/1z/space | old | 20 | 544 | 19.8 | 536 | 260 | 25036 | 1.468 | 382 | 163 |
| shoulder/1z/space | head | 20 | 1136 | 41.7 | 910 | 435 | 41051 | 2.090 | 909 | 227 |
| shoulder/1z/space | new | 20 | 904 | 32.4 | 910 | 435 | 41051 | 1.564 | 681 | 225 |
| flat/1z/dhw | old | 16 | 934 | 35.3 | 850 | 410 | 39588 | 1.430 | 586 | 348 |
| flat/1z/dhw | head | 16 | 1456 | 53.8 | 1038 | 522 | 48244 | 2.107 | 1100 | 361 |
| flat/1z/dhw | new | 16 | 1208 | 43.0 | 1038 | 522 | 48244 | 1.609 | 840 | 370 |
