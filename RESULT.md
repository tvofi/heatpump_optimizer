VERDICT: PASS

# ciproxy-job-special-days-120-d2: result

Decision: whether D2, P14, P10 or v11.1.1 makes any special day worse than the released version.

- Base (main side): ab7f45c2ad693af71ac60614e56cfc76a5e91581
- Head run here: d2 a8e8a5affec7e1242a9c6b999de79f34e189c3b4 (the other heads of the README run on other boxes)
- Probe: refs/heads/probe/job-special-days-120 at 8733f482fea6618b0b366a1ac2b10c40a6af326a (d12_no_worse laid over the checkout; ROWS=extra.json)
- Command: `ROWS=extra.json bash d12_no_worse/many.sh ab7f45c2ad693af71ac60614e56cfc76a5e91581 "d2 a8e8a5affec7e1242a9c6b999de79f34e189c3b4"`
- Processor: Intel Xeon @ 2.10GHz, x86_64, 4 cores
- Time taken: 2 h 5 min wall (started 06:05:49Z, finished 08:11:18Z); solves 2106 s to 4757 s each
- rc: many.sh exit 2 (the head's answer, not a fault, per the brief); the wrapper line reads `=== d2 rc 0`. The command ran through.

## Result of the comparison (compare.txt, 120 rows given)

compare.txt ends `SUM 120 of 120 rows given` and `EXIT 2`. The tail of the file contains rows marked WORSE (for example a valve_upper_direct_slab row, +679.552, spread 618.753) and several LEANS rows. The full words and sums are in d12_no_worse/out-d2/compare.txt in this result ref. Nothing was judged or repaired here.

## Files

- d12_no_worse/out-d2: whole, as the run produced it
- console.txt: the console text of the run

Host paths were scanned and replaced.
