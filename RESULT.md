Replay: 0 % removed

The rule "write the start down first, mark it unknown if no sign comes" would have prevented none of the lost or doubled seats in these records: no doubled seat is confirmed, and writing a start down cannot stop a machine from going silent. 95 % upper bound about 3 % (rule of three over 105 central lost seats, cases treated as independent). Under the decision's bar of 20 %.

A different reading of "remove", "would have flagged a lost seat sooner than the orchestrator did", cannot be decided from the records: between 8 % and 70 % (see section 3). The choice of reading is the owner's.

Scope: queue refs dispatch/q12-{haiku,opus,sonnet}, all versions, 23 to 31 December, read at about 15:20Z on 31 December. Table: table.tsv (one row per job name, 3095). Scripts: ev/.

## 1. What the records say and cannot say

Per job: queued (first commit adding it to a queue), claimed (claim commit time), first and last sign (comms PROGRESS.log), result (DONE line, else result ref commit time), left the queue.

The records cannot say:
- when a machine was asked for (no trigger fire time on any ref or in #3394 comments from 23 December); claim time stands in for it;
- that a machine started and found no job: claim.sh pushes nothing on NO-JOB, and no comment records one. Count unknown, not zero;
- a second claim of one job: the claim ref holds one commit;
- why a job left the queue without a claim;
- which of two jobs wrote a result ref they share;
- when the orchestrator noticed a silent seat, unless it sent STOP or queued a successor. It may have seen it in the trigger console.

## 2. Counts

| kind | count |
|---|---|
| finished | 2087 |
| claimed, no sign of life at all | 112 |
| claimed, sign then neither DONE nor result | 51 |
| never claimed, pulled from the queue | 680 (median 13 min in queue, 90th percentile 93, max 992) |
| never claimed, still queued | 0 |
| ran without a seat claim | 82 |
| still running at the time of reading | 3 |
| claim ref placed by the orchestrator (seed, local, withdrawal) | 80 |

The last two rows include jobs stopped on order. Of the 163 claimed and unfinished: 33 were stopped because the head or plan was superseded, 6 had already published, 19 had a brief without comms (absence of a sign proves nothing). The central "lost" set is the other 105 (75 no sign, 30 sign then silence), 6 of them handed to a replacement machine. The upper set is 157: all but the 6 published.

"Never claimed" is mostly not a lost start: 595 of 680 are CI-proxy jobs pulled within minutes, and nothing says a machine was ever asked.

Claimed twice: 0 by claim ref. Comms show 1 job initialised again after about an hour of silence (ciproxy-4839-992ff1e9). Other repeated INIT lines belong to jobs sharing a comms topic or to a second round.

Same work queued twice: 43 names were posted to two queues and claimed once each. Under different names, 6 pairs carry an identical brief; in none is a doubled seat confirmed.

### Five of each, checked against the refs

Never claimed: ciproxy-batchb-599b556b-r-mutation (holds), ciproxy-batchd-8846b940-p-f (holds), fix-config-flow-input-4623 (holds), ciproxy-4918-f2d49502-p-features (cannot tell: no ref under that name), ciproxy-4890-ec43ace2 (does not hold: run locally, probe/pre-4890-ec43ace2-local).

Claimed, never finished: ciproxy-batch-w2c-e (holds), pins-4855-0d9819c0-1of5 (holds: shards 2 to 5 published, 1 absent), ciproxy-harn-d15-inputs-69d561b4 (holds: a pre-probe verdict exists, no run result), ciproxy-job-d12-other-ff48499e-p0 (no result; stopped as superseded), ciproxy-4880-fd3556a4 (no result; stopped as superseded).

Two starts on one job: ciproxy-4839-992ff1e9 (holds: re-init, not concurrent), rev-4834-42d95295-abb7e340 (does not hold: two jobs share one comms ref), entities-under-coverage-e6494df9 (does not hold: one INIT), ciproxy-g2g1-e6494df9-selftail-a (does not hold: no INIT of its own), pins-4857-07d9785d-9of11 (does not hold: comms belonged to another name).

Same work twice: batch-w2a-d / d2 (second queued while the first was silent; neither ran), d2-abl-pricex / -again (only the second ran), d2-abl-leakprice / -again (only the second ran), emitter-rows-8e6f110b-second / -again (second queued after STOP), plant-shape-f-5d8cfe4d / -r1 (both ran; second queued 2 minutes after STOP).

Machine found no job: none can be named (no record).

The check found the first version of the table wrong on shared comms topics, shared result refs and STOP reasons. The counting was corrected for those three; the corrected rows were not checked by hand a second time.

## 3. Replay at 5, 15 and 30 minutes

Start written = claim time (the ask is earlier, so the rule would fire at least this early). Unknown = no comms line and no result within the limit.

| | 5 min | 15 min | 30 min |
|---|---|---|---|
| central lost seats with no sign, flagged by the rule (of 75) | 75 | 75 | 75 |
| of those, records show noticing after the limit | 13 | 12 | 8 |
| of those, median lead in minutes | 30 | 21 | 12 |
| of those, no record of anyone noticing | 61 | 61 | 61 |
| lost seats that had a sign, flagged (of 51 with sign, all STOP kinds) | 1 | 0 | 0 |
| flagged for nothing, finished jobs (of 2085), from claim | 82 | 60 | 47 |
| flagged for nothing, from queue time (queue wait counted as silence) | 1329 | 758 | 458 |

72 finished jobs show no comms line at all; they make up most of the false alarms from claim.

The rule does not catch a seat that shows life and then dies (30 central cases). It would need a heartbeat limit, which is a different rule.

Detection share, central set of 105: documented later noticing only, 12 %, 11 %, 8 % (5, 15, 30 min); counting every unrecorded case as never noticed, 70 %, 70 %, 66 %. The range is that wide because 61 of 75 silent seats have no record either way.

Doubled: the rule would refuse a blind restart for the pairs where the first seat was silent (w1b-f, w2a-d, both d2-abl) and for the one re-init. In all five the first seat never produced anything, so nothing was doubled and nothing is saved. plant-shape: the first had signed, the rule does not act.

## 4. What the claim refs already prevent

One name cannot be claimed by two seats: 43 names posted to two queues ran once. The orchestrator also blocked jobs by placing the claim ref itself (36 rows). Claim refs do not prevent the same work queued under a second name, and record nothing about a machine that never arrived or found no job.
