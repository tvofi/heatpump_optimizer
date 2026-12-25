VERDICT: PASS

head=b88480dcff93b4b8bc1bee6f98e76083fdcdb321
code=fe27275e807265ab493c593820882538a7dfbf03
main=381da76e7e8f303993c2fafa6b79775b8ae1e422

Job: ciproxy-d2-abl-bld7cyc (batch D2 build 7, the cycle parts).
Decision: which disinfection behaviours are deleted from batch D2.

Commands:
- `bash d2_late/run.sh abl python3 CN 2 new@fe27275e807265ab493c593820882538a7dfbf03 n1@fe27275e807265ab493c593820882538a7dfbf03 n3@fe27275e807265ab493c593820882538a7dfbf03 n4@fe27275e807265ab493c593820882538a7dfbf03 n5@fe27275e807265ab493c593820882538a7dfbf03` : rc=0, about 8000 s wall clock (approximate; one solve at a time, detached run).

Arms finished: base, new, n1, n3, n4, n5. All arms ran to their end; no arm remains, so the verdict is PASS.

Output: out/ holds abl-new@fe27275e807265ab493c593820882538a7dfbf03.txt (the run's tee log), and the cyc-*.jsonl / nul-*.jsonl tables per arm. Host paths were scanned and none remain.
