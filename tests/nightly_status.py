#!/usr/bin/env python3
"""Report the last scheduled run of the Nightly workflow, as its own red check.

WHY THIS EXISTS
---------------
`nightly-ha` and `slow` run only on `schedule` and `workflow_dispatch`. They
are not among the required contexts on the `main-protect` ruleset, and on every
push- and pull-request-triggered commit they are `skipped`. So a scheduled run's
conclusion attaches to whatever commit was `main`'s head when the cron fired --
beside that same commit's own `skipped` entry from the push -- and the next
merge moves the head and strands it. Nothing notifies anyone. Both `nightly-ha`
matrix arms failed on the 2026-09-09 and 2026-09-10 schedules and were found by
a seat sent looking, two nights later (#533).

The countermeasure the root-cause seat costed and REJECTED was a job that files
an issue: it needs `issues: write` against a `permissions: contents: read` floor
this workflow states as deliberate, plus dedupe-and-close logic, and its
standing false-positive cost is an issue filed for a registry outage. This is
the cheaper shape: a distinct check on every pull request that goes RED, reads
the last scheduled run's conclusion, and blocks nothing.

WHY A RED CHECK AND NOT A WARNING INSIDE A GREEN JOB
----------------------------------------------------
`.cursor/rules/ci-autofix.mdc` says read the summary line and not the tick, and
`.cursor/rules/brief-citations.mdc` names `FIXTURE ok: N error(s)` as a shape
"designed to print beside a clean exit, which is exactly the shape that lets a
real error be waved through". A warning printed inside a passing job is that
shape, and the failure being fixed here is precisely that nobody looked. So
this exits non-zero and shows up in the checks list under its own name.

It must not become one of the required contexts. The property that made
`nightly-ha` unrequired is real -- it can go red for a registry outage or a
Home Assistant release, neither of which is a reason to refuse a merge -- and
required-ness would transfer that to every pull request in the repository. The
report says so on every run so that a reader who sees red knows what it costs.

WHICH RUN "THE LAST NIGHTLY" MEANS
----------------------------------
The most recent `schedule`-triggered run of the workflow **that reached a
conclusion**, never the most recent one outright. The two differ for the ~45
minutes the lane takes. A verdict that flips to "no answer" for those minutes
every night teaches people to re-run the check rather than read it, which is
the same blindness this exists to remove. A newer run still in flight is
reported as an extra line, never as the verdict.

THE FIVE STATES, AND WHY EACH DOES WHAT IT DOES
-----------------------------------------------
FAILED   the run's OWN conclusion is outside {success, skipped, neutral}, or at
         least one job of it is. RED. Names every failing job, the age in
         nights, the run id and its URL: "the nightly failed" trains blindness,
         "nightly-ha (stable) failed 2 nights ago, run 34449494849" does not.
         Both halves are needed and the run's half is authoritative: a run can
         conclude `failure`, `cancelled`, `timed_out`, `action_required`,
         `stale` or `startup_failure` while every job the jobs endpoint lists
         reads `success` or `skipped`, and reading only the jobs printed
         `NIGHTLY PASSED ... run conclusion 'failure'` beside exit 0 -- a
         warning next to a clean exit, which is the shape this file argues
         against three paragraphs down.
PASSED   that run exists, is recent enough, its own conclusion is a passing one
         and no job of it failed. GREEN.
RUNNING  no scheduled run has concluded inside the window, and one is in
         flight. RED, and worded as "no concluded result", because a lane whose
         only answer is "ask again later" is a dark lane. It is a distinct
         state from FAILED and prints as one.
ABSENT   no scheduled run at all, from a workflow GitHub reports disabled or
         one registered longer ago than `NEW_WINDOW`; or the newest concluded
         run is older than `--max-age-nights`; or it concluded without running
         one of `REQUIRED_LANES`. RED. "No scheduled run found" must never read
         as "passed", which is the whole failure mode of a check that treats
         missing evidence as good evidence; and neither must "the run
         concluded and the lane inside it was skipped", which is the same error
         one level down. The report names the cause it READ -- GitHub's own
         `state` for the workflow -- and never one it guessed: the arm used to
         say "GitHub disables schedules on repositories with no recent
         activity" of a workflow that was active and nine hours old, and every
         pull request had to answer that false diagnosis in its body.
NEW      no run at all, the workflow is `active`, and GitHub registered it less
         than `NEW_WINDOW` ago -- one cron period plus an hour, so its first
         slot has not yet been owed a run. GREEN, and it says why. Bounded, so
         a schedule that never fires still turns ABSENT within a day of the
         workflow reaching `main`: the window hides no dead cron for longer
         than the first one it would have missed.

Staleness is decided on the newest concluded run whatever its conclusion, and
it wins over FAILED: a failure from nine nights ago is not "the last nightly
failed", it is "the nightly has not run for nine nights", and the two have
different fixes. The report names the old run and its conclusion regardless.

ITS OWN FAILURE MODE
--------------------
If the API call fails, is rate-limited, or returns something this cannot parse,
the check exits UNREADABLE (2) and says so. It does not pass. A check that goes
green when it could not look is worse than no check, because it converts an
open defect into a closed one -- this repository has produced that shape at
least three times (`.cursor/rules/defect-root-cause.mdc`, "A detector must be
shown to detect"). The cost of failing closed is a red check on a GitHub API
outage; the cost of failing open is the two dark nights above, silently.

PERMISSIONS
-----------
Reading workflow runs is Actions metadata, which `contents: read` cannot see.
The job that runs this declares `actions: read` at JOB level, so the workflow's
floor is unchanged for every other job. That is a widening, and a far narrower
one than the rejected `issues: write`: read-only, one job, no write scope
anywhere.

Stdlib only, on purpose: this job installs nothing, so it cannot be broken by
the dependency set -- which is the failure that made #533's lane dark in the
first place -- and it costs seconds.

USAGE
-----
    python tests/nightly_status.py                 # discover the last nightly
    python tests/nightly_status.py --run 34198521690   # classify one named run

`--run` is an operator affordance and the second demonstration arm; the
workflow passes it never, and `tests/entities.py` pins that it does not. Under
`--run` the words "newest" and "last" in the report mean the named run: the
discovery query is not performed, so nothing here has looked for a newer one.
It still refuses a run whose event is not `schedule`, so it cannot be pointed
at a green pull-request run and read as a nightly.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.github.com"
DEFAULT_REPO = "tvofi/heatpump_optimizer"
# nightly.yml since R10-CI-LAYOUT PR 1 (DESIGN-P1 2(a)): the lanes below left
# tests.yml, whose last scheduled run then ages past MAX_AGE_NIGHTS.
DEFAULT_WORKFLOW = "nightly.yml"

# The oldest age still ACCEPTED, which is what "max age" says. One missed night
# is timezone slack or a rescheduled cron; two consecutive misses is exactly the
# #533 incident. Three is the first age that cannot be either of those, so the
# window ends at two and `nights > MAX_AGE_NIGHTS` puts three outside it.
#
# It was 3 against the same `>` comparison, which needed FOUR nights of silence
# and read a three-night gap as a pass -- the constant, its comment and the
# comparison disagreed, and the comment was the one defending a boundary. The
# constant moved rather than the comparison: `> max_age_nights` is the reading
# the flag name `--max-age-nights` already promises, and changing the operator
# instead would have left the flag meaning "the first age refused".
MAX_AGE_NIGHTS = 2

# How long a workflow with no run at all reads NEW rather than ABSENT, measured
# from GitHub's `created_at` for it. `nightly.yml`'s cron is daily -- the same
# fact `MAX_AGE_NIGHTS` counts in -- so its first slot falls within one period
# of whenever the file reached `main`, whatever the slot's clock time; the hour
# is slack for the delay GitHub documents for scheduled runs under load. The
# bound needs only the period, not the cron's clock fields, so it reads no YAML.
# `tests/entities.py` pins the period against the workflow's own `cron:`.
SCHEDULE_PERIOD = dt.timedelta(days=1)
SCHEDULE_LATENCY = dt.timedelta(hours=1)
NEW_WINDOW = SCHEDULE_PERIOD + SCHEDULE_LATENCY

# GitHub's word for a workflow whose schedule may fire. Every other `state`
# (`disabled_inactivity`, `disabled_manually`, `disabled_fork`, `deleted`) is a
# reason it will not, and the report prints that word rather than a guess.
ACTIVE_STATE = "active"

# Conclusions that are not this repository saying no. `skipped` matters: a
# scheduled run of this workflow skips `fast`, `browser`, `typing`,
# `closure-scope` and every autofix job by design, so treating a skip as a
# failure would report red every single night.
OK_CONCLUSIONS = frozenset({"success", "skipped", "neutral"})

# The lanes that exist only on the schedule, and so are the only ones a pull
# request cannot see for itself. A scheduled run in which one of these was
# skipped -- or renamed out of existence -- told nobody anything about it, and
# reporting that as a pass is the same error as reporting "no run found" as
# one. This couples the reporter to these job names ON PURPOSE and it fails
# closed: a rename makes the lane MISSING, which is red, not invisible.
# `tests/entities.py` derives the same set from the workflow's own `if:`
# conditions, so a lane added to the nightly and not added here is refused
# there rather than watched by nobody.
REQUIRED_LANES = ("mutation-ledger", "mutation-ledger-plan",
                  "mutation-ledger-push", "mutation-nightly", "nightly-gate",
                  "nightly-gate-record", "nightly-ha", "setup-outcomes",
                  "setup-outcomes-reach", "slow")

# The events a run may carry and still be read as a nightly, and the branch it
# must be on. `schedule` is the nightly proper. `workflow_dispatch` is the
# VERIFICATION a red report now obliges: without it a seat who fixes the nightly
# has no way to prove it before the next cron, so the check stays red on every
# pull request for up to a day and teaches the blindness this file exists to
# remove -- the failure mode it already names for a warning inside a green job.
#
# Widening the event set does NOT widen what counts, because the guard that
# actually stops a green pull-request run being read as a nightly is
# `REQUIRED_LANES`, not the event: a `pull_request` run SKIPS all four lanes,
# so it is MISSING and therefore red. The event filter is the second lock, and
# it stays shut on `push` and `pull_request`.
#
# A dispatch is only a verification of THIS repository's nightly when it ran on
# the default branch. Dispatches on a feature branch already exist in this
# repository's history, and one of them passing says nothing about `main`.
VERIFYING_EVENTS = frozenset({"schedule", "workflow_dispatch"})
DEFAULT_BRANCH = "main"

# The run-name nightly.yml gives a `lanes=beat` dispatch: the stamp's record
# flush, which runs record-autofix alone and skips every REQUIRED_LANES job.
# It is not a nightly, so it is never the run graded: graded, it would read
# ABSENT after every stamp and hide the last real nightly's jobs.
# `tests/entities.py` evaluates nightly.yml's `run-name:` against this.
BEAT_TITLE = "Nightly record beat"


def is_beat(run: dict | None) -> bool:
    """True for a record-beat dispatch, which no nightly verdict may read."""
    return (run or {}).get("display_title") == BEAT_TITLE

FAILED = "FAILED"
PASSED = "PASSED"
RUNNING = "RUNNING"
ABSENT = "ABSENT"
NEW = "NEW"
UNREADABLE = "UNREADABLE"

EXIT_GREEN = 0
EXIT_RED = 1
EXIT_UNREADABLE = 2

# Printed on every run, green or red. A reader who finds this check red needs
# to know, in the report itself, that it is not the thing standing between them
# and a merge -- otherwise the first red one teaches everybody to ignore it.
NOT_REQUIRED = (
    "This check is NOT one of the required contexts on `main-protect`; a red "
    "here does not block a merge. The nightly lanes can fail for reasons "
    "outside this repository (a registry outage, a Home Assistant release), "
    "which is why they are unrequired and why this must stay unrequired too."
)

# Printed only when red, and it is the half that was missing. Not blocking a
# merge is not the same as being nobody's job: before this, a seat who FIXED the
# nightly had no way to say so, because only a `schedule` run counted and the
# cron is daily. So the red rode along on every pull request until the next
# night, which is precisely how a check teaches people to ignore it -- the
# failure this file was written to remove, reappearing one level up.
OWED_WHEN_RED = (
    "A red here is owed a fix and a PROOF, not an explanation. Fix the lane, "
    "then verify it on the default branch:",
    "    gh workflow run nightly.yml --ref main",
    "and name that run id under `## Red checks` in your pull-request body. A "
    "concluded dispatch on the default branch is read as the nightly here, so "
    "the check goes green on the fix rather than on the next cron.",
    "If the cause is outside this repository, that is a legitimate answer and "
    "it is recorded the same way: name the cause and who owns it, in the body. "
    "What is refused is a red nobody answered.",
)


# How many times a result that would read ABSENT is asked again, in a different
# query shape, and how long to wait before each ask (multiplied by the attempt).
CORROBORATIONS = 2
CORROBORATION_PAUSE_S = 5


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


class Unreadable(Exception):
    """The instrument could not look. Distinct from anything it might see."""


def parse_ts(value: str | None) -> dt.datetime:
    """GitHub's ISO-8601 Zulu timestamps, as aware UTC datetimes.

    A run with no `created_at` is the instrument unable to look, not a nightly
    with a verdict: every caller reads the key with `.get`, so an absent one
    arrives here as None and leaves as `Unreadable`. It used to arrive as a
    KeyError from `r["created_at"]`, which is not what `main` catches -- so the
    check exited 1 with a traceback, and exit 1 is this reporter's word for
    "the nightly FAILED". Exit 2 is what "could not look" is for.
    """
    if value is None:
        raise Unreadable(
            "a run carried no 'created_at'; this reporter's whole answer is "
            "which run is newest, so a run with no clock cannot be classified")
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, ValueError) as exc:
        raise Unreadable(f"unparseable timestamp {value!r}: {exc}") from exc


def nights_ago(when: dt.datetime, now: dt.datetime) -> int:
    """Whole days between two instants, floored at zero.

    "Nights" rather than "days" because the cron is nightly: 0 is last night,
    2 is the age the #533 incident had reached when a human found it.
    """
    return max(0, int((now - when).total_seconds() // 86400))


def run_kind(run: dict | None) -> str:
    """`scheduled` or `dispatched`.

    The report used to call every run it read `scheduled`, which was true while
    only `schedule` runs counted. A verification dispatch read as "the scheduled
    run failed last night" misdescribes its own evidence by a day and by a
    trigger, to the reader the red is addressed to.
    """
    return "dispatched" if (run or {}).get("event") == "workflow_dispatch" else "scheduled"


def phrase_age(nights: int, kind: str = "scheduled") -> str:
    if kind == "dispatched":
        return "in the last verification dispatch" if nights == 0 else (
            f"in a verification dispatch {nights} night(s) ago")
    if nights == 0:
        return "last night"
    if nights == 1:
        return "1 night ago"
    return f"{nights} nights ago"


def pick_runs(runs: list[dict]) -> tuple[dict | None, dict | None]:
    """(newest concluded, newest in flight), newest first by created_at.

    Sorted here rather than trusting the API's order: the answer of this whole
    check depends on which run is newest, and an order that is documented but
    not asserted is one an API change silently reverses.
    """
    ordered = sorted(runs, key=lambda r: parse_ts(r.get("created_at")), reverse=True)
    concluded = next((r for r in ordered if r.get("status") == "completed"), None)
    in_flight = next((r for r in ordered if r.get("status") != "completed"), None)
    return concluded, in_flight


def failing_jobs(jobs: list[dict]) -> list[dict]:
    """Jobs of a concluded run whose conclusion is not an accepted one.

    Fails CLOSED on an unknown or missing conclusion: a value this does not
    recognise is reported rather than waved through, because the alternative is
    a new GitHub conclusion string silently turning the check green.
    """
    return [j for j in jobs if (j.get("conclusion") or "unknown") not in OK_CONCLUSIONS]


def missing_lanes(jobs: list[dict],
                  satisfied: dict[str, str] | None = None) -> list[str]:
    """`REQUIRED_LANES` that did not actually run in this run.

    A matrix arm is `nightly-ha (stable)`, so the lane is the name up to the
    first ` (`. A job that FAILED has run; only a skip, or an absence, counts
    as missing -- unless `satisfied` names the lane: the nightly gate skipped
    it and the green run it rests on was read (`gate_satisfied`).
    """
    ran = {
        j.get("name", "").split(" (")[0]
        for j in jobs
        if (j.get("conclusion") or "") not in ("skipped", "")
    }
    return [lane for lane in REQUIRED_LANES
            if lane not in ran and lane not in (satisfied or {})]


# The nightly change gate (tools/ci/nightly_gate.py) skips a lane whose inputs
# have not moved since its last green run, and names that run in one notice
# on its own job. A skipped lane is satisfied only by that recorded run, read
# back: the job of the same name concluded `success` there, at the sha the
# record names. A skip with no notice, an unreadable one, or a recorded run
# that does not show the lane green stays MISSING, which is red.
GATE_JOB = "nightly-gate"
GATE_TITLE = "NIGHTLY GATE"


def gate_notice(annotations: list[dict]) -> dict[str, dict]:
    """The gate's {job: {"run", "sha"}} from its job's annotations, or {}."""
    for a in annotations:
        if a.get("title") == GATE_TITLE:
            try:
                got = json.loads(a.get("message", ""))
            except ValueError:
                return {}
            return got if isinstance(got, dict) else {}
    return {}


def gate_satisfied(notice: dict[str, dict], recorded: dict[str, tuple[dict, list[dict]]]
                   ) -> dict[str, str]:
    """{lane: "run <id> at <sha>"} for each required lane every one of whose
    gate entries is proven by its recorded run: `recorded[run id]` is that
    run and its jobs, and the entry's job concluded `success` there at the
    entry's sha."""
    proven: dict[str, list[bool]] = {}
    why: dict[str, str] = {}
    for job, entry in notice.items():
        lane = job.split(" (")[0]
        run, jobs = recorded.get(str(entry.get("run")), ({}, []))
        ok = (bool(run) and run.get("head_sha") == entry.get("sha")
              and any(j.get("name") == job and j.get("conclusion") == "success"
                      for j in jobs))
        proven.setdefault(lane, []).append(ok)
        why[lane] = f"run {entry.get('run')} at {str(entry.get('sha'))[:7]}"
    return {lane: why[lane] for lane, oks in proven.items()
            if lane in REQUIRED_LANES and all(oks)}


