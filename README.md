Measurement: the 17 special days that D2 lost against v11.2.0, on D2's newest commit and on batch D without D2. Changes no branch.
From a full checkout (`git fetch --unshallow --tags origin` first; the second commit is on probe/d2-form4, the third on probe/d2-joinb), with this ref's
d12_no_worse directory laid over it. ONE box, one to two hours:

`ROWS=seventeen.json NEXT=all bash d12_no_worse/many.sh ab7f45c2ad693af71ac60614e56cfc76a5e91581 "d2 87b3510eb6927ec748bb46a817869c41e98189b0;joinb 24cfe160e6850aa6213e76ff8e1c03743f873e92"`

Exit 2 of a head is an answer, not a fault. Publish d12_no_worse/out-d2 as soon as it is there, then d12_no_worse/out-joinb, whole, with the console
text. Name the processor and the time taken. Judge nothing, repair nothing.
