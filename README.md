Measurement: does a combi house pay more or go short under batch D2, with its latest-charge plan, and with one rule for how hard a
hot-water charge runs? Changes no branch. From a full checkout (`git fetch --unshallow --tags origin` first, then fetch probe/d2-gate,
probe/d2-late-level so that the three commits are there). Four boxes, one part each; run ONLY your part, with the two
words of your part in front of the command:

part 1: `HOUSES=2 ARMS=top`   part 2: `HOUSES=2 ARMS=mean`   part 3: `HOUSES=1 ARMS=top`   part 4: `HOUSES=0 ARMS=top`

`HOUSES=. ARMS=. HOURS=36 NULLS="0 6 12 18" bash d12_layered/layered.sh "v112 ab7f45c2ad693af71ac60614e56cfc76a5e91581;d2 ca2af75a9dacc7068d1746f81383be35eba31db9;level 92f1b57b1671f4860a41ec7e230a80a2967c2f50"`

24 lives a part. Publish d12_layered/out-layered whole (table.txt, all.jsonl, settings.txt, err.txt), also when it is not complete after 30
minutes: then say how many lives are in. Name the processor and the time taken. Judge nothing, repair nothing.
