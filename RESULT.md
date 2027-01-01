Cells done: 12 of 12

Rows are in rows.jsonl, as perturb.py printed them. Load is /proc/loadavg (1, 5, 15 min) at start and end of each cell.

| cell | state | rc | sec | start | end |
|---|---|---|---|---|---|
| tools/pr/prepr.sh:266:2 | red | 1 | 3213.4 | start 2027-01-01T09:54:31Z load 0.65 0.52 0.22 | end 2027-01-01T10:48:24Z load 1.13 1.06 1.01 exit 0 |
| tools/pr/prepr.sh:366:4 | green | 0 | 3505.2 | start 2027-01-01T10:50:35Z load 4.82 2.37 1.48 | end 2027-01-01T11:49:20Z load 5.31 4.48 4.46 exit 0 |
| tools/pr/prepr.sh:523:4 | red | 1 | 3509.9 | start 2027-01-01T10:50:35Z load 4.82 2.37 1.48 | end 2027-01-01T11:49:25Z load 5.21 4.47 4.46 exit 0 |
| tools/pr/prepr.sh:822:4 | red | 1 | 651.5 | start 2027-01-01T10:50:35Z load 4.82 2.37 1.48 | end 2027-01-01T11:01:46Z load 2.89 4.92 3.54 exit 0 |
| tools/pr/prepr.sh:965:38 | red | 1 | 3463.9 | start 2027-01-01T10:50:35Z load 4.82 2.37 1.48 | end 2027-01-01T11:48:39Z load 4.22 4.23 4.39 exit 0 |
| tools/pr/prepr.sh:1242:22 | red | 1 | 3528.7 | start 2027-01-01T11:01:50Z load 2.98 4.90 3.55 | end 2027-01-01T12:00:59Z load 2.93 3.90 4.25 exit 0 |
| tools/pr/prepr.sh:1389:4 | red | 1 | 3508.1 | start 2027-01-01T11:48:43Z load 4.20 4.22 4.39 | end 2027-01-01T12:47:31Z load 3.63 3.41 3.49 exit 0 |
| tools/pr/prepr.sh:1451:2 | red | 1 | 664.8 | start 2027-01-01T11:49:24Z load 5.31 4.48 4.46 | end 2027-01-01T12:00:49Z load 2.83 3.91 4.26 exit 0 |
| tools/pr/prepr.sh:1749:112 | red | 1 | 346.3 | start 2027-01-01T11:49:28Z load 5.21 4.47 4.46 | end 2027-01-01T11:55:36Z load 4.87 4.08 4.27 exit 0 |
| tools/pr/prepr.sh:1884:2 | red | 1 | 654.4 | start 2027-01-01T11:55:40Z load 5.20 4.16 4.30 | end 2027-01-01T12:06:54Z load 4.24 4.00 4.23 exit 0 |
| tools/pr/prepr.sh:2078:2 | red | 1 | 3499.1 | start 2027-01-01T12:00:53Z load 2.84 3.89 4.25 | end 2027-01-01T12:59:32Z load 1.60 2.08 2.67 exit 0 |
| tools/pr/prepr.sh:2300:24 | red | 1 | 3473.0 | start 2027-01-01T12:01:03Z load 2.94 3.88 4.25 | end 2027-01-01T12:59:16Z load 2.05 2.19 2.71 exit 0 |

## Set-up notes
- Instruments: seats/D11-s3/ at a469efffa30f60efe9fc37e73c67123ad31da528, placed at dev/audit/rounds/round13/D11/s3/ of a separate checkout of the baseline.
- Clones: four plain clones at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, main and origin/main there, no alternates; each in its own DIR as w1, so parallel runs never share a clone. origin URL set to the GitHub URL.
- Interpreter: /opt/hpo/venv-ci. 4 CPUs. `node` on PATH is this box's boxlint wrapper in front of /opt/node22.
- `SANDBOXTMP/`, `BOXDIR`, `BOXHOME/` stand for paths replaced before publishing.
- Cell 266:2 was run alone first; its row has the key shape of results_sites.jsonl.
- A first parallel start was stopped after about two minutes (a queue lock bug gave all four slots cell 366:4); its processes were killed and its logs removed before the run reported here.
