# RESULT main-47d1ccda-c1
head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
note: head is an ancestor of origin/main; main= is origin/main at run time
mode: detached checkout, merge nothing, PYTHONPATH=tests/hastub:custom_components:tests

## Commands
rc=0  python3 tests/manual_plan.py
rc=0  python3 tests/open_meteo.py
rc=0  python3 tests/solar_alignment.py
rc=0  python3 tests/guard_pins.py
rc=0  python3 tests/debug_collect.py

## FAIL lines

## Log tail
  ok   a removed leaf of any other type is searched for and redacted by its text, as a number is, and a None, shorter than any value searched for, is left alone
  ok   the download's plan age is measured at the export: 14 minutes after the solve it reads 14, whatever the payload said when it was published
  ok   the null control: a plan solved a minute before the export reads 1
  ok   a plan stamped ahead of the export clock has an unknowable age, never 0, and a payload with no solve has none
  ok   the download carries its own export time, outside the debug half, read from the clock the debug manifest's generated_at reads
  ok   the manifest labels the finished collection: its first and last row, the 3 h the rows span, and the last row's age at the export, not the configured 7 days
  ok   a collection with no row has no window, and a row stamped ahead of the export clock has an unknowable age, never 0
  ok   a stored instant's age is the seconds to now, none for text that does not parse, and none for an instant ahead of now
  ok   an input reader stamps its health with the instant its ages are measured from
  ok   the download's input ages are re-based to the export: read 2 minutes old and exported 14 minutes later, they read 16
  ok   the null control: a download taken at the publish instant reads the published ages
  ok   input ages with no read instant, or one ahead of the export, stay as published
  ok   one export states one age for one input: the problem message, the problem's age_minutes and input_ages_minutes all read 60 after a 40-minute-late export, and both verdicts are judged at that same instant
  ok   the null control for the same payload: exported at the publish instant, the message reads the published 20 minutes, the ages do not move, and the verdicts stay as published
  ok   an input's own limit is the boundary: at it the reading is not stale, a minute past it the export makes it stale and its verdicts follow the age
  ok   the diagnostic entity's summary counts each failure class, and reads ok with neither
  ok   the shared summary wording names each class present and ok for neither
  ok   the download judges plan_stale at the export with the coordinator's limit: at a 15-minute interval a plan solved 60 minutes ago is fresh, under the 90-minute floor, and stale 96 minutes after it
  ok   a plan the export clock cannot date keeps the payload's plan_stale, and one the payload never judged publishes none
  ok   the self-tests' run time is stored with them, survives a reload, and the manifest states it and its age at the export
  ok   starting a finished collection again clears its self-tests' run time
  ok   a stale limit needs a numeric interval: a bool is no interval, a string is no interval, and zero is a number the 90-minute floor still lifts
  ok   a plan exactly at the limit is not stale, and a tenth of a minute past it is
  ok   a stored run time with no stored results is left out of the document: the two are written together or not at all
  ok   a plan exactly at the limit is fresh at the export, and one a minute past it is stale
  ok   an implausible input re-based past its own limit stays implausible at the export: out of stale_inputs, counted missing, and worded as a fault, not an age
  ok   the null control: the same implausible entry exported inside its limit reads the same, so the check above is about the age crossing the limit
  ok   the precedence census covers every class inputs.py sets: each is driven past its age gate, set before it, or stale itself, and PROBLEM_WORDS, which the card enumerates its wording by, names exactly the published ones
  ok   exported a minute past its own limit, every class reads what the reader says re-reading the same state then: a fault code stays itself, every other class ages into stale, and stale_inputs and input_health agree with the re-read
  ok   the census's null control: exported at the publish instant, every class reads as published
  ok   the solver self-test spreads only rows where a solve ran: a not-run 0 is no duration (D15-s3-01)
  ok   the trace's columns are the config keys holding an entity id, a list's indexed and a mapping's by its sub-key; a person and a calendar are never a column, and no key is spelled like an entity id
  ok   a trace cell: a number at two decimals (a full-precision coordinate leaves as the replay half's), text only from an on/off or selector entity and only as the export passes it, a gap for no state, a non-finite number, a comma, a person id, an address, a token, empty text or another domain's text
  ok   a trace block: an unchanged cell is empty, a minute already written is skipped, a skipped minute is counted in the gap column, a column new to the block opens with a gap, one gone from it reads a gap, and the next UTC day opens a new block
  ok   the manifest's trace summary counts the minutes held and the minutes between the first and the last that are not, and says the arbiter column is absent
  ok   the arbiter's pass record, a mapping or a dataclass instance, becomes prefixed columns where the arbiter publishes one, through the same cell rules; none where it does not (nor for a dataclass type), and the manifest says which
  ok   the trace's hook reads the arbiter's own state: a pass record on ArbiterState.last_pass lands as arbiter cells, its defrost flag 1, its mode, duty and origin as text, its instant and an unread value as gaps; no record, no cells (carry 3)
  ok   the draw-range view carries the map rows as the store record's column strings and the running window as one string per column, equal cell for cell to the stored samples; a window stored before its commands has only its two columns; an empty store has neither key (carry 6)
  ok   with the debug option off no minute timer is registered and nothing is stored (the trace's null control); with it on, one timer a minute
  ok   the minute timer samples nothing before the collection starts, then each mapped input once a minute, and the unload's flush stores the open block
  ok   lifecycle rows: the collection's start, the unload's close and the next load, each with the release that ran it
  ok   a reload keeps the stored trace block and opens the next one beside it
  ok   a cycle row carries the learner freeze, its reason and the input verdict, inside the debug store's declared domain
  ok   a stored trace block outside its domain is dropped alone; the rest loads
  ok   a reload storm keeps only the newest lifecycle rows, 500 of them
  ok   a column new after three samples opens with one gap then two unchanged cells; a block with an unreadable start counts toward nothing, its minutes included; an empty trace holds 0 minutes
  ok   a collector with no mapped column still samples its extra cells; the next UTC day stores the closed block and opens another; at and past seven days nothing more is sampled; a restart clears the trace and the lifecycle rows
  ok   at the inline cap the download is cut in the note's order, each cut listed: snapshots thinned to the first and newest, then a shorter replay window, then the trace's oldest blocks, then the replay half; the cycle rows never
  ok   thinning keeps the first and the newest snapshot, three snapshots are thinned and two never are, and the first trace cut drops one block
  ok   with no replay half the snapshots and then the trace are still cut to the cap
  ok   with the entry's other sections heavier than the headroom, a download one byte over its cap drops the oldest trace day and stays inline, and the file fits the cap (carry 2)
  ok   its null: with the drop order fitting to the constant cap and only the last judge measured, the same download drops no trace day and comes back as the summary
  ok   a recorder history query that fails leaves the manifest saying the recorder could not be read, by the error's class and not its text (which named an id)
  ok   a replay half that fails to build leaves the manifest saying the recorder could not be read, by the error's class and not its text (which named an id), and the bundle fitted without it; with no entry the bundle is not fitted and has no replay half
  ok   the planted leak's control: with the value pass broken, the entry's name planted as a selector's state reaches the download's trace (the probe is not vacuous)
  ok   planted in the trace's inputs, the entry's name, a full-precision coordinate, a person id and a token appear nowhere in the download's trace, no entity id is a trace key, the name's cell decodes as a flagged gap, and the decoded trace passes export.violations
  ok   the manifest names each section's version, and the debug download is version 2

ALL 201 DEBUG COLLECT CHECKS PASSED
rc=0 python3 tests/debug_collect.py

VERDICT: PASS
