# deeplink-mutants-61

Decision: whether the repaired driver at d678adf5 (#4935) still kills the 61 plants whose anchor moved, by the same check as main's.

One commit and half per box; haiku. In a full checkout of tvofi/heatpump_optimizer with node and the CI python on PATH, this ref unpacked to `$P` outside the checkout, fetch the commit first:

- `bash $P/dl_all.sh "$PWD" 959b258ff49d out-main0 0`
- `bash $P/dl_all.sh "$PWD" 959b258ff49d out-main1 1`
- `bash $P/dl_all.sh "$PWD" d678adf52766be84630b83d237a4728b8d0cb50c out-head0 0`
- `bash $P/dl_all.sh "$PWD" d678adf52766be84630b83d237a4728b8d0cb50c out-head1 1`

The script first runs the card test unmutated and stops with `SETUP-REFUSED` if that is red: publish that at once. Then about 30 runs a box, four at a time, 75 to 150 s each. Push `kills?.jsonl` each time a new line appears (look every two minutes), and whole at the end with `self-test.txt`, `run*.txt`, `clean.txt` and the console text. It judges nothing.