def never_ran(workflow: dict | None, now: dt.datetime) -> tuple[str, int, list[str]]:
    """NEW or ABSENT for a workflow with no scheduled or verifying run at all.

    Decided on what GitHub says of the workflow, never on a guessed cause. No
    record (the `--run` path, or a caller that did not read it) is ABSENT: the
    window is a reason to stay green, and an unread reason is not one.
    """
    headline = (f"NIGHTLY {ABSENT}: no scheduled run of the workflow was found "
                "at all.")
    if workflow is None:
        return ABSENT, EXIT_RED, [
            headline,
            "  The workflow's own record was not read, so neither its state nor "
            "its age is known; no run is not a pass.",
        ]
    state = workflow.get("state")
    if not isinstance(state, str):
        raise Unreadable(f"the workflow record carried no 'state' ({state!r})")
    if state != ACTIVE_STATE:
        return ABSENT, EXIT_RED, [
            headline,
            f"  GitHub reports the workflow's state as {state!r}: its schedule "
            "does not fire. Re-enable it (`gh workflow enable "
            f"{workflow.get('path', DEFAULT_WORKFLOW).rsplit('/', 1)[-1]}`) "
            "and verify with a dispatch.",
        ]
    # GitHub writes this stamp with the server's offset (`+02:00` observed on
    # 2026-10-22), unlike a run's Zulu one; the report states it in UTC.
    created = parse_ts(workflow.get("created_at")).astimezone(dt.timezone.utc)
    if created > now:
        # An age read from a stamp ahead of the reading clock is unknowable,
        # never zero -- and zero is the age that would read NEW.
        raise Unreadable(
            f"the workflow's created_at {created.isoformat()} is ahead of this "
            f"clock ({now.isoformat()}); its age is unknowable")
    age_h = (now - created).total_seconds() / 3600
    window_h = NEW_WINDOW.total_seconds() / 3600
    if now - created < NEW_WINDOW:
        return NEW, EXIT_GREEN, [
            f"NIGHTLY {NEW}: the workflow is active and GitHub registered it "
            f"{age_h:.1f} h ago ({created.isoformat()}); no scheduled run "
            "exists yet, and none is owed before its first cron slot.",
            f"  This turns ABSENT at {window_h:.0f} h -- one cron period plus "
            "an hour of schedule latency -- if no run has appeared by then. It "
            "is not a pass: nothing has run.",
        ]
    return ABSENT, EXIT_RED, [
        headline,
        f"  GitHub reports the workflow 'active', registered {age_h:.1f} h ago "
        f"({created.isoformat()}), longer than the {window_h:.0f} h in which "
        "its first scheduled slot falls; the schedule should have fired and "
        "did not.",
    ]


