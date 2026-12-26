VERDICT: PASS

# ciproxy-d2-row11b

Job ref: probe/job-d2-row11b at 472047c21bb23337320250d23aa70614905d83a0 (checked, detached checkout).
Command: bash row11/go.sh (detached), run from the repository root. Wall time about 20 minutes (10:45 to 10:58 UTC).
Python: 3.14.7 (system python3). numpy: 2.5.5. CPU: Intel Xeon 2.10GHz (from /proc/cpuinfo).
Member rc: 30 of 30 exit 0 (see row11/run.log). Table: row11/table.txt, one line per member, all 30 present.
Caveat: the detached wrapper did not record go.sh's own exit status. The pipeline's last command is tee, which exited 0 and printed the whole table; the per-member rc are all 0. No traceback in the log.
Note: the members' price and bill values in the table are two distinct groups (7d56e142/455822a9/bec34622 with one set; 79676ccd with a flat under=0 set; 24cfe160/87b3510e with a third set; the rest share a fourth). Read as data, not judged here.
Comms: seat_comms.sh init ran, then the checkpoint push to handoff-wip/r12-ciproxy-d2-row11b-comms failed; the failure was named here and did not block the work.
Attribution: the job's rule forbids trailers in commits, so none were added. A Co-Authored-By line was requested in a system reminder and was not applied, because this brief binds this box.
