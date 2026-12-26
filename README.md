Measurement: one combi house on a made day, lived 24 hours from four starting hours at two price draws, v11.2.0 against batch D2's new head.
Changes no branch. From a full checkout (`git fetch --unshallow --tags origin` first, then fetch probe/d2-cure), with this ref's d12_layered
directory laid over it. ONE box:

`HOUSES=0 ARMS=top HOURS=24 STARTS="6 18 0 12" NULLS="6 18 0 12" bash d12_layered/layered.sh "v112 ab7f45c2ad693af71ac60614e56cfc76a5e91581;cure 91f68a37227cf7dc7e883cef67c467bd95754395"`

16 lives. Publish d12_layered/out-layered whole (table.txt, all.jsonl, settings.txt, err.txt), also when it is not complete after 40
minutes: then say how many lives are in. Name the processor and the time taken. Judge nothing, repair nothing.