def verdict(
    concluded: dict | None,
    in_flight: dict | None,
    jobs: list[dict],
    now: dt.datetime,
    max_age_nights: int = MAX_AGE_NIGHTS,
    workflow: dict | None = None,
    in_flight_jobs: list[dict] | None = None,
    satisfied: dict[str, str] | None = None,
) -> tuple[str, int, list[str]]:
    """Classify. Returns (state, exit code, report lines).

    Pure: every input is data, so the five states are drivable from
    `tests/entities.py` without a network. `workflow` is GitHub's record of the
    workflow itself (`state`, `created_at`), read only when no run exists.
    """
    if concluded is None:
        if in_flight is not None:
            started = parse_ts(in_flight.get("created_at"))
            return RUNNING, EXIT_RED, [
                f"NIGHTLY {RUNNING}: no scheduled run has CONCLUDED; run "
                f"{in_flight['id']} started {started.isoformat()} and is still "
                f"{in_flight.get('status', '?')}.",
                f"  {in_flight.get('html_url', '')}",
                "  There is no answer about the nightly yet. This is not a pass.",
            ]
        return never_ran(workflow, now)

    started = parse_ts(concluded.get("created_at"))
    nights = nights_ago(started, now)
    kind = run_kind(concluded)
    where = [
        f"  {kind} run {concluded['id']}, {started.isoformat()}, "
        f"head {str(concluded.get('head_sha', ''))[:7]}, "
        f"run conclusion {concluded.get('conclusion')!r}",
        f"  {concluded.get('html_url', '')}",
    ]
    if in_flight is not None:
        where.append(
            f"  (run {in_flight['id']} is still in flight; this verdict is the "
            "last CONCLUDED one, which is what 'the last nightly' means here)"
        )

    if nights > max_age_nights:
        return ABSENT, EXIT_RED, [
            f"NIGHTLY {ABSENT}: the newest CONCLUDED scheduled run is "
            f"{phrase_age(nights, kind)}, older than the {max_age_nights}-night "
            "window. The cron is daily, so nights are being missed.",
            *where,
            "  Reported as absent rather than by its conclusion: a result this "
            "old does not describe the tree, whatever it said.",
        ]

    # THE RUN'S OWN CONCLUSION IS AUTHORITATIVE; the job list refines it.
    #
    # This block did not exist. `verdict` classified from `failing_jobs(jobs)`
    # alone, so a run GitHub concluded `failure` -- while every job the jobs
    # endpoint listed read `success` or `skipped` -- printed
    # `NIGHTLY PASSED ... run conclusion 'failure'` and exited 0. All nine
    # non-`success` run conclusions did. That is a warning beside a clean exit,
    # the shape this module's docstring argues against by name, printed about
    # itself. A run can conclude non-`success` with no failing job in the
    # listing: a `startup_failure` before any job exists, a cancellation, a
    # required-approval stall, a job the listing does not carry.
    #
    # DESIGN CHOICE, said out loud so a later reader reads it as a tightening
    # rather than a defect: the whole vocabulary is refused, not only what has
    # been observed. Backtests over 15 scheduled and 100 recent runs produced
    # `failure` and nothing else -- `cancelled`, `timed_out`, `action_required`
    # and `stale` are absent from the observed population entirely. Untested is
    # not cleared, and a hole no current input reaches is still a hole in a
    # check whose whole job is to not lie.
    run_conclusion = concluded.get("conclusion")
    run_failed = run_conclusion not in OK_CONCLUSIONS
    bad = failing_jobs(jobs)
    # SUPERSEDED FAILURES. The nightly takes ~3.5 h (mutation-nightly and the
    # ledger push run last), so a NEWER run is routinely still in flight when
    # this reads; "the newest CONCLUDED run" then names a run a later one has
    # already answered. On 2026-11-06 `slow` failed in dispatch 42235215315
    # (14:35Z) and passed in 42242870295 and 42247578523 while their
    # mutation lanes ran on, and this check read red for about 71 minutes:
    # from 18:06:31Z, when 42235215315 concluded, to 19:17:32Z, when
    # 42242870295 concluded green and became the newest concluded run. A
    # failed job is superseded ONLY when a strictly newer
    # in-flight run has already concluded the SAME job green. A job still
    # pending, failed, skipped or absent there supersedes nothing, so a lane
    # that is really red stays red.
    if bad and in_flight is not None and in_flight_jobs and parse_ts(
            in_flight.get("created_at")) > started:
        greens = {j.get("name") for j in in_flight_jobs
                  if j.get("conclusion") == "success"}
        if all(j.get("name") in greens for j in bad):
            where.append(
                "  failed job(s) superseded by the newer in-flight run "
                f"{in_flight['id']}, which already concluded them green: "
                + ", ".join(sorted(j.get("name", "?") for j in bad)))
            bad, run_failed = [], False
    if bad or run_failed:
        if bad:
            names = ", ".join(sorted(j.get("name", "?") for j in bad))
            headline = f"NIGHTLY {FAILED}: {names} failed {phrase_age(nights, kind)}."
        else:
            # "The nightly failed" trains blindness, so when the job list is
            # clean the report has to say what the evidence actually is --
            # otherwise a reader opens the run, sees every job green, and
            # concludes the check is broken.
            headline = (
                f"NIGHTLY {FAILED}: the {kind} run itself concluded "
                f"{run_conclusion!r} {phrase_age(nights, kind)}, and no job of it "
                "reported a failure."
            )
        detail = ["  failing jobs:", *[
            f"    {j.get('name', '?')}  {j.get('conclusion') or 'unknown'}  "
            f"{j.get('html_url', '')}"
            for j in sorted(bad, key=lambda j: j.get("name", ""))
        ]] if bad else [
            "  No job in the listing failed, so the run's own conclusion is "
            "the evidence: a run can conclude outside "
            f"{sorted(OK_CONCLUSIONS)} with no failing job listed -- a "
            "startup failure before any job exists, a cancellation, a "
            "required approval, or a job this listing does not carry.",
            f"  {len(jobs)} job(s) were listed and judged.",
        ]
        return FAILED, EXIT_RED, [headline, *where, *detail]

    gone = missing_lanes(jobs, satisfied)
    where += [f"  {lane}: skipped by the nightly gate, its inputs unchanged "
              f"since {how}, which ran it green"
              for lane, how in sorted((satisfied or {}).items())
              if lane in missing_lanes(jobs)]
    if gone:
        return ABSENT, EXIT_RED, [
            f"NIGHTLY {ABSENT}: nothing failed, but {', '.join(gone)} did not "
            f"run in that {kind} run ({phrase_age(nights, kind)}).",
            *where,
            "  A lane that was skipped or renamed away reported nothing, and "
            "nothing is not a pass. Green here would mean this check had "
            "stopped watching the thing it was written for.",
        ]

    return PASSED, EXIT_GREEN, [
        f"NIGHTLY {PASSED}: every job of the scheduled run below succeeded or "
        f"was skipped, {phrase_age(nights, kind)}.",
        *where,
        f"  {len(jobs)} job(s) in that run, "
        f"{sum(1 for j in jobs if j.get('conclusion') == 'success')} succeeded, "
        f"{sum(1 for j in jobs if j.get('conclusion') == 'skipped')} skipped.",
    ]


