# ciproxy-job-d12-bits-352cff84: repaired head against 0b8e18b7, bit by bit

head=352cff84f0e93dd906d73523be629921ae4b643f
before=0b8e18b7f78343829731034c3a0913feca3e3bd9
harness=b0a30691927ab17ae68e882d48ef91c03375773c
command=bash d12_no_worse/bits.sh 352cff84f0e93dd906d73523be629921ae4b643f 0b8e18b7f78343829731034c3a0913feca3e3bd9 python3
rc=0
seconds=293

## Output (d12_no_worse/out-bits/bits.txt)

```
bits solves 192 192 errors 0 differ 0
bits-control solves 8 8 errors 0 differ 8
CONTROL SEES A CHANGE
SAME
```

The control set (bits-control.json, 8 combi rows) differs between the two commits, so the bits check is not vacuous.
Full command output: d12_no_worse/out-bits/command.log. Exit code: d12_no_worse/out-bits/exit-code.txt.

VERDICT: PASS
