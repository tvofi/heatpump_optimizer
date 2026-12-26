VERDICT: PASS

Job: ciproxy-d2-form-unit
Decision: whether D2 ships in this form.
Head: a8e8a5affec7e1242a9c6b999de79f34e189c3b4 (variant 60ce2fd628d10927fe5515faf32fc76554892be2, v11.2.0 ab7f45c2ad693af71ac60614e56cfc76a5e91581)
Checkout: cd51713b8d4fe9028084ceaf7f053229be6e65c2 (detached)

Command: bash d2_late/form.sh unit (run once, detached, to the box log)
Script exit code: 0 ("form.sh unit ends rc 0")
FAILED lines: none (d2_late/out/failed.txt absent)
Python: 3.14.7
numpy: 2.5.5

Result files: d2_late/out/table.txt (unit-1, unit-10, unit-100 head against main), d2_late/out/*.jsonl (12 files), box log d2_late/out/box.log.