def _get(url: str, token: str | None) -> dict:
    """One GET. Every failure raises Unreadable; none returns a green answer."""
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "heatpump-optimizer-nightly-status",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read()
    except urllib.error.HTTPError as exc:
        remaining = exc.headers.get("x-ratelimit-remaining") if exc.headers else None
        rate = " (rate limit exhausted)" if remaining == "0" else ""
        raise Unreadable(f"HTTP {exc.code} from {url}{rate}") from exc
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise Unreadable(f"could not reach {url}: {exc}") from exc
    try:
        return json.loads(body)
    except (ValueError, TypeError) as exc:
        raise Unreadable(f"unparseable JSON from {url}: {exc}") from exc


def _jobs(repo: str, run_id: int, token: str | None) -> list[dict]:
    """Every job of one run, or Unreadable. Never a partial list.

    One page of 100 and no `Link` following, and the received `total_count` was
    never compared to what arrived -- so a run with more than 100 jobs would
    have had its overflow dropped in silence, and a dropped failing job is a
    PASS. Comparing the two numbers is cheaper than pagination and removes the
    silent case rather than the limit.

    The property that makes the refusal unreachable today is that no run of
    this workflow comes near a hundred jobs -- not a specific count, which
    moves every time a job is added or a matrix arm changes. The rule, so a
    later reader re-derives rather than trusts: take the N most recent runs of
    `nightly.yml` and read `.total_count` from
    `/repos/<repo>/actions/runs/<id>/jobs`; the maximum is what matters. It is
    an order of magnitude below the page size. The day it is not, this raises
    `Unreadable` instead of lying, and that is the day to follow `Link` here.
    """
    payload = _get(f"{API}/repos/{repo}/actions/runs/{run_id}/jobs?per_page=100",
                   token)
    jobs = payload.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        raise Unreadable(f"run {run_id} reported no jobs")
    total = payload.get("total_count")
    if isinstance(total, int) and total != len(jobs):
        raise Unreadable(
            f"run {run_id} reports {total} job(s) and this page carried "
            f"{len(jobs)}: the listing is not the whole run, and a job this "
            "never saw cannot be judged"
        )
    return jobs


