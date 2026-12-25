# ciproxy-d2-abl-bldrows: D2 build box `bldrows`

Head: f045e4eff1daf2c15d5979ea0f080c272dcffd20 (detached)
Command (from the repository root, one run): `bash d2_late/run.sh abl python3 TIS 2 new@b9807ffb9180655f475761cf8d2da13d4334c25f r0@b9807ffb9180655f475761cf8d2da13d4334c25f main`
Exit code: 1
Python 3.14.7, numpy 2.5.5

## Result

The run stopped with exit 1 and printed no traceback or error line in its log (`d2_late/out/run.log`, paths replaced). The log ends after the `I 901` rows lines and the `RC=1` marker. Which stage returned 1 was not determined: the stage-level scripts write only their own outputs, and the run was not repeated, as the brief allows one run only.

Output present in `d2_late/out`: `abl-new@b9807ffb9180655f475761cf8d2da13d4334c25f.txt`, `rows-base.jsonl`, `rows-main.jsonl`, `rows-new.jsonl`, `rows-r0.jsonl`.

Not produced: the `abl-<N>.txt` for the other arms, and the `table` output, which the run writes only after its last stage.

The build therefore does not yet hold the rows for the combi-store repair decision. Whether the build holds the rows is not decided by this box.

VERDICT: FAIL
