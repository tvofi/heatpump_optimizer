# job-d12-dis-head-3a502952-p0 -- disinfection table, head side, part 0 of 6

VERDICT: DIFFERENT

- head: 3a502952b83f7215fb96ee33d5c8cb6eb4febf8e (tree.sha)
- tool.sha: c9962d4ff56a7f8963b242a51b69284ec687eaad
- harness: d12_cycle/side.sh (checkout 74dc8e938bcbc4dd0d0e1093264d396f8a5467b5, full history)
- command: `bash d12_cycle/side.sh 3a502952b83f7215fb96ee33d5c8cb6eb4febf8e head 0/6 python3 d12_cycle/kept`
- rc: 2
- seconds: 5852
- cores: 4
- last line of side.txt: COMPLETE

Output folder: d12_cycle/out-head-0 (published whole, whatever the exit code).
Exit code 2 means a house is worse or a row differs, as side.txt records:
`HOUSES 10 of 10 given`, with `MISSED BY THE HEAD ALONE: 1`, `MISSED BY BOTH: 8`, `met on both: 1`.
Judged by the script only; no interpretation added.