def _discover(repo: str, workflow: str, token: str | None,
              default_branch: str, since: dt.date | None = None) -> list[dict]:
    """Candidate nightly runs, one listing per verifying event.

    `since` switches the query from "the newest ten" to "every run created on
    or after that date", which is the second shape the corroboration asks in.
    """
    runs: list[dict] = []
    for event in sorted(VERIFYING_EVENTS):
        shape = (f"per_page=10" if since is None
                 else f"per_page=30&created=%3E%3D{since.isoformat()}")
        payload = _get(
            f"{API}/repos/{repo}/actions/workflows/{workflow}/runs"
            f"?event={event}&{shape}", token)
        found = payload.get("workflow_runs")
        if not isinstance(found, list):
            raise Unreadable(
                f"the {event} runs listing carried no 'workflow_runs' array")
        # A dispatch on a feature branch is somebody testing their own
        # branch, not a statement about the nightly. Dropped here rather
        # than in pick_runs so the age window still sees every candidate.
        # A record beat is dropped here too: it runs no nightly lane.
        runs += [r for r in found
                 if not is_beat(r)
                 and (r.get("event") != "workflow_dispatch"
                      or r.get("head_branch") == default_branch)]
    return runs


def collect(repo: str, workflow: str, token: str | None,
            run_id: int | None,
            default_branch: str = DEFAULT_BRANCH,
            now: dt.datetime | None = None,
            max_age_nights: int = MAX_AGE_NIGHTS,
            ) -> tuple[dict | None, dict | None, list[dict], dict | None]:
    """Fetch what `verdict` classifies. Three GETs on the discovery path.

    A fourth, the workflow's own record, only when no run was found at all:
    that is the one question a run cannot answer, and asking it on every pull
    request would spend the API for nothing.
    """
    if run_id is not None:
        run = _get(f"{API}/repos/{repo}/actions/runs/{run_id}", token)
        if run.get("event") not in VERIFYING_EVENTS:
            raise Unreadable(
                f"run {run_id} was triggered by {run.get('event')!r}, not "
                f"one of {sorted(VERIFYING_EVENTS)}; this reports on the "
                "nightly and refuses to call any other run one"
            )
        if (run.get("event") == "workflow_dispatch"
                and run.get("head_branch") != default_branch):
            raise Unreadable(
                f"run {run_id} was dispatched on {run.get('head_branch')!r}, "
                f"not {default_branch!r}; a dispatch verifies the nightly only "
                "on the default branch"
            )
        if is_beat(run):
            raise Unreadable(
                f"run {run_id} is a record beat ({BEAT_TITLE!r}): it runs no "
                "nightly lane, so it verifies nothing"
            )
        concluded, in_flight = pick_runs([run])
    else:
        now = now or dt.datetime.now(dt.timezone.utc)
        concluded, in_flight = pick_runs(
            _discover(repo, workflow, token, default_branch))
        # CORROBORATE BEFORE CALLING IT ABSENT. On 2026-10-01 one run of this
        # job (PR #1808, 14:07Z) read the newest scheduled run as 2026-09-21
        # while the listing it queries held a run from 09:00Z that day; the
        # same query, the same base and the same code passed on the 40 other
        # pull-request runs of that day, and passes from a shell minutes later.
        # The listing endpoint served an answer that was not the whole one, and
        # the reader took the first answer as the truth. A red that a re-ask
        # clears teaches everybody to re-run the check -- the blindness this
        # file exists to remove -- so a result that would read ABSENT is asked
        # again, in a DIFFERENT shape (a `created` window instead of the
        # newest-ten page), and the union is judged. A nightly that is truly
        # absent is absent in every shape, so it still goes red; only an
        # answer no second look agrees with is overruled.
        for attempt in range(CORROBORATIONS):
            if concluded is not None and nights_ago(
                    parse_ts(concluded.get("created_at")), now
            ) <= max_age_nights:
                break
            _sleep(CORROBORATION_PAUSE_S * (attempt + 1))
            since = (now - dt.timedelta(days=max_age_nights + 1)).date()
            more = _discover(repo, workflow, token, default_branch,
                             since=since)
            concluded, in_flight = pick_runs(
                [*more, *(r for r in (concluded, in_flight) if r is not None)])
    jobs = _jobs(repo, concluded["id"], token) if concluded else []
    record = (_get(f"{API}/repos/{repo}/actions/workflows/{workflow}", token)
              if run_id is None and concluded is None and in_flight is None
              else None)
    return concluded, in_flight, jobs, record


