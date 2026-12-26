VERDICT: PASS

# ciproxy-d2-form-rows-0: result

Decision: whether D2 ships in this form.

- Head: a8e8a5affec7e1242a9c6b999de79f34e189c3b4 ; variant: 60ce2fd628d10927fe5515faf32fc76554892be2 ; main v11.2.0: ab7f45c2ad693af71ac60614e56cfc76a5e91581
- Checkout: detached at cd51713b8d4fe9028084ceaf7f053229be6e65c2
- Command: `bash d2_late/form.sh rows-0`, run detached to a box log
- Exit code of the script: 0 (`form.sh rows-0 ends rc 0`)
- Python 3.14.7, numpy 2.5.5 (same box as the previous job; not re-run for this one)
- Timing: the script's start and end stamps are 05:40:00Z and 06:02:30Z (about 22 min)
- Files: d2_late/out/table.txt present; suite.txt and failed.txt not present (the valve part was not run; this part is rows-0 only)

## table.txt (rows-0, head against main; 124 rows)

Last line, verbatim:
`moved 36 | sums bill 4208.21 -> 4058.24; over 1113.35 -> 1096.61; under 867.71 -> 867.81; missed 157.61 -> 20.83; price 4642944.83 -> 2141974.07; cpu 309.16 -> 338.41 | longest solve 42.97`

The full table is in table.txt in this result ref. Judged by no one here; the decision is left to the owner.

## Box log

d2.log ends with `form.sh rows-0 ends rc 0` and `RC 0`. No traceback, no FAILED line.

Host paths replaced in every published file.
