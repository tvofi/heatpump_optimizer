head=4b13bf22f20c69b6a26af769135273dd5ccc2a16
harness=80af06bd4027fc344cbf3da22823f18ef4c39510
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
command=HOUSES=cold.json bash d12_cycle/cycle.sh 4b13bf22f20c69b6a26af769135273dd5ccc2a16 0/2 python3 88b4b39842505cf7c2b084d1c38ee3a5de9623ee
rc=0
seconds=971

Output: out-0/ (compare.txt, head.jsonl, main.jsonl); command output in command.log.
Result: HOUSES 6 -- missed by head alone 0, later on head by more than 2 h 0, fails on head alone 0, missed by both 4, missed by main alone 0, fails on both or main 0, met on both 2.
The 4 missed-by-both cases are the same on head and main (smart valve, one zone, combi 500 L, limit 55).
VERDICT: PASS