def read_gate(repo: str, jobs: list[dict], token: str | None) -> dict[str, str]:
    """`gate_satisfied` for a run whose required lanes the gate skipped: its
    notice, then each recorded run and its jobs. Any read that fails proves
    nothing, so the lane stays MISSING."""
    gate = next((j for j in jobs if j.get("name") == GATE_JOB
                 and j.get("conclusion") == "success"), None)
    if gate is None or not missing_lanes(jobs):
        return {}
    try:
        payload = _get(f"{gate.get('check_run_url', '')}/annotations?per_page=50",
                       token)
    except Unreadable:
        return {}
    notice = gate_notice(payload if isinstance(payload, list) else [])
    recorded: dict[str, tuple[dict, list[dict]]] = {}
    for rid in {str(e.get("run")) for e in notice.values()
                if isinstance(e, dict)}:
        try:
            recorded[rid] = (_get(f"{API}/repos/{repo}/actions/runs/{rid}", token),
                             _jobs(repo, int(rid), token))
        except (Unreadable, ValueError):
            continue
    return gate_satisfied({k: v for k, v in notice.items()
                           if isinstance(v, dict)}, recorded)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY")
                    or DEFAULT_REPO)
    ap.add_argument("--workflow", default=DEFAULT_WORKFLOW)
    ap.add_argument("--run", type=int, default=None,
                    help="classify this scheduled run instead of discovering "
                         "the last one (operator affordance; the workflow "
                         "passes it never)")
    ap.add_argument("--max-age-nights", type=int, default=MAX_AGE_NIGHTS)
    ap.add_argument("--default-branch", default=DEFAULT_BRANCH,
                    help="the branch a workflow_dispatch must have run on "
                         "before it counts as verifying the nightly")
    args = ap.parse_args(argv)

    now = dt.datetime.now(dt.timezone.utc)
    try:
        concluded, in_flight, jobs, record = collect(
            args.repo, args.workflow, os.environ.get("GITHUB_TOKEN"), args.run,
            args.default_branch, now, args.max_age_nights)
        fly_jobs = None
        if (in_flight is not None and concluded is not None
                and failing_jobs(jobs)):
            try:
                fly_jobs = _jobs(args.repo, in_flight["id"],
                                 os.environ.get("GITHUB_TOKEN"))
            except Unreadable:
                fly_jobs = None  # no jobs yet: supersedes nothing
        state, code, lines = verdict(
            concluded, in_flight, jobs, now, args.max_age_nights, record,
            fly_jobs, read_gate(args.repo, jobs, os.environ.get("GITHUB_TOKEN")))
    except Unreadable as exc:
        state, code = UNREADABLE, EXIT_UNREADABLE
        lines = [
            f"NIGHTLY {UNREADABLE}: this check could not read the last "
            f"scheduled run -- {exc}",
            "  Failing closed on purpose. A check that goes green when it "
            "could not look converts an open defect into a closed one.",
        ]

    # The obligation prints only on a red, where it is actionable. On a green
    # run it would be noise, and noise beside a pass is the shape this file
    # argues against.
    owed = ["", *OWED_WHEN_RED] if code != 0 else []
    report = "\n".join([*lines, "", NOT_REQUIRED, *owed])
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"### nightly-status: {state}\n\n```\n{report}\n```\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
