#!/usr/bin/env python3
"""Derive and apply the scoped gate's dependency closures.

The gate is the throughput bottleneck: a full run is about forty minutes,
and most changes cannot reach most of it. This module lets ``tests/run.sh``
run only the scripts a change can affect -- without anyone ever writing down,
by hand, what a script depends on. Measured on the real suite: a
release-notes change reaches one script, a change to the card's JavaScript
reaches ten, a change to the optimizer reaches 38 of 44.

The closures are MEASURED, never declared. ``closure.py record`` runs a test
script for real under two instruments at once, and a third where it exists:

  * a ``sys.addaudithook`` hook that records every ``open`` the run performs,
    every ``compile``/``exec`` of a file, and every subprocess it spawns;
  * ``sys.modules`` at the end of the run, filtered to files inside the repo;
    and
  * ``strace -f`` over the run and every child it spawns, where ``strace``
    exists (CI's Linux recorder): the hook sees one process, so a child's
    reads reached the record as its argv alone (R9 D14-s5-01).

The union of those, expressed as repo-relative paths, is the closure. That
catches the things an import graph cannot see -- ``tests/golden/*.json``,
``strings.json``, ``services.yaml``, ``manifest.json``, ``VERSION``, the
translations, ``tests/harness.py``, the plan payload -- because the run
actually opened them. Node scripts (``tests/card.mjs``) are recorded under
``strace`` when it exists, or under ``tests/node_fs_trace.mjs`` (an
``--import`` wrap of ``fs`` and the ESM loader) on Darwin and anywhere
else ``strace`` is missing.

A hand-maintained table would rot on the first refactor and nobody would
notice. This one cannot rot silently either: the post-merge gate on ``main``
re-records every closure while it runs the full suite anyway and fails if the
committed file misses anything a real run touched (``closure.py check``).

Commands
--------
    record <script> --out-dir DIR   run one script instrumented, write its record
    merge  --in-dir DIR             fold records into tests/closures.json
    check  --in-dir DIR [--partial] fail if the committed closures under-approximate

    autofix --in-dir DIR [--partial] [--out PATH]
                                    merge UNDER-SCOPED recordings; print AUTOFIX: <status>
    autofix-report --job J --status S
                                    redden an autofix job that repaired nothing
    prune                           drop committed closure entries whose path
                   [--out PATH]     is no longer a file (#1310)

    select --files ... | --diff REF decide which scripts a change needs
                   [--workdir DIR]  ...and write the plan where run.sh reads it
    coverage-trust --reuse-dir DIR --expect MARKER
                                    tests.yml's per-script-coverage marker check
    coverage-shards [--walls TSV] [--of N] [--shard K/N [--receipt DIR] | --join DIR --out-dir DIR]
                                    split a coverage plan (stdin) over CI jobs:
                                    the `shards=` output line, one shard's plan
                                    lines, its receipt, or the join
    coverage-summary SCRIPTS_TSV   the coverage job's reuse count and backstop line

    affected --files ... | --diff REF | --files-from FILE
                   [--workdir DIR]  decide whether THIS check must run for a change,
                                    and which closures it has to re-derive

    lane-plan [--scripts-from FILE | --all-scripts] [--lanes N] [--out-dir DIR]
                                    shard a derivation's scripts across lanes
                                    (bound: 3 on CI, 4 on a seat box); FILE is
                                    what `affected` selected, --all-scripts the
                                    full arm's whole recording set

    shard-plan (--scripts-from FILE | --all-scripts) [--of N] [--count | --shard K/N]
                                    split a derivation over CI jobs: the
                                    `closure_shards=` output line, the count, or
                                    one shard's scripts
    shard-receipt (--scripts-from FILE | --all-scripts) --shard K/N --out-dir DIR
                   [--from DIR]     name and hash one shard's recordings
    shard-join (--scripts-from FILE | --all-scripts) --tree SHA --in-dir DIR
                   --out-dir DIR [--matrix JSON] [--of N]
                                    one recordings dir from every shard, or a
                                    refusal per fault

    show                            print the committed closures
    selftest                        pin merge() against a silent shrink (#527)

Nothing here imports the integration; recording does, by running the tests.
"""
from __future__ import annotations

import argparse
import ast
import collections
import contextlib
import hashlib
import io
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLOSURES = ROOT / "tests" / "closures.json"

# Issue #934 (D3-INST): tests/closures_recorded/ holds per-script timing files.
# Two differential guards record with cheap arguments (derive_closures.sh:
# golden.py --only __no_such_scenario__, env_drift.py --cache-key <ref> --all)
# taking sub-second wall time. Standalone runs sized from this table cost
# minutes (the judge measured golden.py at 160.9 s vs 0.4 s recorded).
# The seconds are honest for what was run; the disclosure keeps a reader
# from mistaking them for the cost of a real differential run. Both merge
# paths stamp this text so a partial (--single) repair cannot leave a
# pre-#934 comment alive in the committed file.
CLOSURES_COMMENT = (
    "MEASURED, not written by hand. Regenerate with "
    "tests/derive_closures.sh; the post-merge gate on main re-records "
    "these and fails if this file misses anything a real run touched. "
    "The recorded seconds (tests/closures_recorded/) for the two "
    "differential guards (tests/golden.py, "
    "tests/env_drift.py) time the deliberately cheap stub invocation "
    "derive_closures.sh records with (golden.py --only "
    "__no_such_scenario__, env_drift.py --cache-key <ref> --all), not a "
    "real differential run: a real one costs minutes, the record says "
    "under a second (#934)."
)

# Scripts that are shared plumbing or driven by another script never select on
# their own, mirroring tests/run.sh. Script setup_qa_render.mjs is WIRED into
# the card lane (#101) yet stays unselectable like rolling.py. Making it
# selectable needs Linux derive-lane recordings plus a coordinated
# closures.json update. Its dependencies (card source and payload) are already
# covered by card.mjs's closure, which strace on main will grow with
# dom_stub.mjs next run.
# Script card_browser.mjs, the real-browser layout lane (issue #96), is
# excluded because it requires Chromium. Since no other lane installs
# Chromium, the closures job cannot record it, so it runs in its own job.
# Script nightly_ha.py (#521) goes further: it needs Docker and a Home
# Assistant image, so no gate lane or closures job can run or record it. Its own nightly job runs it.
NOT_A_TEST = {
    "harness.py", "profiles.py", "closure.py", "gate_lock.py",
    # features.py's worker-deadline checks (#3232), a module it imports and
    # runs, kept out of features.py so CodeQL's extraction of that module
    # fits its job limit. Measured through features.py's closure.
    "worker_deadlines.py",
    # The shared fixture plants (R11-ARBITER-PLANT): the fixtures tests/features.py
    # and the seam scripts both read, imported and never run. Measured through
    # the closure of each script importing it.
    "plants.py",
    # The setters of what a solve leaves, imported by the suites that set it.
    "solve_state.py",
    # The process view's population (R11-OWNER-SETUP-PROCESS-VIEW): the
    # install cells features_surface.py imports and card.mjs runs for JSON.
    # Measured through the closure of each script reading it.
    "plant_cells.py",
    # The zone groups' fixture and its contract with the producer
    # (R12-NZONE-CARD-DOCS): plan_view.py and features_surface.py import it.
    # Measured through the closure of each script reading it.
    "zone_rows.py",
    # The case runner and recorder (R11-CI-CASE-SELECT): a gate file below,
    # never a test of its own; tests/entities.py runs its self-test.
    "case_select.py",
    # The comment ratchet (R11-SEAM-comments-tests): an arm of doc_claims.py,
    # which imports and runs it. Measured through doc_claims.py's closure.
    "comment_ratchet.py",
    # Physics metamorphic oracles (B3.3): run in a subprocess by
    # features_model.py (like dst_checks.py), kept NOT_A_TEST so
    # script_runs_per_push stays flat. Measured through features_model.py.
    "physics_metamorphic.py",
    # The lane-skip decision instrument (R9-CI-SKIP): it reads this table to
    # decide whether `fast`/`coverage`/`browser` may report `skipped`, so it
    # is driven by the workflow's decision steps, never by the suite. NOT
    # inert: `tests/entities.py` runs its self-test, so an edit that breaks
    # the decision pins selects that script.
    "lane_skip.py",
    "setup_qa_render.mjs",
    "card_browser.mjs", "nightly_ha.py",
    # The replay lane (round 8, move 2): recorded days through the real
    # coordinator, a step of the nightly `slow` job, and on a pull request
    # only when `replay_reach` below finds its diff reaching what the lane
    # times (tests.yml's `replay` job). NOT inert: `tests/entities.py` drives its
    # invariant controls, its sanitiser over every fixture and the synthetic
    # fixture's regeneration, so a change to any of them selects a script.
    "replay.py",
    # The nightly's reporter (#533): its own `nightly-status` job runs it on
    # every pull request, and it needs the GitHub Actions API, which this suite
    # has neither the network nor the token for. Like `nightly_ha.py` above it
    # is NOT_A_TEST and is NOT inert: `tests/entities.py` imports it and drives
    # its four states, so a change to how it classifies selects a script.
    "nightly_status.py",
    # The delivery ledger replaced `record_status.py` and its `record-status`
    # job. That job reported main's `record` CONCLUSION, which failed on 28 of
    # 40 commits because it required a row RIGHT NOW while the protocol writes
    # batches SOON. No workflow defines a `delivery-status` job; it walks
    # `<last tag>..origin/main`. This suite lacks that remote and asks about
    # the record, not this tree. NOT_A_TEST and NOT inert: `tests/entities.py` imports it
    # and drives both sides of its threshold, so a change to how it classifies
    # selects a script.
    "delivery_status.py",
    # The two instruments beside the gate rather than in it (#195). Each has
    # its own CI job, which is never scoped and runs on every pull request
    # regardless of what this gate selects -- the `card_browser.mjs` argument,
    # one directory over. `coverage_ratchet.py` needs a coverage payload from
    # tools/coverage/coverage_tree.sh, an instrumented re-run of the
    # whole gate, and `mutation_table.py` re-runs gate scripts against a
    # mutated copy of the tree; run.sh running either would have the suite run
    # itself. NOT_A_TEST and NOT inert: `tests/entities.py` imports both and
    # drives their operators and their kill rule, so a change to how either
    # classifies selects a script instead of selecting nothing.
    "coverage_ratchet.py", "mutation_table.py",
    # The CI ratchet (round-9, tvofi's request) enforces one-way budgets over CI
    # cost and code health. It runs in its own push-to-main job from metrics the
    # gate emits, since this suite lacks other jobs' artifacts and Actions API
    # access. Neither test nor inert: `tests/entities.py` imports it to pin its
    # refusal rule, `--record` guard, and null control, so classification
    # edits select that script.
    "ci_ratchet.py",
    # The runner's speed probe (R10-HOTFIX-CI-CRITPATH-4): a step of each
    # heavy CI job, timed by the Actions API, never a test of this suite.
    # NOT_A_TEST and NOT inert: `tests/entities.py` imports it to pin its
    # fixed work and the workflow steps that name it.
    "host_probe.py",
    # The #996 instance counter: the record seat runs it by hand against
    # the issue thread via `gh`, which this suite has neither the network
    # nor the token for, and its verdict is about the record rather than
    # about this tree. NOT_A_TEST and NOT inert: `tests/entities.py`
    # imports it and drives its counting rule, its threshold and its CLI
    # on a fixture thread, so a change to how it counts selects a script.
    "issue996_count.py",
    # The P11 floor arm's library and its record/verify tool (R9-RCA-1869):
    # recording needs `gh` and the network, verifying needs the floor's own
    # Home Assistant, which the nightly-ha job runs it in. NOT_A_TEST and NOT
    # inert: `tests/entities.py` imports it and checks production against the
    # snapshot it reads, so a change to either selects that script.
    "ha_floor.py",
    # The shared DOM stub (#101) and its rig, imported by the four Node
    # harnesses (card.mjs, card_browser.mjs, setup_qa_render.mjs, card_drift.mjs),
    # are libraries and never run. File dom_stub.mjs was missing from v6.1.2 to
    # v6.2.7. Since a selectable script with no closure forces FULL, every
    # scoped PR gate between quietly ran everything.
    "dom_stub.mjs", "card_rig.mjs",
    # Preload for `_record_node` when strace is missing. Not a test.
    "node_fs_trace.mjs",
    # The shared throwaway-repository helper (R9-RCA-stamp-race): a library
    # the scripts that build a scratch git repository import. Its own
    # `--check` and `--self-test` run in governance's instrument-self-tests,
    # which is never scoped. NOT inert: entities.py, layout.py and
    # doc_claims.py import it, so an edit to it selects them.
    "throwaway_git.py",
    # Deterministic all-pairs generality covering-array runner (R12-OWNER-GENERALITY-MATRIX,
    # decision 0018): run on demand with --emit-ledger / --all / --self-test, never wired as
    # a suite lane that raises ci_budgets.json. Not INERT because doc_claims.py's comment
    # ratchet and class_ratchet.py read every tests/*.py file.
    "generality_matrix.py",
    # Shared settled-start thermal plant and whole-house setup outcome lane
    # (R12-OWNER-SETUP-TESTS, p1): run by nightly.yml and the scoped PR selector,
    # never wired into fast. Not INERT because doc_claims.py and class_ratchet.py
    # read every tests/*.py file.
    "house_plant.py",
    "setup_outcomes.py",
}
# dst_checks.py is a test, but features.py runs it in a subprocess; it is
# recorded so its closure can be folded into features.py's, never selected.
DRIVEN_BY_OTHERS = {"dst_checks.py": "features.py"}

# Scripts that run only under SLOW=1 never run in the scoped `fast` job. The
# nightly's `slow` lane runs them directly and unscoped, so their closures
# could never decide anything either. They are excluded rather than recorded
# because recording is slow. Script rolling.py alone takes over an hour under
# the audit hook (62 min vs 37 unhooked), wasting most of a derivation's
# clock on an unused answer.
#
# This is a different exclusion from DRIVEN_BY_OTHERS, which means "another
# script runs this one". Nothing runs rolling.py; the gate simply never
# chooses whether to.
#
# Safety: excluding a script from selection cannot cause it to be skipped
# when it would otherwise have run, because scoping never reaches it. If
# scoping is ever extended to the slow job, this set must shrink first --
# tests/entities.py excludes SLOW_GATED from its full-plan script list.
SLOW_GATED = {"rolling.py"}

# A dependency of another kind: not "what changes this script's answer" but
# "what must run first for it to run at all". Script plan_view.py WRITES the
# payload card.mjs reads. Dropping plan_view.py while picking card.mjs leaves
# the card without a payload, or on a developer box with a stale one. Selecting
# card.mjs selects its producer too.
PRODUCERS = {
    "tests/card.mjs": ["tests/plan_view.py"],
    # The markup gate renders both sides against the same payload.
    "tests/card_drift.mjs": ["tests/plan_view.py"],
    # The setup render reads the same payload (run.sh, lane_e2e). Not selectable
    # (NOT_A_TEST), so only lane_edges reads this entry: a fast shard keeps it
    # with its writer (tools/ci/shards.py).
    "tests/setup_qa_render.mjs": ["tests/plan_view.py"],
}

# ---------------------------------------------------------------------------
# Paths that no test can read, so a change to them cannot break one. This is
# the only claim in this file made by a person rather than a run, so it stays
# tiny AND checked. Function `merge` fails if any appears inside a recorded
# closure, because that proves a test reads it.
#
# Everything else that is not in any closure forces a FULL run. "No test reads
# it" is not something to assume about a file nobody measured.
#
# The list is shorter than it looks like it should be, because the check took
# entries off it:
#
#   README.md, RELEASE_NOTES.md -- tests/entities.py reads both, checking the
#     documented behaviour against the code. They are dependencies.
#   the integration's icon and brand images -- they sit inside
#     custom_components/, so they are inside env_drift.py's rule-widened
#     closure whatever anyone thinks about them, and saying otherwise here is
#     an inconsistency waiting to be believed.
INERT = (
    "LICENSE",
    # The per-span table (R11-CI-CASE-SELECT-P3, design 708c6fc7 section 3).
    # Only `case_select.plan` reads it, and only on a pull request under
    # GATE_SCOPE=auto; every other run runs every span whatever it says, and
    # tools/ci/shards.py reads only its span seconds to balance shards. So a
    # table-only commit changes no script's outcome and selects none; what can
    # be wrong is the table, which `plan`'s `at` check and the nightly's
    # `case_select.py underscoped` read. A plan over a diff that moves it runs
    # whole (case_select.TABLE_REL). `inert_closure_violations` refuses a
    # closure that reads it.
    "tests/case_closures.json",
    # The nightly survivor record (`mutation_table.SURVIVORS`): only
    # `drain_pool`, in the nightly `mutation-ledger` lane, reads it, and
    # `mutation-ledger-push` rewrites it on main. No gate script reads it; the
    # functions that read and write it are pinned in tests/entities.py on
    # temporary files. An unreadable record draws as no record. INERT_EXCEPT
    # overrides this entry: tests/entities.py grades the record's routing.
    "tests/mutation_survivors.json",
    # The private-advisory pointer (#801). GitHub renders it; no gate script
    # reads it. Same class as LICENSE / DISCLAIMER.md: an unclassified root
    # file forced the FULL suite and failed the orphan check on #819.
    "SECURITY.md",
    # The community-standards files GitHub renders (owner's item, round 11):
    # the code of conduct and the issue forms. No gate script reads them.
    "CODE_OF_CONDUCT.md",
    ".github/ISSUE_TEMPLATE/",
    "NOTICE",
    # docs/ except the handover (HANDOVER_DIR below) and the pages a gate
    # script pins (INERT_EXCEPT below, #937 and #939) -- the same split
    # README.md, RELEASE_NOTES.md and tests/README.md needed before it.
    "docs/",
    # R9-RO-5: the governance corpus and the programme record moved out of
    # docs/, .claude/rules/ and tools/audit/briefs/. They are prose. The
    # living handover is the hole is_handover cuts, under dev/programme/ as
    # well as under docs/ so a second copy put back in the old place is
    # unclassified rather than inert. `_is_citation_source` below reads the
    # roles and dimensions contracts and a carry's JSON back out of the prefix.
    "dev/governance/",
    "dev/programme/",
    ".gitignore",
    # Write-once audit EVIDENCE: reports people run by hand, outside the
    # gate. Nothing under tests/ imports or opens the prose, the .out runs,
    # the .json tables or the .sh/.mjs harnesses nobody wired in, and the
    # `merge` check below proves it every time the closures are re-derived.
    # Narrowed from `tools/` (#372): that wider prefix also covered
    # tools/release/stamp.py, live release-critical code that was exempt
    # only by sharing a directory with the evidence. Narrowing to
    # tools/audit/ makes stamp.py an ordinary tracked file the recorder must
    # classify, so a test that imports it pulls its closure in on its own --
    # no exemption, no hidden call site. The prefix no longer covers the
    # round harness .py corpus itself (#995): harness_headers.py's discovery
    # opens every dev/audit/rounds/round*/D*/*.py, so those files are read by
    # the gate and `_is_header_corpus` below takes them out of this claim.
    "tools/audit/",
    # Seat hand-off notes (`handoff/<round>/...`), tracked on a fix branch and
    # read by no gate script, are docs-class prose. Not on main, this prefix
    # covers nothing until a branch carries them. Without it, the unmeasured-file
    # rule forced MODE: FULL, so three seats (#1693, #1694, #1713) derived
    # scope on a scratch commit instead.
    "handoff/",
    # Everything below is here for one reason: a file that is neither in a
    # closure nor on this list forces the WHOLE suite, because an unmeasured
    # file is not a safe skip. That rule is right, and it was quietly costing
    # full runs. Renaming one identifier in setup_qa_render.mjs -- a script
    # people run by hand to eyeball the setup diagram -- ran all sixteen
    # scripts, stress.py included, for a change no test can see.
    #
    # `orphan_files()` below keeps this list honest: it lists every tracked
    # file that is in no closure and on no list, and tests/entities.py fails
    # when that set is not empty. So a new file has to be classified once,
    # deliberately, instead of silently making every gate full.
    # The reorganisation's archive and the audit record that has already
    # moved (R9-RO-4). Same claim as tools/audit/: prose and evidence no gate
    # script opens. The round harnesses under dev/audit/rounds/ are the one
    # read inside it: `_is_header_corpus` (R9-RO-8, #1921) takes them out of
    # this claim, as it took tools/audit/round*/ out of the tools/audit/ one.
    "dev/archive/",
    "dev/audit/",
    ".claude/",
    # R9-RO-6: policy, PR, coverage and device instruments left the
    # INERT prefixes they were under. The directory stays unread except
    # the files INERT_EXCEPT names, which tests/entities.py opens.
    "tools/policy/",
    "tools/pr/",
    "tools/coverage/",
    "tools/devices/",
    # The plan model (`tools/plan/replan.py` and the measured durations it
    # reads) is run by hand at a wave edge and read by the page renderer
    # `tools/audit/seat/plan_page.py`. Gate scripts listed in INERT_EXCEPT open
    # specific files under it (class_ratchet.py, entities.py). An inert home of
    # the same kind as the four above, and `tests/entities.py`'s
    # must-classify check names it too -- a new file there still has to be
    # classified, it is just classified as unread.
    "tools/plan/",
    # Cursor project rules (`.cursor/rules/*.mdc`). Agents load them; nothing
    # under tests/ reads them. Same reason `.claude/` is here -- save the
    # policy files `_is_citation_source` below reads back out of it.
    ".cursor/",
    # Antigravity workspace skills and hooks (.agents/), generated by
    # rules_sync.mjs; nothing under tests/ opens them.
    ".agents/",
    # Orientation for a session that starts cold. Claude Code loads a root
    # CLAUDE.md automatically, which is the whole reason it cannot live under
    # docs/ with the rest of the prose. Nothing under tests/ reads it for its
    # own checks -- unlike README.md and RELEASE_NOTES.md above, which
    # entities.py checks against the code. It is a citation SOURCE, though, so
    # `_is_citation_source` below takes it back off this list for the #2227 arm.
    "CLAUDE.md",
    # The harness-neutral twin of the entry above: ZCode and Codex auto-load a
    # root AGENTS.md instead of CLAUDE.md. It defers to CLAUDE.md and states no
    # policy of its own, and no check reads it either -- except as a citation
    # source, on the entry above's terms. It is still
    # measured policy -- POLICY_GLOBS matches it and policy_budgets.json caps
    # it -- only this gate has no dependency on it beyond that.
    "AGENTS.md",
    "DISCLAIMER.md",
    # The long-term direction page (#3616): prose linked from README.md, read by no gate script.
    "ROADMAP.md",
    # The quality-scale register (#229) sat here until #951 because no gate
    # script read it. Issue #951 ended that. Script tests/entities.py now reads
    # the register to pin coverage-bearing rows, and tests/harness_headers.py
    # executes dev/audit/rounds/round4/D10/qs_rules.py, which reads it too.
    # The file moved to entities.py's closure instead of remaining inert
    # beside a read (the #357 contradiction). hassfest
    # still skips it for custom repos; that is about the external checker,
    # not this gate.
    # The pull-request template. GitHub renders it into a new body; no gate
    # script reads it as a body, though `_is_citation_source` below reads it as
    # a citation source for the #2227 arm. It is NOT under
    # `.github/workflows/`, so the GATE_FILES
    # prefix above does not cover it, and an unclassified file forces the whole
    # suite -- which is how a template edit would otherwise cost a full run.
    # Its headings ARE checked, by policy_lint's pr-body class against the
    # `pr-contract` job's required set, in the governance workflow rather than
    # in this gate.
    ".github/PULL_REQUEST_TEMPLATE.md",
    # GitHub reads it -- for review requests always, for the code-owner check
    # once decision 0008's rule is live; nothing in this gate opens it.
    ".github/CODEOWNERS",
    # Home Assistant blueprint YAMLs, linked from README.md and
    # docs/automations.md and imported by users through HA's blueprint
    # importer -- shipped, read by users, and read by gate scripts in closures.json.
    "blueprints/",
    # tests/card_browser.mjs, tests/setup_qa_render.mjs and tests/throwaway_git.sh
    # left this list (R11-SEAM-comments-tests): doc_claims.py's comment ratchet
    # reads the comments of every tests/ script, so each is in its closure.
    # Its playwright manifest (#1548): the `browser` job copies it beside its
    # package-lock.json for `npm ci`. The lock is NOT listed: tests/entities.py
    # reads every tracked package-lock.json for its integrity fields.
    "tests/pwlane/package.json",
    # No workflow is INERT: tests/entities.py reads every workflow file.
)

# Directories whose files are ONE dependency (design/ledger-layout). Keeping
# one file per ledger row ensures two branches recording different rows touch
# separate paths. Listing every row in a closure would serialize branches on
# one shared line here. Thus any open under these directories records the
# directory, `select` maps changes to it, and rules treat it as real. A changed row selects
# exactly the scripts that read any row -- the same scoping a single-file
# ledger had.
#: Each script's recorded run ({seconds, rc}), one file per script under this
#: directory beside the table, at `<script>.json` (R11-SHARED-LIST-FRAGMENTS
#: K1). One shared `recorded` table in tests/closures.json put every branch
#: that re-recorded any script on one block of one file; a file per script
#: keeps two branches recording different scripts on different paths, the
#: `UNIT_DIRS` ledger layout. `recorded_table` is the one reader and
#: `write_recorded` the one writer.
RECORDED_REL = "tests/closures_recorded/"
UNIT_DIRS = (
    "tests/mutation_ledger/",
    RECORDED_REL,
)


def unit_of(rel: str) -> str:
    """The closure entry a path is recorded and selected as."""
    for unit in UNIT_DIRS:
        if rel.startswith(unit):
            return unit
    return rel


# Changing the gate itself, or how the closures are derived, invalidates every
# closure at once: run everything.
GATE_FILES = (
    "tests/run.sh",
    "tests/closure.py",
    "tests/closures.json",
    "tests/requirements-ci.txt",
    # The hashed constraints every CI `pip install` builds an sdist under
    # (#1548). PyYAML, which every gate script's environment carries, is one
    # such sdist, so a change here changes how the gate's own dependency is
    # built -- the same argument as the requirements file above.
    "tests/requirements-build.txt",
    # File `tests.yml` ALONE, not the whole directory. It defines the job matrix,
    # interpreter versions, installed dependencies, and the GATE_SCOPE the gate
    # runs under. A change to it can alter how every script behaves beyond any
    # recorded closure, which defines a gate file. Other non-listed workflows
    # are read by `tests/entities.py` (while `nightly.yml`, listed below, runs
    # gate scripts directly). An edit selects `tests/entities.py` through its
    # closure instead of forcing every closure. Previously a doc-only change to
    # `governance.yml` forced the full suite, including `tests/stress.py`,
    # taking 23 minutes on the pull request AND on the push to main.
    ".github/workflows/tests.yml",
    # The CI umbrella (R10-CI-LAYOUT). PR 0 lands it as an inert
    # `workflow_dispatch` stub; the umbrella that replaces it calls the Tests
    # lanes and defines the gate's verdict, which is what a gate file means.
    # Listed from the stub on, so the replacing edit is FULL by construction.
    ".github/workflows/ci.yml",
    # Its sweep re-runs `gate` jobs, so it decides which verdict stands at a
    # head as ci.yml does (U0c).
    ".github/workflows/gate-sweep.yml",
    # The umbrella's programs (R10-CI-LAYOUT P2a): the prelude decides the
    # GATE_SCOPE every lane runs under and gate.py is the one required check,
    # so a change here changes the gate's verdict as ci.yml does.
    "tools/ci/",
    # The nightly lanes' workflow and nightly-ha's composite action
    # (R10-CI-LAYOUT PR 1, DESIGN-P1 2(a)): both run gate scripts --
    # tests/rolling.py under SLOW, mutation_table.py, tests/nightly_ha.py --
    # with the arguments and dependencies they set, the criterion above.
    ".github/workflows/nightly.yml",
    ".github/actions/nightly-ha/action.yml",
    # How the closures are DERIVED is as load-bearing as the closures: change
    # a lane here and every recording that follows is taken differently.
    "tests/derive_closures.sh",
    "tests/node_fs_trace.mjs",
    # The skip decision for the heavy Tests lanes: a change here changes
    # which runs those lanes believe they may skip, exactly as a change to
    # run.sh changes what they run. It cannot be a measured closure of
    # itself, so it is a gate file -- the same argument as closure.py.
    "tests/lane_skip.py",
    # R11-CI-CASE-SELECT (design 25fa1f76): the case splitter, runner and
    # recorder. How a long script's cases are cut, run and recorded is as
    # load-bearing as how its closure is derived, so a change runs everything.
    # The per-span table it writes is INERT, not here (P3, design 708c6fc7).
    "tests/case_select.py",
)


# The one hole in `docs/` (#518). Exactly one handover may exist, and
# `tests/entities.py` reads it to say so -- which makes it a dependency, and a
# file cannot be both read by a test and declared unread. Every OTHER
# `docs/handover*.md` is left unclassified on purpose: it is then in no closure
# and on no list, so `select` refuses to skip anything (MODE: FULL) and
# `orphan_files` reports it. A second handover is therefore refused on the pull
# request that adds it, not on the push to main that follows.
# The living file is dev/programme/HANDOVER.md (R9-RO-5). docs/ stays a hole:
# a handover put back there is not inert, so it is an orphan and forces FULL.
HANDOVER_DIRS = ("dev/programme/", "docs/")
HANDOVER_DIR = HANDOVER_DIRS[0]
HANDOVER_STEM = "handover"


def is_handover(rel: str) -> bool:
    """A path whose first segment under a handover directory starts with `handover`.

    Deliberately wider than the one filename: it also catches a dated sibling
    and a `handovers/` directory someone reaches for once the flat name is
    refused, which is the shape the ban would otherwise be one rename from.
    Both directories count, so the living file and a copy put back under
    docs/ are the same class.
    """
    for directory in HANDOVER_DIRS:
        if not rel.startswith(directory):
            continue
        first = rel[len(directory):].lower().split("/", 1)[0]
        if first.startswith(HANDOVER_STEM):
            return True
    return False


# tools/audit/ is INERT because it holds write-once evidence nothing in the gate
# reads. preflight.sh is the exception: tests/entities.py executes it, so a
# change to it must select that script. Left inside the prefix it would be
# declared unread while being read -- the INERT-vs-recorded contradiction #357
# exists to refuse, and the same shape that let tests/nightly_ha.py's blocking
# pin go stale in silence (#533).
#
# The same argument reaches `.claude/workflows/`. The stale-policy-corpus pins
# copy `policy_lint.mjs`, its imports, and its vendored library graph into a
# fixture repository, then run `preflight.sh`. Because POLICY_GLOBS defines
# "what is policy" for this repository, a second copy inside a test is the
# defect CLAUDE.md forbids. Copying it is reading it: left inside the `.claude/` prefix these
# would be declared unread while tests/entities.py opens them on every run.
#
# This is an exact-match list, and the fixture derives its copy set by walking
# those imports, so the two can disagree. A module added to that graph later is
# copied, read, and refused here as the #357 contradiction by name. That
# refusal is the intended degradation: one line to add, never unread files.

# .gitignore left INERT while a gate script reads it is the same contradiction.
# #743 gave tests/card_drift.mjs a `git` call -- claimsAreThisBranchs, the guard
# that stopped it failing branches for another lane's claims -- and every git
# invocation reads .gitignore. CI said so itself: "UNDER-SCOPED: tests/card_drift.mjs
# really reads 1 file(s) the committed closure does not list: .gitignore". It was
# declared unread while being read, so `closures` went red on main and
# closures-autofix could not repair it: merging the recording produces the
# INERT-and-recorded pair #357 exists to refuse, so the bot returns skip-still-fails.
INERT_EXCEPT = (
    "tools/pr/preflight.sh",
    # tests/entities.py reads both (the class catalogue and the policy sweep's
    # known-bad list); CI's closures job said UNDER-SCOPED. The dev/audit/ and
    # dev/governance/ prefixes stay INERT, these two join the recorded closure.
    "dev/audit/config/bugclasses.json",
    "dev/governance/config/policy_known_bad.json",
    # R11-SEAM-comments-tests: tests/doc_claims.py's comment ratchet imports the
    # D5 unit enumerator. Same route as orchestrator_tick.py: tools/audit/ stays
    # INERT, this file joins the recorded closure.
    "tools/audit/text_ledger.py",
    # R11-DOCS-SUPPORTED-INSTALLS: tests/doc_claims.py imports the supported-installs
    # generator and reads its registry (check_supported_installs). CI's closures job
    # said INERT READS UNDER-APPROXIMATED. Same route as text_ledger.py: the prefixes
    # stay INERT, these two join the recorded closure, so an edit selects doc_claims.py.
    "tools/audit/enumerate.py",
    "dev/audit/config/supported_installs.json",
    # R10-FLY-REPLAN-DEFECTS: tests/entities.py runs the orchestrator tick's
    # self-test, whose closure holds roster_lib.py (a roster_lib edit must run it).
    # CI's closures-autofix refused: INERT and read. Same route as the files below:
    # the tools/audit/seat/ files stay INERT, this one moves to the recorded closure.
    "tools/audit/seat/orchestrator_tick.py",
    # R10-CI-PRIORITY-PAUSE: that self-test reads the tier setting (owed-line ranks);
    # dev/audit/ is INERT by prefix, so the file moves to the recorded closure.
    "dev/audit/config/ci_priority.json",
    # tests/entities.py reads the bundle registry; dev/audit/ stays INERT by
    # prefix while this file joins the recorded closure so an edit selects entities.py.
    "dev/audit/config/bundles.json",
    # R11-PRE-SECURITY-PRIVACY: governance.yml and prepr.sh run check-wave-script.mjs,
    # which reads each dimension's owner_only flag here; CI's closures job said
    # INERT READS UNDER-APPROXIMATED, and inert_reads alone leaves it UNDER-SCOPED.
    # It moves to the recorded closure, so a scopes edit selects tests/entities.py.
    "dev/audit/config/scopes.json",
    # R11-OWNER-CARD-STARTUP-LOADING: tests/card.mjs runs `enumerate.py d12-cells`,
    # whose population_axes reads this file. dev/audit/ is INERT by prefix, so the
    # file moves to the recorded closure (an edit selects tests/card.mjs).
    "dev/audit/config/objective.json",
    # ... and that file's own readers: tests/entities.py loads the two new
    # R10-CI-PRIORITY-PAUSE modules (ci_priority.py, ci_pause.py) and runs
    # their self-tests, so the tools/audit/seat/ INERT prefix must not hide them.
    "tools/audit/seat/ci_priority.py",
    "tools/audit/seat/ci_pause.py",
    # R11-CLOSEOUT-POLICY-FRICTION: ci_pause.py imports ci_rerun.py for its inherited-red
    # read, so tests/entities.py's run of that self-test opens it. Same route as ci_priority.py.
    "tools/audit/seat/ci_rerun.py",
    # R11-PRE-STANDING-SCRIPTS: the tick loads the owed watch (its fired-ledger,
    # seat-on and FIRE-OWED reads moved there), so that self-test reads it. Same
    # route as ci_priority.py: the prefix stays INERT, the file joins the closure.
    "tools/audit/seat/owed_watch.py",
    # R11-PRE-ACK-COMPLETION part 2: the tick's self-test feeds the lines it emits through
    # owed_unactioned's reader (the cap line, the design-review line), so that self-test reads it;
    # ci_predict's self-test-reads arm names it UNDER-SCOPED. Same route as owed_watch.py.
    "tools/audit/seat/owed_unactioned.py",
    # R11-HOTFIX-CLOSURES-VERIFY-EIGHT: tests/entities.py parses verify_eight.py's `worker`
    # to pin that it mutates early_cutoff.py only through source_swapped (0cd09e404c), so
    # every run reads it. inert_reads alone left it UNDER-SCOPED: `check` compares a
    # recording against the closure list only. Same route as owed_watch.py.
    "tools/audit/seat/verify_eight.py",
    # R11-INSTR-head-readiness part E: the tick imports open_driver.py at load (`odrv`), so that
    # self-test reads it; ci_predict's self-test-reads arm names it UNDER-SCOPED, at the merge base
    # too. Same route as owed_watch.py.
    "tools/audit/seat/open_driver.py",
    # ... and that self-test reads these three (pr_cap.py, budget_raise_gate.py,
    # app_approve.sh), which ci_predict's self-test-reads arm names UNDER-SCOPED.
    "tools/audit/seat/pr_cap.py",
    "tools/policy/budget_raise_gate.py",
    "tools/pr/app_approve.sh",
    # R10-SEAT-IDENTITY-P5: tests/entities.py reads the seat generator and its
    # self-test (both added by this group). Same route as orchestrator_tick.py:
    # tools/audit/seat/ stays INERT, these two join the recorded closure.
    "tools/audit/seat/seat_gen.py",
    "tools/audit/seat/seat_gen_selftest.py",
    # #2216: tests/entities.py reads the coverage stage, one of the three
    # HPO_CI_METRICS emitters, to pin that it keeps the metrics file from the
    # scripts it runs; left inside the tools/coverage/ prefix it would be
    # declared unread while being read (#357).
    "tools/coverage/coverage_tree.sh",
    # R9-RO-4: tests/entities.py reads tools/pr/README.md. tools/pr/ is INERT
    # (R9-RO-6). Left inside the prefix the note is declared unread while
    # being read, and check refuses the committed table before it compares
    # a recording (#357).
    "tools/pr/README.md",
    # R10-CI-CONCURRENCY: tests/entities.py opens the cancel-superseded job's
    # program (CI's recording at 72a3f1bbd, which closures-autofix could not
    # merge: skip-merge-failed on this pair). Same route as the README above:
    # the tools/pr/ prefix stays INERT, the file moves to the recorded closure.
    "tools/pr/cancel_superseded.py",
    # R10-BODY-CONTRACT-P3: the figure-block renderer and its registry; same route
    # as cancel_superseded.py above (prefix INERT, file moves to the recorded closure).
    "tools/pr/figure_block.py",
    "tools/pr/figure_registry.json",
    # R10-CI-LAYOUT P2b: tests/entities.py imports U5's harness modules (`_u5_load`:
    # run_part.py, unitcheck.py) and opens codeql.yml's program tools/pr/codeql_scope.py
    # (U3's pins). CI's recording on probe #2656 (closures-autofix job 120356230438)
    # refused the merge, skip-merge-failed on these three: INERT and read. Same route as
    # cancel_superseded.py above: the prefixes stay INERT, the files move to the recorded closure.
    "dev/audit/harnesses/r10_ci_layout_u5/run_part.py",
    "dev/audit/harnesses/r10_ci_layout_u5/unitcheck.py",
    "tools/pr/codeql_scope.py",
    # R10-ORCH-PLANPAGE: state_docs.py's self-test (which tests/entities.py runs)
    # builds the plan page from the real roster, so it imports the plan model and
    # opens its measured durations. CI predict (self-test-reads) found both INERT
    # and read. Same route as codeql_scope.py above: the tools/plan/ prefix stays
    # INERT, the two files move to the recorded closure.
    "tools/plan/replan.py",
    "tools/plan/durations.json",
    # Also read by that self-test (the page renderer replan feeds): tools/audit/seat/
    # stays INERT, this file joins the recorded closure.
    "tools/audit/seat/plan_page.py",
    # R11-PRE-PLAN-RENDER: plan_page.py imports the round's phases section, so
    # the same self-test opens it; it joins the recorded closure beside it.
    "tools/audit/seat/plan_phases.py",
    # R11-PLAN-CAPACITY-PAUSES: replan.py (a recorded read above) imports gh_calls'
    # ISO-instant grammar, so tests/entities.py's load of it opens this file. CI's
    # closures job 146495441906 on #4172 was UNDER-SCOPED on it and closures-autofix
    # ended skip-merge-failed (INERT and read). Same route as topic_grammar.py:
    # tools/audit/seat/ stays INERT, this file joins the recorded closure.
    "tools/audit/seat/gh_calls.py",
    # R11-D12-CAUSE-LANGUAGE-POLICY (#4222): tests/entities.py's bytecode-swap
    # census parses verify_eight.py's `worker` from source (0cd09e404c), so the
    # run opens this file. CI's closures job 149347394803 on #4222 was
    # UNDER-SCOPED on it and closures-autofix ended skip-merge-failed (INERT
    # and read). Same route as gh_calls.py: it joins the recorded closure.
    "tools/audit/seat/verify_eight.py",
    # R10-TICK-LEVELS P2: roster_sync.py (already a recorded read above) imports
    # the topic grammar's one owner in-process, so tests/entities.py's load of it
    # opens this file. CI's closures job 128825445404 was UNDER-SCOPED on it and
    # closures-autofix ended skip-merge-failed (INERT and read). Same route as
    # plan_page.py: tools/audit/seat/ stays INERT, this file joins the recorded
    # closure, so an edit to the grammar selects tests/entities.py.
    "tools/audit/seat/topic_grammar.py",
    # R11-INSTR-HEAD-READINESS: tests/entities.py reads head_ready.py (merge_train.py
    # imports it). Same route as topic_grammar.py: the tools/audit/seat/ prefix stays INERT,
    # this file joins the recorded closure.
    "tools/audit/seat/head_ready.py",
    # R11-RECARRY-HEAD-RULE: tests/entities.py's `_recarry_head_fixture` runs
    # review_carry.py beside policy_lint.mjs's `carriedHead`. CI's closures job
    # on #3954 was UNDER-SCOPED on it and closures-autofix ended skip-merge-failed
    # (INERT and read). Same route as topic_grammar.py: tools/audit/seat/ stays
    # INERT, this file joins the recorded closure, so a carry-rule edit selects
    # tests/entities.py.
    "tools/audit/seat/review_carry.py",
    # R11-TRAIN-THROUGHPUT-P2 (#4261): tests/entities.py opens churn_guard.py and
    # its self-test, measured beside the blast rank that reads `parse_verdict` and
    # `standing` (CI's closures job 150924306758 at 8ba549d5: UNDER-SCOPED on both,
    # closures-autofix skip-merge-failed, INERT and read). Same route as
    # review_carry.py: tools/audit/seat/ stays INERT, these join the recorded closure.
    "tools/audit/seat/churn_guard.py",
    "tools/audit/seat/churn_guard_selftest.py",
    # R9-RO-6: the device-fixture scripts moved under tools/devices/, which is
    # INERT. tests/entities.py and tests/features.py import them, so an edit
    # selects those scripts. Left inside the prefix they would be declared
    # unread while being read.
    "tools/devices/gen_device_fixtures.py",
    "tools/devices/measure_prefill_corpus.py",
    # The round-harness exceptions that used to sit here (#817's three round-3
    # files and #951's qs_rules.py) moved to `_is_header_corpus` below. Dynamic
    # discovery in #995 made the read set the whole
    # dev/audit/rounds/round*/D*/*.py corpus. Exact entries cannot track a glob,
    # and maintaining 212 lines is error-prone. Same refusal either way: declaring the prefix unread while
    # the gate opens the files is #357.
    # #937: tests/entities.py reads the configuration reference to pin that
    # it names every shipped options field -- the README's promise about
    # exactly that file. The docs/ prefix stays INERT; the reference moves
    # to entities.py's recorded closure, so an edit to it selects that
    # script instead of skipping.
    "docs/configuration.md",
    # Issue #939 follows the same route for architecture.md. Script
    # tests/entities.py pins module counts, the module map, and the HA boundary
    # against the tree, so contributor docs are a gate dependency, not inert.
    "docs/architecture.md",
    # #941: tests/entities.py drives the real Power Headroom sensor over
    # the fuse x tariff grid and reads the automation examples to pin that
    # they name every state the sensor publishes. Same move as the
    # reference above: the docs/ prefix stays INERT, the file moves to
    # entities.py's recorded closure.
    "docs/automations.md",
    # #1413: tests/doc_claims.py reads the remaining reader docs, the shipped
    # blueprints and the generated model figures to derive the claim set from
    # the documents and the fact set from code, failing closed on a stale-prose
    # contradiction (D5-01/D6-01/D6-03). Same route as the three above: the
    # docs/ and blueprints/ prefixes stay INERT, and each file a gate script
    # opens moves to doc_claims.py's recorded closure, so an edit to it selects
    # that script instead of skipping. A file a gate script reads is a
    # dependency, not inert prose, whatever directory it lives in.
    "docs/dashboard-card.md",
    "docs/ecl110.md",
    "docs/heat-curve.md",
    "docs/how-it-works.md",
    "docs/setup.md",
    # R10-OUTSIDE-CONTRIBUTOR-CYCLE: the contributor guide is a reader doc
    # like the four above, and CI's closures job recorded tests/doc_claims.py
    # and tests/harness_headers.py opening it. Same route: out of the INERT
    # prefix, into those two scripts' recorded closures.
    "docs/CONTRIBUTING.md",
    "docs/img/model/dhw-demand-windows.svg",
    "docs/img/model/dhw-store-decay.svg",
    "docs/img/model/marginal-cop.svg",
    "docs/img/model/make_model_figures.py",
    # R9-WEB-1: tests/doc_claims.py opens the product page to pin every claim
    # on it to the reader documents, so the page is a gate script's read, not
    # inert prose: an edit to it selects doc_claims.py. The self-hosted fonts
    # and the page's images are only stat()ed by that arm (the recorder traces
    # openat), so they stay under the docs/ prefix. The arm also opens
    # DISCLAIMER.md for the page's DISCLAIMER.md#disclaimer claims.
    "docs/index.html",
    # #2298: the image-size arm of tests/doc_claims.py OPENS each PNG a sized
    # <img> on a published page names, to read its IHDR, so those files are
    # its reads, not stat()s: a re-exported screenshot of another height
    # selects the script. The rest of docs/img/ stays under the prefix. A new
    # sized <img> adds its PNG here, as a new reader doc does above.
    "docs/img/card/advisor-light.png",
    "docs/img/card/card-plan-chart.png",
    "docs/img/card/options-hot-water-by-day.png",
    "docs/img/card/plan-why-light.png",
    "docs/img/model/card-dhw-band-weekly.png",
    "docs/img/readme/how-it-works.png",
    "docs/img/setup/01-first-screen.png",
    "docs/img/setup/03-menu.png",
    "docs/img/setup/04-quick-setup.png",
    "docs/img/setup/08-setup-overview.png",
    # R9-WEB-3: the same arm opens the stylesheet the built pages link, to refuse
    # a third-party @import or url() in it; the route docs/index.html took.
    "docs/site/docs.css",
    # R10-ARCH-DOCS-FIRST: the coffee-button arm opens the README button's SVG
    # to compare its light and dark colours with docs.css's tokens, and the
    # doc-wiring arm opens the round-10 roster to resolve the target markers
    # (only when a marker is present). Same route as the stylesheet above: the
    # docs/ and dev/programme/ prefixes stay INERT, the two files move to
    # doc_claims.py's recorded closure.
    "docs/img/brand/coffee.svg",
    # R10-README-GRAPHICS: the Marketplace arm of tests/doc_claims.py opens the manifest and hashes each mermaid
    # figure it names, light and dark, to refuse a block or a PNG that moved without the other. Same route as coffee.svg above:
    # the docs/ prefix stays INERT, and the six files move to doc_claims.py's recorded closure.
    "docs/img/readme/mermaid_figures.json",
    "docs/img/readme/mermaid-how-the-pieces-fit.png",
    "docs/img/readme/mermaid-setup-flow.png",
    "docs/img/readme/mermaid-how-the-pieces-fit-dark.png",
    "docs/img/readme/mermaid-setup-flow-dark.png",
    "docs/img/readme/how-it-works-dark.png",
    "dev/programme/rosters/wave-r10-groups.json",
    # R10-ARCH-DOCS-WIRING: the card-figure arm opens the page-figure record and
    # every listed page PNG to inspect IHDR (the two light PNGs are above). The
    # doc-wiring arm also opens each script that receives an argument from those
    # two pages to verify that argument appears in it. Same route: the prefixes stay INERT, the files move to
    # doc_claims.py's recorded closure.
    "docs/img/card/pages.json",
    "docs/img/card/advisor-dark.png",
    "docs/img/card/health-dark.png",
    "docs/img/card/health-light.png",
    "docs/img/card/plan-dark.png",
    "docs/img/card/plan-light.png",
    "docs/img/card/plan-why-dark.png",
    "docs/img/card/process-card-dark.png",
    "docs/img/card/process-card-light.png",
    "docs/img/card/process-valves-dark.png",
    "docs/img/card/process-valves-light.png",
    "docs/img/card/savings-dark.png",
    "docs/img/card/savings-light.png",
    "docs/img/card/setup-dark.png",
    "docs/img/card/setup-light.png",
    "docs/img/card/tile-dark.png",
    "docs/img/card/tile-light.png",
    "tools/audit/seat/bus.sh",
    "tools/audit/seat/cloud_relay.sh",
    "tools/audit/seat/heartbeat.sh",
    # R10-ARCH-DOCS (#2395): tests/doc_claims.py's machinery_edge_findings opens each file dev/README.md's
    # machinery table cites, for the quoted text that performs the edge.
    "tools/audit/seat/beat_jobs.py",
    "tools/audit/seat/body_push.sh",
    "tools/audit/seat/cloud_dispatch.py",
    "tools/audit/seat/instruments/beatd.py.md",
    "tools/audit/seat/instruments/cloud_dispatch.py.md",
    "tools/audit/seat/instruments/heartbeat.sh.md",
    "tools/audit/seat/instruments/merge_train.py.md",
    "tools/audit/seat/instruments/tick_loop.sh.md",
    "tools/audit/seat/open_pr.sh",
    "tools/audit/seat/postmerge.py",
    "tools/audit/seat/roster_queue.py",
    "tools/audit/seat/tick_loop.sh",
    "DISCLAIMER.md",
    "blueprints/automation/charge_ev_from_grid_headroom.yaml",
    "blueprints/automation/economy_mode_on_price_peak.yaml",
    "blueprints/automation/notify_on_manual_plan.yaml",
    "blueprints/automation/notify_wood_cheaper_window.yaml",
    "blueprints/automation/notifications.yaml",
    ".gitignore",
    # Issue #995, the .gitignore story one lane later: the live-header harness
    # check runs dev/audit/rounds/round4/D6/claims.py, rewriting these caches.
    # Next in the same lane, card_drift.mjs calls `git diff --name-only HEAD`
    # (threeDotFiles), so git hashes that stat-dirty pair. Running strace -f
    # records those opens, triggering UNDER-SCOPED on tests/card_drift.mjs for
    # claims.json and claims.md.
    # The claims harness is frozen evidence, so the churn is not suppressed.
    # Both files leave INERT like .gitignore and enter that script's closure.
    # That over-approximates by content safely because diff names cannot move
    # card_drift's verdict, whereas under-scoping skips scripts.
    # R9-RO-8: origin/main's agreement_py.py, which every PR job restores from
    # base, imports these two from their old home. They stay until R9-RO-9 lands
    # after main carries the updated grader (carry-1922.json). Because
    # tests/entities.py loads governance_cost by path, the tools/audit/ prefix
    # would wrongly mark a read file unread (#357).
    "tools/audit/round4/D11/governance_cost.py",
    "tools/audit/round4/D11/d11lib.py",
    # R10-CI-LAYOUT: tests/entities.py opens these three. Left on the
    # tools/audit/ prefix they are declared unread while being read: the
    # recording files them under inert_reads and also in the closure, and
    # merge refuses that pair. An edit selects entities.py, the
    # tools/policy/agreement.mjs route below.
    "tools/audit/seat/merge_train.py",
    "tools/audit/seat/queue_pre_flight.py",
    "tools/audit/seat/tmp_paths.py",
    # R10-FLY-BUS-BASH32: tests/entities.py loads it for the bare-array rule.
    "tools/audit/seat/bare_array.py",
    # R10-FLOW-AUTOTRAIN: merge_train.py imports these two when tests/entities.py
    # loads it (proof_watch for the verdict grammar, ledger for the sweep's
    # train-stop hold). CI's recording at f3bd78c35 (closures job 121037861937)
    # said UNDER-SCOPED, and closures-autofix refused the merge as INERT and read.
    "tools/audit/seat/ledger.py",
    "tools/audit/seat/proof_watch.py",
    "dev/audit/rounds/round4/D6/claims.json",
    "dev/audit/rounds/round4/D6/claims.md",
    "tools/policy/policy_lint.mjs",
    "tools/policy/brief_lint.mjs",
    "tools/policy/counts.mjs",
    "tools/policy/render_md.mjs",
    # r10-codeql-dependabot: policy_lint.mjs imports it and tests/entities.py
    # imports it directly (the dependabot.yml agreement check).
    "tools/policy/dependabot_contract.mjs",
    # tests/entities.py opens these. Left on the tools/policy/ prefix they
    # are declared unread while being read: the recording files them under
    # inert_reads and also in the closure, and merge refuses that pair.
    # An edit selects entities.py, the policy_lint.mjs route.
    "tools/policy/agreement.mjs",
    "tools/policy/check-wave-script.mjs",
    "tools/policy/field_coverage.mjs",
    "tools/policy/figure_census.mjs",
    "tools/policy/fragments_sync.mjs",
    "tools/policy/friction_issues.mjs",
    "tools/policy/policy_lint_mutants.mjs",
    "tools/policy/rules_sync.mjs",
    "tools/policy/vendor/markdown-it.min.js",
    "tools/policy/vendor/markdown-it.LICENSE",
    # r10-hotfix-nonrequired-reds: tests/entities.py's _pcr_unrestored rule
    # reads the source of every python3 program policy_lint.mjs spawns, and
    # policy_lint.mjs spawns this one. An edit selects entities.py.
    "tools/policy/budget_raise_gate.py",
    # Issue #1240 (D13-03): tests/entities.py reads the wave script to re-derive
    # VERDICT_CLASSES and pin the stats histogram's block-class set. This guards
    # against stale copies, like policy_lint.mjs above. Any file a gate script
    # opens is a dependency, not inert, under any prefix.
    # An edit to the verdict grammar now selects tests/entities.py.
    ".claude/workflows/web-fix-wave.js",
    # r10-codeql-dependabot: tests/entities.py runs `node --check` over every
    # file codeql.yml's paths-ignore matches (the Claude Code workflow scripts)
    # to pin that only unparseable files are ignored -- read, so not inert.
    ".claude/workflows/audit-find.js",
    # R10-FLOW-AUDIT-PLAN: the P3 workflow is a new member of the same glob, so
    # the same `node --check` sweep opens it. CI's closures job named the pair
    # at 2f15a24cd -- "INERT READS UNDER-APPROXIMATED: tests/entities.py:
    # .claude/workflows/audit-plan.js" -- and `closures-autofix` answered
    # skip-merge-failed: the file is read, so calling it inert is the defect.
    ".claude/workflows/audit-plan.js",
    ".claude/workflows/audit-verify.js",
    ".claude/workflows/web-stamp.js",
    ".claude/workflows/web-triage.js",
    # Round 9's batch re-runner for the judge (PLAN R3): tests/entities.py
    # imports it and runs fixture harnesses through it, so a change to it
    # selects that script -- the web-fix-wave.js route, one line.
    "tools/audit/judge_batch.py",
    # #1514: tests/entities.py maps each context in the recorded required set
    # to the job that produces it, and refuses one a body edit can re-report as
    # skipped. The fixture is the list the ruleset reads, so it is a
    # dependency, the web-fix-wave.js route: an edit to it selects entities.py.
    "tools/policy/fixtures/required-contexts.json",
    # #1303 (D13-01): tests/entities.py reads the by-design-red exclusion list
    # and the D13 harness that consumes it, to pin that the harness reads the
    # REGISTERED artifact rather than a copy beside itself (step 11: a check
    # pins the artifact it READS). Both routes are the web-fix-wave.js one --
    # the file a gate script opens is a dependency, not inert prose. The
    # harness path is seven parts (dev/audit/rounds/round5/D13/seat-a/dora_cfr.py),
    # so the `dev/audit/` prefix keeps it INERT and `_is_header_corpus`
    # (six parts) does not reach it: one exact line, by name, as before. The
    # `.json` artifact is under the `.claude/` prefix and never matches
    # `_is_header_corpus` at all. An edit to either now selects
    # tests/entities.py instead of skipping it.
    "dev/governance/config/cfr_exclusions.json",
    "dev/audit/rounds/round5/D13/seat-a/dora_cfr.py",
    # The 9 fixtures that harness READS follow the #1303 route. The check drives
    # `dora_cfr.main()` with `git` patched to raise on its first call. Before
    # that call, `main()` reads `window_merges.json` and one
    # `checkruns_<sha>.json` per merge head, so those 9 opens always happen. A
    # malformed or missing `window_merges.json` reddens the #1303 check before
    # `load_exclusions` runs. Because a read is a dependency, these leave the
    # `dev/audit/` prefix like dora_cfr.py and cfr_exclusions.json. Eight path
    # parts exceed `_is_header_corpus` (six), so each needs an exact line. The
    # other three fixtures in that directory (`prs_graphql.json`, read only
    # after `main()`'s first git call, and the two `pulls_*.json`, which
    # nothing in this route opens) stay INERT.
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_1cc89e020f.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_2de1c18233.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_6fae33b1da.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_72cfa89288.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_ac8b1ecfc5.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_dec0b4ea2d.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_e7139a7f38.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/checkruns_f50dcc90e5.json",
    "dev/audit/rounds/round5/D13/seat-a/fixtures/window_merges.json",
    # Issue #2227: tests/entities.py's cited-program arm loads every program
    # cited by live policy or a carry's `remeasure` under a historical prefix.
    # It then reads the program's source for opened paths on the
    # web-fix-wave.js route. carry-201 commands this one; the other cited
    # programs are already excepted above. An edit to it selects entities.py.
    "dev/audit/rounds/round5/D11/seat-b/corpus_churn.py",
    # R9-FR-10: tests/entities.py loads record_row.py and roster_lib.py by
    # importlib (the record-autofix generator and the branch-to-group lookup)
    # and drives figure_lint.mjs through node, so each is a dependency of a
    # gate script. Left inside their prefixes they would be declared unread
    # while being read -- the #357 contradiction -- and `closures` went red
    # on exactly that at the round-2 head (INERT READS UNDER-APPROXIMATED;
    # the CI recording named all three). Each moves to entities.py's
    # recorded closure, so an edit to one selects that script instead of
    # skipping it -- the preflight.sh and policy_lint.mjs routes.
    "tools/policy/figure_lint.mjs",
    "tools/audit/seat/record_row.py",
    "tools/audit/seat/roster_lib.py",
    # R10-FLY-GH-READ-RETRY: record_row.py imports gh_read.py, the read rule
    # its `_api` reads under, and runs its self_test(), so entities.py's load
    # of the generator reads it the same way -- the ref_privacy.py route below.
    "tools/audit/seat/gh_read.py",
    # R11-GH-READ-PRCONTRACT-WIRE: entities.py's pinned-grader census resolves
    # pr-contract's read runner (#2731), which CI's recording measures as a
    # read, so closures-autofix refused it INERT and read. The gh_read.py route.
    "tools/audit/seat/gh_read_run.py",
    # R9-RO-14: tests/entities.py loads state_docs.py by importlib and runs
    # its self-test. That self-test SPAWNS state-doc generators on subprocess
    # command lines. Because a repo path on a command line is a real dependency,
    # the beat and every generator it runs land in entities.py's closure. Left inside the
    # `tools/audit/` prefix they would be declared unread while being read --
    # the #357 contradiction, measured three times on this list already. They
    # leave the prefix the way record_row.py and roster_lib.py did, so an edit
    # to the beat, or to a generator it runs, selects tests/entities.py
    # instead of skipping it.
    "tools/audit/seat/state_docs.py",
    "tools/audit/seat/plan_table.py",
    "tools/audit/seat/resume_doc.py",
    "tools/audit/seat/handover_prompt.py",
    # #2883: `merge_throughput.py flow` is the FLOW-BOARD.md generator, the
    # fourth state doc's, and it lives beside the seat directory rather than
    # in it. Same route as the four above: state_docs spawns it with its path
    # on the command line, and `_exec_record` records any repo path on a
    # subprocess command line as a read, so it is a read tests/entities.py
    # performs. The pull request that added the call did not re-derive after
    # it, so the committed closure never listed the file and CI's closures job
    # named it -- INERT READS UNDER-APPROXIMATED, run 40548660478.
    "tools/audit/merge_throughput.py",
    # R10-MACHINERY-RATCHETS: tests/entities.py loads machinery_ratchet.py
    # and reads the budgets file it grades through the program's own reader,
    # so both are reads entities.py performs. Same route as the two above:
    # they leave their INERT prefixes, so an edit to either selects
    # tests/entities.py instead of skipping it.
    "tools/audit/machinery_ratchet.py",
    "dev/governance/config/machinery_budgets.json",
    # #2883 round 3: `roster_lib.blob_at` lists a path's tree entry with
    # `git ls-tree ... -- <path>`, and its self-test, which tests/entities.py
    # runs, passes these two roster paths on that command line, so
    # `_exec_record` records each as a read. CI's closures job named the pair
    # (INERT READS UNDER-APPROXIMATED, check-run 122599859589), and the
    # `--single` merge refuses them as INERT and recorded. The route is the one
    # wave-r10-groups.json took for doc_claims.py above: the
    # dev/programme/ prefix stays INERT, and the two files move to
    # entities.py's recorded closure.
    "dev/programme/rosters/critical-path.json",
    "dev/programme/rosters/wave-r9-groups.json",
    # #2310: state_docs.py imports ref_privacy.py, the push guard its push
    # path calls, so entities.py's load of the beat reads it the same way.
    "tools/audit/seat/ref_privacy.py",
    # R12-OWNER-HOME-PATH: state_docs.py's push path also loads content_guard.py,
    # which reads what the push holds; the same read, one module further.
    "tools/audit/seat/content_guard.py",
    # #2554: state_docs.py imports roster_sync.py, the roster-sync step
    # `beat --apply` runs, and roster_sync imports roster_edit.py and
    # carry_audit.py, so entities.py's load of the beat reads all three.
    # closures run 119202770035 was UNDER-SCOPED on exactly these.
    "tools/audit/seat/roster_sync.py",
    "tools/audit/seat/roster_edit.py",
    "tools/audit/carry_audit.py",
    # R9-RO-2b: tests/entities.py opens codeowners_gap.py, the pathspec that
    # the governance restore passes to git on the arm's planted diff. Seven path
    # parts put it outside `_is_header_corpus` (six), while `dev/audit/` kept it
    # INERT. Closures run 37395017010 was UNDER-SCOPED on that read. Filing it
    # under inert_reads left it out of the closure, and merge refuses that pair. It
    # leaves the prefix the way roster_lib.py did, so an edit selects
    # tests/entities.py.
    "dev/audit/rounds/round6/D11/fix/codeowners_gap.py",
    # R9-RO-7: tests/harness_headers.py imports repo_root.py. Three path
    # parts, so `_is_header_corpus` (five) does not reach it and the
    # tools/audit/ prefix would keep it INERT while this gate script reads
    # it. It leaves the prefix the way judge_batch.py did. The mjs and sh
    # copies stay on the prefix: the scan's child opens them, strace -f
    # records that under inert_reads, and the hook does not follow the child.
    "tools/audit/repo_root.py",
    # R9-RO-7: tests/entities.py opens these eight tools/policy scripts.
    # The tools/policy/ prefix kept them INERT. Filing them under
    # inert_reads left them out of the closure, and merge refuses the pair
    # of INERT and recorded. closures job 112576325018 was UNDER-SCOPED on
    # that read. They leave the prefix the way figure_lint.mjs did, so an
    # edit selects tests/entities.py.
    "tools/policy/agreement.mjs",
    "tools/policy/check-wave-script.mjs",
    "tools/policy/field_coverage.mjs",
    "tools/policy/figure_census.mjs",
    "tools/policy/fragments_sync.mjs",
    "tools/policy/friction_issues.mjs",
    "tools/policy/policy_lint_mutants.mjs",
    "tools/policy/rules_sync.mjs",
    # R10-TRAIN-HOLD (issue #2302): tests/entities.py reads this file's
    # HOLD_REF constant so the record beat's ref name and the train's match.
    # That is the TRAIN-HOLD block's cross-half pin. Keeping `tools/audit/` INERT
    # while entities.py opens this file caused #357's contradiction in run
    # 0c216ecc. It leaves the prefix like record_row.py so edits select
    # tests/entities.py.
    "tools/audit/seat/merge_train.py",
    # R10-RECORD-API-O1: tests/entities.py runs the burst replay to pin that
    # it counts demand as record + enumerate + rest. The dev/audit/harnesses/
    # prefix kept it INERT while entities.py opens it, and closures-autofix
    # refused the merge, skip-merge-failed on this pair (job 123595508827).
    # It leaves the prefix the way the U5 harnesses did; enumerate_api_calls.py
    # stays INERT, read only by the replay's child under inert_reads.
    "dev/audit/harnesses/record_burst_replay.py",
    # R10-WHY-NOW-WIDGET: tests/features.py imports this harness and drives
    # its `comfort_schedule`, so a caller left on the old
    # `_build_comfort_bounds` shape fails a named check. The
    # dev/audit/harnesses/ prefix kept it INERT while features.py opens it:
    # closures job 128558742815 was INERT READS UNDER-APPROXIMATED, and
    # closures-autofix ended skip-merge-failed on the pair. It leaves the
    # prefix the way record_burst_replay.py did, so an edit selects
    # tests/features.py.
    "dev/audit/harnesses/r10_demand_overbook.py",
    # R10-DEPENDABOT-3414-COMPAT: tests/entities.py imports this harness and
    # runs its `--tree` reader over every hash lock, so an edit selects it.
    "dev/audit/harnesses/dependabot_stale_hash.py",
    # R11-OWNER-FEATURES-SPLIT: tests/entities.py imports the freeze harness
    # and runs its `tree_refusals` over tests/features.py, so an edit to the
    # seam rule or the refusals selects it.
    "dev/audit/harnesses/features_freeze.py",
    # R11-OUTSIDE-DHW-APPROACH-LEARNER: tests/features_plan.py drives the learner
    # through Bankaifan's series (#3529), so an edit to the fixture selects it.
    "dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json",
    # R11-MUTATION-SURVIVOR-ROUTING: tests/entities.py now reads the committed
    # survivor register and, through the routing grade, these two tools/audit/
    # scripts. Closures job 145952155874 was INERT READS UNDER-APPROXIMATED on
    # all three, and
    # closures-autofix ended skip-merge-failed. Same route as
    # orchestrator_tick.py: the prefixes stay INERT, the files join the
    # recorded closure, so an edit to any of them selects tests/entities.py.
    "tests/mutation_survivors.json",
    "tools/audit/check_scopes.py",
    "tools/audit/enumerate.py",
    # R12-HARN-D15-REPLAY: tools/replay/dbg_bundle_gen.py's gate checks, which
    # tests/entities.py runs, execute the restart reader over planted tags and a
    # planted restart, so an edit to it can turn that script red.
    "dev/audit/harnesses/d15_restart_gaps.py",
)


def _is_header_corpus(rel: str) -> bool:
    """The live-header harness corpus tests/harness_headers.py DISCOVERY opens.

    Function ``_discover()`` globs ``dev/audit/rounds/round*/D*/*.py`` and
    ``dev/audit/harnesses/*.py``, and reads each match's full file for the
    ``live-header`` marker. Every matching file is a read the recorder sees,
    whether executed or marked or not. A change to any of them can flip the
    executed set itself. Issue #817 moved the first three out of the
    ``tools/audit/`` INERT prefix one exact-match line at a time. Issue #951
    moved a fourth, and #995's dynamic discovery turned the class into the
    whole corpus (212 files at landing, one more per harness). The
    claim is the SHAPE of the read set, stated once, mirroring the glob --
    including the ``__init__.py`` guard, which the discovery check applies
    before the read, so such a file stays unopened and inside the prefix.

    Both directions stay checked. A gate read OUTSIDE this shape (like a
    harness reading evidence .md/.json, or an uncovered directory) lands in a
    closure while still INERT. Function `merge` or `check` then refuses the
    pair (#357). A file this predicate names that no closure covers
    shows up in `orphan_files()` and forces the FULL suite -- so neither
    widening nor narrowing this rule can rot silently.
    """
    parts = rel.split("/")
    # R9-RO-8: the corpus moved under dev/audit/rounds/, one segment deeper
    # (tvofi D3). A five-part tools/audit/round*/D*/*.py path is no longer the
    # read, so it stays inside the tools/audit/ prefix.
    return (
        len(parts) == 6
        and parts[0] == "dev" and parts[1] == "audit" and parts[2] == "rounds"
        and parts[3].startswith("round") and parts[4].startswith("D")
        and parts[5].endswith(".py") and parts[5] != "__init__.py"
    ) or (
        len(parts) == 4
        and parts[0] == "dev" and parts[1] == "audit" and parts[2] == "harnesses"
        and parts[3].endswith(".py") and parts[3] != "__init__.py"
    )


def _is_archscore(rel: str) -> bool:
    """The architecture score's own files (R9-EG-A1).

    ``tests/arch_score.py`` imports the code, measures through
    ``tests/structure.py``, reads the stored corpus vectors and the pinned
    verdicts, and runs every planted and red-team script, so each of them is a
    dependency of that script and none is inert. Stated as the directory's shape
    and not as one line per file: the corpus alone is a vector per commit, and a
    list nobody keeps honest is what ``_is_header_corpus`` replaced. ``ABOUT.md`` is
    one of them: ``hub_reaches`` holds its reach table to the script's own.
    """
    return rel.startswith("tools/audit/archscore/")


def _is_class_ratchet(rel: str) -> bool:
    """The class ratchet's enumerators and their record (R11-CLASS-RATCHET): ``tests/class_ratchet.py``
    runs every module under ``tools/audit/classes/`` and reads ``dev/audit/config/class_ratchet.json``,
    so an edit to one selects it; stated as the directory's shape, as ``_is_archscore`` is."""
    return rel.startswith("tools/audit/classes/") or rel == "dev/audit/config/class_ratchet.json"


# The text tests/entities.py's N-move-stale-path arm reads for cited programs
# covers a CARRY's JSON (`remeasure` command) and live POLICY text. For policy
# text, the arm asks policy_lint.mjs's `policyFiles()` for POLICY_GLOBS instead
# of copying them. The shapes below match that corpus after the move map:
# pre-move names from policyFiles() resolve to `.claude/rules/` and
# `dev/governance/{roles,dimensions}/`, where the arm opens them. The two
# cannot drift unnoticed. If policyFiles() returns a file missed here,
# entities.py's source-select check fails, while extra files fail
# `orphan_files`.
#
# Reading them from the worktree is what makes an edit to one select
# tests/entities.py instead of skipping it. Left INERT (their old shape), the
# citation half runs only on the push to main. Handover #518 and nightly lane
# #533 each closed that late-gate shape by reading the file in a gate script
# (#2312, F2).
_CITATION_POLICY = (
    r"CLAUDE\.md",
    r"AGENTS\.md",
    r"tests/README\.md",
    r"dev/audit/README\.md",
    r"\.github/PULL_REQUEST_TEMPLATE\.md",
    r"\.claude/workflows/web-fragments\.md",
    r"\.claude/skills/[a-z0-9-]+/SKILL\.md",
    r"\.claude/rules/[a-z0-9-]+\.md",
    r"dev/governance/roles/[A-Za-z0-9_.-]+\.md",
    r"dev/governance/dimensions/[A-Za-z0-9_.-]+\.md",
    r"dev/governance/dimensions/criteria/[A-Za-z0-9_.-]+\.md",
)


def _is_citation_source(rel: str) -> bool:
    return (rel.startswith("dev/programme/carries/") and rel.endswith(".json")) or \
        any(re.fullmatch(p, rel) for p in _CITATION_POLICY)


def is_inert(rel: str) -> bool:
    if (is_handover(rel) or rel in INERT_EXCEPT or _is_header_corpus(rel)
            or _is_archscore(rel) or _is_class_ratchet(rel) or _is_citation_source(rel)):
        return False
    return any(rel == p or (p.endswith("/") and rel.startswith(p)) for p in INERT)


def orphan_files() -> list[str]:
    """Tracked files that are in no closure and on no list.

    Each one forces the FULL suite when touched, because `select` refuses to
    skip a script on the strength of a file it has never measured. That refusal
    is correct; a long list of orphans is not. This is the list, so a test can
    hold it at zero and a new file gets classified once instead of silently
    making every gate full.

    A file belongs in exactly one of four places: a measured closure (a test
    reads it), `INERT` (nothing in the gate reads it), `GATE_FILES` (changing
    it invalidates every closure), or `SLOW_GATED` (a test this gate does not
    run). Anything else is an oversight.
    """
    import subprocess

    tracked = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True
    ).stdout.split()
    if not CLOSURES.exists():
        return []
    closures = json.loads(CLOSURES.read_text())["closures"]
    covered = {f for files in closures.values() for f in files}
    selectable = set(selectable_scripts())
    slow = {f"tests/{name}" for name in SLOW_GATED}
    return sorted(
        f
        for f in tracked
        if f not in covered
        and unit_of(f) not in covered
        and f not in selectable
        and f not in slow
        and not is_inert(f)
        and not is_gate_file(f)
    )


def is_gate_file(rel: str) -> bool:
    return any(rel == p or (p.endswith("/") and rel.startswith(p)) for p in GATE_FILES)


def inert_closure_violations(closures: dict[str, list[str]]) -> list[str]:
    """Files declared INERT ("nothing in the gate reads this") that also
    appear inside a recorded closure ("a test does read this"). The two
    declarations contradict, and the recorded trace is the one taken from a
    running process, so a hit here means either INERT is wrong or the
    recorder over-approximated (#357). `merge` has refused a fresh
    re-derivation on this since it was written; the closures CI job runs
    `--record-only` and never calls `merge`, so nothing on that path ever
    asked the question. Called from both `merge` (a fresh fold) and `check`
    (the committed table, which is what the CI job that never reaches
    `merge` actually validates)."""
    return sorted({f for files in closures.values() for f in files if is_inert(f)})


def test_scripts() -> list[str]:
    """Every runnable test script, as repo-relative paths."""
    out = []
    for p in sorted(list((ROOT / "tests").glob("*.py")) + list((ROOT / "tests").glob("*.mjs"))):
        if p.name in NOT_A_TEST:
            continue
        out.append(str(p.relative_to(ROOT)))
    return out


def selectable_scripts() -> list[str]:
    return [
        s
        for s in test_scripts()
        if Path(s).name not in DRIVEN_BY_OTHERS and Path(s).name not in SLOW_GATED
    ]


def suite_order(names) -> list[str]:
    """The suite's order for ``names``, with the PRODUCERS edge honoured.

    ``test_scripts`` returns ``sorted()``, which is run.sh's order for almost
    every script -- but not for the card pair. ``sorted()`` puts
    ``tests/card.mjs`` ("c") ahead of ``tests/plan_view.py`` ("p"), while
    run.sh runs the plan payload's producer first, because the card reads the
    file plan_view.py writes. Honouring PRODUCERS for membership and then
    reordering into bare suite order undid it for position: the scoped
    re-record ran the card against no payload and failed (#1146). Here every
    producer is moved ahead of the consumers that need it; every other script
    keeps suite order.
    """
    scripts = selectable_scripts()
    pending = set(names)
    out: list[str] = []
    while pending:
        for s in scripts:
            if s in pending and not any(p in pending for p in PRODUCERS.get(s, ())):
                out.append(s)
                pending.discard(s)
                break
        else:
            # A cycle among producers would spin forever. PRODUCERS is a plain
            # "runs first" map with none today; emit the remainder in suite
            # order so a caller still gets a list rather than hanging the gate.
            out += [s for s in scripts if s in pending]
            break
    return out


# ---------------------------------------------------------------------------
# recording


def _pyc_source(path: Path) -> Path | None:
    """The .py a ``__pycache__`` bytecode cache was compiled from, or None.

    PEP 3147 layout only: ``<dir>/__pycache__/<stem>.<tag>.pyc`` stands for
    ``<dir>/<stem>.py``. Anything else found under ``__pycache__`` -- a
    tagless name, a nested directory, a non-.pyc file -- is not a cache the
    import machinery reads, and maps to nothing.
    """
    if path.parent.name != "__pycache__":
        return None
    parts = path.name.split(".")
    if len(parts) < 3 or parts[-1] != "pyc":
        return None
    return path.parent.parent / (".".join(parts[:-2]) + ".py")


def _rel(path: str) -> str | None:
    """Repo-relative path, or None when the path is outside the repo.

    A bytecode-cache .pyc maps to the source it was compiled from (#1309),
    so a warm-__pycache__ load attributes the same file a cold one does.
    """
    if not path:
        return None
    try:
        p = Path(path)
        if not p.is_absolute():
            p = Path.cwd() / p
        p = Path(os.path.normpath(str(p)))
        rel = p.relative_to(ROOT)
    except (ValueError, OSError):
        return None
    s = str(rel)
    if s.startswith(".git/") or s == ".git":
        return None
    if "__pycache__" in s:
        # A .pyc open is a source read in disguise (#1309). On a warm cache the
        # import machinery opens only bytecode, never `.py`. Modules loaded via
        # spec_from_file_location + exec_module without sys.modules (like
        # dev/audit/rounds/round4/D11/governance_cost.py and tools/release/stamp.py
        # in tests/entities.py) miss the end-of-run sweep. A warm-box derivation
        # then omits them, and check() reads the miss as "safe: over-scoped". The cache file is
        # the one observable handle on that load, so attribute the source
        # it was compiled from. A cache whose source is gone, or a non-.pyc
        # file parked under __pycache__, still attributes nothing.
        src = _pyc_source(p)
        if src is None:
            return None
        p = src
        try:
            s = str(p.relative_to(ROOT))
        except ValueError:
            return None
    # The instrument is not a dependency of what it measures. Its table is
    # different: changing tests/closures.json only runs scripts whose entry
    # changed. Because tests/entities.py pins `select` and `affected` against
    # that table, entities.py must carry closures.json in its closure (R9-F10.9).
    if s == "tests/closure.py":
        return None
    # A DIRECTORY is not a dependency. The audit hook sees `open` on directories
    # too (os.scandir, os.listdir, tree walks), yet directories carry no content
    # to stale against. Recording them caused #356's `--single` run to add bare
    # `golden` and `tests` entries for tests/entities.py missing from a full
    # re-derive. Helper `check` then flagged an under-approximation naming
    # nonexistent files, breaking `closures` for scoped PRs (#365). Anything
    # that is not a regular file goes the same way: a path opened and unlinked
    # within the run is not a dependency either.
    try:
        if not p.is_file():
            return None
    except OSError:
        return None
    return unit_of(s)


def _exec_record(script: str, out_path: str, extra_args: list[str]) -> int:
    """Run `script` in this process under an audit hook and dump its record."""
    opened: set[str] = set()
    spawned: list[list[str]] = []

    def hook(event, args):  # noqa: ANN001 - audit hook signature
        try:
            if event == "open":
                p = args[0]
                if isinstance(p, (str, bytes, os.PathLike)):
                    r = _rel(os.fsdecode(p))
                    if r:
                        opened.add(r)
            elif event in ("compile", "exec"):
                pass
            elif event in ("subprocess.Popen", "os.exec", "os.posix_spawn"):
                argv = args[1] if event == "subprocess.Popen" else args[1]
                try:
                    spawned.append([os.fsdecode(a) for a in argv])
                except Exception:
                    pass
        except Exception:
            pass

    started = time.time()
    rc = 0
    sys.argv = [script, *extra_args]
    sys.addaudithook(hook)
    import runpy

    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as exc:
        rc = int(exc.code or 0) if not isinstance(exc.code, str) else 1
    except BaseException:  # noqa: BLE001 - a failing test still has a closure
        import traceback

        traceback.print_exc()
        rc = 1

    modules = set()
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None)
        if f:
            r = _rel(f)
            if r:
                modules.add(r)

    # Any repo path that showed up on a subprocess command line is a real
    # dependency too -- that is how features.py reaches tests/dst_checks.py.
    for argv in spawned:
        for a in argv:
            r = _rel(a)
            if r and (ROOT / r).exists():
                opened.add(r)

    record = {
        "script": _rel(str(Path(script).resolve())),
        "rc": rc,
        "seconds": round(time.time() - started, 1),
        "files": sorted(opened | modules),
        "inert_reads": sorted(f for f in opened if _is_real_file(f) and is_inert(f)),
        "spawned": [" ".join(a) for a in spawned][:200],
        "how": "audithook+sys.modules",
        "argv": [script, *extra_args],
    }
    Path(out_path).write_text(json.dumps(record, indent=1))
    return rc


_STRACE_OPEN = re.compile(r'openat\([^,]+,\s*"([^"]+)"')


def _require_strace() -> None:
    if shutil.which("strace"):
        return
    print(
        "closure: node recording requires strace, which is not available on "
        f"{platform.system()} ({platform.machine()}). "
        "Re-derive node scripts (tests/*.mjs) on Linux or anywhere strace is "
        "installed; CI's closures job records on Linux.",
        file=sys.stderr,
    )
    raise SystemExit(1)


def _record_node(script: str, out_path: str, env: dict) -> int:
    """Record a node script's repo file reads.

    Linux CI uses strace (openat). Darwin has no strace; SIP blocks dtruss.
    The portable path is ``node --import tests/node_fs_trace.mjs``: wrap
    ``fs`` and the ESM loader. Over-approx is safe; under-approx is not.
    """
    if shutil.which("strace"):
        return _record_node_strace(script, out_path, env)
    return _record_node_preload(script, out_path, env)


def _record_node_strace(script: str, out_path: str, env: dict) -> int:
    _require_strace()
    trace = Path(out_path).with_suffix(".strace")
    started = time.time()
    cmd = ["strace", "-f", "-qq", "-e", "trace=openat", "-o", str(trace),
           "node", script]
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    files = set()
    for line in trace.read_text(errors="replace").splitlines():
        m = _STRACE_OPEN.search(line)
        if m:
            r = _rel(m.group(1))
            if r and _is_real_file(r):
                files.add(r)
    trace.unlink(missing_ok=True)
    return _write_node_record(script, out_path, proc, files, "strace", started)


def _record_node_preload(script: str, out_path: str, env: dict) -> int:
    sink = Path(out_path).with_suffix(".nodeopens")
    started = time.time()
    e = dict(env)
    e["CLOSURE_ROOT"] = str(ROOT)
    e["CLOSURE_NODE_TRACE"] = str(sink)
    preload = (ROOT / "tests" / "node_fs_trace.mjs").resolve().as_uri()
    cmd = ["node", "--import", preload, script]
    proc = subprocess.run(cmd, cwd=ROOT, env=e, capture_output=True, text=True)
    files = set()
    if sink.exists():
        try:
            files = {unit_of(f) for f in json.loads(sink.read_text()) if (ROOT / f).is_file()}
        except json.JSONDecodeError:
            files = set()
        sink.unlink(missing_ok=True)
    Path(str(sink) + ".mod").unlink(missing_ok=True)
    return _write_node_record(
        script, out_path, proc, files, "node-fs-trace", started)


def _write_node_record(
    script: str, out_path: str, proc: subprocess.CompletedProcess,
    files: set[str], how: str, started: float,
) -> int:
    record = {
        "script": script if not Path(script).is_absolute() else _rel(script) or script,
        "rc": proc.returncode,
        "seconds": round(time.time() - started, 1),
        "files": sorted(files),
        "spawned": [],
        "how": how,
        "stdout_tail": proc.stdout[-2000:],
        "stderr_tail": proc.stderr[-2000:],
    }
    Path(out_path).write_text(json.dumps(record, indent=1))
    return proc.returncode


def _warm_index() -> None:
    """Refresh git's stat cache, so a record is the script's and not the runner's.

    A closure is supposed to be a property of the script and the tree. It was
    also, silently, a property of the checkout's git index. Command `git diff
    --name-only HEAD` (run by tests/card_rig.mjs's threeDotFiles and
    tests/env_drift.py's three_dot_files) reads the CONTENT of stale index
    entries. Any stat-only difference has to be verified before git calls the
    file unchanged, and strace records those reads. So on a worktree whose
    index is stat-stale for every entry, the recording is the whole tracked
    tree. Record #1243 for card_drift.mjs held 976 files (978 tracked minus
    two `_rel` filters) against 78 committed, causing the 898-file
    UNDER-SCOPED line. The same effect is the 2-file case INERT_EXCEPT
    documents for #995, which must stay recorded. There the pair git hashed was
    stat-DIRTY, because harness_headers.py had just rewritten it.

    What separates the two is why the entry is stale, and only one of them is
    the script's business. Command `git update-index --refresh` is the same
    verification, done once here outside the instrument. Git re-hashes what it
    must and persists the result to .git/index, so a stat-stale-but-unchanged
    entry avoids reads during recording. Files that genuinely differ from HEAD
    stay stale, are hashed by the run itself, and enter the closure. This
    cannot drop a file in a diff list, so the #995 pair keeps entering
    card_drift.mjs's closure.

    It also made the full re-derive green and the scoped one red on the same
    tree. The full arm records tests/card.mjs (the same three git commands by
    the same rig) before card_drift.mjs, warming the index. The scoped arm
    records only the diff's scripts, and #1243's scoped set (entities.py,
    env_drift.py, golden.py, plan_view.py, card_drift.mjs) refreshes nothing.

    Best effort on purpose. The lanes of a full derive record in parallel, and a
    .git/index another lane is rewriting has a lock; that leaves the measurement
    exactly as it is without this function. Nothing here may fail a record.
    """
    for attempt in range(3):
        try:
            proc = subprocess.run(
                ["git", "update-index", "-q", "--refresh"],
                cwd=ROOT, capture_output=True, text=True)
        except OSError:
            return
        # --refresh exits 1 for an entry that genuinely needs updating, which is
        # the normal case here (a script that rewrites a tracked file, the
        # register caches of #995). Only .git/index.lock is worth a retry.
        if "index.lock" not in (proc.stderr or ""):
            return
        if attempt < 2:
            time.sleep(0.5)


RECORDING_ENV = "HPO_CLOSURE_RECORDING"


def record(script: str, out_dir: Path, args: list[str] | None = None) -> int:
    _warm_index()
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / (Path(script).name + ".json")
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "tests" / "hastub") + os.pathsep + env.get("PYTHONPATH", "")
    # Tells the script it is being recorded, not graded: stress.py then prints
    # a CPU or wall-clock miss instead of failing on it, because beside two
    # other recording lanes and this hook the ratio measures the recorder. A
    # run that reached its end and exited 1 on a timing verdict otherwise
    # reads as truncated, and `skip-failed-recording` left a real UNDER-SCOPED
    # for a human three times on #1987 (dev/audit/rca/R9-RCA-stress-recording.md).
    env[RECORDING_ENV] = "1"
    if script.endswith(".mjs"):
        return _record_node(script, str(out), env)
    cmd = [sys.executable, str(ROOT / "tests" / "closure.py"), "--exec-record", script,
           str(out), *(args or [])]
    if not shutil.which("strace"):
        return subprocess.run(cmd, cwd=ROOT, env=env).returncode
    # The audit hook sees this process only. Child processes like a `python -P`
    # driver or plan_view.py under doc_claims.py read files unseen by the hook,
    # leaving only argv in the record. Selection skipped scripts on changes to
    # those files (R9 D14-s5-01: 22 hastub modules under deployment_shape.py).
    # Where strace exists, such as CI's Linux recorder, the run traces every
    # child and unions both observations.
    trace = out.with_suffix(".strace")
    proc = subprocess.run(["strace", "-f", "-qq", "-y", "-e",
                           "trace=openat,execve,clone,clone3,fork,vfork",
                           "-o", str(trace), *cmd], cwd=ROOT, env=env)
    _union_strace(out, trace)
    return proc.returncode


# `openat(..., "path", ...) = 3</resolved/path>`: with -y strace prints the
# path the returned descriptor names, absolute whatever the child's cwd.
_STRACE_FD = re.compile(r'openat\([^,]+,\s*"(?:[^"\\]|\\.)*"[^)]*\)\s*=\s*\d+<([^>]+)>')


_STRACE_PID = re.compile(r"^(\d+)\s+")
# An execve or a fork can be split by another process's line into
# `<unfinished ...>` and `<... NAME resumed>`; the path is on the first half.
_STRACE_EXEC = re.compile(r'execve\("([^"]+)"')
_STRACE_RESUMED = re.compile(r"<\.\.\. (execve|clone3?|v?fork) resumed>")
_STRACE_SPAWN = re.compile(r"\b(clone3?|v?fork)\(")
_STRACE_RET = re.compile(r"\)\s*=\s*(-?\d+)")


def strace_files(trace: Path, inert: bool = False) -> set[str]:
    """The repo files Python (and, when `inert=False`, node) children opened.

    With `inert=True` it returns the INERT files Python processes opened, which
    `_union_strace` files under `inert_reads` (R9-F10.9d). Keeping `inert=True`
    python-only prevents node policy linters from flooding `inert_reads`.

    Only a process whose last exec was a tracked interpreter, and what it forks
    without exec, counts. That covers Python children importing files the hook
    misses (R9 D14-s5-01) and node children opening non-INERT repo files
    (#4573, e.g. `tools/policy/vendor/markdown-it.min.js`). A `git` child's
    reads are a content scan whose result reaches the script as git's output
    (`_warm_index`).

    A child's read of an INERT path is dropped from the closure. The list is
    the classification, and the docs-only skip `affected` rests on it.
    Measured at R9 F10.3, tests/harness_headers.py's round-harness children
    read five such files (DISCLAIMER.md, LICENSE, three docs/ pages). Moving
    them into a closure is a reclassification for the owner.
    """
    files = set()
    py: set[str] = set()
    execd: set[str] = set()  # a child's exec can print before its fork returns
    pending: dict[str, str] = {}
    prefixes = ("python",) if inert else ("python", "node")
    for line in trace.read_text(errors="replace").splitlines():
        pid_m = _STRACE_PID.match(line)
        pid = pid_m.group(1) if pid_m else ""
        resumed = _STRACE_RESUMED.search(line)
        call = resumed.group(1) if resumed else None
        e = _STRACE_EXEC.search(line)
        if e:
            call, pending[pid] = "execve", e.group(1)
        elif call is None and _STRACE_SPAWN.search(line):
            call = "spawn"
        ret = _STRACE_RET.search(line)
        if call == "execve":
            if ret and ret.group(1) == "0" and pid in pending:
                execd.add(pid)
                if Path(pending.pop(pid)).name.startswith(prefixes):
                    py.add(pid)
                else:
                    py.discard(pid)
            continue
        if call is not None:
            child = ret.group(1) if ret else ""
            if pid in py and child not in execd and int(child or 0) > 0:
                py.add(child)
            continue
        if pid not in py:
            continue
        m = _STRACE_FD.search(line)
        if m:
            r = _rel(m.group(1))
            if r and _is_real_file(r) and is_inert(r) == inert:
                files.add(r)
    return files


def _union_strace(out: Path, trace: Path) -> None:
    """Fold a traced run's repo reads into the audit-hook record at `out`."""
    try:
        seen = strace_files(trace)
        inert_seen = strace_files(trace, inert=True)
        rec = json.loads(out.read_text())
    except (OSError, json.JSONDecodeError):
        return
    finally:
        trace.unlink(missing_ok=True)
    rec["files"] = sorted(set(rec["files"]) | seen)
    rec["inert_reads"] = sorted(set(rec.get("inert_reads", ())) | inert_seen)
    rec["how"] = rec.get("how", "") + "+strace"
    out.write_text(json.dumps(rec, indent=1))


# ---------------------------------------------------------------------------
# merging and rules


def _is_real_file(rel: str) -> bool:
    """Keep files that exist. A trace also catches directory opens (`tests`,
    `golden`) and paths a run probed and did not find; neither is something a
    change can be made to, and a directory in a closure would match nothing."""
    p = ROOT / rel
    if rel in UNIT_DIRS:
        return p.is_dir()
    return p.is_file()


# The one part of the integration a behaviour capture cannot reach.
#
# Helper `_widen` gives env_drift the WHOLE integration because no tracer can
# see which files a capture in another worktree depended on. That covers every
# Python file, though not the bundled card. Module frontend.py registers
# `www/` as a static HTTP directory without opening it, so a capture never
# reads its bytes.
#
# Measured before narrowing the rule, both captures on the same tree with
# `env_drift.py --capture . <out> --all`:
#
#   null control     card asset edited (`www/heatpump-optimizer-card.js:14`,
#                    CARD_VERSION 5.4.20 -> 9.9.99): all 55 scenarios
#                    byte-identical, sha256
#                    294c98fb07f7bac0e16342a13a34c354577cf88c60bc9a1e73c52d4432890c10
#                    on both sides
#   positive control  one token, `thermal_model.py:2683`
#                    (`T_room * dt` -> `T_room * dt * 1.0001`): captures
#                    differ, sha256
#                    656df8995f3692d18d12992679aa0dda6b13e082463763e84ca460636736411c
#
# So the card cannot move a capture, and the capture would notice if it could.
# Re-measured at 48f4263 (the merge base after the fork moved). The sha256s
# above are tied to that tree and will shift when re-run on a later one, while
# null == baseline and positive != baseline must hold.
# Without this, every card-only pull request ran env_drift's 55-scenario double
# capture -- the most expensive script in the suite -- to prove a plan that
# could not have changed.
FRONTEND_ASSETS = ("custom_components/heatpump_optimizer/www/",)


def _is_frontend_asset(rel: str) -> bool:
    return any(rel.startswith(prefix) for prefix in FRONTEND_ASSETS)


# A second file the whole-integration rule cannot see, for another reason (#357).
# File quality_scale.yaml was declared INERT while also recorded inside the
# closures of env_drift.py and golden.py. Function `merge` below refuses that
# contradiction, though CI's `--record-only` path never checked it.
#
# Decided by measurement, not by reading, on the same tree with
# `env_drift.py --capture . <out> --all` and a direct call to
# `golden.capture()` over five scenarios:
#
#   null control      quality_scale.yaml edited (a trailing comment line
#                     appended): env_drift capture is byte-identical, sha256
#                     294c98fb07f7bac0e16342a13a34c354577cf88c60bc9a1e73c52d4432890c10
#                     before and after. Function golden.capture() over the
#                     first five SCENARIOS keys (winter_single_dhw,
#                     winter_two_zone_dhw, winter_single_no_dhw,
#                     winter_two_zone_no_dhw, summer_dhw_only) is byte-identical,
#                     sha256 e8bea574c835572442b70180e7747f2ad0c718e42f34aed12af8ff34fecf1be6
#                     before and after.
#
#   positive control  the same probe line as FRONTEND_ASSETS above,
#                     `thermal_model.py:2683` (`T_room * dt` ->
#                     `T_room * dt * 1.0001`): env_drift capture sha256 changes
#                     to 656df8995f3692d18d12992679aa0dda6b13e082463763e84ca460636736411c.
#                     Function golden.capture() over the same five scenarios
#                     changes to
#                     84bd6b951368845c5bdcaca6f420f2baafe9f37cd7880b6b4c64b6765dc69546.
#
# Hassfest skips the quality-scale register for custom repositories, and
# neither capture moves when it changes. That is the measured basis this
# exclusion keeps, and it survives #951. The register left INERT when
# entities.py began reading it, yet a DIRECT read recorded in that script's
# closure is not a WIDENED one. Neither env_drift.py nor golden.py needs to
# run in every register-editing pull request. The
# recorder was the one that was wrong in #357, matching the accepted
# over-approximation ground #251/D3-09 was closed on. Re-measured at
# 48f4263, same caveat as above: the pair (identical / different) is the
# claim, not the exact digits.
NEVER_WIDENED = ("custom_components/heatpump_optimizer/quality_scale.yaml",)


def _widen(closures: dict[str, set[str]]) -> None:
    """Apply, in place, the rules a trace cannot know.

    Shared by the full fold and partial (``--single``) overlay so re-recording
    keeps rule-widened closures current instead of reverting to raw traces.
    Otherwise ``env_drift.py`` and ``golden.py`` drop newly added files like
    ``tests/golden/card_claimed_drift.txt`` and break main's closures job."""
    # A script another script drives contributes its whole closure to its
    # driver, and is not selectable on its own.
    for child, parent in DRIVEN_BY_OTHERS.items():
        c, p = f"tests/{child}", f"tests/{parent}"
        if c in closures and p in closures:
            closures[p] |= closures[c]
            del closures[c]

    # PRODUCERS means "must run first" for selection, and the same edge is a
    # closure rule. Script plan_view.py writes the payload that card.mjs and
    # card_drift.mjs read, so anything affecting the payload affects them.
    # Script card_drift.mjs lacked this union, so a full fold of its 6-file raw
    # trace silently replaced the committed 66 (#527).
    for consumer, producers in PRODUCERS.items():
        if consumer in closures:
            for prod in producers:
                if prod in closures:
                    closures[consumer] |= closures[prod]

    # RULE: env_drift compares BEHAVIOUR between two checkouts, in a
    # subprocess, in a worktree outside this repo. No tracer in this process
    # can see which integration files that behaviour depends on, so the
    # closure is the whole integration -- never a file-name argument.
    ed = "tests/env_drift.py"
    if ed in closures:
        for p in sorted((ROOT / "custom_components").rglob("*")):
            rel = str(p.relative_to(ROOT))
            if (p.is_file() and "__pycache__" not in rel
                    and not _is_frontend_asset(rel) and rel not in NEVER_WIDENED):
                closures[ed].add(rel)
        for p in sorted((ROOT / "tests" / "golden").glob("*")):
            if p.is_file():
                closures[ed].add(str(p.relative_to(ROOT)))
        # The stub Home Assistant the capture runs against is included for the
        # same reason. Its baseline commit's tracked content fixes every byte
        # of tests/golden.py, tests/profiles.py, tests/hastub/, and
        # custom_components/, as env_drift.py's header states. Coordinator and
        # config-flow captures under --all also run through this stub.
        # The recording lane runs env_drift with a cache key and no capture,
        # so no trace here can see those reads. Until the package root
        # stopped importing the coordinator eagerly they arrived by
        # accident, through an import chain that had nothing to do with what
        # the capture depends on.
        for p in sorted((ROOT / "tests" / "hastub").rglob("*")):
            rel = str(p.relative_to(ROOT))
            if p.is_file() and "__pycache__" not in rel:
                closures[ed].add(rel)
    # golden.py stands in for env_drift in strict mode and captures the same
    # scenarios, so it carries the same closure.
    g = "tests/golden.py"
    if g in closures and ed in closures:
        closures[g] |= closures[ed]



def _fold(records: dict[str, dict]) -> dict[str, list[str]]:
    """Records -> closures, applying the rules a trace cannot know.

    Filtering happens here rather than in the tracer so that it applies
    identically to every record, including ones taken before the filter
    existed.
    """
    closures: dict[str, set[str]] = {}
    for name, rec in records.items():
        closures[name] = {f for f in rec["files"] if _is_real_file(f)}
        # The script's own file is a dependency of itself, even if the tracer
        # somehow missed the read.
        closures[name].add(name)

    _widen(closures)
    return {k: sorted(v) for k, v in sorted(closures.items())}


def _keep_committed_files(name: str, old: set[str], fresh: set[str]) -> list[str]:
    """Never shrink a committed closure -- except past a file that is gone.

    Under-approximation is the direction that makes the gate skip a script.
    A shrinking sibling used to abort the whole merge, so one unreproducible
    node lane vetoed an unrelated repair, and the refusal told you to run a
    full derive -- the path that replaced 66 with 6 (#527).

    The guard is right for a file that still exists and wrong for one that
    does not. A committed entry whose path is not a file is a PHANTOM: a path
    no run can open, so no trace can ever re-record it, and it is not a
    dependency of the script it is filed under. Keeping it is not the safe
    direction: `select` reads the dead entry as a measurement. Thus a diff
    that re-creates that path is scoped to a script that never read it
    instead of running FULL for the unmeasured file (#1310). Drop phantoms,
    loudly; keep every real shrink and print each kept path to stderr.
    """
    phantom = sorted(f for f in old if not _is_real_file(f))
    if phantom:
        print(f"closure: {name} lists {len(phantom)} file(s) that do not "
              f"exist; dropping them.", file=sys.stderr)
        for p in phantom:
            print(f"    {p}", file=sys.stderr)
        old = old - set(phantom)
    dropped = sorted(old - fresh)
    if not dropped:
        return sorted(fresh)
    print(f"closure: {name} would drop {len(dropped)} file(s) the committed "
          f"closure listed; keeping them.", file=sys.stderr)
    for d in dropped:
        print(f"    {d}", file=sys.stderr)
    return sorted(old | fresh)


def prune(out: Path = CLOSURES) -> int:
    """Drop committed closure entries whose path is not an existing file.

    `merge` drops phantoms as it writes (#1310), but a table that predates
    the guard -- or one edited by hand -- carries them until a full
    re-derivation folds every script. This repairs the committed file in
    place, touching only the entries no run can re-record, so it needs no
    recordings and no lane. Same predicate the recorder filters with
    (`_is_real_file`), applied to the table `select` actually trusts.
    """
    if not out.exists():
        print(f"closure: {out} is missing", file=sys.stderr)
        return 1
    payload = json.loads(out.read_text())
    total = 0
    for table_key in ("closures", "inert_reads"):
        table = payload.get(table_key, {})
        for name in sorted(table):
            files = table[name]
            real = [f for f in files if _is_real_file(f)]
            phantom = sorted(set(files) - set(real))
            if phantom:
                print(f"closure: {table_key} {name} drops {len(phantom)} phantom entry(ies):",
                      file=sys.stderr)
                for p in phantom:
                    print(f"    {p}", file=sys.stderr)
                total += len(phantom)
            if real or table_key == "closures":
                table[name] = sorted(real)
            else:
                del table[name]  # `_fold_inert_reads`: a script that read none has no key
    write_closures(out, payload)
    print(f"closure: pruned {total} phantom entry(ies) from {out}")
    return 0



#: A re-recorded timing inside this factor of the committed one keeps the
#: committed value (R9-CI-2b, tvofi 2026-10-08). Recordings of one script vary
#: 0.3x-3.4x run to run, and every rewrite inside that noise made two branches
#: that re-recorded the same script conflict on GitHub, which runs no merge
#: driver. In practice, 60 of 72 rewrites over 21 merges were inside 2x.
#: Files gate_lock.py and tools/pr/ci_predict.py read these timings too.
#: Function mutation_table.recorded_seconds() seeds three things: the sweep order, the
#: budget estimate (budget_seconds) and a lazy driver's timeout,
#: max(floor, TIMEOUT_SCALE x seconds) with TIMEOUT_SCALE 3. A run up to 2x the
#: kept value thus still fits its timeout. Keep SECONDS_BAND below
#: TIMEOUT_SCALE. Constant tools/merge/ledger_merge.py's SECONDS_BAND is the driver's twin.
SECONDS_BAND = 2.0
#: The tables whose keys and string lists the layout sorts.
_LAYOUT_TABLES = ("closures", "inert_reads")
_RECORDED_SUFFIX = ".json"


def recorded_dir(table: Path | None = None) -> Path:
    """The per-script recordings directory beside `table` (default CLOSURES)."""
    return (CLOSURES if table is None else Path(table)).parent / Path(RECORDED_REL).name


def recorded_text(entry: dict) -> str:
    """One recording's committed text: the closures layout (indent 1, keys sorted)."""
    return json.dumps(entry, indent=1, sort_keys=True) + "\n"


def _recorded_from(names_and_texts) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for rel, text in names_and_texts:
        if not rel.endswith(_RECORDED_SUFFIX):
            continue
        try:
            entry = json.loads(text)
        except ValueError:
            continue
        if isinstance(entry, dict):
            out[rel[:-len(_RECORDED_SUFFIX)]] = entry
    return dict(sorted(out.items()))


def recorded_table(table: Path | None = None) -> dict[str, dict]:
    """``{script: {"seconds", "rc"}}`` from the work tree's recordings beside
    `table`; {} where there are none. An unreadable file is no recording."""
    d = recorded_dir(table)
    if not d.is_dir():
        return {}
    pairs = []
    for p in d.rglob("*" + _RECORDED_SUFFIX):
        try:
            pairs.append((p.relative_to(d).as_posix(), p.read_text()))
        except OSError:
            continue
    return _recorded_from(pairs)


def recorded_table_at(ref: str, cwd: Path | None = None) -> dict[str, dict] | None:
    """`recorded_table` as committed at `ref`; None where git cannot read it."""
    cwd = ROOT if cwd is None else cwd
    ls = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, "--", RECORDED_REL],
                        cwd=cwd, capture_output=True, text=True)
    if ls.returncode != 0:
        return None
    pairs = []
    for rel in ls.stdout.split("\n"):
        if not rel:
            continue
        got = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=cwd,
                             capture_output=True, text=True)
        if got.returncode != 0:
            return None
        pairs.append((rel[len(RECORDED_REL):], got.stdout))
    return _recorded_from(pairs)


def write_recorded(table: Path, entries: dict, retire: bool = False) -> None:
    """Write each ``{script: entry}`` to its own file beside `table`, leaving a
    file whose text is unchanged untouched; with `retire`, delete the
    recordings of every script `entries` does not name (a full fold)."""
    d = recorded_dir(table)
    for script, entry in entries.items():
        f = d / (script + _RECORDED_SUFFIX)
        text = recorded_text(entry)
        if not f.is_file() or f.read_text() != text:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
    if retire:
        for script in set(recorded_table(table)) - set(entries):
            f = d / (script + _RECORDED_SUFFIX)
            f.unlink()
            for parent in f.parents:
                if parent == d.parent or any(parent.iterdir()):
                    break
                parent.rmdir()


def migrate_recorded(table: Path, payload: dict) -> int:
    """Move a legacy `recorded` table out of `payload` into the per-script
    files, in place. A script that already has a file keeps it -- the files
    are newer than any table a stale branch merges back -- so only a script
    with none takes the table's entry. Returns how many files it wrote."""
    legacy = payload.pop("recorded", None)
    if not isinstance(legacy, dict):
        return 0
    have = recorded_table(table)
    fresh = {k: v for k, v in legacy.items() if k not in have and isinstance(v, dict)}
    write_recorded(table, fresh)
    return len(fresh)


def stable_seconds(committed, measured):
    """`measured`, unless it lies inside SECONDS_BAND of `committed`."""
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
               for v in (committed, measured)):
        return measured
    if committed / SECONDS_BAND <= measured <= committed * SECONDS_BAND:
        return committed
    return measured


def canonical_text(payload: dict) -> str:
    """write_closures' serialisation of `payload`: the one text the layout allows."""
    payload = dict(payload)
    for t in _LAYOUT_TABLES:
        if t in payload:
            payload[t] = {k: sorted(set(v)) if isinstance(v, list) else v
                          for k, v in payload[t].items()}
    return json.dumps(payload, indent=1, sort_keys=True) + "\n"


def layout_errors(payload: dict, text: str | None = None) -> list[str]:
    """Where `payload` departs from the layout two branches can text-merge.

    Every table's keys and every string list are kept in sorted order, each
    list free of duplicates. An entry's line is then fixed by its value, not
    by which writer appended it, so two branches adding different entries edit
    different lines (R9-CI-2b: #2010's INERT list grew at its tail on both
    sides and conflicted on GitHub)."""
    errs = []
    if "recorded" in payload:
        errs.append(f"recorded: the timings live one file per script under {RECORDED_REL}, "
                    "not in this table")
    for t in _LAYOUT_TABLES:
        table = payload.get(t, {})
        if list(table) != sorted(table):
            errs.append(f"{t}: keys out of order")
        for k, v in table.items():
            if isinstance(v, list) and v != sorted(set(v)):
                errs.append(f"{t}.{k}: entries out of order")
    # Order alone is not the layout: a {seconds, rc} entry, unsorted top-level
    # keys or another indent pass it and are rewritten by the next canonical
    # write, which is the churn the layout exists to stop (#2057 round 1).
    if text is not None and not errs and text != canonical_text(payload):
        errs.append("text is not write_closures' serialisation (indent 1, keys sorted at every depth)")
    return errs


def write_closures(out: Path, payload: dict) -> None:
    """Write the table in the layout `layout_errors` checks -- the only writer."""
    out.write_text(canonical_text(payload))


def canonical(out: Path = CLOSURES) -> int:
    """Rewrite the committed table in the layout, changing no entry; a legacy
    `recorded` table moves to its per-script files (`migrate_recorded`)."""
    payload = json.loads(out.read_text())
    moved = migrate_recorded(out, payload)
    write_closures(out, payload)
    if moved:
        print(f"closure: moved {moved} recording(s) to {recorded_dir(out)}")
    print(f"closure: {out} is in the layout")
    return 0


def _fold_inert_reads(table: dict, records: dict) -> None:
    """File each recording's INERT reads under its script, in place (R9-F10.9d).

    INERT files stay out of every closure -- that classification is the owner's
    -- but a `run_always` script runs whatever the plan says. The merge
    fast path (`tools/audit/merge_fastpath.py`) must know which INERT files such
    a script actually opened, to tell a `docs/delivery` row nothing reads from a
    doc `harness_headers.py` does. A script that read none has no key; the
    table's own presence says the recorder measured it.

    GROW-ONLY against the table it is handed (#1886): the audithook sees only
    its own process, so a Darwin `--single` of a script whose Linux recording
    carries inert_reads (LICENSE, opened by processes only `strace` catches)
    records an empty list. A fold that replaced the entry dropped it,
    reddening the next CI recording as INERT READS UNDER-APPROXIMATED.
    Keeping an entry the run at hand cannot see is the safe direction:
    over-approximation costs the merge fast path a run it may not have
    needed, under-approximation merges a change to a read INERT file unread.
    """
    for k, r in records.items():
        reads = sorted(
            f for f in set(table.get(k, ())) | set(r.get("inert_reads", ()))
            if _is_real_file(f))
        if reads:
            table[k] = reads
        else:
            table.pop(k, None)


def _load_recording(path: Path) -> dict:
    """A recording, re-read under THIS tree's INERT list.

    A Python or node child's non-INERT reads (and Python's INERT reads) reach
    the record only through `strace_files`,
    which splits them by the `is_inert` of the tree that RECORDED them: an
    INERT one goes under `inert_reads` and nowhere else. A recording kept
    across an INERT edit (a CI artifact merged after INERT_EXCEPT moved
    the file out) therefore still reads the file as unread. Thus `merge`
    left it out of the closure and `check` over the same recording passed.
    Probe B2's closures job then went UNDER-SCOPED on
    tests/harness_headers.py's reads of r10_ci_layout_u5/run_part.py and
    unitcheck.py (job 120398407061). Function `_fold` filters at fold time so a rule
    applies to records taken before it existed; this is the same rule for
    the INERT split. Only that direction moves: an in-process INERT read is
    already in `files`, where the #357 refusal answers it.
    """
    rec = json.loads(path.read_text())
    moved = [f for f in rec.get("inert_reads", ()) if not is_inert(f)]
    if moved:
        rec["files"] = sorted(set(rec.get("files", ())) | set(moved))
        rec["inert_reads"] = [f for f in rec["inert_reads"] if f not in moved]
    return rec


def merge(in_dir: Path, out: Path, allow_failures: bool = False,
          partial: bool = False) -> int:
    records = {}
    for f in sorted(in_dir.glob("*.json")):
        rec = _load_recording(f)
        name = rec["script"]
        records[name] = rec
    # DRIVEN_BY_OTHERS scripts ARE recorded (their closure folds into their
    # driver's), so they stay in the expectation; SLOW_GATED ones are not
    # recorded at all, so demanding them here would fail every re-derivation.
    expected = [s for s in test_scripts() if Path(s).name not in SLOW_GATED]
    missing = [s for s in expected if s not in records]
    if missing and not partial:
        print(f"closure: no recording for {', '.join(missing)}", file=sys.stderr)
        return 1
    if not records:
        print("closure: nothing recorded to merge", file=sys.stderr)
        return 1
    # A recording that ended early records only what the run reached before it
    # stopped, which is an UNDER-approximation -- exactly the direction that
    # makes the gate skip a script it should have run. Refuse it.
    broken = sorted(k for k, r in records.items() if r["rc"] != 0)
    if broken and not allow_failures:
        print("closure: these scripts failed while being recorded, so their",
              file=sys.stderr)
        print("closure is only what they reached before stopping:", file=sys.stderr)
        for b in broken:
            print(f"  {b} (exit {records[b]['rc']}) -- see the run output",
                  file=sys.stderr)
        # The flag belongs to THIS command, not to derive_closures.sh, which
        # rejects it as an unknown argument (#1071). A script whose own checks
        # pin the classification being re-recorded can only be recorded this
        # way round: record, merge with the flag, then a plain --single once
        # the committed file already lists the files and rc is 0.
        print("Fix them, or record and merge in two steps if you have checked",
              file=sys.stderr)
        print("that the run still exercised every import and every file read:",
              file=sys.stderr)
        print("  ./tests/derive_closures.sh --record-only --out-dir D", file=sys.stderr)
        print("  python3 tests/closure.py merge --in-dir D --partial --allow-failures",
              file=sys.stderr)
        return 1
    if partial:
        # Overlay just what was recorded onto the committed file: the
        # `--single` path (#90). Every other script's closure stays exactly
        # as committed -- untouched is more trustworthy than stale, and the
        # closures job on main re-derives everything on its own schedule.
        if not out.exists():
            print(f"closure: {out} does not exist; a partial merge needs it",
                  file=sys.stderr)
            return 1
        payload = json.loads(out.read_text())
        # Refresh the disclosure even though everything else in the payload
        # is preserved: a partial merge is the sanctioned way this file is
        # rewritten (#90's --single), so a stale pre-#934 comment would
        # otherwise survive every repair (#934).
        payload["_comment"] = CLOSURES_COMMENT
        closures = payload["closures"]
        migrate_recorded(out, payload)
        recorded = recorded_table(out)
        rewritten: dict = {}
        # Overlay the fresh records on the committed closures and apply the
        # same rules the full fold applies. Without this a single re-record
        # wrote the raw trace, and a rule-widened closure (env_drift.py,
        # golden.py: the whole integration plus every file in tests/golden/)
        # silently lost its widening.
        overlay = {k: set(v) for k, v in closures.items()}
        for k, r in records.items():
            fresh = {f for f in r["files"] if _is_real_file(f)} | {k}
            # node-fs-trace sees Node opens, not strace -f children. Union
            # so Darwin --single can grow a node closure without dropping
            # files only Linux strace recorded.
            if r.get("how") == "node-fs-trace" and k in closures:
                overlay[k] = set(closures[k]) | fresh
            else:
                overlay[k] = fresh
        _widen(overlay)
        touched = set(records)
        for child, parent in DRIVEN_BY_OTHERS.items():
            if f"tests/{child}" in records:
                touched.discard(f"tests/{child}")
                touched.add(f"tests/{parent}")
        for consumer, producers in PRODUCERS.items():
            if consumer in overlay and any(p in records for p in producers):
                touched.add(consumer)
        pair = {"tests/golden.py", "tests/env_drift.py"}
        if touched & pair:
            touched |= pair & set(overlay)
        for k in sorted(touched):
            old = set(closures.get(k, ()))
            closures[k] = _keep_committed_files(k, old, set(overlay[k]))
            if k in records:
                rewritten[k] = {
                    "seconds": stable_seconds(recorded.get(k, {}).get("seconds"),
                                              records[k].get("seconds", 0)),
                    "rc": records[k]["rc"],
                }
        # The #357 refusal the full fold applies, scoped to the entries this
        # overlay writes. Without it `--single` -- the sanctioned Darwin
        # re-derivation path -- wrote an INERT-and-recorded pair the full
        # merge and CI's `check` both refuse. On #995, harness_headers.py's
        # discovery closure grew to 216 files inside the tools/audit/ prefix,
        # and only the selftest's full-merge pin caught it before push.
        # Touched entries only, so a stale table elsewhere cannot veto an
        # unrelated repair -- the cross-lane veto is what #527 removed.
        bad = inert_closure_violations(
            {k: closures[k] for k in sorted(touched) if k in closures})
        if bad:
            print("closure: files on the INERT list are actually read by tests:",
                  file=sys.stderr)
            for b in bad:
                print(f"  {b}", file=sys.stderr)
            print("  remove them from INERT in tests/closure.py, or except them,",
                  file=sys.stderr)
            print("  then re-run this merge -- check refuses this pair on CI.",
                  file=sys.stderr)
            return 1
        payload["closures"] = closures
        _fold_inert_reads(payload.setdefault("inert_reads", {}), records)
        write_closures(out, payload)
        write_recorded(out, rewritten)
        print(f"closure: updated {len(touched)} closure(s) in {out}")
        for k in sorted(touched):
            print(f"  {k:26s} {len(closures[k]):4d} files")
        return 0
    closures = _fold(records)
    prev_inert: dict[str, list[str]] = {}
    prev_recorded: dict = {}
    if out.exists():
        prev_payload = json.loads(out.read_text())
        prev = prev_payload.get("closures", {})
        # Seed the inert table with the committed entries (#1886), so the
        # grow-only fold keeps them. A full merge's records are Linux strace
        # unions, but the table must not depend on this run having re-seen
        # every INERT open an earlier recording measured. Entries for scripts
        # this fold does not emit are retired, and drop here rather than
        # surviving every re-derivation.
        migrate_recorded(out, prev_payload)
        prev_recorded = recorded_table(out)
        prev_inert = {k: list(v) for k, v in
                      prev_payload.get("inert_reads", {}).items()
                      if k in records}
        for k, fresh in list(closures.items()):
            closures[k] = _keep_committed_files(k, set(prev.get(k, ())), set(fresh))
    bad = inert_closure_violations(closures)
    if bad:
        print("closure: files on the INERT list are actually read by tests:", file=sys.stderr)
        for b in bad:
            print(f"  {b}", file=sys.stderr)
        print("  remove them from INERT in tests/closure.py.", file=sys.stderr)
        return 1
    payload = {
        "_comment": CLOSURES_COMMENT,
        "closures": closures,
        "inert_reads": prev_inert,
    }
    _fold_inert_reads(payload["inert_reads"], records)
    write_closures(out, payload)
    write_recorded(out, {k: {"seconds": stable_seconds(
                                 prev_recorded.get(k, {}).get("seconds"), records[k]["seconds"]),
                             "rc": records[k]["rc"]}
                         for k in sorted(records)}, retire=True)
    print(f"closure: wrote {out} ({len(closures)} scripts)")
    for k, v in closures.items():
        print(f"  {k:26s} {len(v):4d} files")
    return 0


def production_names() -> dict[str, str]:
    """Every top-level name a production module defines, name -> module.

    The ``_``-private majority is deliberately included: a test file
    defining its own ``_apply_house_heat_loss_scale`` is exactly as bad
    as one defining ``HOUSE_LOSS_ALPHA`` -- worse, actually, because the
    underscore reads like an import alias.
    """
    names: dict[str, str] = {}
    comp = ROOT / "custom_components" / "heatpump_optimizer"
    for p in sorted(comp.glob("*.py")):
        try:
            tree = ast.parse(p.read_text())
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                 ast.ClassDef)):
                names[node.name] = p.stem
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        names[t.id] = p.stem
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                names[node.target.id] = p.stem
    return names


def no_copies() -> int:
    """Fail when a test file defines a symbol production also defines.

    The rule this enforces is written in tests/README.md and was violated
    twice in one session (issue #91): a test re-implements a production
    formula -- a local confidence curve, a local materiality guard -- and
    asserts against its own copy. The assertion CAN fail, so it survives
    the review that catches tests that cannot, but it fails when the
    TEST FILE's arithmetic changes rather than when production's does,
    and its mutation proofs prove the copy.

    This is deliberately the cheap version the issue proposes: a name
    collision. It is not airtight against a copy that renames the local,
    and it does not try to be -- it raises the cost of the accident,
    which is what this is. Nobody did it on purpose.

    Judged per top-level scope, because that is where a test file's
    helpers live; a same-named LOCAL inside a function is shadowing a
    production name only within those few lines, which the collision
    list would make noisy rather than useful.
    """
    prod = production_names()
    # ``DOMAIN`` and friends are generic enough that a test-local use of
    # the WORD is not a copy claim; anything the tests import is usage,
    # not a definition. Only definitions collide.
    imported_ok = set()
    failed = 0
    for script in test_scripts() + ["tests/harness.py", "tests/profiles.py"]:
        if not script.endswith(".py") or script in NOT_A_TEST:
            if script not in ("tests/harness.py", "tests/profiles.py"):
                continue
        path = ROOT / script
        if not path.exists():
            continue
        tree = ast.parse(path.read_text())
        # What this file legitimately brings in from production: direct
        # from-imports and attributes of imported production modules.
        prod_modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module and (
                node.module.startswith("heatpump_optimizer")
            ):
                for a in node.names:
                    imported_ok.add(a.asname or a.name)
            elif isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.startswith("heatpump_optimizer"):
                        prod_modules.add(a.asname or a.name.split(".")[-1])
            elif (isinstance(node, ast.Attribute)
                  and isinstance(node.value, ast.Name)
                  and node.value.id in prod_modules):
                imported_ok.add(node.attr)
        for node in tree.body:
            defined: str | None = None
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                 ast.ClassDef)):
                defined = node.name
            elif isinstance(node, ast.Assign):
                if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    defined = node.targets[0].id
            if defined is None or defined not in prod:
                continue
            print(f"COPY-CLAIMED: {script} defines '{defined}', which is "
                  f"production's {prod[defined]}.{defined}")
            failed += 1
    if failed:
        print()
        print(f"{failed} test-file symbol(s) share a name with production.")
        print("A test must import the production symbol, not re-implement")
        print("it: an assertion against a copy fails when the copy changes,")
        print("not when production does. See tests/README.md -- 'import the")
        print("real thing'.")
        return 1
    print("closure: no test file defines a symbol production also defines")
    return 0


# check()'s last line on rc 0; closures-autofix reads it back from check.txt.
_CHECK_OK_LINE = "closure: committed closures cover every file this run touched"

def check(in_dir: Path, partial: bool = False) -> int:
    """Fail if the committed closures MISS anything a fresh run touched.

    Under-approximation is the dangerous direction: it is what makes the gate
    skip a script it should have run. Over-approximation only costs time, so
    it is reported and tolerated.

    ``partial`` is the scoped path of the closures job (see ``affected``):
    only the scripts a diff can reach were re-derived, so the roster check
    below -- "a selectable script with no recording at all" -- would fail by
    construction. It is dropped there and only there, and `affected` returns
    FULL whenever a selectable script has no committed closure, so the scoped
    path cannot run on the tree where that roster check would have fired.
    """
    if not CLOSURES.exists():
        print("closure: tests/closures.json is missing", file=sys.stderr)
        return 1
    table = json.loads(CLOSURES.read_text())
    committed = table["closures"]
    # Same contradiction `merge` refuses, checked here too (#357): the
    # closures CI job runs `derive_closures.sh --record-only`, which never
    # calls `merge`, so a file that is both INERT and inside a recorded
    # closure was never caught in the configuration that actually executes.
    bad = inert_closure_violations(committed)
    if bad:
        print("closure: files on the INERT list are inside a recorded "
              "closure (committed tests/closures.json):", file=sys.stderr)
        for b in bad:
            print(f"  {b}", file=sys.stderr)
        print("  A file cannot be declared unread (INERT) and recorded as "
              "read (in a closure) at the same time. Either it genuinely "
              "affects that script's output and must leave INERT, or the "
              "recorder over-approximated and should stop recording it "
              "(#357).", file=sys.stderr)
        return 1
    # The same existence rule the recorder applies to a fresh trace (#1310),
    # applied to the table `select` actually trusts. The check below reads the
    # fresh recordings, so a phantom the never-shrink guard carried into the
    # committed file -- a path renamed away after it was recorded -- was never
    # asked the question. It is not merely over-scope: over-scope costs time,
    # while a phantom is a FALSE claim that `select` reads as a measurement.
    # Thus a diff that re-creates that path is scoped to a script that never
    # read it instead of running FULL for the unmeasured file. Fail rather
    # than note, and name the repair. The committed file is pruned in the
    # pull request that added this rule (#1310).
    # Tracked inert_reads too (R9-RO-10): a move leaves a dead old-path entry
    # there with no other warning. The merge fast path then believes a script
    # reads a file that cannot change (#2015's merge kept the EG-B7 harness's
    # old path that way).
    phantoms = sorted(
        (script if table_key == "closures" else f"{script} (inert_reads)", name)
        for table_key in ("closures", "inert_reads")
        for script, files in table.get(table_key, {}).items()
        for name in files
        if not _is_real_file(name)
    )
    if phantoms:
        print("PHANTOM: a committed closure lists a file that does not exist;")
        print("  no run can open it, so nothing re-records it, and `select`")
        print("  reads the dead entry as a measurement that never happened")
        print("  (#1310). Repair the table without a re-derivation:")
        for script, name in phantoms:
            print(f"    {script}: {name}")
        print("  python3 tests/closure.py prune")
        return 1
    records = {}
    for f in sorted(in_dir.glob("*.json")):
        rec = _load_recording(f)
        records[rec["script"]] = rec
    if not records:
        print("closure: no fresh recordings to check against", file=sys.stderr)
        return 1
    # A recorded entry must be a regular FILE. The scoped and full re-derives
    # silently assume they produce the same closure for the same script, and
    # that assumption is what `--single` rests on; directory entries are how it
    # broke (#365). Checked on the fresh recordings rather than on the committed
    # table, so a recorder that starts emitting them again is caught at the run
    # that emits them, not a merge later.
    non_files = sorted(
        (script, name)
        for script, rec in records.items()
        for name in rec.get("files", ())
        if not _is_real_file(name)
    )
    if non_files:
        print("NOT A FILE: a closure recorded something that is not a regular file;")
        print("  a directory carries no content a closure can be stale against,")
        print("  and recording one makes the scoped and full re-derives disagree (#365).")
        for script, name in non_files:
            print(f"    {script}: {name}")
        return 1
    # The INERT reads the merge fast path trusts (R9-F10.9d) are an
    # under-approximation the same way a closure is: a read the table misses
    # lets a change to that file merge without the run that would grade it.
    missed = sorted(
        (script, name)
        for script, rec in records.items()
        for name in rec.get("inert_reads", ())
        if _is_real_file(name)
        and name not in table.get("inert_reads", {}).get(script, ()))
    if missed:
        print(f"{_INERT_READS_HEAD} a recording opened an INERT file the")
        print("  committed `inert_reads` does not list for it; the merge fast path")
        print("  would treat a change to it as unread (R9-F10.9d). Re-derive:")
        print("  ./tests/derive_closures.sh --single <script>")
        for script, name in missed:
            print(f"    {script}: {name}")
        return 1
    # LOUD, before anything else: a selectable script with no recording at
    # all is the silent-degradation case (issue #90). The full arm's lanes
    # record a roster derived from the tree since round-9 C1. Before that
    # the roster was hard-coded, so a newly added test script was invisible
    # to the under-approximation comparison below (it was never run). The
    # only symptom was the PR gate quietly reverting to full mode while CI
    # stayed green. Failing here, on main,
    # does not block the PR that added the script but does not let the
    # omission survive either.
    unmeasured = [] if partial else [
        s for s in selectable_scripts() if s not in records]
    if unmeasured:
        print("closure: selectable script(s) with NO recording this run:")
        for s in unmeasured:
            print(f"    {s}")
        print()
        print("No closure can be recorded for a script the lanes never ran,")
        print("so the scoped gate silently runs FULL on every PR until this")
        print("is fixed. Record just it with:")
        print("  ./tests/derive_closures.sh --single <script>")
        print("(the full arm derives its roster from the tree since round-9")
        print("C1, so no lane edit is owed), then commit the re-derived")
        print("tests/closures.json.")
        return 1
    # Fold only when the recordings cover everything a re-derivation produces
    # -- a partial run cannot fold, because a driver may be missing the very
    # recording that would be folded into it. SLOW_GATED scripts are never
    # recorded, so they must not count towards that expectation or a complete
    # run would look partial and dst_checks.py would be checked as if it were
    # selectable in its own right.
    expected_recordings = {
        s for s in test_scripts() if Path(s).name not in SLOW_GATED
    }
    if set(records) >= expected_recordings:
        fresh = _fold(records)
    else:
        # A driven child has no committed entry of its own: its reads must be
        # in its driver's, which is what the full fold checks (R9-F10.9).
        fresh = {k: sorted(set(v["files"]) | {k}) for k, v in records.items()}
        for child, parent in DRIVEN_BY_OTHERS.items():
            c, p = f"tests/{child}", f"tests/{parent}"
            if c in fresh:
                fresh[p] = sorted(set(fresh.get(p, ())) | set(fresh.pop(c)))
    failed = 0
    for name, files in sorted(fresh.items()):
        have = set(committed.get(name, ()))
        if name not in committed:
            print(f"UNDER-SCOPED: {name} has no committed closure")
            failed += 1
            continue
        missing = sorted(set(files) - have)
        if missing:
            print(f"UNDER-SCOPED: {name} really reads {len(missing)} file(s) "
                  f"the committed closure does not list:")
            for m in missing:
                print(f"    {m}")
            failed += 1
        extra = sorted(have - set(files))
        if extra:
            print(f"note: {name} lists {len(extra)} file(s) this run did not "
                  f"touch (safe: over-scoped)")
    if failed:
        print()
        print(f"{failed} closure(s) are stale. Re-derive the named script:")
        print("    ./tests/derive_closures.sh --single <script>")
        print("and commit tests/closures.json. A full derive_closures.sh off")
        print("Linux replaces node-lane recordings; --single cannot shrink them.")
        return 1
    layout = layout_errors(table, CLOSURES.read_text())
    if layout:
        # GitHub merges this file with no driver; a table out of the layout
        # conflicts with every branch that re-records it (R9-CI-2b).
        print(f"closure: tests/closures.json is out of its layout ({len(layout)}):")
        for e in layout[:10]:
            print(f"    {e}")
        print("  rewrite it with: python3 tests/closure.py canonical")
        return 1
    print(_CHECK_OK_LINE)
    return 0


def autofix_allowed(*, event_name: str, closures_result: str,
                    head_repo: str, repo: str, commit_subject: str,
                    loop_subject: str = "ci: re-record closures") -> bool:
    """True only for a failed same-repo PR job that is not our own push."""
    return (
        event_name == "pull_request"
        and closures_result == "failure"
        and head_repo == repo
        and commit_subject != loop_subject
    )


def retrigger_needed(*, pushed: bool, used_pat: bool) -> bool:
    """A GITHUB_TOKEN push's pull_request runs wait for approval; dispatch."""
    return pushed and not used_pat


# Every autofix job pushes only on `changed`, and every other status used to fall
# through to job success. A job that repaired nothing thus looked exactly like
# one that did, and `.cursor/rules/ci-autofix.mdc`'s "wait for the bot commit"
# waited for a commit no step would push (#523). These are the statuses that
# owe a human nothing: a repair happened, or none was ever attempted.
#
# Service `claims-autofix` is a different shape, not a mirror. Function
# `apply_inherited_claims` reports no attempted-and-failed status at all. Its
# `skip-not-inherited` is the ordinary answer for every `fast` failure that was
# not INHERITED CLAIMS. Unlike `closures-autofix`, that job never asks which it
# was, so reddening it would redden every unrelated `fast` failure twice. Its
# entry exists for the summary line and to fail closed on future statuses, not
# because any current status means a skipped repair.
AUTOFIX_QUIET = {
    "closures-autofix": (
        "changed", "skip-clean", "skip-not-allowed", "skip-not-under-scoped"),
    # `skip-moves-nothing-claimable` is a REFUSAL rather than a missed repair:
    # the branch's three-dot cannot have moved a fixture, so its claim file is
    # not the bot's to rewrite, and there is nothing for a human to wait for.
    # `skip-cannot-compare` is quiet for the opposite reason -- the three-dot
    # could not be computed, which `check_claims_hygiene` reports as
    # CANNOT COMPARE on the same run, and two jobs shouting one fact is how
    # the earlier three CI failures became unreadable.
    "claims-autofix": ("changed", "skip-not-allowed", "skip-not-inherited",
                       "skip-moves-nothing-claimable", "skip-cannot-compare"),
    # `skip-not-unpinned` is every `mutation` failure that was not a ratchet
    # refusal, and `skip-nothing-killed` is a measurement whose own summary
    # pinned nothing (every site survived). Also, `skip-head-moved` is a
    # measurement of a head a newer push replaced, which the newer run
    # measures: none is a skipped repair. Status `skip-measure-failed` (no summary: a red baseline, a
    # refusal, a crash), `skip-nothing-drivable`, `skip-no-measurement`,
    # `skip-no-base-program` and `skip-unchanged` are, and redden.
    "mutation-autofix": ("changed", "skip-not-allowed", "skip-not-unpinned",
                         "skip-nothing-killed", "skip-head-moved"),
}

# Keyed by status where the job-wide remedy would misdirect. A failed
# recording is not repaired by re-deriving: the script stopped early, so its
# recorded closure is truncated, and re-deriving it here would record the same
# truncation.
_AUTOFIX_STATUS_REMEDY = {
    "skip-failed-recording":
        "A script exited non-zero WHILE being recorded, so its closure is only\n"
        "what it reached before stopping -- and merging that would under-scope\n"
        "the gate, which is why the merge refuses it. The under-approximation\n"
        "this job was going to repair is real and still unrepaired.\n"
        "Fix the failing script first; the closures job re-records on the next\n"
        "push and this repair then happens on its own.\n",
    "skip-manual-repair-owed":
        "The closures job's check failed, and not on UNDER-SCOPED or INERT\n"
        "READS, the only failures this job repairs. Repair it by hand from the\n"
        "closures log: PHANTOM: python3 tests/closure.py prune; NOT A FILE or an\n"
        "INERT pair: fix the recording or the INERT list it contradicts.\n",
    "skip-classifier-disagrees":
        "The closures job (this PR's tests/closure.py) printed UNDER-SCOPED;\n"
        "the base's copy this job is pinned to stops before that comparison\n"
        "(usually: this PR moves a file out of INERT), and its merge would\n"
        "refuse the same pair. Re-derive the script the closures log names:\n"
        "    ./tests/derive_closures.sh --single <script>\n"
        "and commit tests/closures.json.\n",
}

_AUTOFIX_REMEDY = {
    "closures-autofix":
        "Re-derive the failing script yourself and commit tests/closures.json:\n"
        "    ./tests/derive_closures.sh --single <script>\n"
        "Python lanes record through sys.addaudithook, so a Darwin recording of\n"
        "one is sound; a Darwin recording of a node lane can only widen a Linux\n"
        "one, never replace it.",
    "claims-autofix":
        "Rewrite tests/golden/claimed_drift.txt and card_claimed_drift.txt for\n"
        "THIS diff by hand, keeping `claims-for:` and any `# may-drift:` line.",
    "mutation-autofix":
        "Pin the new sites yourself and commit tests/mutation_ledger/:\n"
        "    python3 tests/mutation_table.py --pin-killed --base origin/main\n"
        "A site no driver kills needs a killing check or a survivor_triage\n"
        "verdict; no tool writes either.",
}


# The statuses of a measurement the job APPLIED, which can still have left a
# site alive: the pins that were killed are pushed (`changed`) or none was
# (`skip-nothing-killed`). A survivor is the one thing no tool disposes
# (ci-autofix.md). Issues #2840, #2817 and #2832 each read that green as "nothing
# owed". A measurement the job did not apply -- `skip-head-moved`, a newer
# push's to measure -- reports no survivor, because it stays quiet.
AUTOFIX_SURVIVOR_GRADED = {"mutation-autofix": ("changed", "skip-nothing-killed")}


def autofix_survivors_owed(job: str, status: str, survivors=()) -> bool:
    """True when an applied measurement left a site alive (the job goes red)."""
    return bool(survivors) and status in AUTOFIX_SURVIVOR_GRADED.get(job, ())


def autofix_repair_failed(job: str, status: str, survivors=()) -> bool:
    """True when `job`'s status means a repair is owed and no commit is coming.

    Fails closed. A status this table does not carry -- one invented later, or
    the empty string a crashed merge step leaves in the job output -- is a
    repair nobody can wait for, and so is an unknown job.
    """
    return (status not in AUTOFIX_QUIET.get(job, ())
            or autofix_survivors_owed(job, status, survivors))


def autofix_report(job: str, status: str, survivors=()) -> tuple[int, str]:
    """The job's verdict on its own status: exit code, and what to say."""
    if autofix_survivors_owed(job, status, survivors):
        return 1, (
            f"{job}: {status} -- {len(survivors)} added site(s) left alive: "
            + "; ".join(survivors) + ".\n"
            "Every kill the measurement made is pinned; these are not, and\n"
            "no tool disposes a survivor. Each needs a killing check or a\n"
            "survivor_triage verdict, written by a seat (ci-autofix.md).\n")
    if not autofix_repair_failed(job, status):
        return 0, f"{job}: {status} -- nothing owed to a human."
    return 1, (
        f"{job}: {status} -- THE REPAIR DID NOT HAPPEN.\n"
        "No commit will be pushed, so waiting for one waits forever. This is\n"
        "the case `.cursor/rules/ci-autofix.mdc` already lists as a human\n"
        "judgment call, and its rule against re-recording an UNDER-SCOPED\n"
        "yourself does not apply once the bot has reported that it did not.\n"
        + _AUTOFIX_STATUS_REMEDY.get(status, _AUTOFIX_REMEDY.get(job, "")))


def _autofix_report_cmd(job: str, status: str) -> int:
    # The sites a measurement left alive arrive as `AUTOFIX_SURVIVORS`, `;`
    # separated, from the job's apply step: an environment variable, not a
    # flag, because the job runs the BASE's copy of this program.
    survivors = [x.strip() for x in
                 os.environ.get("AUTOFIX_SURVIVORS", "").split(";") if x.strip()]
    rc, text = autofix_report(job, status, survivors)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        # The point of the finding: legible without opening the log.
        with open(summary, "a") as fh:
            fh.write(f"### {job}\n\n```\n{text}\n```\n")
    return rc


_INERT_READS_HEAD = "INERT READS UNDER-APPROXIMATED:"


def stale_scripts(check_output: str) -> set[str]:
    """The scripts `check` named as under-approximated: each UNDER-SCOPED
    line's, and each entry under the INERT READS heading."""
    names = set(re.findall(r"^UNDER-SCOPED: (\S+)", check_output, re.M))
    inert = False
    for line in check_output.splitlines():
        if line.startswith(_INERT_READS_HEAD):
            inert = True
        elif inert and (m := re.match(r"^    (\S+): ", line)):
            names.add(m.group(1))
        elif inert and not line.startswith("  "):
            inert = False
    return names


def apply_under_scoped_recordings(in_dir: Path, *, partial: bool = True) -> str:
    """Merge recordings into CLOSURES only when check printed UNDER-SCOPED
    or INERT READS UNDER-APPROXIMATED -- the two failures a merge of the
    Linux recordings repairs (#1886 for the second; R9-CI-1 made it the bot's).

    Returns one of: changed, skip-clean, skip-not-under-scoped,
    skip-classifier-disagrees, skip-failed-recording, skip-manual-repair-owed,
    skip-merge-failed, skip-still-fails, skip-unchanged. Restores the
    previous closures.json text and recordings unless the status is changed.
    """
    in_dir = Path(in_dir)
    check_txt = in_dir / "check.txt"  # before `in_dir` may move to `kept`
    prev = CLOSURES.read_text() if CLOSURES.exists() else None
    prev_recorded = recorded_table(CLOSURES)

    def _restore() -> None:
        if prev is None:
            if CLOSURES.exists():
                CLOSURES.unlink()
        else:
            CLOSURES.write_text(prev)
        write_recorded(CLOSURES, prev_recorded, retire=True)

    try:
        records = [json.loads(p.read_text()) for p in sorted(in_dir.glob("*.json"))]
    except (json.JSONDecodeError, OSError):
        return "skip-merge-failed"
    # The recordings were made on the pull request's MERGE tree; this job
    # checks out the branch HEAD. A path main added and the branch has not
    # merged is absent here, and `check` answered it NOT A FILE before the
    # under-approximation comparison -- no UNDER-SCOPED, so the quiet
    # `skip-not-under-scoped` while the closures job had printed UNDER-SCOPED
    # (#1569). A path this tree lacks cannot be in this tree's closure (the
    # recorder's existence rule, #1310), so it is dropped; a path that exists
    # and is not a regular file is kept, and NOT A FILE still refuses it. The
    # kept recordings go to a subdirectory, which the `*.json` glob of the
    # input directory does not reach.
    absent = sorted({f for r in records for f in r.get("files", ())
                     if not os.path.lexists(ROOT / f)})
    if absent:
        print(f"closures-autofix: dropped {len(absent)} recorded path(s) this "
              f"tree does not have: {', '.join(absent[:5])}", file=sys.stderr)
        kept = in_dir / "present-in-this-tree"
        kept.mkdir(exist_ok=True)
        for i, r in enumerate(records):
            r = dict(r, files=[f for f in r.get("files", ()) if f not in absent])
            (kept / f"{i:04d}.json").write_text(json.dumps(r))
        in_dir = kept
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = check(in_dir, partial=partial)
    except (KeyError, TypeError, json.JSONDecodeError, OSError):
        return "skip-merge-failed"
    if rc == 0:
        return "skip-clean"
    said = out.getvalue() + err.getvalue()
    if "UNDER-SCOPED" not in said and _INERT_READS_HEAD not in said:
        # This job runs the BASE's closure.py (D11-s1-03); the closures job
        # ran the PR's and tee'd it to check.txt. Quiet is true only where
        # that check PASSED (its success line). UNDER-SCOPED there is #1846;
        # any other failure (INERT READS, PHANTOM...) is not the bot's to
        # repair, which makes it a human's, not nothing (#1864). Read as
        # data: it can only redden this job.
        lines = check_txt.read_text(errors="replace").splitlines() \
            if check_txt.is_file() else None
        if lines is None or _CHECK_OK_LINE in lines:
            return "skip-not-under-scoped"
        under = any(l.startswith("UNDER-SCOPED: ") for l in lines)
        return "skip-classifier-disagrees" if under else "skip-manual-repair-owed"
    # Only now, because `closures-autofix` runs on ANY `closures` failure and
    # a failed recording is common to several of them. Reddening it before the
    # test above would fire on every no-copies, NOT-A-FILE or INERT failure
    # that happened to coincide with one, and send its reader to re-derive a
    # closure that was never stale. Past this line UNDER-SCOPED was printed,
    # so this is not that no-op -- and `merge(allow_failures=False)` below
    # would refuse these records anyway, as `skip-merge-failed`. This says
    # which refusal it was, and keeps it loud (#523). The UNDER-SCOPED may
    # itself be an artefact of the failure (an error path reads files the
    # clean path does not), which is why the remedy is "fix the script", not
    # "re-derive it".
    #
    # Only a failed recording OF a stale script refuses (R9-CI-1). One of an
    # unrelated script -- stress.py on a timing verdict, a consumer whose
    # producer the scoped lane recorded late (#1146) -- truncates only its own
    # trace, which is left out of the merge below. It thus cannot under-scope
    # the closure being repaired. A driven child counts as its driver, whose
    # closure it folds into.
    failed = {r.get("script") for r in records if r.get("rc", 0) != 0}
    failed |= {f"tests/{DRIVEN_BY_OTHERS[Path(s).name]}" for s in set(failed)
               if s and Path(s).name in DRIVEN_BY_OTHERS}
    if failed & stale_scripts(said):
        return "skip-failed-recording"
    if failed:
        print(f"closures-autofix: left out {len(failed)} failed recording(s) of "
              f"script(s) the check did not name: {', '.join(sorted(failed))}",
              file=sys.stderr)
        good = in_dir / "recorded-cleanly"
        good.mkdir(exist_ok=True)
        for i, r in enumerate(records):
            if r.get("rc", 0) == 0:
                (good / f"{i:04d}.json").write_text(json.dumps(r))
        in_dir = good

    mout, merr = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(mout), contextlib.redirect_stderr(merr):
            mrc = merge(in_dir, CLOSURES, allow_failures=False, partial=partial)
    except (KeyError, TypeError, json.JSONDecodeError, OSError):
        _restore()
        return "skip-merge-failed"
    if mrc != 0:
        _restore()
        # `merge` printed its reason -- a refused INERT pair, a recording it
        # will not fold without --allow-failures, a shrink it kept -- to the
        # streams captured above. They used to be throwaway buffers, so
        # `closures-autofix` reported a bare `skip-merge-failed` and the job
        # log carried no cause: the reader had to re-derive one (#1139).
        # Surface the text beside the status. The status STRING is unchanged,
        # deliberately: `autofix_repair_failed` and the job's `GITHUB_OUTPUT`
        # are keyed on it.
        reason = (mout.getvalue() + merr.getvalue()).strip()
        if reason:
            print(reason, file=sys.stderr)
        return "skip-merge-failed"

    out2, err2 = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out2), contextlib.redirect_stderr(err2):
            rc2 = check(in_dir, partial=partial)
    except (KeyError, TypeError, json.JSONDecodeError, OSError):
        _restore()
        return "skip-still-fails"
    if rc2 != 0:
        _restore()
        return "skip-still-fails"
    new = CLOSURES.read_text() if CLOSURES.exists() else None
    if new == prev and recorded_table(CLOSURES) == prev_recorded:
        return "skip-unchanged"
    return "changed"


def _autofix_cmd(in_dir: Path, out: Path, partial: bool) -> int:
    global CLOSURES
    orig = CLOSURES
    CLOSURES = out
    try:
        status = apply_under_scoped_recordings(in_dir, partial=partial)
    finally:
        CLOSURES = orig
    print(f"AUTOFIX: {status}")
    return 0


# ---------------------------------------------------------------------------
# The batch proof's recordings (C2), from the round-9 heavy-script
# consolidation pre-study
# (dev/audit/rounds/round9/prestudy/heavy-script-consolidation-prestudy.md,
# landed on handoff/r9-heavy-consolidation-prestudy). Its other mechanism, C1,
# derived a closure from the coverage job's traced run; R10-CI-LAYOUT PR 1
# (W1, owner ruling D-4) removed it at its source, so every script records
# bare.
#
# C2 moves a MEASUREMENT, never an answer, and stores nothing across trees.
# It re-checks recordings that a proof run made on a BYTE-IDENTICAL tree with
# the same committed tests/closures.json, and fails closed. A miss, mismatch,
# or unhealthy record re-records, which keeps the pre-study's safety property
# and CLAUDE.md rule 1 (a wrong closure reddens main at the next full push).
# The only silent case of a mislabeled artifact is guarded by the tree-hash
# key checked against a manifest written by the recording checkout. The check
# that consumes recordings runs unchanged either way.


def _manifest_tree(in_dir: Path) -> str | None:
    manifest = in_dir / "tree.txt"
    if not manifest.is_file():
        return None
    return manifest.read_text().strip()


def _loadable_recordings(in_dir: Path) -> list[dict] | None:
    """Every *.json in the dir, loadable and shaped like a recording, or None."""
    out = []
    for f in sorted(in_dir.glob("*.json")):
        try:
            rec = json.loads(f.read_text())
        except (json.JSONDecodeError, OSError):
            return None
        if not isinstance(rec, dict) or "script" not in rec or "files" not in rec:
            return None
        out.append(rec)
    return out


def proof_consume(expect_tree: str, in_dir: Path) -> int:
    """C2: refuse anything but this run's own tree's recordings.

    The batch proof (a workflow_dispatch of the Tests workflow on a batch
    branch) re-records every closure on tree P_n and uploads the recordings
    under a name carrying that tree's hash. The last merge of the batch
    produces a push run on a byte-identical tree, so its `closures` job can
    consume them instead of re-recording. That only runs when the artifact
    itself proves the tree, and the proof's check already ran green on that
    same tree against the same committed table (the batch would not have merged
    otherwise). Everything here is refusal: a missing manifest, a mismatched
    label, an empty artifact or a malformed recording exits 1 and the caller
    falls back to the full re-record, which is the fail-closed direction.
    """
    problems = []
    label = _manifest_tree(in_dir)
    if label is None:
        problems.append("no tree.txt manifest -- the artifact does not name "
                        "the tree its recordings were made on")
    elif label != expect_tree:
        problems.append(
            f"manifest tree {label} is not this run's tree {expect_tree}")
    recs = _loadable_recordings(in_dir)
    if recs is None:
        problems.append("a recording is missing or malformed")
        recs = []
    for rec in recs:
        if rec.get("rc") not in (0, None):
            problems.append(
                f"{rec['script']}'s recording exited {rec.get('rc')!r}; a "
                "run that did not end has a truncated read set")
    if not recs and not problems:
        problems.append("the artifact carries no recordings")
    # THE ROSTER: consuming means the full arm below is SKIPPED, so what is
    # consumed must satisfy the full check's own "a selectable script with
    # no recording at all" rule by itself. A proof set missing any script
    # fails closed here
    # and the merge's push run re-records fresh, rather than dying at the
    # check step with half an arm.
    have = {Path(rec["script"]).name for rec in recs}
    missing = sorted(
        name for name in
        (Path(s).name for s in selectable_scripts())
        if name not in have
        and name not in DRIVEN_BY_OTHERS
        and name not in SLOW_GATED
    )
    if missing:
        problems.append(
            f"the recordings cover {len(have)} script(s) but the selectable "
            f"roster misses {missing[:6]}"
            f"{'...' if len(missing) > 6 else ''}")
    if problems:
        for p in problems:
            print(f"proof-consume: refusing to consume: {p}", file=sys.stderr)
        print("proof-consume: failing closed to a full re-record",
              file=sys.stderr)
        return 1
    print(f"consumed proof recordings (tree {expect_tree}, "
          f"{len(recs)} scripts); tests/closure.py check still runs on them")
    return 0


def changed_between(base: str, head: str, *, dots: str = "...",
                    cwd: Path | str = ROOT, env: dict | None = None) -> list[str]:
    """The files `<base><dots><head>` changed, both sides of every rename. `-z`:
    git C-quotes a non-ASCII or special path in a plain listing, and a quoted
    name matches no prefix and no closure entry (rev-3888)."""
    out = subprocess.run(["git", "diff", "--no-renames", "--name-only", "-z",
                          f"{base}{dots}{head}"], cwd=cwd, env=env,
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"closure: cannot diff {base}{dots}{head}: {out.stderr.strip()}")
    return sorted({l for l in out.stdout.split("\0") if l.strip()})


def changed_files(diff_ref: str) -> list[str]:
    base = subprocess.run(["git", "merge-base", diff_ref, "HEAD"], cwd=ROOT,
                          capture_output=True, text=True)
    ref = base.stdout.strip() if base.returncode == 0 else diff_ref
    try:
        files = changed_between(ref, "HEAD")
    except SystemExit as e:
        raise SystemExit(f"closure: cannot diff against {diff_ref}: {e}") from None
    # Uncommitted work counts too, so a local `run.sh` scopes to what is
    # actually on disk.
    for extra in (["git", "diff", "--no-renames", "--name-only", "-z", "HEAD"],
                  ["git", "ls-files", "-z", "--others", "--exclude-standard"]):
        o = subprocess.run(extra, cwd=ROOT, capture_output=True, text=True)
        files += [l for l in o.stdout.split("\0") if l.strip()]
    return sorted(set(files))


#: Where a changed-file list is built: the census `_selftest_renames` runs.
RENAME_SITES = (".github/workflows/*.yml", "tests/*.py", "tests/*.sh",
                "tests/*.mjs", "tests/*.js",
                "tools/pr/*.py", "tools/pr/*.sh", "tools/pr/*.mjs",
                "tools/policy/*.mjs", "tools/policy/*.js",
                "tools/audit/seat/*.py", "tools/audit/seat/*.sh",
                "tools/release/*.py",
                ".claude/hooks/*.sh", ".claude/hooks/*.mjs")
_DIFF_CALL = re.compile(r"""git diff|["']diff["']\s*,""")
#: A `--name-only` diff that cannot meet a rename, or is one on purpose.
_RENAME_EXEMPT = ("--no-renames", "hash-object -t tree /dev/null",
                  "rename-null-control")
#: (file, text the line must contain, reason). Exact and per file.
RENAME_ALLOW = (
    ("tools/audit/seat/merge_train.py", "the `git diff --name-only h0..h` delta names no branch-own file",  # rename-null-control
     "a docstring describing the delta check; prose, never run"),
    ("tools/audit/seat/ref_privacy.py", "of `git diff --name-only --diff-filter=A`:",  # rename-null-control
     "a refusal message naming the diff; the diff ref_privacy runs already "
     "passes --no-renames"),
    ("tools/policy/policy_lint.mjs", "/git diff/.test(b) && /--name-only/.test(b)",  # rename-null-control
     "a regex over workflow run blocks that then REQUIRES --no-renames in them; "
     "it runs no diff"),
)


def _logical_lines(text: str):
    """(first line number, line) with a shell backslash continuation joined
    to the lines it continues, so a diff whose name-only flag sits on the
    next line is one line to the census."""
    out, buf, start = [], [], 0
    for n, raw in enumerate(text.splitlines(), 1):
        if not buf:
            start = n
        if raw.rstrip().endswith("\\"):
            buf.append(raw.rstrip()[:-1])
            continue
        buf.append(raw)
        out.append((start, " ".join(x.strip() for x in buf)))
        buf = []
    if buf:
        out.append((start, " ".join(x.strip() for x in buf)))
    return out


def rename_sites(root: Path = ROOT) -> tuple[list[str], list[str]]:
    """(refusals, stale allow entries): every rename-detecting `--name-only`
    diff under RENAME_SITES, by the same exact-and-per-file allow shape as
    tests/throwaway_git.py."""
    used, bad = set(), []
    for pattern in RENAME_SITES:
        for f in sorted(root.glob(pattern)):
            rel = f.relative_to(root).as_posix()
            for n, line in _logical_lines(f.read_text(errors="replace")):
                if line.strip().startswith(("#", "//", "*", "/*")) or "--name-only" not in line \
                        or not _DIFF_CALL.search(line) \
                        or any(x in line for x in _RENAME_EXEMPT):
                    continue
                hit = [i for i, (p, t, _) in enumerate(RENAME_ALLOW) if p == rel and t in line]
                if hit:
                    used.update(hit)
                    continue
                bad.append(f"{rel}:{n}: {line.strip()[:140]}")
    stale = [f"{p}: {t!r}" for i, (p, t, _) in enumerate(RENAME_ALLOW) if i not in used]
    return bad, stale


def _rename_probe_lists(dest: str) -> tuple[list[str], list[str]]:
    """(changed_between, porcelain) over a throwaway repository whose one
    commit renames `custom_components/heatpump_optimizer/__init__.py` to
    `dest`."""
    import tempfile
    from throwaway_git import throwaway_git_init
    src = "custom_components/heatpump_optimizer/__init__.py"
    with tempfile.TemporaryDirectory() as td:
        env = throwaway_git_init(td, "-q")
        run = lambda *a: subprocess.run(["git", *a], cwd=td, env=env, check=True,  # noqa: E731
                                        capture_output=True, text=True).stdout
        (Path(td) / src).parent.mkdir(parents=True)
        (Path(td) / src).write_text('"""entry point."""\nDOMAIN = "x"\n' * 20)
        run("add", "-A")
        run("commit", "-qm", "base")
        base = run("rev-parse", "HEAD").strip()
        (Path(td) / dest).parent.mkdir(parents=True, exist_ok=True)
        run("mv", src, dest)
        run("commit", "-qm", "rename")
        porcelain = run("diff", "--name-only", f"{base}...HEAD").split()  # rename-null-control
        return changed_between(base, "HEAD", cwd=td, env=env), porcelain


def _selftest_renames(pin) -> None:
    row = "dev/programme/delivery/99999.md"
    listed, porcelain = _rename_probe_lists(row)
    pin("the changed list keeps both sides of a rename onto a delivery row",
        listed == sorted(["custom_components/heatpump_optimizer/__init__.py", row]),
        str(listed))
    pin("null control: porcelain git diff lists the row alone (the seam is real)",
        porcelain == [row], str(porcelain))
    plan = select(listed)
    pin("so the gate does not scope a deleted entry point to zero scripts",
        bool(plan["run"]), f"{plan['mode']}: {len(plan['run'])} run")
    bad, stale = rename_sites()
    pin("no rename-detecting --name-only diff under RENAME_SITES",
        not bad, "; ".join(bad[:4]))
    pin("no stale RENAME_ALLOW entry", not stale, "; ".join(stale))
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "tests").mkdir()
        (Path(td) / "tests" / "x.py").write_text(
            'a = run(["git", "diff", "--name-only", "b...h"])\n'  # rename-null-control
            'b = run(["git", "diff", "--no-renames", "--name-only", "b...h"])\n')
        (Path(td) / "tools" / "policy").mkdir(parents=True)
        (Path(td) / "tools" / "policy" / "policy_lint.mjs").write_text("")
        (Path(td) / "tests" / "y.mjs").write_text(
            '// git diff --name-only in a comment\n'  # rename-null-control
            'const a = git("diff", "--name-only", `${b}...HEAD`);\n'  # rename-null-control
            'const b = git("diff", "--no-renames", "--name-only", "HEAD");\n')
        (Path(td) / "tests" / "c.sh").write_text(
            'git diff --cached --name-only > files.txt\n'  # rename-null-control
            'n=$(git diff --cached --no-renames --name-only | wc -l)\n')
        (Path(td) / "tests" / "z.sh").write_text(
            'git diff \\\n  --name-only "$B"...HEAD\n'  # rename-null-control
            'git diff \\\n  --no-renames --name-only HEAD\n')
        bad_m, _ = rename_sites(Path(td))
        (Path(td) / "tests" / "y.mjs").unlink()
        (Path(td) / "tests" / "z.sh").unlink()
        (Path(td) / "tests" / "c.sh").unlink()
        bad_t, stale_t = rename_sites(Path(td))
    pin("the census reads .mjs: it refuses the porcelain JS diff, not its twin or the comment",
        [b for b in bad_m if b.startswith("tests/y.mjs:")] == ['tests/y.mjs:2: const a = git("diff", "--name-only", `${b}...HEAD`);'],  # rename-null-control
        str(bad_m))
    pin("the census joins a backslash continuation: it refuses the split porcelain diff at its first line",
        [b for b in bad_m if b.startswith("tests/z.sh:")] == ['tests/z.sh:1: git diff --name-only "$B"...HEAD'],  # rename-null-control
        str(bad_m))
    pin("the census refuses a planted --cached name-only diff that builds a list, not its --no-renames twin",
        [b for b in bad_m if b.startswith("tests/c.sh:")] == ['tests/c.sh:1: git diff --cached --name-only > files.txt'],  # rename-null-control
        str(bad_m))
    pin("the census refuses a planted rename-detecting diff, and only it",
        bad_t == ['tests/x.py:1: a = run(["git", "diff", "--name-only", "b...h"])'], str(bad_t))  # rename-null-control
    pin("and reports every allow entry nothing matches as stale",
        len(stale_t) == len(RENAME_ALLOW)
        and any(x.startswith("tools/policy/policy_lint.mjs: ") for x in stale_t), str(stale_t))


CLOSURES_REL = "tests/closures.json"


def base_closures(diff_ref: str) -> dict | None:
    """The closures the merge base with ``diff_ref`` committed, or None."""
    base = subprocess.run(["git", "merge-base", diff_ref, "HEAD"], cwd=ROOT,
                          capture_output=True, text=True)
    if base.returncode != 0:
        return None
    shown = subprocess.run(["git", "show", f"{base.stdout.strip()}:{CLOSURES_REL}"],
                           cwd=ROOT, capture_output=True, text=True)
    try:
        return json.loads(shown.stdout)["closures"] if shown.returncode == 0 else None
    except (json.JSONDecodeError, KeyError, TypeError):
        return None


def select(files: list[str], base: dict | None = None) -> dict:
    """Decide what to run. Returns a plan; every decision carries its reason.

    ``base`` is the merge base's closures, which a change to
    tests/closures.json itself is measured against: without it that change
    runs everything, as a gate file does.
    """
    if not CLOSURES.exists():
        return {"mode": "full", "reason": "tests/closures.json is missing",
                "run": selectable_scripts(), "skip": {}, "changed": files}
    closures = json.loads(CLOSURES.read_text())["closures"]

    scripts = selectable_scripts()
    unknown = sorted(k for k in closures if k not in scripts)
    if unknown:
        return {"mode": "full",
                "reason": f"closures.json describes scripts that no longer exist: "
                          f"{', '.join(unknown)}",
                "run": scripts, "skip": {}, "changed": files}
    uncovered = [s for s in scripts if s not in closures]
    if uncovered:
        return {"mode": "full",
                "reason": f"no closure recorded for {', '.join(uncovered)}",
                "run": scripts, "skip": {}, "changed": files}

    if not files:
        return {"mode": "full", "reason": "no changed files could be determined",
                "run": scripts, "skip": {}, "changed": files}

    # tests/closures.json is a gate file for everything but this: a script
    # whose entry is unchanged keeps the skip claim it had at the merge base.
    # Thus only the scripts whose entry moved (grown, shrunk or new; a shrink
    # is how a dependency would be hidden) run on its account, plus every
    # script that reads the table (its closure lists it, see `_rel`). The
    # Pushes to main touching production or .github/ run full (tools/ci/prelude.py).
    for f in files:
        if is_gate_file(f) and not (f == CLOSURES_REL and base is not None):
            return {"mode": "full",
                    "reason": f"{f} changes the gate itself, so every closure is suspect",
                    "run": scripts, "skip": {}, "changed": files}
    moved = sorted(s for s in scripts
                   if CLOSURES_REL in files
                   and set(closures[s]) != set((base or {}).get(s, ())))

    known = {f for files_ in closures.values() for f in files_} | {CLOSURES_REL}
    unmapped = [f for f in files if unit_of(f) not in known and not is_inert(f)]
    if unmapped:
        return {"mode": "full",
                "reason": ("no recorded closure mentions "
                           + ", ".join(unmapped[:6])
                           + (" ..." if len(unmapped) > 6 else "")
                           + " -- an unmeasured file is not a safe skip"),
                "run": scripts, "skip": {}, "changed": files}

    # The belt to the closure's braces: any integration change gets a
    # behavioural diff whether or not the closure saw the file. The bundled
    # card is excluded for the same measured reason `_widen` excludes it --
    # a capture cannot read it (see FRONTEND_ASSETS). Without this, the rule
    # above re-selected env_drift for card-only changes even once its closure
    # no longer listed the card. As a result, the most expensive script in the
    # suite ran on every card pull request to prove a plan that could not move.
    touched_integration = [f for f in files
                           if f.startswith("custom_components/")
                           and not _is_frontend_asset(f)]

    run, skip = [], {}
    for s in scripts:
        hits = sorted({unit_of(f) for f in files} & set(closures[s]))
        if hits or s in moved:
            run.append(s)
            continue
        if s == "tests/env_drift.py" and touched_integration:
            run.append(s)
            continue
        skip[s] = {"closure_size": len(closures[s]),
                   "reason": "no changed file is in its measured closure"}

    # Pull in whatever the selected scripts need to have run before them.
    for consumer, producers in PRODUCERS.items():
        if consumer in run:
            for prod in producers:
                if prod in skip:
                    del skip[prod]
                    run.append(prod)
    run = suite_order(run)      # suite order, PRODUCERS edge honoured (#1146)

    return {"mode": "scoped", "reason": "", "run": run, "skip": skip,
            "changed": files, "entry_changed": moved,
            "closure_sizes": {s: len(closures[s]) for s in scripts}}


def print_plan(plan: dict, stream=sys.stdout) -> None:
    """The plan, written so a human scanning the log cannot misread it."""
    w = stream.write
    w("########## scoped gate ##########\n")
    if plan["mode"] == "full":
        w("  MODE: FULL -- every test script runs, nothing is scoped out.\n")
        w(f"  reason: {plan['reason']}\n")
        return
    w(f"  MODE: SCOPED -- {len(plan['run'])} script(s) run, "
      f"{len(plan['skip'])} scoped out.\n")
    w(f"  changed files ({len(plan['changed'])}), measured against the "
      f"recorded closures in tests/closures.json:\n")
    for f in plan["changed"][:60]:
        w(f"      {f}\n")
    if len(plan["changed"]) > 60:
        w(f"      ... and {len(plan['changed']) - 60} more\n")
    w("\n")
    for s_ in plan["run"]:
        moved = " (its tests/closures.json entry changed)" if s_ in plan.get(
            "entry_changed", ()) else ""
        w(f"      RUN   {s_}{moved}\n")
    w("\n")
    for s_, info in plan["skip"].items():
        w(f"      SKIP  {s_}  (closure: {info['closure_size']} files, "
          f"{info['reason']})\n")
    w("\n")
    w("  A skipped script is a claim that no changed file is in its measured\n")
    w("  closure. The claim is re-checked by the FULL unscoped suite that runs\n")
    w("  on every push to main, so a wrong closure turns main red within one\n")
    w("  gate. Set GATE_SCOPE=full to run everything here and now.\n")


def write_plan(plan: dict, workdir: Path) -> None:
    """Emit the plan as three files run.sh can read without parsing JSON."""
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "scope.json").write_text(json.dumps(plan, indent=1))
    if plan["mode"] == "full":
        (workdir / "scope.run").write_text("")   # empty == no scoping
    else:
        (workdir / "scope.run").write_text("\n".join(plan["run"]) + "\n")
    lines = []
    for s, info in plan.get("skip", {}).items():
        lines.append(f"{s}\t{info['closure_size']}\t{info['reason']}")
    (workdir / "scope.skip").write_text("\n".join(lines) + ("\n" if lines else ""))
    import io
    buf = io.StringIO()
    print_plan(plan, buf)
    (workdir / "scope.txt").write_text(buf.getvalue())


def coverage_split(plan: dict, stage: list[str],
                   reusable: set[str]) -> tuple[list[str], list[str]]:
    """(measure, reuse): which coverage-stage scripts a pull request re-runs.

    The coverage job's scoping (R9-F10.9b, #1812). ``stage`` is
    tools/coverage/coverage_tree.sh's script list, as
    ``tests/<name>.py``; ``reusable`` the ones whose per-script coverage data
    the push run at the diff's base left behind. A script is reused only when
    the plan is SCOPED and skips it -- no changed file is in its measured
    closure, so it executes the production lines it executed at the base --
    and its data is there. Everything else is measured: every script under a
    FULL plan, a script the plan runs, and a script with no base data, which a
    cache miss makes every script. The skip claim is the gate's own. The V1
    lever puts the push to main under the same split: its plan comes from the
    same ``select`` at HEAD^1, so a push diff no closure mentions reuses
    nothing. One that clears a script reuses it, under the same
    ``.measured-by`` marker discipline either arm trusts.
    """
    if plan.get("mode") != "scoped":
        return list(stage), []
    skip = set(plan.get("skip", ())) - set(plan.get("run", ()))
    measure = [s for s in stage if s not in skip or s not in reusable]
    return measure, [s for s in stage if s not in measure]


def coverage_split_cli(plan_path: Path, reuse_dir: Path) -> int:
    """Read coverage_tree.sh's script names on stdin; print ``measure`` or
    ``reuse`` before each. A script's base data is ``.coverage.<name>``, or
    ``<name>.nodata`` for one that executed no package line."""
    stage = [line.strip() for line in sys.stdin if line.strip()]
    have = {n for n in stage if (reuse_dir / f".coverage.{n}").is_file()
            or (reuse_dir / f"{n}.nodata").is_file()}
    measure, reuse = coverage_split(
        json.loads(plan_path.read_text()),
        [f"tests/{n}.py" for n in stage], {f"tests/{n}.py" for n in have})
    verb = {**{s: "measure" for s in measure}, **{s: "reuse" for s in reuse}}
    for n in stage:
        print(f"{verb[f'tests/{n}.py']}\t{n}")
    return 0


MEASURED_BY = ".measured-by"


def measured_by_trusted(reuse_dir: Path, expect: str) -> bool:
    """Whether a restored per-script coverage entry is the push to main's.

    The push to main at commit C writes ``.measured-by`` = ``push
    refs/heads/main C`` beside its per/ directory (tests.yml). A restored
    entry is trusted only when its marker is exactly that string at the
    base the key names. Anything else is a discard and every script is
    measured, as on a cache miss: a pull-request head that saved under the
    same key, a non-push run, an entry measured at another commit, a
    marker that cannot be read. Reuse never engages from a non-push run
    (R9-F10.9b, #1812); the V1 lever extends the same check to the push
    arm itself, whose expected base is the push range base (falling back to HEAD^1).
    """
    try:
        return (reuse_dir / MEASURED_BY).read_text().strip() == expect
    except OSError:
        return False


def coverage_trust_cli(reuse_dir: Path, expect: str) -> int:
    """tests.yml's marker check, as a command. Exit 0 trusts the restored
    entry; exit 1 discards it, and the caller measures every script."""
    if measured_by_trusted(reuse_dir, expect):
        print("trusted")
        return 0
    try:
        marker = (reuse_dir / MEASURED_BY).read_text().strip()
    except OSError:
        marker = "none"
    print(f"The restored coverage is not a push to main at the expected "
          f"base (marker: {marker}); measuring every script.")
    return 1


def coverage_summary(scripts_tsv: Path) -> str:
    """The coverage job's summary line, in the job's own words.

    ``scripts_tsv`` is coverage_tree.sh's (script, exit-or-``reused``, wall)
    table. The line states the reuse count and -- because the honest
    statement belongs where the reader is, the V1 design verdict's
    condition -- what the reuse costs. A reused script is not re-measured
    by this run or by the pushes after it, so the full re-measure backstop
    the push arm used to be is gone. Thus a wrong closure hides until the
    coverage cache key changes.
    """
    rows = [line.split("\t") for line in
            scripts_tsv.read_text().splitlines()[1:] if line.strip()]
    total = len(rows)
    reused = sum(1 for r in rows if len(r) > 1 and r[1] == "reused")
    return (f"reused {reused} of {total} script measurements; a reused "
            "script's data is trusted from the closures table and is NOT "
            "re-measured by this run or by the pushes after it -- the full "
            "re-measure backstop is gone, and a wrong closure hides until "
            "the coverage cache key changes")


def not_run(workdir: Path) -> tuple[list[tuple[str, str, str]], list[str]]:
    """What a scoped gate really left out: (did-not-run rows, ran anyway).

    ``scope.skip`` is the plan, and run.sh runs a run_always script whatever
    the plan says, so the plan alone named harness_headers.py and layout.py
    as "did NOT run" on gates that ran them (R9-F10.9). A planned skip counts
    as run only on positive evidence: a manifest line that ran the script and
    none that skipped it -- env_drift.py's run_always ``--claims-only`` line
    beside its skipped capture is not its capture.
    """
    labels = [line.split("\t", 3)[3]
              for m in sorted(workdir.glob("*.manifest"))
              for line in m.read_text().splitlines() if line.count("\t") >= 3]
    skipped = {lab[len("#skip "):] for lab in labels if lab.startswith("#skip ")}
    ran = [lab.split() for lab in labels if not lab.startswith("#skip ")]
    rows, anyway = [], []
    plan = workdir / "scope.skip"
    for line in plan.read_text().splitlines() if plan.exists() else ():
        script, size, reason = (line.split("\t", 2) + ["", ""])[:3]
        if not script:
            continue
        if script not in skipped and any(script in argv for argv in ran):
            anyway.append(script)
        else:
            rows.append((script, size, reason))
    return rows, anyway


def _not_run_cmd(workdir: Path) -> int:
    rows, anyway = not_run(workdir)
    for script, size, reason in rows:
        print(f"  {script:24s} did NOT run -- {reason} (closure: {size} files)")
    if not rows:
        print("  (nothing -- every script ran)")
    for script in anyway:
        print(f"  {script:24s} ran anyway -- run_always, so no scope skips it")
    (workdir / "not_run.count").write_text(f"{len(rows)}\n")
    return 0


# ---------------------------------------------------------------------------
# the closures check's own scope
#
# `select` above decides which TESTS a change needs. This decides whether the
# `closures` job -- the thing that checks the table `select` trusts -- needs to
# run at all, and if so how much of it.
#
# It exists because that job was scoped by the wrong question. It ran on a pull
# request only when the diff ADDED a file under custom_components/ (#332), so a
# change to what a test READS was checked only after it merged. The pull
# request was green, main went red, and a second pull request repaired it.
# That happened five times -- #214, #320, #332, #340, #349 -- and the sharpest
# case is #353, a pull request that exists solely to fix a closure error and
# whose own `closures` check says `skipping`.
#
# Three cases:
#
#   full    a changed file is a GATE_FILE (every closure is suspect at once),
#           or -- the case that matters -- is in NO recorded closure and not
#           INERT. Nothing can be inferred about a file the table has never
#           measured.
#   scoped  some recorded closure contains a changed file, or some script's
#           recorded `inert_reads` reaches one (#2109's class): re-derive
#           exactly those scripts, then run the same `check`. One entry is
#           ~40 s against 30-55 minutes for the full table (the round-9
#           closures pre-study, jobs 114258919874 and 38059574126).
#   skip    no recorded closure contains any changed file and no recorded
#           inert read reaches one. Nothing the gate runs reads them, so no
#           recording can move. A docs-only pull request must still cost
#           nothing, or the scoping this replaces was pointless.
#
# The order matters, and the skip is LAST on purpose. The first draft asked
# "is every changed file INERT?" first, which is a different question. A file
# CAN be on INERT and in a recorded closure simultaneously, like
# quality_scale.yaml before #357 (listed inert while inside env_drift's
# widened closure on main). Asking the hand list first would skip a change to
# a file the table said a test reads. The table decides the skip; INERT only
# licenses a file's ABSENCE from the table. Issue #357 fixed the recorder so
# quality_scale.yaml no longer sits in both places (measured: it does not move
# env_drift's or golden's output). Function `inert_closure_violations()` now
# asserts no other file does either, while the ORDER here stays right
# regardless, which tests/entities.py pins.
#
# The `full` rule carries no path prefix on purpose. The first draft said "a
# changed file under custom_components/ that is in no closure". Its argument
# (an unmeasured file is not a safe skip) has nothing to do with that
# directory: a file under tests/ in no closure is equally unmeasured.
# An inclusion list of one directory fails OPEN when someone adds a file type
# nobody thought about, which is the failure this whole predicate is here to
# stop; the exclusion list (INERT) fails closed. Today the widened rule costs
# nothing measurable because `orphan_files()` returns 0, so every non-inert
# tracked file is in some closure. The gap it closes is hard to reach: a new
# file becomes a dependency only when read by something in a closure, so
# `scoped` fires anyway. It is defensive, not a live hole. (tvofi-claude-09's objection to the
# narrower draft.)


def _ancestor_dirs(rel: str) -> set[str]:
    """Every proper ancestor directory of a repo-relative path.

    The root is deliberately absent: a root-level `inert_reads` entry
    (LICENSE) must not make every other root-level file that entry's
    script's business. Only files INSIDE a directory the recording reached
    -- or the recorded file itself, matched exactly -- select a script.
    """
    parts = rel.split("/")
    return {"/".join(parts[:i]) for i in range(1, len(parts))}


def inert_read_owners(files: list[str], inert_reads: dict[str, list[str]],
                      scripts: set[str]) -> dict[str, dict]:
    """Which scripts' recorded ``inert_reads`` reach ``files``, and how.

    ``inert_reads`` is a recorded READ: the Linux strace union of a real run
    of the script opened that file and filed it under the script because the
    INERT classification keeps it out of the closure (#1886). The #2109
    incident class is exactly a diff the skip rule called INERT while a
    recorded reader demonstrably rglobs its directory: the pull request
    added ``dev/audit/rounds/round9/prestudy/boost_drift_refit.py``.
    Although ``tests/harness_headers.py``'s discovery opens every
    ``dev/audit/rounds/round*`` tree, the fast arm passed in 16 seconds, and
    only the next push to main -- 54 minutes after the merge -- printed
    ``INERT READS UNDER-APPROXIMATED``.

    Two matches, both strictly over-selecting on purpose, because the rule
    must fail toward selection and never toward skip:

      exact   the changed file is itself a recorded inert read of the
              script -- the recording already told us the script opens it;
      dir     the changed file lives under a recorded entry's own directory
              or under that directory's parent. A NEW file can never be in
              the table because it did not exist at the last recording, so the
              recording's reach into its directory is the only measured fact.
              One level above the recorded directory is how far a discovery
              glob can widen silently. The bound keeps the rule from selecting
              a script for EVERY file under a shallow shared ancestor. Without
              a bound, ``round6/D11/fix/`` shares ``dev/`` with
              ``dev/programme/`` and ``dev/governance/``, where every prose
              pull request lives. The residual hole is a change in a
              subtree NO recording's own-or-parent directory reaches (a
              whole new ``round20/``): main's full arm stays its detector,
              exactly as before this rule existed. Only an entry INERT admits
              by a directory widens: an unseen file can join INERT by a
              named entry (``tests/case_closures.json``) only through a
              closure.py edit, a gate file, so the named read's directory
              measures nothing about it.
    """
    allowed_by_script: dict[str, set[str]] = {}
    for s, reads in inert_reads.items():
        allowed = set()
        for e in reads:
            dirs = sorted(_ancestor_dirs(e))
            if not dirs or e in INERT:
                continue                      # root-level, or named by INERT
            allowed.add(dirs[-1])              # the entry's own directory
            if len(dirs) >= 2:
                allowed.add(dirs[-2])          # and that directory's parent
        allowed_by_script[s] = allowed
    owners: dict[str, dict] = {}
    for f in files:
        unit = unit_of(f)
        for s, reads in inert_reads.items():
            if s not in scripts:
                continue
            via = None
            if unit in reads:
                via = f"inert_reads (exact: {unit})"
            else:
                hit = next(
                    (d for d in sorted(allowed_by_script[s],
                                       key=len, reverse=True)
                     if f.startswith(d + "/")),
                    None,
                )
                if hit is not None:
                    via = f"inert_reads (dir: {hit})"
            if via is None:
                continue
            owners.setdefault(s, {"changed": [], "via": via})["changed"].append(f)
    for info in owners.values():
        info["changed"].sort()
    return owners


def affected(files: list[str]) -> dict:
    """Decide whether the closures check must run, and on what. Returns a plan."""
    scripts = selectable_scripts()

    def _full(reason: str) -> dict:
        return {"case": "full", "reason": reason, "rederive": [], "why": {},
                "changed": files}

    # The same preconditions `select` applies, for the same reason: a table
    # that does not describe this tree cannot scope anything, in either
    # direction. They also underwrite `check --partial` -- the scoped path
    # never runs on a tree where a selectable script has no closure, so
    # skipping that check's roster test there cannot hide an unrecorded script.
    if not CLOSURES.exists():
        return _full("tests/closures.json is missing")
    payload = json.loads(CLOSURES.read_text())
    closures = payload["closures"]
    unknown = sorted(k for k in closures if k not in scripts)
    if unknown:
        return _full("closures.json describes scripts that no longer exist: "
                     + ", ".join(unknown))
    uncovered = [s for s in scripts if s not in closures]
    if uncovered:
        return _full("no closure recorded for " + ", ".join(uncovered))
    if not files:
        return _full("no changed files could be determined")

    gate = [f for f in files if is_gate_file(f)]
    if gate:
        return _full(f"{gate[0]} changes the gate itself, so every closure "
                     f"is suspect")

    known = {f for files_ in closures.values() for f in files_}
    unmapped = [f for f in files if unit_of(f) not in known and not is_inert(f)]
    if unmapped:
        return _full("no recorded closure mentions "
                     + ", ".join(unmapped[:6])
                     + (" ..." if len(unmapped) > 6 else "")
                     + " -- nothing can be inferred about a file the table "
                       "has never measured")

    why: dict[str, dict] = {}
    for s in scripts:
        hits = sorted({unit_of(f) for f in files} & set(closures[s]))
        if hits:
            why[s] = {"changed": hits, "via": "closure"}
    # A recorded inert read is a recorded read (#2109's class, above). Because
    # the script opened the file or opens its directory, a diff that touches
    # it must re-derive that script, or the only detector left is main's full
    # arm, one merge late. A closure hit keeps its own entry -- the table's
    # primary claim outranks the secondary one.
    for s, info in inert_read_owners(
            files, payload.get("inert_reads", {}), set(scripts)).items():
        why.setdefault(s, info)
    # A recording is a real run: card.mjs reads the payload plan_view.py
    # writes, so re-deriving the consumer without its producer records a run
    # that found no payload -- and a failed run records only what it reached.
    for consumer, producers in PRODUCERS.items():
        if consumer in why:
            for prod in producers:
                if prod not in why:
                    why[prod] = {"changed": [], "via": f"producer of {consumer}"}
    # A script another script drives in a SUBPROCESS reaches the table only
    # through its driver's fold. Re-deriving the driver re-derives the child too
    # in its own lane (`--single` sets HASTUB_TZ for dst_checks.py like the
    # lane), and `check --partial` folds it in. This replaced a FULL
    # re-derivation of every closure (R9-F10.9). The driver's strace recording
    # already sees the child's reads (R9-F10.3), while the child's recording
    # backs up unstraced recorders.
    children = [f"tests/{c}" for c, p in DRIVEN_BY_OTHERS.items()
                if f"tests/{p}" in why]
    for c in children:
        why[c] = {"changed": [], "via": f"driven by tests/{DRIVEN_BY_OTHERS[Path(c).name]}"}
    # Suite order, so the recordings run in the order run.sh would. That
    # includes the PRODUCERS edge: the plan payload's producer ahead of the
    # card scripts that read it, or a `--single` re-record of the pair runs
    # the card against no payload and fails (#1146). A driven child is not
    # selectable, so suite order cannot place it: it follows its driver.
    rederive = suite_order(why) + children
    if not rederive:
        # Everything that changed is absent from every closure, no recorded
        # inert read reaches it, and `unmapped` above already proved each
        # such file is INERT. Nothing a recording could touch has moved.
        return {"case": "skip",
                "reason": "no recorded closure contains any changed file, no "
                          "script's recorded inert_reads reach them, and "
                          "every one of them is INERT",
                "rederive": [], "why": {}, "changed": files}
    return {"case": "scoped",
            "reason": f"{len(rederive)} closure(s) intersect the diff",
            "rederive": rederive, "why": why, "changed": files}


def print_affected(plan: dict, stream=sys.stdout) -> None:
    """The decision, written so a human scanning the log cannot misread it."""
    w = stream.write
    w("########## closures check ##########\n")
    w(f"  CASE: {plan['case'].upper()} -- {plan['reason']}\n")
    w(f"  changed files ({len(plan['changed'])}):\n")
    for f in plan["changed"][:60]:
        w(f"      {f}\n")
    if len(plan["changed"]) > 60:
        w(f"      ... and {len(plan['changed']) - 60} more\n")
    if plan["case"] == "skip":
        w("  Nothing to re-derive: this check does not run for this change.\n")
        return
    if plan["case"] == "full":
        w("  Every closure is re-derived, exactly as on a push to main.\n")
        return
    w("\n")
    for s in plan["rederive"]:
        info = plan["why"][s]
        pulled = ", ".join(info["changed"][:4]) or info["via"]
        more = f" (+{len(info['changed']) - 4} more)" if len(info["changed"]) > 4 else ""
        w(f"      REDERIVE  {s}  <- {pulled}{more}\n")
    w("\n")
    w("  Every other closure is left alone: no changed file is in it, so a\n")
    w("  fresh recording could not disagree with the committed one. The FULL\n")
    w("  unscoped re-derivation on every push to main re-checks that claim.\n")


def write_affected(plan: dict, workdir: Path) -> None:
    """Emit the decision as files a workflow can read without parsing JSON."""
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "affected.json").write_text(json.dumps(plan, indent=1))
    (workdir / "affected.case").write_text(plan["case"] + "\n")
    (workdir / "affected.scripts").write_text(
        "".join(f"{s}\n" for s in plan["rederive"]))
    import io

    buf = io.StringIO()
    print_affected(plan, buf)
    (workdir / "affected.txt").write_text(buf.getvalue())


# ---------------------------------------------------------------------------
# The timed replay lane on a pull request (R10-REPLAY-SCOPED; tvofi,
# 2026-10-15: "Hard no, only when relevant"). Script replay.py stays
# NOT_A_TEST and nightly.yml's `slow` job runs it in full. A pull request
# whose diff reaches what the lane times runs it once more, in tests.yml's
# unrequired `replay` job, which `closure-scope` gates on this rule. The reach is the per-cycle
# files the lane's cost check names (replay.COST_FILES), the optimizer each
# cycle solves with, the lane itself and its fixtures. COST_FILES is read from
# the lane's source as a literal -- never imported, never copied -- so the lane
# stays its one owner and a lane source this cannot read runs the lane.

REPLAY_LANE = "tests/replay.py"
REPLAY_PACKAGE = "custom_components/heatpump_optimizer/"
_REPLAY_FIXTURE = re.compile(r"\Atests/replay/[^/]+\.json\Z")


def replay_cost_files(source: str | None = None) -> tuple[str, ...]:
    """The lane's ``COST_FILES``, read as a literal from its source."""
    text = (ROOT / REPLAY_LANE).read_text() if source is None else source
    for node in ast.parse(text).body:
        targets = (node.targets if isinstance(node, ast.Assign)
                   else [node.target] if isinstance(node, ast.AnnAssign) else [])
        if any(isinstance(t, ast.Name) and t.id == "COST_FILES" for t in targets):
            return tuple(ast.literal_eval(node.value))
    raise ValueError(f"{REPLAY_LANE} assigns no COST_FILES")


def replay_reach(files: list[str], cost_files: tuple[str, ...] | None = None) -> list[str]:
    """The changed paths that reach the timed replay lane, in input order."""
    cost = replay_cost_files() if cost_files is None else cost_files
    reach = {REPLAY_PACKAGE + f for f in (*cost, "optimizer.py")} | {REPLAY_LANE}
    reach.add("tools/replay/install_replay.py")  # its self-test is a step of the lane
    return [f for f in files if f in reach or _REPLAY_FIXTURE.match(f)]


def replay_decision(files: list[str], source: str | None = None) -> tuple[bool, str]:
    """Run the lane or not, and why; an unreadable lane source runs it."""
    try:
        cost = replay_cost_files(source)
    except (OSError, SyntaxError, ValueError) as e:
        return True, f"cannot read the lane's COST_FILES ({e}); the lane runs"
    hits = replay_reach(files, cost)
    if hits:
        return True, "the diff reaches the timed replay lane: " + ", ".join(hits)
    return False, "the diff reaches none of the timed replay lane's files"


SETUP_OUTCOMES_FILES = frozenset({
    "tests/setup_outcomes.py",
    "tests/house_plant.py",
    "tests/generality_matrix.py",
    "tests/harness.py",
    "tests/profiles.py",
    "dev/audit/config/objective.json",
    "dev/audit/config/setup_curated.json",
    "dev/audit/config/bundles.json",
})


def setup_outcomes_reach(files: list[str]) -> list[str]:
    """Changed paths reaching the whole-house setup-outcomes PR selector."""
    return [
        f for f in files
        if f in SETUP_OUTCOMES_FILES
        or f.startswith("tests/hastub/")
        or (f.startswith(REPLAY_PACKAGE) and f.endswith(".py"))
    ]


def setup_outcomes_decision(files: list[str]) -> tuple[bool, str]:
    """Decide whether the scoped PR setup-outcomes selector runs for ``files``."""
    hits = setup_outcomes_reach(files)
    if hits:
        return True, "the diff reaches setup-outcomes: " + ", ".join(hits[:12])
    return False, "the diff reaches none of setup-outcomes' inputs"


# ---------------------------------------------------------------------------
# The scoped re-derive's lane plan (round-9 merge-path pre-study, R1)
#
# The scoped arm used to loop `--single` over affected.scripts one script at
# a time, so its wall was the SUM of the selected recordings -- 51m18s over
# 24 scripts on #2071's `closures` job (job 114030702792). Meanwhile, the full
# arm's lane-balanced wall is the MAX of its lanes (27m57s-54m45s the same
# day), so the scoped arm paid more than the full one for strictly less
# work, and no runner-speed fix can change that floor. This planner shards the
# same list across lanes so a scoped derivation pays a lane MAX too.
# WHICH lane records a script changes WHEN it is recorded and never WHAT it
# opens (R9-F10.15, the full arm's own result). Each run writes one recording
# file per script per out-dir, and the ordering constraints below are the
# documented ones the serial loop's order already carried.

# The owner's standing bound on concurrent heavy scripts: at most three
# recordings at once on a CI runner, four on a seat box (the gate lease's
# four heavy slots on the 8-core box, 2026-10-10).
LANE_CAP_CI = 3
LANE_CAP_LOCAL = 4


def lane_edges(scripts: list[str]) -> list[tuple[str, str]]:
    """Pairs that must share a lane, first before second.

    Every ``PRODUCERS`` edge and every ``DRIVEN_BY_OTHERS`` pair with both
    ends present. Script plan_view.py writes the payload the card scripts read,
    so the consumer recorded ahead of its producer finds no payload (#1146). A
    driven child follows its driver -- the two constraints `affected` already
    builds into the rederive list's order.
    """
    present = set(scripts)
    edges = []
    for consumer, producers in PRODUCERS.items():
        for prod in producers:
            if consumer in present and prod in present:
                edges.append((prod, consumer))
    for child, driver in DRIVEN_BY_OTHERS.items():
        c, d = f"tests/{child}", f"tests/{driver}"
        if c in present and d in present:
            edges.append((d, c))
    return edges


def _lane_ordered(members: list[str], edges: list[tuple[str, str]]) -> list[str]:
    """``members`` in input order, except where an edge demands otherwise.

    A stable topological sort: the serial loop's relative order, with the
    producer/driver moved ahead of its consumer/child even if the input list
    put it later.
    """
    out: list[str] = []
    remaining = list(members)
    while remaining:
        for s in remaining:
            if not any(b == s and a in remaining for a, b in edges):
                out.append(s)
                remaining.remove(s)
                break
        else:  # a cycle among the constraints: keep the input order
            out += remaining
            break
    return out


def lane_plan(scripts: list[str], recorded: dict, lanes: int,
              units: tuple = ()) -> list[list[str]]:
    """Shard ``scripts`` (affected.scripts order) across ``lanes`` lanes.

    Greedy longest-processing-time over the ``recorded`` seconds table, where
    each constraint group of `lane_edges` moves as one unit so its order
    survives the shard. No lane is left out of the answer, so the union of the
    lanes is exactly the input. ``units`` are more such pairs, the caller's own.
    """
    if lanes < 1:
        raise ValueError("lanes must be >= 1")
    order = {s: i for i, s in enumerate(scripts)}
    if len(order) != len(scripts):
        raise ValueError("duplicate script in the lane plan input: "
                         + next(s for s in order if scripts.count(s) > 1))
    edges = lane_edges(scripts) + [e for e in units if set(e) <= set(scripts)]
    # Union-find over the constraint pairs: a pair shares a lane.
    parent = {s: s for s in scripts}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        parent[find(a)] = find(b)
    groups: dict[str, list[str]] = {}
    for s in scripts:
        groups.setdefault(find(s), []).append(s)

    def secs(s: str) -> float:
        r = recorded.get(s)
        if isinstance(r, dict):
            return float(r.get("seconds", 0.0))
        return float(r or 0.0)

    ranked = sorted(([_lane_ordered(m, edges) for m in groups.values()]),
                    key=lambda g: (-sum(secs(s) for s in g), order[g[0]]))
    loads = [0.0] * lanes
    out: list[list[str]] = [[] for _ in range(lanes)]
    for group in ranked:
        i = min(range(lanes), key=lambda k: (loads[k], k))
        # The whole lane is re-ordered edge-stably at the end, so appending a
        # group mid-lane cannot leave a consumer ahead of its producer.
        out[i].extend(group)
        loads[i] += sum(secs(s) for s in group)
    return [_lane_ordered(ln, edges) for ln in out if ln]


def lane_request(requested: int | None = None) -> int:
    """The lane count a derivation may use, under the owner's standing bound.

    ``requested`` (the ``--lanes`` flag) beats ``$DERIVE_LANES``, which beats
    ``min(cap, cpu_count)``; nothing exceeds the cap. On a CI runner the cap
    is three recordings at once, on a seat box four.
    """
    cap = LANE_CAP_CI if os.environ.get("CI") == "true" else LANE_CAP_LOCAL
    n = requested
    if n is None and os.environ.get("DERIVE_LANES"):
        n = int(os.environ["DERIVE_LANES"])
    if n is None:
        n = min(cap, os.cpu_count() or 1)
    return max(1, min(n, cap))


def _lane_plan_cmd(scripts: list[str], out_dir: Path,
                   lanes: int | None) -> int:
    """Write one ``lane.<n>`` file per lane -- and ``scripts.txt``, the
    input roster -- and print the plan.

    ``tests/derive_closures.sh`` runs the planner, then one background shell
    per lane file, and holds the recordings against ``scripts.txt`` -- so a
    lane that dropped a script is loud, on the scoped arm exactly as on the
    full one. The input is what ``affected`` selected, in its order (the
    scoped arm), or the derived full recording set (``--all-scripts``); the
    planner may reorder within a lane only as far as the constraint edges
    demand.
    """
    if not scripts:
        print("lane-plan: no scripts", file=sys.stderr)
        return 2
    recorded = recorded_table()
    try:
        lanes_out = lane_plan(scripts, recorded, lane_request(lanes))
    except ValueError as exc:
        print(f"lane-plan: {exc}", file=sys.stderr)
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "scripts.txt").write_text("".join(f"{s}\n" for s in scripts))
    for i, ln in enumerate(lanes_out, 1):
        (out_dir / f"lane.{i}").write_text("".join(f"{s}\n" for s in ln))

    def secs(s: str) -> float:
        r = recorded.get(s)
        return float(r.get("seconds", 0.0)) if isinstance(r, dict) else 0.0

    cap = LANE_CAP_CI if os.environ.get("CI") == "true" else LANE_CAP_LOCAL
    print(f"lane plan: {len(lanes_out)} lane(s) for {len(scripts)} script(s), "
          f"bound {cap}"
          + (f", requested {lanes}" if lanes is not None else ""))
    for i, ln in enumerate(lanes_out, 1):
        print(f"  lane {i} ({sum(secs(s) for s in ln):.1f}s recorded): "
              + ", ".join(ln))
    return 0


# ---------------------------------------------------------------------------
# The `closures` job's shards: one recording set, split over CI jobs. Each
# `closures-shard` job records its own scripts and signs a receipt, and
# `closures` joins them. A lost, partial, stale or doubled piece must redden the
# join: a smaller table would let a later change skip the test that catches it.

#: Each shard is one more runner of an account whose concurrent jobs are
#: capped, so four at most. tests.yml's fail-safe matrix lists 1..SHARD_CAP.
SHARD_CAP = 4
#: What one more shard costs before it records: checkout, the pinned installs,
#: node, strace and the probe. A count that shortens the longest shard by no
#: more than this is not worth its runner.
SHARD_START_S = 180.0
#: A script's price when no recording holds a usable second.
SHARD_UNKNOWN_S = 60.0
SHARD_RECEIPT = "shard-receipt.json"


def full_roster() -> list[str]:
    """The full arm's recording set, derived rather than hard-coded (round-9
    C1): `merge`'s own expectation set -- every runnable test script but the
    SLOW_GATED ones. Selectable scripts plus the driven children whose closure
    folds into their driver's (dst_checks.py records beside features.py either
    way)."""
    return [s for s in test_scripts() if Path(s).name not in SLOW_GATED]


def shard_prices(scripts: list[str], recorded: dict) -> dict[str, dict]:
    """``{script: {"seconds"}}`` for `lane_plan`: the recorded seconds, else the
    75th percentile of the usable ones. Never 0, which would hide a script."""
    known = {}
    for s in scripts:
        entry = recorded.get(s)
        v = entry.get("seconds") if isinstance(entry, dict) else None
        if (isinstance(v, (int, float)) and not isinstance(v, bool)
                and math.isfinite(v) and v > 0):
            known[s] = float(v)
    ranked = sorted(known.values())
    default = ranked[math.ceil(0.75 * len(ranked)) - 1] if ranked else SHARD_UNKNOWN_S
    return {s: {"seconds": known.get(s, default)} for s in scripts}


def shard_wall(scripts: list[str], prices: dict[str, dict],
               lanes: int = LANE_CAP_CI, units: tuple = ()) -> float:
    """One shard's estimated seconds: the longest of its runner's lanes."""
    return max(sum(prices[s]["seconds"] for s in lane)
               for lane in lane_plan(scripts, prices, lanes, units))


def shard_count(scripts: list[str], prices: dict[str, dict],
                lanes: int = LANE_CAP_CI, units: tuple = ()) -> int:
    """The smallest count beyond which one more shard shortens the longest one
    by no more than `SHARD_START_S`, up to `SHARD_CAP`."""
    def longest(n: int) -> float:
        return max(shard_wall(s, prices, lanes, units)
                   for s in lane_plan(scripts, prices, n, units))

    n = 1
    while n < SHARD_CAP and longest(n) - longest(n + 1) > SHARD_START_S:
        n += 1
    return n


def shard_plan(scripts: list[str], recorded: dict,
               of: int | None = None, lanes: int = LANE_CAP_CI,
               units: tuple = ()) -> list[list[str]]:
    """The scripts of shard 1..N: `lane_plan`'s own packing, longest constraint
    group first, over N shards of ``lanes`` lanes each. ``of`` forces the count
    (the tests' argument)."""
    if not scripts:
        raise ValueError("the roster is empty")
    prices = shard_prices(scripts, recorded)
    n = shard_count(scripts, prices, lanes, units) if of is None else of
    plan = lane_plan(scripts, prices, n, units)
    if len(plan) != n:
        raise ValueError(f"{n} shard(s) for {len(plan)} group(s) of scripts")
    return plan


def _shard_kn(shard: str) -> tuple[int, int]:
    """(K, N) of ``K/N``."""
    m = re.fullmatch(r"([1-9][0-9]*)/([1-9][0-9]*)", shard)
    if not m or int(m[1]) > int(m[2]):
        raise ValueError(f"{shard!r} is not a shard K/N")
    return int(m[1]), int(m[2])


def _shard_scripts(scripts: list[str], shard: str) -> tuple[int, int, list[str]]:
    """(K, N, the scripts of shard ``K/N``) over the committed recordings."""
    k, n = _shard_kn(shard)
    return k, n, shard_plan(scripts, recorded_table(), n)[k - 1]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _head_tree() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()


def _print_shards(plan: list[list[str]], prices: dict[str, dict],
                  lanes: int = LANE_CAP_CI, units: tuple = ()) -> None:
    for k, own in enumerate(plan, 1):
        print(f"shard {k}/{len(plan)} (~{shard_wall(own, prices, lanes, units) / 60:.1f} min, "
              f"{len(own)} scripts): " + ", ".join(own), file=sys.stderr)


def _shard_plan_cmd(scripts: list[str], of: int | None, count: bool,
                    shard: str | None) -> int:
    """Print one shard's scripts, the count, or the workflow's output line.
    The plan itself goes to stderr."""
    try:
        if shard:
            print("\n".join(_shard_scripts(scripts, shard)[2]))
            return 0
        plan = shard_plan(scripts, recorded_table(), of)
    except ValueError as exc:
        print(f"shard-plan: {exc}", file=sys.stderr)
        return 2
    _print_shards(plan, shard_prices(scripts, recorded_table()))
    print(len(plan) if count
          else "closure_shards=" + json.dumps([*range(1, len(plan) + 1)]))
    return 0


def shard_receipt(scripts: list[str], shard: str, out_dir: Path,
                  from_dir: Path | None = None) -> int:
    """Sign one shard's recordings: the tree, K/N, and each owned recording's
    sha256. Refuses, and writes nothing, while an owned script has none.
    ``from_dir`` is a proof's recordings of this tree (C2), copied in first."""
    try:
        k, n, own = _shard_scripts(scripts, shard)
        out_dir.mkdir(parents=True, exist_ok=True)
        if from_dir is not None:
            for s in own:
                shutil.copy(from_dir / f"{Path(s).name}.json", out_dir)
        tree = _head_tree()
        hashes = {s: _sha256(out_dir / f"{Path(s).name}.json") for s in own}
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"shard-receipt: no receipt: {exc}", file=sys.stderr)
        return 1
    (out_dir / SHARD_RECEIPT).write_text(json.dumps(
        {"tree": tree, "shard": k, "of": n, "recordings": hashes}, indent=1) + "\n")
    print(f"shard-receipt: shard {k}/{n} of tree {tree}, {len(own)} recording(s)")
    return 0


def _shard_receipts(in_dir: Path, parts: tuple = ()) -> tuple[list[tuple[Path, dict]], list[str]]:
    """(every readable receipt with its directory, the unreadable ones as faults).
    One directory per artifact, or `in_dir` itself: actions/download-artifact
    extracts a lone match there. ``parts`` are the directories inside one artifact."""
    subdirs = sorted(d for d in in_dir.iterdir()
                     if d.is_dir() and d.name not in parts) if in_dir.is_dir() else []
    out, faults = [], []
    for d in ([in_dir] if in_dir.is_dir() and any(in_dir.glob("*.json")) else []) + subdirs:
        try:
            r = json.loads((d / SHARD_RECEIPT).read_text())
            if not (type(r["shard"]) is type(r["of"]) is int and isinstance(r["tree"], str)
                    and isinstance(r["recordings"], dict)):
                raise ValueError("not a receipt")
            out.append((d, r))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            faults.append(f"{d.name}: no readable receipt ({type(exc).__name__})")
    return out, faults


def _shard_files_faults(d: Path, r: dict) -> list[str]:
    """The faults of one shard's files against its own receipt."""
    names = {f"{Path(s).name}.json": s for s in r["recordings"]}
    faults = [f"{d.name}: unexpected {p.name}" for p in sorted(d.glob("*.json"))
              if p.name not in names and p.name != SHARD_RECEIPT]
    for name, s in names.items():
        try:
            if _sha256(d / name) != r["recordings"][s]:
                faults.append(f"{s}: its recording is not the one the receipt hashed")
            rec = json.loads((d / name).read_text())
            if rec["script"] != s or not isinstance(rec["files"], list):
                faults.append(f"{s}: its recording is not a recording of it")
        except OSError:
            faults.append(f"{s}: the receipt names a recording that is not there")
        except (ValueError, KeyError, TypeError):
            faults.append(f"{s}: its recording does not parse")
    return faults


def shard_faults(scripts: list[str], tree: str, in_dir: Path, of: int | None = None,
                 matrix: str = "") -> tuple[list[str], list[tuple[Path, dict]]]:
    """(every reason not to join the shards under ``in_dir``, their receipts),
    against the plan drawn here from this tree, never the shards' word for it."""
    try:
        plan = shard_plan(scripts, recorded_table(), of)
    except ValueError as exc:
        return [str(exc)], []
    return _join_faults(scripts, plan, tree, in_dir, _shard_files_faults, matrix)


def _join_faults(scripts: list[str], plan: list[list[str]], tree: str, in_dir: Path,
                 files_faults, matrix: str = "",
                 parts: tuple = ()) -> tuple[list[str], list[tuple[Path, dict]]]:
    """`shard_faults` against a drawn ``plan``; ``files_faults(dir, receipt)``
    names what is wrong with one shard's own files."""
    n = len(plan)
    receipts, faults = _shard_receipts(in_dir, parts)
    if matrix.strip() not in ("", json.dumps([*range(1, n + 1)])):
        faults.append(f"the matrix ran shards {matrix}, the plan has 1..{n}")
    seen = collections.Counter(r["shard"] for _, r in receipts)
    faults += [f"shard {k}/{n} is missing" for k in range(1, n + 1) if not seen[k]]
    faults += [f"shard {k} came {c} times" for k, c in sorted(seen.items()) if c > 1]
    ran = collections.Counter(s for _, r in receipts for s in r["recordings"])
    faults += [f"{s}: never recorded" for s in scripts if not ran[s]]
    faults += [f"{s}: recorded {c} times" for s, c in sorted(ran.items()) if c > 1]
    faults += [f"{s}: not of the roster" for s in sorted(set(ran) - set(scripts))]
    for d, r in receipts:
        if r["of"] != n:
            faults.append(f"{d.name}: a shard of {r['of']}, the plan has {n}")
        elif not 1 <= r["shard"] <= n or set(r["recordings"]) != set(plan[r["shard"] - 1]):
            faults.append(f"{d.name}: its scripts are not the plan's for shard {r['shard']}")
        if r["tree"] != tree:
            faults.append(f"{d.name}: a receipt of tree {r['tree']}, this is {tree}")
        faults += files_faults(d, r)
    return faults, receipts


def shard_join(scripts: list[str], tree: str, in_dir: Path, out_dir: Path,
               of: int | None = None, matrix: str = "") -> int:
    """Join the shards' recordings into ``out_dir``, laid out as one unsharded
    derivation leaves them, or refuse (1) and copy nothing. A recording with a
    nonzero ``rc`` is joined: `check` and the autofix judge it as ever."""
    faults, receipts = shard_faults(scripts, tree, in_dir, of, matrix)
    if out_dir.is_dir() and any(out_dir.glob("*.json")):
        faults.append(f"{out_dir} already holds recordings")
    if faults:
        for f in faults:
            print(f"shard-join: REFUSE {f}", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    for d, r in receipts:
        for s in r["recordings"]:
            for p in (d / f"{Path(s).name}.json", d / f"{Path(s).name}.out"):
                if p.suffix == ".json" or p.is_file():
                    shutil.copy(p, out_dir)
    print(f"shard-join: {len(receipts)} shard(s), {len(scripts)} recording(s) of tree {tree}")
    return 0


# ---------------------------------------------------------------------------
# The coverage stage's shards: the same packing, receipt and refusals over the
# scripts tools/coverage/coverage_tree.sh measures. A lost shard whose lines
# other scripts cover would leave every percentage where it was, so the join
# refuses on receipts and never reads a percentage.

#: coverage_tree.sh's lanes on a CI runner: one per CPU.
COVERAGE_LANES = 4
#: The plan lines coverage_tree.sh's `run_plan` runs as one unit.
COVERAGE_UNITS = (("tests/plan_view.py", "tests/doc_claims.py"),)


def coverage_shards(lines: list[str], walls: Path | None = None, of: int | None = None
                    ) -> tuple[list[str], list[list[str]], str, dict[str, dict]]:
    """(the scripts to measure, their shards, the whole plan's hash, the prices).

    ``lines`` are the stage's plan, ``measure`` or ``reuse``, a tab and a name.
    A script is priced by the base's ``walls`` where it times it, else as
    `shard_prices` does; a reused one costs nothing and is in no shard, so a
    plan that reuses every script has none."""
    rows = [line.split("\t") for line in lines if line.strip()]
    if not rows or any(len(r) != 2 or r[0] not in ("measure", "reuse") for r in rows):
        raise ValueError("not a coverage plan")
    if len({r[1] for r in rows}) != len(rows):
        raise ValueError("a script is in the coverage plan twice")
    measure = [f"tests/{name}.py" for verb, name in rows if verb == "measure"]
    recorded = dict(recorded_table())
    if walls is not None and walls.is_file():
        for name, _, wall in (w.partition("\t") for w in walls.read_text().splitlines()):
            if wall.isdigit():  # a script timed at 0 s is cheap, not unpriced
                recorded[f"tests/{name}.py"] = {"seconds": float(wall) or 1.0}
    if of is not None and not measure:
        raise ValueError(f"{of} shard(s) of a plan that measures nothing")
    shards = shard_plan(measure, recorded, of, COVERAGE_LANES, COVERAGE_UNITS) if measure else []
    shards = [[s for s in measure if s in own] for own in shards]
    digest = hashlib.sha256(json.dumps([rows, shards]).encode()).hexdigest()
    return measure, shards, digest, shard_prices(measure, recorded)


def _coverage_data(d: Path, script: str) -> list[Path]:
    """What a measured script left in ``d``/per: its data, or `.nodata`."""
    n = Path(script).stem
    return [p for p in (d / "per" / f".coverage.{n}", d / "per" / f"{n}.nodata") if p.is_file()]


def _coverage_sha(p: Path) -> str:
    """The file's name and hash: `.nodata` in place of data is another file."""
    return f"{p.name} {_sha256(p)}"


def coverage_shard_receipt(own: list[str], shard: str, digest: str, out_dir: Path) -> int:
    """Sign what one shard measured: tree, K/N, the plan's hash and, per script,
    its data's sha256, exit and wall. Refuses while one of them is missing."""
    k, n = _shard_kn(shard)
    try:
        rows = [r.split("\t") for r in (out_dir / "scripts.tsv").read_text().splitlines()[1:]]
        runs = {f"tests/{name}.py": [int(rc), int(wall)] for name, rc, wall in rows}
        if sorted(runs) != sorted(own) or len(rows) != len(own):
            raise ValueError(f"scripts.tsv times {sorted(runs)}, the shard is {own}")
        data = {s: _coverage_data(out_dir, s) for s in own}
        bad = [s for s in own if len(data[s]) != 1]
        if bad:
            raise ValueError(f"no single coverage data of {bad}")
        text = json.dumps({"tree": _head_tree(), "shard": k, "of": n, "plan": digest, "runs": runs,
                           "recordings": {s: _coverage_sha(data[s][0]) for s in own}}, indent=1)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"coverage-shards: no receipt: {exc}", file=sys.stderr)
        return 1
    (out_dir / SHARD_RECEIPT).write_text(text + "\n")
    print(f"coverage-shards: shard {k}/{n} signed, {len(own)} script(s)")
    return 0


def _coverage_files_faults(d: Path, r: dict, digest: str) -> list[str]:
    """The faults of one coverage shard's files against its receipt, and of the
    receipt against the plan drawn here."""
    faults = []
    if r.get("plan") != digest:
        faults.append(f"{d.name}: its plan is not the one drawn here (another base entry); "
                      "re-running all jobs draws one plan for every shard")
    runs = r.get("runs") if isinstance(r.get("runs"), dict) else {}
    known = {p for s in r["recordings"] for p in _coverage_data(d, s)}
    faults += [f"{d.name}: unexpected {p.name}" for p in sorted((d / "per").glob("*"))
               if p not in known and (p.name.startswith(".coverage.") or p.suffix == ".nodata")]
    for s, sha in r["recordings"].items():
        data = _coverage_data(d, s)
        if len(data) != 1:
            faults.append(f"{s}: the receipt names one coverage data file, {len(data)} are there")
        elif _coverage_sha(data[0]) != sha:
            faults.append(f"{s}: its coverage data is not what the receipt hashed")
        run = runs.get(s)
        if not (isinstance(run, list) and len(run) == 2 and all(type(v) is int for v in run)):
            faults.append(f"{s}: the receipt holds no exit and wall of it")
    return faults


def coverage_shard_join(scripts: list[str], plan: list[list[str]], digest: str, tree: str,
                        in_dir: Path, out_dir: Path) -> int:
    """Lay every shard's per/ data, scripts.tsv and provenance.tsv out in
    ``out_dir`` as one run that measured ``scripts`` leaves them, or refuse (1)
    with every reason and copy nothing. A nonzero exit is joined: the stage
    reads none (coverage_tree.sh)."""
    faults, receipts = _join_faults(scripts, plan, tree, in_dir,
                                    lambda d, r: _coverage_files_faults(d, r, digest),
                                    parts=("per", "logs"))
    if (out_dir / "scripts.tsv").exists() or any((out_dir / "per").glob("*")):
        faults.append(f"{out_dir} already holds a measurement")
    if faults:
        for f in faults:
            print(f"coverage-shards: REFUSE {f}", file=sys.stderr)
        return 1
    per = out_dir / "per"
    per.mkdir(parents=True, exist_ok=True)
    runs = {}
    for d, r in receipts:
        for s in r["recordings"]:
            shutil.copy(_coverage_data(d, s)[0], per)
            runs[s] = r["runs"][s]
    (out_dir / "scripts.tsv").write_text("script\texit\twall_s\n" + "".join(
        f"{Path(s).stem}\t{runs[s][0]}\t{runs[s][1]}\n" for s in scripts))
    (per / "provenance.tsv").write_text("".join(f"{Path(s).stem}\tmeasured\n" for s in scripts))
    print(f"coverage-shards: joined {len(receipts)} shard(s), {len(scripts)} measured script(s) of tree {tree}")
    return 0


def _coverage_shards_cmd(a: argparse.Namespace) -> int:
    """coverage_tree.sh's plan on stdin; print the workflow's ``shards=`` line,
    one shard's own plan lines (``--shard``), or sign or join."""
    try:
        of = _shard_kn(a.shard)[1] if a.shard else a.of
        measure, plan, digest, prices = coverage_shards(sys.stdin.read().splitlines(), a.walls, of)
    except ValueError as exc:
        print(f"coverage-shards: {exc}", file=sys.stderr)
        return 2
    if a.join:
        return coverage_shard_join(measure, plan, digest, _head_tree(), a.join, a.out_dir)
    if a.shard:
        own = plan[_shard_kn(a.shard)[0] - 1]
        if a.receipt:
            return coverage_shard_receipt(own, a.shard, digest, a.receipt)
        print("\n".join(f"measure\t{Path(s).stem}" for s in own))
        return 0
    _print_shards(plan, prices, COVERAGE_LANES, COVERAGE_UNITS)
    print("shards=" + json.dumps([*range(1, len(plan) + 1)]))
    return 0


# ---------------------------------------------------------------------------
# #527: a full merge used to replace tests/card_drift.mjs's committed 66 with
# the raw 6-file trace, and the refusal that said "run a full re-derivation"
# was the same path. A partial merge aborted the whole overlay at the first
# shrink, so one unreproducible lane vetoed an unrelated repair.


def _selftest_write_records(rec_dir: Path, mapping: dict[str, list[str]],
                            inert: dict[str, list[str]] | None = None) -> None:
    rec_dir.mkdir(parents=True, exist_ok=True)
    for script, files in mapping.items():
        (rec_dir / f"{Path(script).name}.json").write_text(json.dumps({
            "script": script, "rc": 0, "seconds": 0.1, "files": files,
            # `inert_reads` is what a Linux strace union adds (#1886's
            # dimension): absent is exactly a Darwin audithook record.
            **({"inert_reads": inert[script]} if inert and script in inert
               else {}),
        }))


def _selftest_coverage_reuse(pin) -> None:
    """The V1 lever's acceptance bar (the BUILD-with-conditions design
    verdict), as tests: a push diff no closure mentions reuses nothing, end to
    end, and reuse never engages from a non-push run. Also, the coverage job's
    summary line states the reuse count and the bounded loss where the reader
    is."""
    # Condition 1, at both ends of the chain the push arm runs: select()
    # over a diff whose files no closure mentions answers FULL ...
    stage = ["tests/a.py", "tests/b.py"]
    full = select(["r9-v1-no-closure-probe.md"])
    pin("a push diff no closure mentions selects a FULL plan",
        full["mode"] == "full", str(full.get("reason")))
    # ... and coverage_split under a FULL plan reuses nothing, even from a
    # fully populated base: zero reuse is the plan mode's decision, not the
    # skip list's -- a FULL plan that also names a skip measures the skipped
    # script anyway.
    split = coverage_split(full, stage, set(stage))
    pin("the FULL plan reuses nothing from a fully populated base",
        split == (stage, []), repr(split))
    hostile = {"mode": "full", "run": ["tests/a.py"],
               "skip": {"tests/b.py": {}}}
    split = coverage_split(hostile, stage, set(stage))
    pin("a FULL plan measures even the script its own skip names",
        split == (stage, []), repr(split))

    # Condition 2: the marker discipline. A non-push run's entry, an entry
    # measured at another commit, and a missing marker are all discards.
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        push = "push refs/heads/main " + "5" * 40
        (d / MEASURED_BY).write_text(push + "\n")
        pin("the push marker at the expected base is trusted",
            measured_by_trusted(d, push))
        pr = "pull_request refs/pull/9/merge " + "5" * 40
        pin("a non-push run's marker is discarded: reuse never engages "
            "from a non-push run", not measured_by_trusted(d, pr))
        pin("a push marker naming another commit is discarded",
            not measured_by_trusted(d, "push refs/heads/main " + "6" * 40))
        pin("a missing marker is a discard, never a trust",
            not measured_by_trusted(d / "absent", push))
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc_trusted = coverage_trust_cli(d, push)
            rc_discard = coverage_trust_cli(d / "absent", push)
        # The rc pair and the captured output are deliberately NOT echoed
        # in a detail. CodeQL's clear-text-logging query models the CLI's
        # return (it reads the .measured-by marker, a file-derived value) as
        # sensitive, and the flow lands in pin()'s FAIL print (code-scanning
        # alert 36). On failure rerun `python3
        # tests/closure.py coverage-trust` for the diagnosis.
        pin("coverage-trust exits 0 only on the trusted marker",
            rc_trusted == 0 and rc_discard == 1
            and "measuring every script" in buf.getvalue(),
            "the rc pair and the CLI's output are deliberately not "
            "echoed here: they carry the marker text (alert 36)")

    # Condition 3: the summary line, computed from the instrument's own
    # table and stated where the reader is.
    with tempfile.TemporaryDirectory() as td:
        t = Path(td) / "scripts.tsv"
        t.write_text("script\texit\twall_s\n"
                     "features\t0\t900\n"
                     "golden\treused\t0\n"
                     "layout\treused\t0\n"
                     "plan_view\t0\t10\n")
        line = coverage_summary(t)
        pin("the summary line states the reuse count and the backstop loss",
            line.startswith("reused 2 of 4 script measurements")
            and "backstop" in line, repr(line))
        t.write_text("script\texit\twall_s\nfeatures\t0\t900\n")
        pin("a run that reused nothing says so",
            coverage_summary(t).startswith("reused 0 of 1 script measurements"),
            repr(coverage_summary(t)))

    # The wiring, pinned where it runs: the push arm restores the range
    # base's entry through the same key formula, trusts it only through
    # closure.py's marker check, and writes the summary into the job summary.
    # Meanwhile, the instrument provenances every entry it leaves in per/.
    # The two Actions expressions are pinned piecewise: the line is located by
    # its output identifier and its shell shape asserted in fragments. That
    # avoids a single literal naming a ${{ steps.*.outputs.* }} expression,
    # which CodeQL models as sensitive data reaching this selftest's print
    # (code-scanning alert 36 on #2163). The pin is not weakened: the same
    # whole workflow line must still be present, with the identifier sitting
    # between the shell fragments. Every mention must match identically (at
    # least one), so breaking, diverging, or deleting a line fails the pin.
    yml = (ROOT / ".github" / "workflows" / "tests.yml").read_text()

    def pinned_expr(hits: list, head: str, tail: str) -> str:
        """The shared identifier between head and tail across non-empty hits,
        or "" if empty, any hit lacks that shape, or hits diverge."""
        if not hits:
            return ""
        vals = set()
        for line in hits:
            if not (line.startswith(head) and line.endswith(tail)):
                return ""
            vals.add(line[len(head):-len(tail)])
        return next(iter(vals)) if len(vals) == 1 else ""

    pin("the push arm restores through the same key formula",
        pinned_expr([ln.strip() for ln in yml.splitlines()
                     if "steps.covkey.outputs.restore_key" in ln],
                    "key: ${{ ", " }}")
        == "steps.covkey.outputs.restore_key")
    yml_lines = yml.splitlines()
    select_diffs = [
        yml_lines[i + 1].strip() if i + 1 < len(yml_lines) else ""
        for i, ln in enumerate(yml_lines)
        if "tests/closure.py select" in ln
    ]
    pin("the push arm's plan comes from select at the restored base",
        pinned_expr(select_diffs,
                    '--diff "${{ ', ' }}" \\')
        == "steps.covkey.outputs.restore_base"
        and "coverage-trust" in yml)
    pin("the coverage job states the reuse count in its summary",
        "coverage-summary" in yml and "GITHUB_STEP_SUMMARY" in yml)
    tree_sh = (ROOT / "tools" / "coverage" / "coverage_tree.sh").read_text()
    pin("coverage_tree.sh provenances every entry it leaves in per/",
        tree_sh.count("provenance.tsv") >= 2)


def selftest() -> int:
    """Drive merge() and check() against the #527 trap. No suite recording."""
    failed = 0
    n = 0

    # #934 (D3-INST): the recorded seconds for the two differential guards
    # time the cheap stub invocation derive_closures.sh records them with
    # (golden.py --only __no_such_scenario__, env_drift.py --cache-key <ref>
    # --all). The committed table said 0.5 s for a standalone golden.py run
    # the judge measured at 160.9 s. Since the recordings are the only
    # per-script timing table in the tree, a reader sizing a gate run off it
    # is misled ~300x unless the file's own comment discloses the stub.
    # Both write paths are pinned: a partial merge that only preserved a
    # stale comment would keep pre-#934 text alive through every --single
    # repair of this file.
    disclosure = ("cheap", "golden.py", "env_drift.py")

    def pin(name: str, cond: bool, detail: str = "") -> None:
        nonlocal failed, n
        n += 1
        if cond:
            print(f"  ok   {name}")
        else:
            failed += 1
            extra = f"  [{detail}]" if detail else ""
            print(f"  FAIL {name}{extra}")

    print("\n=== closure shrink guard (#527) ===")
    committed = json.loads(CLOSURES.read_text())["closures"]
    drift = "tests/card_drift.mjs"
    raw_six = [
        "VERSION",
        "tests/card_drift.mjs",
        "tests/card_rig.mjs",
        "tests/dom_stub.mjs",
        "tests/golden/card_claimed_drift.txt",
        "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
    ]
    old_drift = set(committed[drift])
    pin(
        "card_drift.mjs's committed closure covers plan_view.py",
        set(committed["tests/plan_view.py"]) <= old_drift,
        f"missing {sorted(set(committed['tests/plan_view.py']) - old_drift)}",
    )
    pin(
        "the 6-file raw trace is a strict subset of that claim",
        set(raw_six) < old_drift,
        f"missing from committed: {sorted(set(raw_six) - old_drift)}",
    )

    expected = [s for s in test_scripts() if Path(s).name not in SLOW_GATED]
    mapping = {}
    for s in expected:
        mapping[s] = list(committed[s]) if s in committed else [s]
    mapping[drift] = raw_six

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        out = td_path / "closures.json"
        out.write_text(CLOSURES.read_text())
        rec = td_path / "rec"
        _selftest_write_records(rec, mapping)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, allow_failures=False, partial=False)
        after = json.loads(out.read_text())["closures"][drift]
        dropped = sorted(old_drift - set(after))
        pin(
            "a full merge does not drop files from card_drift.mjs",
            rc == 0 and old_drift <= set(after),
            f"rc={rc} after={len(after)} dropped={len(dropped)} "
            f"first={dropped[:4]!r}",
        )
        full_comment = json.loads(out.read_text()).get("_comment", "")
        pin(
            "a full merge writes the _comment's stub-seconds disclosure",
            all(w in full_comment for w in disclosure),
            f"_comment={full_comment!r}",
        )

    grower = "tests/open_meteo.py"
    grower_old = [grower]
    grower_new = [grower, "tests/harness.py"]
    shrinker = "tests/frontend.py"
    shrinker_old = [shrinker, "tests/harness.py"]
    shrinker_new = [shrinker]
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        out = td_path / "closures.json"
        out.write_text(json.dumps({
            "closures": {grower: grower_old, shrinker: shrinker_old},
        }))
        rec = td_path / "rec"
        _selftest_write_records(rec, {grower: grower_new, shrinker: shrinker_new})
        buf, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            rc = merge(rec, out, allow_failures=False, partial=True)
        payload = json.loads(out.read_text())["closures"]
        log = buf.getvalue() + err.getvalue()
        pin(
            "a shrinking script does not abort an unrelated grow",
            rc == 0
            and "tests/harness.py" in payload[grower]
            and "tests/harness.py" in payload[shrinker],
            f"rc={rc} grower={payload.get(grower)!r} "
            f"shrinker={payload.get(shrinker)!r}",
        )
        pin(
            "the shrink path does not tell you to run a full derive",
            "full re-derivation" not in log.lower(),
            f"log={log[-400:]!r}",
        )

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        out = td_path / "closures.json"
        out.write_text(json.dumps({
            "closures": {grower: grower_old},
        }))
        rec = td_path / "rec"
        _selftest_write_records(rec, {grower: grower_new})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, allow_failures=False, partial=True)
        payload = json.loads(out.read_text())["closures"]
        pin(
            "a grow-only partial merge still grows (null control)",
            rc == 0 and payload[grower] == sorted(grower_new),
            f"rc={rc} files={payload.get(grower)!r}",
        )

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        out = td_path / "closures.json"
        out.write_text(json.dumps({
            "_comment": "MEASURED, not written by hand.",
            "closures": {grower: grower_old},
        }))
        rec = td_path / "rec"
        _selftest_write_records(rec, {grower: grower_new})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, allow_failures=False, partial=True)
        stale_comment = json.loads(out.read_text()).get("_comment", "")
        pin(
            "a partial merge refreshes a stale _comment",
            rc == 0 and all(w in stale_comment for w in disclosure),
            f"rc={rc} _comment={stale_comment!r}",
        )

    widened = {
        drift: {drift},
        "tests/plan_view.py": {"tests/plan_view.py", "tests/profiles.py"},
        "tests/card.mjs": {"tests/card.mjs"},
    }
    _widen(widened)
    pin(
        "card_drift.mjs inherits plan_view.py's closure the way card.mjs does",
        "tests/profiles.py" in widened[drift]
        and "tests/profiles.py" in widened["tests/card.mjs"],
        f"drift={sorted(widened[drift])!r} card={sorted(widened['tests/card.mjs'])!r}",
    )

    brc, blog = _selftest_broken_message()
    pin(
        "a broken-recording refusal names the command that takes the flag",
        brc == 1
        and "tests/closure.py merge" in blog
        and "--record-only" in blog
        and "re-run with --allow-failures" not in blog,
        f"rc={brc} log={blog[-400:]!r}",
    )

    crc, log = _selftest_stale_message()
    pin(
        "a stale-closure refusal names --single, not a bare full derive",
        crc == 1
        and "--single" in log
        and "Regenerate with tests/derive_closures.sh and commit" not in log,
        f"rc={crc} log={log[-400:]!r}",
    )

    fstatus, flog, nstatus, nlog = _selftest_merge_failure_diagnostic()
    pin(
        "a refused merge surfaces merge()'s reason, not just skip-merge-failed",
        fstatus == "skip-merge-failed"
        and "INERT list are actually read by tests" in flog,
        f"status={fstatus!r} log={flog[-400:]!r}",
    )
    pin(
        "and a merge that succeeds carries no merge reason (null control)",
        nstatus == "changed"
        and "INERT list are actually read by tests" not in nlog,
        f"status={nstatus!r} log={nlog[-200:]!r}",
    )

    # #1309 (D3-01): the recorder must attribute a warm-__pycache__ load of a
    # file path. The audit hook fires `open` on the .pyc when the cache is
    # warm and never on the .py. A module loaded the way entities.py loads
    # governance_cost.py (spec_from_file_location + exec_module, never
    # inserted into sys.modules) is invisible to the sweep too. A warm-box
    # re-derivation thus recorded the dependency as absent, and check() read
    # the miss as "safe: over-scoped". The property, not the instance:
    # any repo pyc path maps to the source it was compiled from, a pyc whose
    # source is gone maps to nothing, and the cold path is unchanged. Pure
    # path arithmetic -- the pinned arm needs no cache to exist, so it holds
    # on a cold CI checkout exactly as on a warm box.
    tag = sys.implementation.cache_tag
    pin(
        "a warm __pycache__ .pyc open attributes the source it was compiled from",
        _rel(str(ROOT / "tests" / "__pycache__" / f"harness.{tag}.pyc"))
        == "tests/harness.py",
        f"_rel(tests/__pycache__/harness.{tag}.pyc)="
        f"{_rel(str(ROOT / 'tests' / '__pycache__' / f'harness.{tag}.pyc'))!r}",
    )
    pin(
        "the #1309 instance maps: governance_cost's cache attributes its source",
        _rel(str(ROOT / "tools/audit/round4/D11/__pycache__"
                 / f"governance_cost.{tag}.pyc"))
        == "tools/audit/round4/D11/governance_cost.py",
        f"_rel(governance_cost.{tag}.pyc)="
        f"{_rel(str(ROOT / 'tools/audit/round4/D11/__pycache__' / f'governance_cost.{tag}.pyc'))!r}",
    )
    pin(
        "a cache whose source is gone attributes nothing (null control)",
        _rel(str(ROOT / "tests" / "__pycache__" / f"no_such_module.{tag}.pyc"))
        is None,
        f"_rel(no_such_module.{tag}.pyc)="
        f"{_rel(str(ROOT / 'tests' / '__pycache__' / f'no_such_module.{tag}.pyc'))!r}",
    )
    pin(
        "the cold path is unchanged (control)",
        _rel(str(ROOT / "tests" / "harness.py")) == "tests/harness.py",
        f"_rel(tests/harness.py)="
        f"{_rel(str(ROOT / 'tests' / 'harness.py'))!r}",
    )


    pin(
        "the header corpus is the six-part path under dev/audit/rounds",
        _is_header_corpus("dev/audit/rounds/round3/D2/dst_window_factors.py")
        and not _is_header_corpus("tools/audit/round3/D2/dst_window_factors.py")
        and not _is_header_corpus("dev/audit/rounds/round3/D2/__init__.py")
        and not _is_header_corpus("dev/audit/rounds/round3/D2/sub/x.py")
        and not _is_header_corpus("dev/audit/rounds/round3/notD/x.py")
        and _is_header_corpus("dev/audit/harnesses/x.py")
        and not _is_header_corpus("dev/audit/harnesses/__init__.py")
        and not _is_header_corpus("dev/audit/harnesses/sub/x.py")
        and not _is_header_corpus("dev/audit/harnesses/x.json"),
        "the path-length arm did not move with the corpus",
    )

    # #1310 (D3-02): a committed closure entry whose path is not an existing
    # file is a PHANTOM. Helper `_keep_committed_files` never shrank a
    # committed closure (#527), which is right for a file that still exists
    # and wrong for one that does not. A path no test can read is not a
    # dependency, yet `select` reads the dead entry as a measurement. Thus a
    # diff that re-creates that path is scoped to a script that never read it
    # instead of running FULL for an unmeasured file. The repair has three arms --
    # `merge` drops phantoms, `prune` repairs a table that predates the
    # guard, and `check` fails on one in the committed table -- pinned here
    # against a synthetic table, since the live one is already pruned.
    phantom = "tests/record_status.py"   # renamed to delivery_status.py (#896)
    kept_real = "tests/harness.py"       # exists, absent from the fresh run
    caller = "tests/open_meteo.py"
    rover = [s for s in test_scripts() if Path(s).name not in SLOW_GATED]

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        out = td_path / "closures.json"
        out.write_text(json.dumps({
            "closures": {caller: [caller, phantom, kept_real]},
        }))
        rec = td_path / "rec"
        # Every other script records just itself, so the full fold's roster
        # check passes; the caller's fresh trace is only the caller.
        _selftest_write_records(rec, {s: [s] for s in rover} | {caller: [caller]})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, allow_failures=False, partial=False)
        after = set(json.loads(out.read_text())["closures"][caller])
        pin(
            "merge drops a committed entry whose path does not exist (#1310)",
            rc == 0 and phantom not in after,
            f"rc={rc} after={sorted(after)!r}",
        )
        pin(
            "merge still keeps a committed REAL file the run did not touch "
            "(#527 null control)",
            kept_real in after,
            f"after={sorted(after)!r}",
        )

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        fake = td_path / "closures.json"
        rec = td_path / "rec"
        _selftest_write_records(rec, {caller: [caller, kept_real]})
        crc, log = _selftest_phantom_check(
            fake, {caller: [caller, phantom, kept_real]}, rec)
        pin(
            "check fails on a phantom in the COMMITTED table (#1310)",
            crc == 1 and phantom in log and "PHANTOM" in log,
            f"rc={crc} log={log[-300:]!r}",
        )
        # Null control: the same table, phantom removed, is clean.
        crc2, log2 = _selftest_phantom_check(
            fake, {caller: [caller, kept_real]}, rec)
        pin(
            "check passes on the same table once the phantom is gone (#1310 "
            "null control)",
            crc2 == 0,
            f"rc={crc2} log={log2[-300:]!r}",
        )
        # R9-RO-10: the same refusal over inert_reads, which a move leaves
        # dead with no other warning; null control is the table above.
        crc3, log3 = _selftest_phantom_check(
            fake, {caller: [caller, kept_real]}, rec, {caller: [phantom]})
        pin(
            "check fails on a phantom in the committed inert_reads (R9-RO-10)",
            crc3 == 1 and phantom in log3 and "(inert_reads)" in log3,
            f"rc={crc3} log={log3[-300:]!r}",
        )

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        out = td_path / "closures.json"
        out.write_text(json.dumps({
            "closures": {caller: [caller, phantom, kept_real], "all-dead": [phantom]},
            "inert_reads": {caller: [phantom, kept_real], "only-dead": [phantom]},
        }))
        pruner = globals().get("prune")
        if pruner is None:
            pin("prune drops committed phantom entries (#1310)", False,
                "closure.prune is absent")
        else:
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                prc = pruner(out)
            after = set(json.loads(out.read_text())["closures"][caller])
            pin(
                "prune drops committed phantom entries (#1310)",
                prc == 0 and phantom not in after and kept_real in after,
                f"rc={prc} after={sorted(after)!r}",
            )
            dead = json.loads(out.read_text())["closures"].get("all-dead")
            pin(
                "prune keeps a closures key whose every entry was a phantom, "
                "empty: select reads a missing key as no closure recorded (R9-RO-9a)",
                dead == [],
                f"closures['all-dead'] after={dead!r}",
            )
            ir = json.loads(out.read_text())["inert_reads"]
            pin(
                "prune drops dead inert_reads entries, and a key left with none (R9-RO-10)",
                ir == {caller: [kept_real]},
                f"inert_reads after={ir!r}",
            )
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                prc2 = pruner(out)
            pin(
                "prune is idempotent (#1310 null control)",
                prc2 == 0
                and set(json.loads(out.read_text())["closures"][caller]) == after,
                f"rc={prc2} after={sorted(after)!r}",
            )

    # Issue #1886 (R9-FR-4): `inert_reads` is grow-only against the committed
    # table. The audithook sees only its own process, so a Darwin `--single`
    # of a script whose Linux recording carries inert_reads (LICENSE is
    # opened by processes only strace catches, `_union_strace`) records an
    # empty list. A fold that REPLACED the entry dropped it, so the next
    # Linux recording reddened INERT READS UNDER-APPROXIMATED, the arm that
    # prevents the merge fast path from treating a read INERT file as unread.
    # An input emptier than the committed entry never drops a file on either
    # merge path, while a fuller recording still grows it.
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        out = td_path / "closures.json"
        rec = td_path / "rec"

        def fresh_table() -> None:
            out.write_text(json.dumps({
                "closures": {grower: grower_old},
                "inert_reads": {grower: ["LICENSE"]},
            }))

        fresh_table()
        # Audithook shape: same files, no inert reads the hook can see.
        _selftest_write_records(rec, {grower: grower_new})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, allow_failures=False, partial=True)
        inert = json.loads(out.read_text()).get("inert_reads", {})
        pin(
            "a partial merge keeps committed inert_reads the run cannot "
            "see (#1886)",
            rc == 0 and inert.get(grower) == ["LICENSE"],
            f"rc={rc} inert={inert.get(grower)!r}",
        )

        fresh_table()
        _selftest_write_records(rec, {grower: grower_new},
                                inert={grower: ["SECURITY.md"]})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, allow_failures=False, partial=True)
        inert = json.loads(out.read_text()).get("inert_reads", {})
        pin(
            "a recording that saw other inert reads grows, never swaps "
            "(#1886 grow arm)",
            rc == 0 and inert.get(grower) == ["LICENSE", "SECURITY.md"],
            f"rc={rc} inert={inert.get(grower)!r}",
        )

        # The full merge writes a fresh payload, so keeping the committed
        # entries there is a deliberate seed, not a side effect: without it
        # every full re-derivation drops every committed inert read.
        fresh_table()
        _selftest_write_records(rec, {s: [s] for s in rover})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, allow_failures=False, partial=False)
        inert = json.loads(out.read_text()).get("inert_reads", {})
        pin(
            "a full merge keeps committed inert_reads the run cannot see "
            "(#1886)",
            rc == 0 and inert.get(grower) == ["LICENSE"],
            f"rc={rc} inert={inert.get(grower)!r}",
        )

    # The #1886 sequence end to end: a Darwin-shaped --single merge, then
    # check() against a Linux-shaped recording of the same script -- the
    # order CI reddened in. Its own helper for the CLOSURES swap
    # (`_selftest_phantom_check`'s pattern).
    crc, clog = _selftest_inert_sequence()
    pin(
        "the #1886 sequence stays green: Darwin merge, then Linux check",
        crc == 0 and "INERT READS UNDER-APPROXIMATED" not in clog,
        f"rc={crc} log={clog[-300:]!r}",
    )

    print("\n=== coverage reuses only what the scoped gate skips (#1812) ===")
    stage = ["tests/a.py", "tests/b.py", "tests/c.py", "tests/d.py"]
    every = set(stage)
    scoped = {"mode": "scoped", "run": ["tests/a.py"],
              "skip": {"tests/b.py": {}, "tests/c.py": {}}}
    # The mode decides, not the skip list: a plan that is not SCOPED reuses
    # nothing even when it names a skip (a design choice, pinned here).
    pin("a FULL plan measures every script, base data or not",
        coverage_split({"mode": "full", "run": stage,
                        "skip": {"tests/b.py": {}}}, stage, every)
        == (stage, []))
    pin("a plan of no known mode measures every script",
        coverage_split({"skip": {"tests/b.py": {}}}, stage, every)
        == (stage, []))
    split = coverage_split(scoped, stage, {"tests/a.py", "tests/b.py",
                                           "tests/d.py"})
    pin("scoped: only a skipped script with base data is reused",
        split == (["tests/a.py", "tests/c.py", "tests/d.py"], ["tests/b.py"]),
        f"got {split!r}")
    pin("scoped, cache miss: nothing is reused",
        coverage_split(scoped, stage, set()) == (stage, []))
    with tempfile.TemporaryDirectory() as td:
        reuse = Path(td)
        (reuse / ".coverage.b").write_text("")
        (reuse / "c.nodata").write_text("")
        plan_file = reuse / "scope.json"
        plan_file.write_text(json.dumps(scoped))
        buf, real_stdin = io.StringIO(), sys.stdin
        sys.stdin = io.StringIO("a\nb\nc\nd\n")
        try:
            with contextlib.redirect_stdout(buf):
                coverage_split_cli(plan_file, reuse)
        finally:
            sys.stdin = real_stdin
        pin("coverage-split reads .coverage.<n> and <n>.nodata as base data",
            buf.getvalue() == "measure\ta\nreuse\tb\nreuse\tc\nmeasure\td\n",
            repr(buf.getvalue()))

    _selftest_coverage_reuse(pin)

    print("\n=== a recording's rc says whether it ended, and the log says it (#1987) ===")
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        seen = td_path / "seen"
        probe = td_path / "probe.py"
        probe.write_text("import os, sys\n"
                         f"open(sys.argv[1], 'w').write(os.environ.get({RECORDING_ENV!r}, ''))\n")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            record(str(probe), td_path / "rec", [str(seen)])
        got = seen.read_text() if seen.is_file() else None
        pin(f"record() runs the script with {RECORDING_ENV}=1, the flag stress.py "
            "keys its timing verdicts on", got == "1", f"the script saw {got!r}")
        pin("stress.py reads the same variable name",
            f'CLOSURE_RECORDING_ENV = "{RECORDING_ENV}"'
            in (ROOT / "tests" / "stress.py").read_text())
        pin("harness_headers.py reads the same variable name (its CPU-headroom grade)",
            f'RECORDING_ENV = "{RECORDING_ENV}"'
            in (ROOT / "tests" / "harness_headers.py").read_text())
        for code in (3, 0):
            stub = td_path / f"py{code}"
            stub.write_text(f"#!/bin/sh\nexit {code}\n")
            stub.chmod(0o755)
            res = subprocess.run(
                ["bash", "tests/derive_closures.sh", "--single", "tests/x.py",
                 "--record-only", "--out-dir", str(td_path / f"d{code}")],
                cwd=ROOT, env={**os.environ, "PYTHON": str(stub)},
                capture_output=True, text=True)
            pin(f"derive_closures.sh's done line reports a recording's exit {code}",
                f"done   tests/x.py (exit {code})" in res.stdout, res.stdout[-300:])

    print("\n=== a layout git merges without a driver (R9-CI-2b) ===")
    _selftest_layout(pin)
    _selftest_recorded(pin)
    _selftest_recorded_readers(pin)

    print("\n=== the batch proof's recordings fail closed (round-9 C2) ===")
    _selftest_proof(pin)
    print("\n=== the scoped re-derive's lane plan (round-9 R1) ===")
    _selftest_lane_plan(pin)
    print("\n=== the closures job's shards ===")
    _selftest_shard_plan(pin)
    _selftest_shard_join(pin)
    _selftest_shard_runner(pin)
    print("\n=== the coverage stage's shards ===")
    _selftest_coverage_plan(pin)
    _selftest_coverage_join(pin)
    _selftest_coverage_runner(pin)
    print("\n=== the changed-file list keeps both sides of a rename (O17) ===")
    _selftest_renames(pin)
    _selftest_inert_split(pin)

    if failed:
        print(f"\n{failed} of {n} closure shrink pins FAILED")
        return 1
    print(f"\nALL {n} closure shrink pins PASSED")
    return 0


def _proof_fixture(td: Path, tree: str, *, manifest: bool = True,
                    recordings: int | None = None, rc: int = 0,
                    roster: bool = True) -> Path:
    d = td / "proof"
    d.mkdir(parents=True, exist_ok=True)
    if manifest:
        (d / "tree.txt").write_text(tree + "\n")
    # None means the whole selectable roster; an int means a partial set
    # (which the roster refusal below must catch).
    names = ([Path(s).name for s in selectable_scripts()
              if Path(s).name not in DRIVEN_BY_OTHERS
              and Path(s).name not in SLOW_GATED] if roster
             else [f"rec{i}.py" for i in range(recordings or 1)])
    for i, name in enumerate(names[:recordings] if recordings is not None
                             else names):
        (d / f"rec{i}.json").write_text(json.dumps({
            "script": f"tests/{name}", "rc": rc,
            "files": [f"tests/{name}"],
        }))
    return d


def _selftest_proof(pin) -> None:
    good = "1" * 40
    other = "2" * 40
    with tempfile.TemporaryDirectory() as td:
        d = _proof_fixture(Path(td), good)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = proof_consume(good, d)
        pin("proof-consume accepts recordings whose manifest names this tree",
            rc == 0 and "consumed proof recordings" in buf.getvalue(),
            f"rc={rc} out={buf.getvalue()[-200:]!r}")
    for name, kwargs, why in (
        ("a manifest naming ANOTHER tree",
         {"tree": other, "expect": good},
         "the #2109 class: recordings of a different tree passing the check"),
        ("no manifest at all", {"manifest": False},
         "the artifact does not name its tree"),
        ("an artifact with no recordings", {"recordings": 0},
         "nothing to check"),
        ("an unhealthy recording", {"rc": 1},
         "a run that died has a truncated read set"),
        ("a set missing selectable scripts", {"recordings": 3},
         "consuming skips the full arm, so the set must satisfy the full "
         "check's roster rule alone"),
    ):
        with tempfile.TemporaryDirectory() as td:
            kwargs = dict(kwargs)
            expect = kwargs.pop("expect", None)
            tree = kwargs.pop("tree", good)
            d = _proof_fixture(Path(td), tree, **kwargs)
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                rc = proof_consume(expect or good, d)
            pin(f"proof-consume refuses {name}",
                rc == 1, f"rc={rc}")
    with tempfile.TemporaryDirectory() as td:
        d = _proof_fixture(Path(td), good)
        (d / "rec0.json").write_text("{not json")
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = proof_consume(good, d)
        pin("proof-consume refuses a malformed recording",
            rc == 1, f"rc={rc}")


def _selftest_lane_plan(pin) -> None:
    """The planner's invariants, on synthetic tables, plus the bash runner.

    The pure-function pins fix the policy (coverage, constraints, balance,
    the owner's lane bound), while the subprocess pins drive the real
    ``derive_closures.sh --scripts-from`` under a stub interpreter that
    stands in for ``closure.py`` at the runner's own interface. The stub
    implements ``lane-plan`` by splitting the input into ``$DERIVE_LANES``
    lane files and ``record`` by touching one ``.json`` per script. That
    exercises the runner's contract -- plan, spawn one shell per lane file,
    record every line -- without running a real recording.
    """
    four = ["tests/a.py", "tests/b.py", "tests/c.py", "tests/d.py"]
    rec = {"tests/a.py": {"seconds": 100.0}, "tests/b.py": {"seconds": 90.0},
           "tests/c.py": {"seconds": 20.0}, "tests/d.py": {"seconds": 10.0}}
    plan = lane_plan(four, rec, 2)
    pin("the lanes cover every script exactly once",
        sorted(s for ln in plan for s in ln) == sorted(four), repr(plan))
    pin("LPT balances the recorded seconds across the lanes",
        sorted(sum(rec[s]["seconds"] for s in ln) for ln in plan)
        == [110.0, 110.0],
        repr([sum(rec[s]["seconds"] for s in ln) for ln in plan]))
    pin("an unrecorded script plans at 0.0s rather than refusing",
        lane_plan(["tests/new.py"], rec, 4) == [["tests/new.py"]],
        repr(lane_plan(["tests/new.py"], rec, 4)))
    pin("more lanes than scripts leaves no empty lane behind",
        lane_plan(["tests/a.py"], rec, 4) == [["tests/a.py"]],
        repr(lane_plan(["tests/a.py"], rec, 4)))
    try:
        lane_plan(["tests/a.py", "tests/a.py"], rec, 2)
        pin("a duplicate input script is refused", False, "no ValueError")
    except ValueError:
        pin("a duplicate input script is refused", True, "ValueError")

    # The two documented ordering constraints, with the input list putting
    # the consumer FIRST -- the sharder, not the caller, must move the
    # producer/driver ahead of it (the #1146 shape).
    cards = ["tests/card.mjs", "tests/wood_advisor.py", "tests/card_drift.mjs",
             "tests/plan_view.py"]
    crec = {s: {"seconds": 1.0} for s in cards}
    plan = lane_plan(cards, crec, 4)
    card_lane = next(ln for ln in plan if "tests/card.mjs" in ln)
    pin("plan_view.py shares a lane with both card scripts it feeds",
        "tests/plan_view.py" in card_lane
        and next(ln for ln in plan if "tests/card_drift.mjs" in ln) is card_lane,
        repr(plan))
    pin("and is recorded ahead of them, from a list that put it last",
        card_lane.index("tests/plan_view.py")
        < min(card_lane.index("tests/card.mjs"),
              card_lane.index("tests/card_drift.mjs")),
        repr(card_lane))
    pair = lane_plan(["tests/dst_checks.py", "tests/features.py"],
                     {"tests/features.py": {"seconds": 5.0}}, 2)
    pin("a driven child shares its driver's lane, driver first",
        len(pair) == 1 and pair[0] == ["tests/features.py", "tests/dst_checks.py"],
        repr(pair))

    saved = {k: os.environ.get(k) for k in ("CI", "DERIVE_LANES")}
    try:
        os.environ["CI"] = "true"
        pin("the CI bound is three lanes", lane_request() == 3,
            f"lane_request()={lane_request()}")
        pin("and a request past it is clamped, never honoured",
            lane_request(9) == 3, f"lane_request(9)={lane_request(9)}")
        del os.environ["CI"]
        pin("the seat bound is four lanes", lane_request(4) == 4,
            f"lane_request(4)={lane_request(4)}")
        pin("a seat request past four is clamped too",
            lane_request(5) == 4, f"lane_request(5)={lane_request(5)}")
        os.environ["DERIVE_LANES"] = "1"
        pin("$DERIVE_LANES requests the lane count (the serial control)",
            lane_request() == 1, f"lane_request()={lane_request()}")
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # The planner over the tree's own table and names, through the CLI the
    # runner calls: the card pair must land together with plan_view first.
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        want = ["tests/card.mjs", "tests/plan_view.py", "tests/wood_advisor.py"]
        (td_path / "in.txt").write_text("".join(f"{s}\n" for s in want))
        res = subprocess.run(
            [sys.executable, str(ROOT / "tests" / "closure.py"), "lane-plan",
             "--scripts-from", str(td_path / "in.txt"),
             "--out-dir", str(td_path / "lanes")],
            cwd=ROOT, capture_output=True, text=True)
        lane_files = sorted((td_path / "lanes").glob("lane.*"))
        got = [l.strip() for f in lane_files for l in f.read_text().splitlines()
               if l.strip()]
        pin("the CLI plans every input script over the live table",
            res.returncode == 0 and sorted(got) == sorted(want),
            res.stdout + res.stderr)
        card_file = next(f for f in lane_files if "card.mjs" in f.read_text())
        lines = [l.strip() for l in card_file.read_text().splitlines() if l.strip()]
        pin("the live-table plan keeps plan_view.py ahead of the card in its lane",
            "tests/plan_view.py" in lines
            and lines.index("tests/plan_view.py") < lines.index("tests/card.mjs"),
            repr(lines))
        pin("and never exceeds the owner's lane bound",
            len(lane_files) <= lane_request(), f"{len(lane_files)} lane file(s)")

    # The bash runner, under the stub described above: four one-second
    # recordings across two lanes must overlap in time and produce exactly
    # the input's recording set.
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        stub = td_path / "lanestub"
        stub.write_text(
            "#!/bin/sh\n"
            "case \"$2\" in\n"
            "  lane-plan)\n"
            "    n=${DERIVE_LANES:-2}; i=0\n"
            "    while read -r s; do\n"
            "      [ -n \"$s\" ] || continue\n"
            "      i=$((i + 1)); echo \"$s\" >> \"$6/lane.$(( (i - 1) % n + 1 ))\"\n"
            "    done < \"$4\"\n"
            "    exit 0 ;;\n"
            "  record)\n"
            "    printf 'S %s %s\\n' \"$3\" \"$(date +%s)\" >> \"$LANELOG\"\n"
            "    sleep 1\n"
            "    printf 'E %s %s\\n' \"$3\" \"$(date +%s)\" >> \"$LANELOG\"\n"
            "    touch \"$5/$(basename \"$3\").json\" ;;\n"
            "esac\n"
            "exit 0\n")
        stub.chmod(0o755)
        want = [f"tests/p{i}.py" for i in range(1, 5)]
        (td_path / "in.txt").write_text("".join(f"{s}\n" for s in want))
        out = td_path / "rec"
        log = td_path / "spans.log"
        res = subprocess.run(
            ["bash", "tests/derive_closures.sh", "--scripts-from",
             str(td_path / "in.txt"), "--record-only", "--out-dir", str(out)],
            cwd=ROOT, env={**os.environ, "PYTHON": str(stub),
                           "DERIVE_LANES": "2", "LANELOG": str(log)},
            capture_output=True, text=True)
        got = sorted(p.name for p in out.glob("*.json"))
        pin("the runner records every listed script exactly once",
            res.returncode == 0
            and got == sorted(Path(s).name + ".json" for s in want),
            f"rc={res.returncode} got={got} {res.stdout[-300:]}")
        spans: dict[str, tuple[int, int]] = {}
        for line in log.read_text().splitlines():
            parts = line.split()
            if len(parts) == 3 and parts[0] in ("S", "E") and parts[1] in want:
                t = spans.setdefault(parts[1], [0, 0])
                t[0 if parts[0] == "S" else 1] = int(parts[2])
        overlap = any(
            spans[a][0] <= spans[b][1] and spans[b][0] <= spans[a][1]
            for i, a in enumerate(want) for b in want[i + 1:])
        pin("two recordings ran at the same time (a lane MAX, not a serial SUM)",
            len(spans) == len(want) and overlap,
            f"spans={spans!r}")
        # A script the runner cannot record at all -- the stub refuses one
        # by name -- must take the derive with it: a lane that silently
        # drops a script would leave the scoped check comparing nothing.
        stub.write_text(
            "#!/bin/sh\n"
            "case \"$2\" in\n"
            "  lane-plan)\n"
            "    cp \"$4\" \"$6/lane.1\"\n"
            "    exit 0 ;;\n"
            "  record)\n"
            "    [ \"$3\" = \"tests/p2.py\" ] && exit 9\n"
            "    touch \"$5/$(basename \"$3\").json\" ;;\n"
            "esac\n"
            "exit 0\n")
        out2 = td_path / "rec2"
        res = subprocess.run(
            ["bash", "tests/derive_closures.sh", "--scripts-from",
             str(td_path / "in.txt"), "--record-only", "--out-dir", str(out2)],
            cwd=ROOT, env={**os.environ, "PYTHON": str(stub)},
            capture_output=True, text=True)
        pin("a script recorded by no lane fails the derive loudly",
            res.returncode != 0 and "tests/p2.py" in res.stdout
            and not (out2 / "p2.py.json").exists(),
            f"rc={res.returncode} {res.stdout[-300:]}")

    # The FULL arm (round-9 C1): the same planner over the derived recording
    # set, the same runner. The pure pins hold the derived plan's invariants
    # against the live tree and table (coverage, constraints, balance), and the
    # CLI pins hold the --all-scripts input and its usage refusal. Meanwhile,
    # the runner pin drives the real derive_closures.sh with no --single and no
    # --scripts-from under a stub planner that derives its roster the way the
    # real one does: from the tree, into scripts.txt.
    full_scripts = [s for s in test_scripts() if Path(s).name not in SLOW_GATED]
    table = recorded_table()

    def _rec_secs(s: str) -> float:
        r = table.get(s)
        return float(r.get("seconds", 0.0)) if isinstance(r, dict) else 0.0

    fplan = lane_plan(full_scripts, table, LANE_CAP_CI)
    flat = [s for ln in fplan for s in ln]
    pin("the full arm's plan covers every recorded script exactly once",
        sorted(flat) == sorted(full_scripts) and len(flat) == len(full_scripts),
        f"{len(flat)} planned of {len(full_scripts)}")
    fedges = lane_edges(full_scripts)
    pin("every producer/driver edge stays inside one lane, in order",
        all(any(a in ln and b in ln and ln.index(a) < ln.index(b)
                for ln in fplan) for a, b in fedges),
        repr(fedges))
    loads = [sum(_rec_secs(s) for s in ln) for ln in fplan]
    print(f"  ..   full-arm lane walls (recorded s): "
          + ", ".join(f"lane {i + 1} {v:.1f}" for i, v in enumerate(loads)))
    # The balance claim that the hard-coded layout fails: its lane 3 was
    # 2,706 s of a ~4,014 s table -- 2 * 2,706 > total, no second lane even
    # overlaps it. A planned max lane under half the table means the other
    # lanes together outweigh the pole, which is what a lane MAX wall buys.
    # One indivisible script heavier than half the table makes that
    # unsatisfiable for EVERY plan, so the pin's second arm pins the optimum
    # instead. No partition's max lane can drop below the heaviest single
    # script, so a plan whose wall equals it has nothing left to prove. A
    # degenerate plan (everything in one lane) still fails both arms.
    pole = max(_rec_secs(s) for s in full_scripts)
    pin("the planned max lane is under half the table's recorded seconds,"
        " or equals the heaviest indivisible script no plan can beat",
        2 * max(loads) < sum(loads) or max(loads) == pole,
        f"max {max(loads):.1f}s, total {sum(loads):.1f}s, pole {pole:.1f}s")

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        res = subprocess.run(
            [sys.executable, str(ROOT / "tests" / "closure.py"), "lane-plan",
             "--all-scripts", "--out-dir", str(td_path / "lanes")],
            cwd=ROOT, capture_output=True, text=True)
        roster = (td_path / "lanes" / "scripts.txt")
        got = ([l.strip() for f in (td_path / "lanes").glob("lane.*")
                for l in f.read_text().splitlines() if l.strip()]
               if roster.exists() else [])
        pin("the CLI derives the full arm's recording set from the tree",
            res.returncode == 0 and roster.exists()
            and sorted(got) == sorted(full_scripts),
            res.stdout + res.stderr)
        res = subprocess.run(
            [sys.executable, str(ROOT / "tests" / "closure.py"), "lane-plan",
             "--all-scripts", "--scripts-from", str(td_path / "in.txt"),
             "--out-dir", str(td_path / "lanes2")],
            cwd=ROOT, capture_output=True, text=True)
        pin("and refuses both inputs at once",
            res.returncode == 2, f"rc={res.returncode} {res.stderr[-200:]}")

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        stub = td_path / "fullstub"
        stub.write_text(
            "#!/bin/sh\n"
            "case \"$2\" in\n"
            "  lane-plan)\n"
            "    printf 'tests/q1.py\\ntests/q2.py\\ntests/q3.py\\n' \\\n"
            "      > \"$6/scripts.txt\"\n"
            "    printf 'tests/q1.py\\n' > \"$6/lane.1\"\n"
            "    printf 'tests/q2.py\\ntests/q3.py\\n' > \"$6/lane.2\"\n"
            "    exit 0 ;;\n"
            "  record)\n"
            "    touch \"$5/$(basename \"$3\").json\" ;;\n"
            "esac\n"
            "exit 0\n")
        stub.chmod(0o755)
        out = td_path / "frec"
        res = subprocess.run(
            ["bash", "tests/derive_closures.sh", "--record-only",
             "--out-dir", str(out)],
            cwd=ROOT, env={**os.environ, "PYTHON": str(stub)},
            capture_output=True, text=True)
        got = sorted(p.name for p in out.glob("*.json"))
        pin("the full arm records every derived script through the planner",
            res.returncode == 0
            and got == ["q1.py.json", "q2.py.json", "q3.py.json"],
            f"rc={res.returncode} got={got} {res.stdout[-300:]} "
            f"{res.stderr[-200:]}")


def _selftest_shard_plan(pin) -> None:
    """The plan: every script once, the constraints kept, stable, priced by
    usable seconds only, and the count drawn from the estimate."""
    full = full_roster()
    table = recorded_table()
    print("  ..   full roster, estimated minutes per shard: " + "; ".join(
        f"{n}: " + "/".join(f"{shard_wall(s, shard_prices(full, table)) / 60:.1f}"
                            for s in shard_plan(full, table, n))
        for n in range(1, SHARD_CAP + 1)))
    for n in range(1, SHARD_CAP + 1):
        plan = shard_plan(full, table, n)
        pin(f"{n} shard(s) hold the full roster exactly once, each constraint in one shard",
            sorted(s for sh in plan for s in sh) == sorted(full) and len(plan) == n
            and all(any(a in sh and b in sh for sh in plan) for a, b in lane_edges(full)),
            repr(plan))
    pin("the plan is the same at every draw",
        shard_plan(full, table) == shard_plan(list(full), dict(reversed(table.items()))))
    six = [f"tests/s{i}.py" for i in range(6)]

    def rec(**over) -> dict:
        return {s: {"seconds": over.get(Path(s).stem, 600.0)} for s in six}

    prices = shard_prices(six, rec(s0=1.0, s1=2.0))
    pin("a recorded second is the price (null control)",
        prices["tests/s0.py"]["seconds"] == 1.0, repr(prices))
    for bad in (float("nan"), float("inf"), 0, -5.0, "9", None, True):
        got = shard_prices(six, rec(s0=bad, s1=2.0))["tests/s0.py"]["seconds"]
        pin(f"seconds of {bad!r} price at the 75th percentile of the usable ones",
            got == 600.0, repr(got))
    pin("a script with no recording prices there too, and an empty table at a constant",
        shard_prices(six, {six[1]: {"seconds": 7.0}})[six[0]]["seconds"] == 7.0
        and shard_prices(six, {})[six[0]]["seconds"] == SHARD_UNKNOWN_S)
    before = shard_plan(six, rec(), 2)
    after = shard_plan(six, rec(s5=6000.0), 2)
    pin("a script that grew moves at the next recording, with no edit",
        [len(s) for s in before] == [3, 3] and ["tests/s5.py"] in after, repr((before, after)))
    # Six equal scripts are two deep on one shard's three lanes, one deep on two shards'.
    counts = {name: len(shard_plan(sc, r)) for name, sc, r in (
        ("one heavy script", six, rec(**{f"s{i}": 10.0 for i in range(1, 6)})),
        ("a gain equal to the start cost", six, rec(**{f"s{i}": SHARD_START_S for i in range(6)})),
        ("a gain just past it", six, rec(**{f"s{i}": SHARD_START_S + 1 for i in range(6)})),
        ("more work than the cap takes", [f"tests/w{i}.py" for i in range(60)],
         {f"tests/w{i}.py": {"seconds": 3000.0} for i in range(60)}))}
    pin("the count grows only while a shard saves more than its start, up to the cap",
        list(counts.values()) == [1, 1, 2, SHARD_CAP], repr(counts))
    for what, sc, of in (("an empty roster", [], None), ("a repeated script", six + six[:1], None),
                         ("more shards than groups", six, 7), ("a count of 0", six, 0)):
        try:
            got = shard_plan(sc, rec(), of)
        except ValueError:
            got = None
        pin(f"the plan refuses {what}", got is None, repr(got))


def _selftest_shard_join(pin) -> None:
    """One good set of shards joins; each planted fault refuses, names itself
    and copies nothing."""
    roster = [f"tests/s{i}.py" for i in range(6)]
    tree = "a" * 40
    plan = shard_plan(roster, recorded_table(), 2)

    def drive(plant=None, **kw) -> tuple[int, str, list[str]]:
        with tempfile.TemporaryDirectory() as tds:
            td = Path(tds)
            for k, own in enumerate(plan, 1):
                d = td / "in" / f"closures-shard-{k}"
                d.mkdir(parents=True)
                for s in own:
                    (d / f"{Path(s).name}.json").write_text(json.dumps(
                        {"script": s, "rc": int(s == roster[0]), "seconds": 1.0, "files": [s]}))
                    (d / f"{Path(s).name}.out").write_text("log\n")
                (d / SHARD_RECEIPT).write_text(json.dumps(
                    {"tree": tree, "shard": k, "of": 2, "recordings": {
                        s: _sha256(d / f"{Path(s).name}.json") for s in own}}))
            if plant:
                plant(td / "in" / "closures-shard-1", td / "in" / "closures-shard-2")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = shard_join(kw.pop("roster", roster), tree, td / "in", td / "out",
                                kw.pop("of", 2), **kw)
            left = sorted(p.name for p in (td / "out").glob("*")) if (td / "out").is_dir() else []
            return rc, out.getvalue() + err.getvalue(), left

    def receipt(d: Path, edit) -> None:
        r = json.loads((d / SHARD_RECEIPT).read_text())
        edit(r)
        (d / SHARD_RECEIPT).write_text(json.dumps(r))

    def give(a: Path, b: Path) -> None:
        """Shard 2 records and signs shard 1's first script too."""
        name = f"{Path(plan[0][0]).name}.json"
        shutil.copy(a / name, b)
        receipt(b, lambda r: r["recordings"].update({plan[0][0]: _sha256(b / name)}))

    def stranger(a: Path, b: Path) -> None:
        (b / "x.py.json").write_text('{"script": "tests/x.py", "files": []}')
        receipt(b, lambda r: r["recordings"].update({"tests/x.py": _sha256(b / "x.py.json")}))

    first = f"{Path(plan[0][0]).name}.json"
    whole = sorted(f"{Path(s).name}{x}" for s in roster for x in (".json", ".out"))
    for what, plant, kw in (
            ("every shard", None, {}),
            ("a matrix naming the plan's shards", None, {"matrix": "[1, 2]"}),
            ("a lone artifact extracted into the directory itself",
             lambda a, b: ([p.rename(a.parent / p.name) for p in [*a.iterdir()]], a.rmdir()), {})):
        rc, log, left = drive(plant, **kw)
        pin(f"the join takes {what}, a recording with rc 1 included (null control)",
            rc == 0 and left == whole and f"2 shard(s), 6 recording(s) of tree {tree}" in log,
            f"rc={rc} left={left} {log}")
    faults = (
        ("a missing shard", lambda a, b: shutil.rmtree(b), "shard 2/2 is missing"),
        ("no shard at all", lambda a, b: shutil.rmtree(a.parent), "shard 1/2 is missing"),
        ("a doubled shard", lambda a, b: shutil.copytree(a, a.parent / "again"), "shard 1 came 2 times"),
        ("a shard of another count", lambda a, b: receipt(b, lambda r: r.update(of=3)), "a shard of 3"),
        ("a receipt of another tree", lambda a, b: receipt(b, lambda r: r.update(tree="b" * 40)),
         "a receipt of tree b"),
        ("a shard with no receipt", lambda a, b: (b / SHARD_RECEIPT).unlink(), "no readable receipt"),
        ("a receipt that is no receipt", lambda a, b: (b / SHARD_RECEIPT).write_text("[]"),
         "no readable receipt"),
        ("a script never recorded",
         lambda a, b: ((a / first).unlink(), receipt(a, lambda r: r["recordings"].pop(plan[0][0]))),
         f"{plan[0][0]}: never recorded"),
        ("a script recorded twice", give, f"{plan[0][0]}: recorded 2 times"),
        ("a script the plan gives another shard", lambda a, b: (
            give(a, b), (a / first).unlink(), receipt(a, lambda r: r["recordings"].pop(plan[0][0]))),
         "not the plan's for shard 2"),
        ("a script not of the roster", stranger, "tests/x.py: not of the roster"),
        ("a recording changed after its receipt",
         lambda a, b: (a / first).write_text((a / first).read_text() + " "), "not the one the receipt hashed"),
        ("a recording the receipt names and nobody uploaded",
         lambda a, b: (a / first).unlink(), "a recording that is not there"),
        ("an unparsable recording", lambda a, b: (
            (a / first).write_text("{"),
            receipt(a, lambda r: r["recordings"].update({plan[0][0]: _sha256(a / first)}))),
         "does not parse"),
        ("another script's recording under its name", lambda a, b: (
            (a / first).write_text('{"script": "tests/x.py", "files": []}'),
            receipt(a, lambda r: r["recordings"].update({plan[0][0]: _sha256(a / first)}))),
         "not a recording of it"),
        ("an unexpected json", lambda a, b: (b / "extra.json").write_text("{}"), "unexpected extra.json"),
        ("a loose json beside the shards", lambda a, b: (a.parent / "extra.json").write_text("{}"),
         "no readable receipt"),
    )
    for what, plant, want in faults:
        rc, log, left = drive(plant)
        pin(f"the join refuses {what}", rc == 1 and want in log and not left,
            f"rc={rc} left={left} {log}")
    for what, want, kw in (("an empty roster", "the roster is empty", {"roster": []}),
                           ("shards of a count the plan does not draw", "shard 3/3 is missing", {"of": 3}),
                           ("a matrix that is not the plan's", "the matrix ran shards", {"matrix": "[1, 2, 3]"})):
        rc, log, left = drive(**kw)
        pin(f"the join refuses {what}", rc == 1 and want in log and not left,
            f"rc={rc} left={left} {log}")


def _selftest_shard_runner(pin) -> None:
    """The real derive_closures.sh --shard over the real planner; only
    ``record`` is a stub, which writes a recording or, on request, none."""
    roster = ["tests/card.mjs", "tests/plan_view.py", "tests/layout.py", "tests/frontend.py"]
    with tempfile.TemporaryDirectory() as tds:
        td = Path(tds)
        (td / "in.txt").write_text("".join(f"{s}\n" for s in roster))
        stub = td / "py"
        stub.write_text(
            "#!/bin/sh\n"
            "[ \"$1\" = tests/gate_lock.py ] && exit 0\n"
            "[ \"$2\" = record ] || exec \"$REALPY\" \"$@\"\n"
            "[ \"$3\" != \"$DROP\" ] || exit 9\n"
            "printf '{\"script\": \"%s\", \"rc\": 0, \"files\": []}' \"$3\" "
            "> \"$5/$(basename \"$3\").json\"\n")
        stub.chmod(0o755)

        def derive(*args: str, drop: str = "") -> subprocess.CompletedProcess:
            return subprocess.run(
                ["bash", "tests/derive_closures.sh", "--scripts-from", str(td / "in.txt"), *args],
                cwd=ROOT, env={**os.environ, "PYTHON": str(stub), "REALPY": sys.executable,
                               "DROP": drop}, capture_output=True, text=True)

        def shard(k: int, into: str, **kw) -> tuple[int, set[str]]:
            d = td / into / f"closures-shard-{k}"
            res = derive("--shard", f"{k}/2", "--record-only", "--out-dir", str(d), **kw)
            return res.returncode, {p.name for p in d.glob("*.json")}

        got = [shard(k, "good") for k in (1, 2)]
        tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT,
                              capture_output=True, text=True).stdout.strip()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            rc = shard_join(roster, tree, td / "good", td / "out", 2)
        pin("two --shard runs record their own scripts, sign them, and join to the whole list",
            [g[0] for g in got] == [0, 0] and got[0][1] & got[1][1] == {SHARD_RECEIPT}
            and rc == 0 and {p.name for p in (td / "out").glob("*.json")}
            == {f"{Path(s).name}.json" for s in roster}, f"{got} rc={rc} {err.getvalue()}")
        rc, names = shard(1, "short", drop=shard_plan(roster, recorded_table(), 2)[0][0])
        pin("a shard missing one of its recordings fails and signs nothing",
            rc != 0 and SHARD_RECEIPT not in names, f"rc={rc} {names}")
        rc, _ = shard(1, "good")
        pin("a shard refuses a directory that already holds recordings", rc == 2, f"rc={rc}")
        for args in (["--shard", "1/2"], ["--shard", "1/2", "--record-only"],
                     ["--shard", "3/2", "--record-only", "--out-dir", str(td / "o")],
                     ["--shard", "1/9", "--record-only", "--out-dir", str(td / "o")]):
            rc = derive(*args).returncode
            pin(f"derive_closures.sh refuses {' '.join(args[:3])}{' without --out-dir' if len(args) == 3 else ''}",
                rc == 2, f"rc={rc}")


def _selftest_coverage_plan(pin) -> None:
    """The coverage plan: each measured script once, a reused one nowhere, the
    plan_view.py unit whole, and the base's walls before the recorded seconds."""
    stage = sorted(Path(s).stem for s in _coverage_stage())
    full = [f"measure\t{n}" for n in stage]
    for of in (None, 1, 2, 3, SHARD_CAP):
        measure, plan, _, prices = coverage_shards(full, None, of)
        if of is None:
            print("  ..   the fast stage at the recorded seconds, estimated minutes per shard: " + "/".join(
                f"{shard_wall(s, prices, COVERAGE_LANES, COVERAGE_UNITS) / 60:.1f}" for s in plan))
        pin(f"{of or 'the planned'} coverage shard(s) hold the stage exactly once, in plan order, one unit whole",
            sorted(s for sh in plan for s in sh) == sorted(measure) and len(measure) == len(stage)
            and len(plan) == (of or len(plan))
            and all(sh == [s for s in measure if s in sh] for sh in plan)
            and any(set(COVERAGE_UNITS[0]) <= set(sh) for sh in plan), repr(plan))
    w = [f"measure\tw{i}" for i in range(8)]
    with tempfile.TemporaryDirectory() as td:
        walls = Path(td) / "walls.tsv"

        def count(text: str, lines=w) -> int:
            walls.write_text(text)
            return len(coverage_shards(lines, walls)[1])

        long = "".join(f"w{i}\t{int(SHARD_START_S) + 1}\n" for i in range(8))
        got = (count(""), count(long), count(long.replace("181", "180")),
               count(long, [w[0]] + [x.replace("measure", "reuse") for x in w[1:]]),
               count(long, [x.replace("measure", "reuse") for x in w]))
        pin("the base's walls draw the count, by the closures job's start rule over four lanes; "
            "a reused script draws no shard", got == (1, 2, 1, 1, 0), repr(got))
        walls.write_text("w0\t0\nw1\t900\nw2\tx\n")
        prices = coverage_shards(w, walls)[3]
        pin("a script timed at 0 s stays cheap, one the base did not time takes the fallback",
            [prices[f"tests/w{i}.py"]["seconds"] for i in range(3)] == [1.0, 900.0, 900.0], repr(prices))
        base = [coverage_shards(w, walls, 2)[2]]
        base += [coverage_shards(x, y, n)[2] for x, y, n in (
            (w, walls, 2), (w, None, 2), (w, walls, 3), (["reuse\tw0"] + w[1:], walls, 2), (w + ["reuse\tr0"], walls, 2))]
        pin("the plan's hash is one per plan: another base, count or reuse is another hash",
            base[0] == base[1] and len(set(base)) == 5, repr(base))
    for what, lines, of in (("no plan", [], None), ("a line that is no plan line", ["w0"], None),
                            ("an unknown verb", ["skip\tw0"], None), ("a script twice", w + w[:1], None),
                            ("a script both measured and reused", w + ["reuse\tw0"], None),
                            ("more shards than units", w, 9), ("a shard of nothing measured", ["reuse\tw0"], 1)):
        try:
            got = coverage_shards(lines, None, of)
        except ValueError:
            got = None
        pin(f"the coverage plan refuses {what}", got is None, repr(got))


def _coverage_stage() -> list[str]:
    """The `fast` stage's scripts, by coverage_tree.sh's own `plan` mode."""
    with tempfile.TemporaryDirectory() as td:
        res = subprocess.run(["bash", "tools/coverage/coverage_tree.sh", "fast"], cwd=ROOT, text=True,
                             env={**os.environ, "PYTHON": sys.executable, "W5P_WORK": td, "W5P_SHARD": "plan",
                                  "W5P_SCOPE": "", "W5P_REUSE": ""}, capture_output=True)
    return re.findall(r"tests/\w+\.py", res.stderr)


def _selftest_coverage_join(pin) -> None:
    """A good set of coverage shards joins; each planted fault refuses, names
    itself and copies nothing."""
    lines = [f"measure\ts{i}" for i in range(6)] + ["reuse\tr0"]
    measure, plan, digest, _ = coverage_shards(lines, None, 2)
    tree = "a" * 40
    gone, first = plan[0][0], Path(plan[0][0]).stem

    def drive(plant=None, dirty=False) -> tuple[int, str, list[str], str]:
        with tempfile.TemporaryDirectory() as tds:
            td = Path(tds)
            for k, own in enumerate(plan, 1):
                d = td / "in" / f"coverage-shard-1-{k}"
                (d / "per").mkdir(parents=True)
                (d / "logs").mkdir()
                for s in own:
                    n = Path(s).stem
                    (d / "per" / (f"{n}.nodata" if n == "s5" else f".coverage.{n}")).write_text(
                        "" if n == "s5" else n)
                (d / SHARD_RECEIPT).write_text(json.dumps({
                    "tree": tree, "shard": k, "of": 2, "plan": digest, "runs": {s: [0, 7] for s in own},
                    "recordings": {s: _coverage_sha(_coverage_data(d, s)[0]) for s in own}}))
            if plant:
                plant(td / "in" / "coverage-shard-1-1", td / "in" / "coverage-shard-1-2")
            if dirty:
                (td / "out" / "per").mkdir(parents=True)
                (td / "out" / "per" / ".coverage.old").write_text("")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = coverage_shard_join(measure, plan, digest, tree, td / "in", td / "out")
            left = sorted(p.name for p in (td / "out" / "per").glob("*"))
            tsv = td / "out" / "scripts.tsv"
            return rc, out.getvalue() + err.getvalue(), left, tsv.read_text() if tsv.is_file() else ""

    def receipt(d: Path, edit) -> None:
        r = json.loads((d / SHARD_RECEIPT).read_text())
        edit(r)
        (d / SHARD_RECEIPT).write_text(json.dumps(r))

    def lone(a: Path, b: Path) -> None:
        for p in [*a.iterdir()]:
            p.rename(a.parent / p.name)
        a.rmdir()

    def give(a: Path, b: Path) -> None:
        """Shard 2 measures and signs shard 1's first script too."""
        shutil.copy(a / "per" / f".coverage.{first}", b / "per")
        receipt(b, lambda r: (r["recordings"].update({gone: _coverage_sha(b / "per" / f".coverage.{first}")}),
                              r["runs"].update({gone: [0, 7]})))

    whole = sorted([f".coverage.s{i}" for i in range(5)] + ["provenance.tsv", "s5.nodata"])
    table = "script\texit\twall_s\n" + "".join(f"s{i}\t0\t7\n" for i in range(6))
    failed = table.replace(f"{first}\t0", f"{first}\t1")
    for what, plant in (("every shard", None), ("a lone artifact extracted into the directory itself", lone),
                        ("a script that exited 1", lambda a, b: receipt(a, lambda r: r["runs"].update({gone: [1, 7]})))):
        rc, log, left, tsv = drive(plant)
        pin(f"the coverage join takes {what} and lays out one run's ledgers (null control)",
            rc == 0 and left == whole
            and tsv == (failed if "exited" in what else table), f"rc={rc} left={left} {tsv!r} {log}")
    data = f"per/.coverage.{first}"
    for what, plant, want in (
            ("a missing shard", lambda a, b: shutil.rmtree(b), "shard 2/2 is missing"),
            ("no shard at all", lambda a, b: shutil.rmtree(a.parent), "shard 1/2 is missing"),
            ("a doubled shard", lambda a, b: shutil.copytree(a, a.parent / "again"), "shard 1 came 2 times"),
            ("a shard that died before its receipt", lambda a, b: (b / SHARD_RECEIPT).unlink(),
             "no readable receipt"),
            ("a receipt cut short", lambda a, b: (b / SHARD_RECEIPT).write_text('{"tree":'), "no readable receipt"),
            ("a shard of another count", lambda a, b: receipt(b, lambda r: r.update(of=3)), "a shard of 3"),
            ("a receipt of another tree", lambda a, b: receipt(b, lambda r: r.update(tree="b" * 40)),
             "a receipt of tree b"),
            ("a shard of another plan", lambda a, b: receipt(b, lambda r: r.update(plan="0")),
             "re-running all jobs draws one plan"),
            ("a receipt naming no plan", lambda a, b: receipt(b, lambda r: r.pop("plan")), "its plan is not"),
            ("a script never measured", lambda a, b: (
                (a / data).unlink(), receipt(a, lambda r: r["recordings"].pop(gone))), f"{gone}: never recorded"),
            ("a script measured twice", give, f"{gone}: recorded 2 times"),
            ("a script the plan gives another shard", lambda a, b: (
                give(a, b), (a / data).unlink(), receipt(a, lambda r: r["recordings"].pop(gone))),
             "not the plan's for shard 2"),
            ("data changed after its receipt", lambda a, b: (a / data).write_text("x"),
             "not what the receipt hashed"),
            ("data nobody uploaded", lambda a, b: (a / data).unlink(), "0 are there"),
            ("data and a nodata mark of one script", lambda a, b: (a / f"per/{first}.nodata").write_text(""),
             "2 are there"),
            ("data turned into a nodata mark", lambda a, b: (a / data).rename(a / f"per/{first}.nodata"),
             "not what the receipt hashed"),
            ("data the receipt does not name", lambda a, b: (b / "per/.coverage.zz").write_text(""),
             "unexpected .coverage.zz"),
            ("a receipt with no exit and wall", lambda a, b: receipt(a, lambda r: r["runs"].pop(gone)),
             "holds no exit and wall")):
        rc, log, left, tsv = drive(plant)
        pin(f"the coverage join refuses {what}", rc == 1 and want in log and not left and not tsv,
            f"rc={rc} left={left} {log}")
    for what, text, want in (("its own scripts, each once", "a\t0\t1\nb\t1\t2\n", 0),
                             ("one script too few", "a\t0\t1\n", 1),
                             ("a script twice", "a\t0\t1\nb\t0\t1\nb\t0\t1\n", 1),
                             ("a wall that is no number", "a\t0\t1\nb\t0\tx\n", 1)):
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            (Path(td) / "per").mkdir()
            for n in ("a", "b"):
                (Path(td) / "per" / f".coverage.{n}").write_text(n)
            (Path(td) / "scripts.tsv").write_text("script\texit\twall_s\n" + text)
            rc = coverage_shard_receipt(["tests/a.py", "tests/b.py"], "1/1", digest, Path(td))
            signed = (Path(td) / SHARD_RECEIPT).is_file()
        pin(f"a shard whose scripts.tsv times {what} {'is refused a receipt' if want else 'signs'}",
            rc == want and signed is not bool(want), f"rc={rc} signed={signed} {err.getvalue()}")
    rc, log, left, _ = drive(dirty=True)
    pin("the coverage join refuses a directory that already holds a measurement",
        rc == 1 and "already holds a measurement" in log and left == [".coverage.old"], f"rc={rc} {left} {log}")


def _selftest_coverage_runner(pin) -> None:
    """The real coverage_tree.sh, one job against two joined shards, over a tree
    of seven stub scripts and a stub tracer whose combine concatenates."""
    names = ["aa", "bb", "cc", "dd", "plan_view", "doc_claims", "nn"]
    with tempfile.TemporaryDirectory() as tds:
        td = Path(tds)
        (td / "custom_components/heatpump_optimizer").mkdir(parents=True)
        (td / "custom_components/heatpump_optimizer/manifest.json").write_text("{}")
        (td / "tests").mkdir()
        (td / "tests/closure.py").symlink_to(Path(__file__).resolve())
        (td / "tests/run.sh").write_text("".join(f'run "$PYTHON" tests/{n}.py\n' for n in names))
        base = td / "base"
        base.mkdir()
        (base / ".coverage.aa").write_text("tests/aa.py of the base\n")
        (base / "walls.tsv").write_text("aa\t41\nbb\t900\n")
        (td / "scope.json").write_text(json.dumps({"mode": "scoped", "run": [], "skip": {"tests/aa.py": {}}}))
        stub = td / "py"
        stub.write_text(
            "#!/bin/sh\n"
            'case "$1" in\n'
            "  -c) exit 0 ;;\n"
            '  tests/closure.py) exec "$REALPY" "$@" ;;\n'
            '  tests/coverage_ratchet.py) [ -z "$FLOOR" ] || echo "  FAIL package coverage"; exit 0 ;;\n'
            "  -m) verb=$3; for a; do\n"
            '        case "$a" in --rcfile=*) df=$(sed -n "s/^data_file = //p" "${a#--rcfile=}") ;; esac\n'
            '        [ "$prev" = -o ] && out=$a; prev=$a; last=$a; done\n'
            '      [ "$verb" != json ] || cp "$df" "$out"\n'
            '      if [ "$verb" = combine ]; then\n'
            '        [ -d "$last" ] || last=${df%/*}; cat "$last"/.coverage.* > "$df.new"; mv "$df.new" "$df"\n'
            "      fi; exit 0 ;;\n"
            "esac\n"
            '[ "$1" != "tests/$DIE.py" ] || kill -9 $PPID\n'
            '[ "$1" != "tests/$EAT.py" ] || rm -f "$W5P_WORK/out/scripts.tsv"\n'
            '[ -z "$W5P_SHARD$W5P_SHARDS_DIR" ] || exit 9\n'
            '[ "$1" = tests/nn.py ] || echo "$1" > "$(sed -n "s/^data_file = //p" "$COVERAGE_PROCESS_START").$$"\n'
            '[ "$1" != tests/cc.py ]\n')
        stub.chmod(0o755)

        def tree(work: str, shard: str, **kw) -> tuple[int, str]:
            res = subprocess.run(
                ["bash", str(ROOT / "tools/coverage/coverage_tree.sh"), "fast"], cwd=td, text=True,
                capture_output=True, env={
                    **os.environ, "PYTHON": str(stub), "REALPY": sys.executable, "W5P_WORK": str(td / work),
                    "W5P_SHARD": shard, "W5P_SHARDS_DIR": str(td / "in"), "W5P_REUSE": str(base),
                    "W5P_SCOPE": str(td / "scope.json"), "HPO_CI_METRICS": str(td / f"{work}.m"),
                    "DIE": "", "EAT": "", "FLOOR": "", **kw})
            return res.returncode, res.stdout + res.stderr

        def left(work: str) -> dict:
            out = td / work / "out"

            def rows(name: str) -> list[list[str]]:
                return sorted(r.split("\t") for r in (out / name).read_text().splitlines())

            return {"json": (out / "coverage.json").read_text(),
                    "per": {p.name: p.read_text() for p in (out / "per").iterdir() if p.suffix != ".tsv"},
                    "provenance": rows("per/provenance.tsv"), "exits": [r[:2] for r in rows("scripts.tsv")],
                    "timed": sorted(r[0] for r in rows("per/walls.tsv"))}

        def upload(k: int) -> None:
            shutil.rmtree(td / "in" / f"s{k}", ignore_errors=True)
            shutil.copytree(td / f"w{k}" / "out", td / "in" / f"s{k}")

        rc, log = tree("one", "")
        one = left("one")
        pin("one job over the stub measures six scripts, reuses one and records nn as nodata",
            rc == 0 and one["json"].count("\n") == 6 and "of the base" in one["json"]
            and "nn.nodata" in one["per"] and ["cc", "1"] in one["exits"], f"rc={rc} {one} {log[-300:]}")
        rc, log = tree("p", "plan")
        pin("plan mode prints the shards the plan is worth and measures nothing",
            rc == 0 and "\nshards=[1, 2]\n" in f"\n{log}" and not (td / "p/out/scripts.tsv").exists(), f"rc={rc} {log}")
        got = [tree(f"w{k}", f"{k}/2") for k in (1, 2)]
        for k in (1, 2):
            upload(k)
        signed = [sorted(json.loads((td / f"in/s{k}" / SHARD_RECEIPT).read_text())["recordings"]) for k in (1, 2)]
        rc, log = tree("join", "join/2")
        pin("two shards joined leave what one job leaves: the json, per/, the ledgers and the timed scripts",
            [g[0] for g in got] == [0, 0] and sum(map(len, signed)) == 6 and rc == 0 and left("join") == one,
            f"{got} rc={rc} {log[-500:]}")
        rows = sorted(r.split("\t")[1:3] for m in ("w1.m", "w2.m", "join.m") for r in (td / m).read_text().splitlines())
        pin("their metric rows are one job's",
            rows == sorted(r.split("\t")[1:3] for r in (td / "one.m").read_text().splitlines()), repr(rows))
        rc, log = tree("floor", "join/2", FLOOR="1")
        pin("a joined measurement below the floor re-measures the reused script in the join",
            rc == 0 and "of the base" not in left("floor")["json"] and ["aa", "measured"] in left("floor")["provenance"],
            f"rc={rc} {log[-300:]}")
        rc, log = tree("own", "join")
        pin("a join that draws the count itself takes shards of that count (null control)",
            rc == 0 and left("own") == one, log[-300:])
        rc, log = tree("count", "join/3")
        pin("a join refuses shards of a count the plan does not draw",
            rc == 1 and "a shard of 2, the plan has 3" in log and not (td / "count/out/coverage.json").exists(), log[-300:])
        rc, log = tree("miss", "join/2", W5P_REUSE="", W5P_SCOPE="")
        pin("a join whose base entry is not the shards' refuses",
            rc == 1 and "re-running all jobs" in log and not (td / "miss/out/coverage.json").exists(), log[-300:])
        rc, _ = tree("w2", "2/2", DIE=Path(signed[1][0]).stem, W5P_WORK=str(td / "dead"))
        pin("a shard killed while it measures signs nothing",
            rc != 0 and not (td / "dead/out" / SHARD_RECEIPT).exists(), f"rc={rc}")
        shutil.rmtree(td / "in/s2")
        shutil.copytree(td / "dead/out", td / "in/s2")
        rc, log = tree("lost", "join/2")
        pin("and its join names the shard and writes no coverage.json",
            rc == 1 and "shard 2/2 is missing" in log and not (td / "lost/out/coverage.json").exists(), log[-300:])
        rc, _ = tree("eaten", "2/2", EAT=Path(signed[1][0]).stem)
        pin("a shard that cannot sign exits nonzero",
            rc == 1 and not (td / "eaten/out" / SHARD_RECEIPT).exists(), f"rc={rc}")
        for bad in ("3/2", "x", "1/9"):
            rc, _ = tree("bad", bad)
            pin(f"coverage_tree.sh refuses W5P_SHARD={bad}", rc == 2, f"rc={rc}")


def _selftest_recorded(pin) -> None:
    """The per-script recordings (R11-SHARED-LIST-FRAGMENTS K1): the one writer
    and the one reader agree, the legacy table migrates without loss, and a
    ref read matches the work tree."""
    with tempfile.TemporaryDirectory() as tds:
        td = Path(tds)
        out = td / "tests" / "closures.json"
        out.parent.mkdir()
        a, b = "tests/a.py", "tests/sub/b.mjs"
        write_recorded(out, {a: {"seconds": 3.5, "rc": 0}, b: {"seconds": 70.0, "rc": 1}})
        files = sorted(p.relative_to(td).as_posix() for p in td.rglob("*.json"))
        pin("write_recorded writes one file per script at <dir>/<script>.json",
            files == [f"{RECORDED_REL}{a}.json", f"{RECORDED_REL}{b}.json"], repr(files))
        pin("recorded_table reads back what write_recorded wrote",
            recorded_table(out) == {a: {"seconds": 3.5, "rc": 0}, b: {"seconds": 70.0, "rc": 1}},
            repr(recorded_table(out)))
        fa = recorded_dir(out) / (a + ".json")
        pin("a recording's text is the closures layout",
            fa.read_text() == '{\n "rc": 0,\n "seconds": 3.5\n}\n', repr(fa.read_text()))
        os.utime(fa, (1, 1))
        write_recorded(out, {a: {"rc": 0, "seconds": 3.5}})
        pin("an unchanged recording is not rewritten", fa.stat().st_mtime == 1)
        write_recorded(out, {a: {"seconds": 4.0, "rc": 0}}, retire=True)
        pin("a full fold retires the recordings it does not name, and their empty directories",
            recorded_table(out) == {a: {"seconds": 4.0, "rc": 0}}
            and not (recorded_dir(out) / "tests/sub").exists(),
            repr(sorted(p.name for p in td.rglob("*"))))
        (recorded_dir(out) / "tests/c.py.json").write_text("{not json")
        pin("an unreadable recording is no recording",
            set(recorded_table(out)) == {a}, repr(recorded_table(out)))
        (recorded_dir(out) / "tests/c.py.json").unlink()
        # The migration: a script with a file keeps it, one without takes the
        # legacy entry, and the table loses the key.
        payload = {"closures": {}, "recorded": {a: {"seconds": 99.0, "rc": 0},
                                                "tests/d.py": {"seconds": 2.0, "rc": 0}}}
        moved = migrate_recorded(out, payload)
        pin("migrate_recorded keeps an existing file, writes a missing one and drops the key",
            moved == 1 and "recorded" not in payload
            and recorded_table(out) == {a: {"seconds": 4.0, "rc": 0},
                                        "tests/d.py": {"seconds": 2.0, "rc": 0}},
            f"moved={moved} {recorded_table(out)!r}")
        pin("migrate_recorded on a table with no legacy key writes nothing (null control)",
            migrate_recorded(out, {"closures": {}}) == 0)
        legacy = {"_comment": "c", "closures": {}, "inert_reads": {},
                  "recorded": {"tests/e.py": {"seconds": 5.0, "rc": 0}}}
        out.write_text(json.dumps(legacy))
        with contextlib.redirect_stdout(io.StringIO()):
            rc = canonical(out)
        text = out.read_text()
        pin("canonical moves a legacy table out and leaves the table in the layout",
            rc == 0 and layout_errors(json.loads(text), text) == []
            and recorded_table(out).get("tests/e.py") == {"seconds": 5.0, "rc": 0},
            f"rc={rc} {text[:200]!r}")
        pin("layout_errors refuses a legacy recorded table and passes it removed (null control)",
            layout_errors(legacy) != [] and layout_errors(
                {k: v for k, v in legacy.items() if k != "recorded"}) == [],
            repr(layout_errors(legacy)))
        # A full fold re-times what it recorded and retires the rest.
        full = td / "full" / "closures.json"
        full.parent.mkdir()
        full.write_text(json.dumps({"closures": {"tests/layout.py": ["tests/layout.py"],
                                                 "tests/gone.py": ["tests/gone.py"]}}))
        write_recorded(full, {"tests/layout.py": {"seconds": 9.0, "rc": 0},
                              "tests/gone.py": {"seconds": 1.0, "rc": 0}})
        rec = td / "full-rec"
        rec.mkdir()
        expected = [s for s in test_scripts() if Path(s).name not in SLOW_GATED]
        for i, s in enumerate(expected):
            (rec / f"{i:04d}.json").write_text(json.dumps({
                "script": s, "rc": 0, "seconds": 30.0 if s == "tests/layout.py" else 1.0,
                "files": [s]}))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, full, partial=False)
        got = recorded_table(full)
        pin("a full merge writes the recordings it took and retires every other",
            rc == 0 and "tests/gone.py" not in got and set(got) == set(expected)
            and got["tests/layout.py"] == {"seconds": 30.0, "rc": 0},
            f"rc={rc} {len(got)} of {len(expected)} gone={got.get('tests/gone.py')}")
        sys.path.insert(0, str(ROOT / "tests"))
        from throwaway_git import throwaway_git_environ, throwaway_git_init  # noqa: PLC0415
        env = throwaway_git_init(td, "-q")
        for argv in (["add", "-A"], ["commit", "-qm", "r"]):
            subprocess.run(["git", *argv], cwd=td, env=env, capture_output=True, check=True)
        with throwaway_git_environ():
            at = recorded_table_at("HEAD", cwd=td)
            gone = recorded_table_at("no-such-ref", cwd=td)
        pin("recorded_table_at reads the committed recordings the work tree holds",
            at == recorded_table(out) and len(at) == 3, repr(at))
        pin("recorded_table_at is None at a ref git cannot read", gone is None)
    live = recorded_table()
    pin("the tree's recordings are per-script files, each a script with seconds and rc",
        bool(live) and all((ROOT / s).is_file() and set(e) == {"seconds", "rc"}
                           for s, e in live.items()),
        f"{len(live)} recording(s)")


def _selftest_recorded_readers(pin) -> None:
    """The two callers that take the recordings beside CLOSURES: the lane plan
    balances on their seconds, and autofix counts a recordings-only re-timing
    as a change to push (each with its null control)."""
    global CLOSURES
    orig = CLOSURES
    four = ["tests/a.py", "tests/b.py", "tests/c.py", "tests/d.py"]
    secs = {"tests/a.py": 100.0, "tests/b.py": 90.0, "tests/c.py": 20.0, "tests/d.py": 10.0}
    with tempfile.TemporaryDirectory() as tds:
        td = Path(tds)
        CLOSURES = td / "tests" / "closures.json"
        CLOSURES.parent.mkdir()
        try:
            write_recorded(CLOSURES, {s: {"seconds": v, "rc": 0} for s, v in secs.items()})
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                rc = _lane_plan_cmd(four, td / "lanes", 2)
            totals = sorted(sum(secs[s] for s in p.read_text().split())
                            for p in (td / "lanes").glob("lane.*"))
            pin("lane-plan balances the recordings beside CLOSURES, and prints their seconds",
                rc == 0 and totals == [110.0, 110.0] and "(110.0s recorded)" in buf.getvalue(),
                f"rc={rc} {totals} {buf.getvalue()!r}")
            pin("an empty table plans those four unbalanced (null control)",
                sorted(sum(secs[s] for s in ln) for ln in lane_plan(four, {}, 2))
                != [110.0, 110.0])
            write_closures(CLOSURES, {"closures": {"tests/features.py": ["tests/features.py"]}})
            write_recorded(CLOSURES, {"tests/features.py": {"seconds": 50.0, "rc": 0}}, retire=True)
            real_check = globals()["check"]

            def under_scoped_once(in_dir, partial=False, _n=[0]):
                _n[0] += 1
                if _n[0] % 2:
                    print("UNDER-SCOPED: tests/features.py")
                    return 1
                return 0

            def drive(tag: str, seconds: float) -> tuple[str, dict]:
                rec = td / f"rec-{tag}"
                rec.mkdir()
                (rec / "features.json").write_text(json.dumps({
                    "script": "tests/features.py", "rc": 0, "seconds": seconds,
                    "files": ["tests/features.py"]}))
                globals()["check"] = under_scoped_once
                try:
                    with contextlib.redirect_stderr(io.StringIO()):
                        status = apply_under_scoped_recordings(rec, partial=True)
                finally:
                    globals()["check"] = real_check
                return status, recorded_table(CLOSURES)

            drive("seed", 50.0)  # merge's own layout, so only the recording can move next
            moved = drive("moved", 500.0)
            pin("autofix pushes a re-timing that changes only a recording",
                moved == ("changed", {"tests/features.py": {"seconds": 500.0, "rc": 0}}),
                repr(moved))
            same = drive("same", 500.0)
            pin("and calls an identical one unchanged (null control)",
                same[0] == "skip-unchanged", repr(same))
        finally:
            CLOSURES = orig


def _selftest_layout(pin) -> None:
    """GitHub merges tests/closures.json with no driver, so the writer's layout
    is what decides whether two branches conflict (R9-CI-2b). Drives the real
    merge(), check() and a real `git merge-file` over their output."""
    real = ["LICENSE", "README.md", "VERSION", "tests/layout.py"]
    script = "tests/layout.py"

    def table(seconds: float, files: list, inert: list) -> dict:
        # `seconds` is the committed recording, written beside the table by
        # `merged`; the table itself carries none (R11-SHARED-LIST-FRAGMENTS K1).
        return {"_comment": CLOSURES_COMMENT,
                "closures": {script: files},
                "inert_reads": {script: inert} if inert else {},
                "_seconds": seconds}

    def record(td: Path, name: str, seconds: float, files: list,
               inert: list | None = None) -> Path:
        rec = td / name
        rec.mkdir()
        (rec / "layout.py.json").write_text(json.dumps({
            "script": script, "rc": 0, "seconds": seconds, "files": files,
            **({"inert_reads": inert} if inert else {})}))
        return rec

    def merged(td: Path, base: dict, rec: Path, tag: str) -> Path:
        (td / tag).mkdir()
        out = td / tag / "closures.json"
        base = dict(base)
        seconds = base.pop("_seconds", None)
        if seconds is not None:
            write_recorded(out, {script: {"seconds": seconds, "rc": 0}})
        out.write_text(json.dumps(base, indent=1) + "\n")
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = merge(rec, out, partial=True)
        pin(f"{tag}: the partial merge succeeds", rc == 0, f"rc={rc}")
        return out

    with tempfile.TemporaryDirectory() as tds:
        td = Path(tds)
        base = table(200.0, [script, "VERSION"], [])
        # Two branches re-record the same script, both inside the band.
        a = merged(td, base, record(td, "ra", 180.0, [script, "VERSION"]), "within-band")
        got = recorded_table(a)[script]["seconds"]
        pin("a timing re-recorded within 2x keeps the committed seconds",
            got == 200.0, f"seconds={got}")
        b = merged(td, base, record(td, "rb", 450.0, [script, "VERSION"]), "outside-band")
        got = recorded_table(b)[script]["seconds"]
        pin("a timing re-recorded outside 2x takes the new seconds",
            got == 450.0, f"seconds={got}")
        # The live #2010/#2053/#2054 shape: both sides re-time the script and
        # one also grows its closure. With the band, only the growth is a change.
        canon = td / "base.json"
        write_closures(canon, {k: v for k, v in base.items() if k != "_seconds"})
        o = merged(td, json.loads(canon.read_text()),
                   record(td, "ro", 180.0, [script, "VERSION"]), "ours")
        t = merged(td, json.loads(canon.read_text()),
                   record(td, "rt", 230.0, [script, "VERSION", "README.md"]), "theirs")
        res = subprocess.run(["git", "merge-file", "-p", str(o), str(canon), str(t)],
                             capture_output=True, text=True)
        pin("two branches re-timing one script merge with no driver",
            res.returncode == 0, res.stdout[:300])

    with tempfile.TemporaryDirectory() as tds:
        td = Path(tds)
        # A committed table in the pre-R9-CI-2b order: an INERT list appended
        # at its tail, keys out of order. Any write puts it in the layout.
        legacy = {"_comment": CLOSURES_COMMENT,
                  "recorded": {script: {"seconds": 1.0, "rc": 0},
                               "README.md": {"seconds": 1.0, "rc": 0}},
                  "closures": {script: [script], "README.md": ["README.md"]},
                  "inert_reads": {script: ["VERSION", "LICENSE"]}}
        out = merged(td, legacy, record(td, "rl", 1.0, [script]), "legacy")
        text = out.read_text()
        pin("a merge writes sorted keys and sorted lists",
            layout_errors(json.loads(text)) == []
            and text == json.dumps(json.loads(text), indent=1, sort_keys=True) + "\n",
            text[:300])
        pin("a merge moves a legacy recorded table to the per-script files",
            "recorded" not in json.loads(text)
            and recorded_table(out) == {"README.md": {"seconds": 1.0, "rc": 0},
                                        script: {"seconds": 1.0, "rc": 0}},
            repr(recorded_table(out)))
        pin("layout_errors names a legacy recorded table, an unsorted list and unsorted keys",
            layout_errors(legacy) == [f"recorded: the timings live one file per script under "
                                      f"{RECORDED_REL}, not in this table",
                                      "closures: keys out of order",
                                      "inert_reads.tests/layout.py: entries out of order"],
            repr(layout_errors(legacy)))
        global CLOSURES
        orig, fake = CLOSURES, td / "committed.json"
        rec = record(td, "rc", 1.0, [script])
        for name, payload, want in (("a sorted table", table(1.0, [script], ["LICENSE", "VERSION"]), 0),
                                    ("an unsorted table", table(1.0, [script], ["VERSION", "LICENSE"]), 1)):
            payload.pop("_seconds")
            fake.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
            CLOSURES = fake
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                    rc = check(rec, partial=True)
            finally:
                CLOSURES = orig
            pin(f"check {'passes' if want == 0 else 'refuses'} {name}",
                rc == want and (want == 0 or "closure.py canonical" in buf.getvalue()),
                f"rc={rc} {buf.getvalue()[-300:]!r}")
        # The layout is write_closures' serialisation, byte for byte, not only
        # the order of keys and lists: three texts a pre-R9-CI-2b writer or a
        # hand edit produces passed an order-only check (#2057 round 1).
        good = table(1.0, [script], ["LICENSE", "VERSION"])
        good.pop("_seconds")
        canon_text = json.dumps(good, indent=1, sort_keys=True) + "\n"
        legacy_rec = dict(good, recorded={script: {"rc": 0, "seconds": 1.0}})
        variants = (
            ("write_closures' own text (null control)", canon_text, 0),
            ("a legacy recorded table in its own layout",
             json.dumps(legacy_rec, indent=1, sort_keys=True) + "\n", 1),
            ("top-level keys unsorted", json.dumps(
                {k: good[k] for k in ("closures", "inert_reads", "_comment")},
                indent=1) + "\n", 1),
            ("indent 2", json.dumps(good, indent=2, sort_keys=True) + "\n", 1),
        )
        for name, text, want in variants:
            fake.write_text(text)
            CLOSURES = fake
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                    rc = check(rec, partial=True)
            finally:
                CLOSURES = orig
            pin(f"check {'passes' if want == 0 else 'refuses'} {name}", rc == want,
                f"rc={rc} {buf.getvalue()[-200:]!r}")
    errs = layout_errors(json.loads(CLOSURES.read_text()), CLOSURES.read_text())
    pin("the committed tests/closures.json is in the layout", errs == [], repr(errs[:5]))


def _selftest_broken_message() -> tuple[int, str]:
    """merge()'s broken-recording refusal, captured (#1071).

    A bare "re-run with --allow-failures" sends a seat to
    `derive_closures.sh --single X --allow-failures`, which answers `unknown
    argument` -- the refusal has to name the command the flag belongs to.
    """
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        rec = td_path / "rec"
        rec.mkdir(parents=True)
        (rec / "open_meteo.py.json").write_text(json.dumps({
            "script": "tests/open_meteo.py", "rc": 1, "seconds": 0.1,
            "files": ["tests/open_meteo.py"],
        }))
        buf, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            rc = merge(rec, td_path / "out.json", allow_failures=False, partial=True)
        return rc, buf.getvalue() + err.getvalue()


def _selftest_stale_message() -> tuple[int, str]:
    grower = "tests/open_meteo.py"
    global CLOSURES
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        fake = td_path / "closures.json"
        fake.write_text(json.dumps({"closures": {grower: [grower]}}))
        rec = td_path / "rec"
        _selftest_write_records(rec, {grower: [grower, "tests/harness.py"]})
        orig = CLOSURES
        CLOSURES = fake
        buf, err = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = check(rec, partial=True)
        finally:
            CLOSURES = orig
        return rc, buf.getvalue() + err.getvalue()


def _selftest_inert_sequence() -> tuple[int, str]:
    """The #1886 replay in miniature: merge, then check (#1886).

    A Darwin ``--single`` records the audithook's view only (no inert reads
    for a script whose Linux recording carries them). Merging that used to drop
    the committed entry, so the next Linux-shaped recording reddened
    check()'s INERT READS UNDER-APPROXIMATED arm. Drives the same two steps
    on a synthetic table: a partial merge whose recording sees no inert
    reads, then check() against a recording that sees LICENSE.
    """
    global CLOSURES
    grower = "tests/open_meteo.py"
    files = [grower, "tests/harness.py"]
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        fake = td_path / "closures.json"
        fake.write_text(json.dumps({
            "closures": {grower: files},
            "inert_reads": {grower: ["LICENSE"]},
        }))
        darwin = td_path / "darwin"
        _selftest_write_records(darwin, {grower: files})
        linux = td_path / "linux"
        _selftest_write_records(linux, {grower: files},
                                inert={grower: ["LICENSE"]})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            merge(darwin, fake, allow_failures=False, partial=True)
        orig = CLOSURES
        CLOSURES = fake
        buf, err = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = check(linux, partial=True)
        finally:
            CLOSURES = orig
        return rc, buf.getvalue() + err.getvalue()


def _selftest_inert_split(pin) -> None:
    """A recording's INERT split is re-read under this tree's list (`_load_recording`).

    The recording is the shape probe B2 merged: a child's read of a file
    INERT_EXCEPT has since moved out, filed under `inert_reads` alone by the
    classifier that recorded it. Module merge_train.py is excepted out of the
    tools/audit/ prefix here; LICENSE stays INERT.
    """
    print("\n=== a recording's INERT split is this tree's (r10-rca-inert-closure-recording) ===")
    caller, moved, inert = ("tests/harness_headers.py",
                            "tools/audit/seat/merge_train.py", "LICENSE")
    pin("the fixture's moved file is out of INERT and its kept one is INERT",
        not is_inert(moved) and is_inert(inert))
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        fake, rec = td_path / "closures.json", td_path / "rec"
        _selftest_write_records(rec, {caller: [caller]}, {caller: [moved, inert]})
        crc, log = _selftest_phantom_check(
            fake, {caller: [caller]}, rec, {caller: [moved, inert]})
        pin("check reads a stale recording's INERT read of an excepted file as "
            "UNDER-SCOPED",
            crc == 1 and "UNDER-SCOPED" in log and moved in log, f"rc={crc} log={log[-300:]!r}")
        crc2, log2 = _selftest_phantom_check(
            fake, {caller: [caller, moved]}, rec, {caller: [inert]})
        pin("check passes once the closure lists it and inert_reads keeps only "
            "the INERT file (null control)",
            crc2 == 0, f"rc={crc2} log={log2[-300:]!r}")
        write_closures(fake, {"closures": {caller: [caller]},
                              "inert_reads": {}})
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            mrc = merge(rec, fake, partial=True)
        table = json.loads(fake.read_text())
        pin("merge of the same recording writes the excepted file into the "
            "closure and only the INERT one under inert_reads",
            mrc == 0 and moved in table["closures"][caller]
            and table["inert_reads"].get(caller) == [inert],
            f"rc={mrc} closure={table['closures'].get(caller)!r} "
            f"inert={table['inert_reads'].get(caller)!r}")


def _selftest_phantom_check(fake: Path, closures: dict, rec: Path,
                            inert_reads: dict | None = None) -> tuple[int, str]:
    """Drive check() against a committed table `closures`, captured (#1310).

    check() reads the module-level CLOSURES, so the table under test is
    swapped in for the call and restored after -- the `_selftest_stale_message`
    pattern, kept in its own function so selftest() never rebinds the global.
    Returns (rc, captured stdout+stderr).
    """
    global CLOSURES
    # Through the writer, so the table is in its layout and check() reaches
    # the phantom test rather than refusing the order (R9-CI-2b).
    write_closures(fake, {"closures": closures,
                          "inert_reads": inert_reads or {}})
    orig = CLOSURES
    CLOSURES = fake
    buf, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            rc = check(rec, partial=True)
    finally:
        CLOSURES = orig
    return rc, buf.getvalue() + err.getvalue()


def _selftest_merge_failure_diagnostic() -> tuple[str, str, str, str]:
    """`apply_under_scoped_recordings` surfaces a refused merge's reason (#1139).

    Returns (status, log) for a drive whose merge must REFUSE, then (status,
    log) for the same drive one file over, where the merge succeeds -- the
    null control. A recorded closure that names an INERT file is exactly what
    `merge` refuses (#357), and `merge` prints why. The capture buffers at the
    `merge` call used to be throwaway objects, so `closures-autofix` reported a
    bare `skip-merge-failed` with no cause anywhere in the job log.
    """
    script = "tests/open_meteo.py"

    def drive(files: list[str]) -> tuple[str, str]:
        global CLOSURES
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            fake = td_path / "closures.json"
            fake.write_text(CLOSURES.read_text())
            rec = td_path / "rec"
            _selftest_write_records(rec, {script: [script, *files]})
            orig = CLOSURES
            CLOSURES = fake
            buf, err = io.StringIO(), io.StringIO()
            try:
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                    status = apply_under_scoped_recordings(rec, partial=True)
            finally:
                CLOSURES = orig
            return status, buf.getvalue() + err.getvalue()

    # `LICENSE` is INERT and a regular file, so merge() refuses the pair and
    # prints the refusal; `tests/harness.py` is ordinary, so the same overlay
    # merges cleanly.
    return drive(["LICENSE"]) + drive(["tests/harness.py"])


def _roster(a: argparse.Namespace) -> list[str]:
    """The scripts a planning command was given: a file's, or the full arm's."""
    if a.all_scripts:
        return full_roster()
    return [l.strip() for l in Path(a.scripts_from).read_text().splitlines() if l.strip()]


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--exec-record":
        return _exec_record(sys.argv[2], sys.argv[3], sys.argv[4:])
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record"); r.add_argument("script"); r.add_argument("--out-dir", required=True)
    # REMAINDER, not "*": the arguments being forwarded start with dashes
    # (--only, --cache-key), and argparse reads those as options of its own.
    # That silently recorded nothing for golden.py and env_drift.py once.
    r.add_argument("--args", nargs=argparse.REMAINDER, default=[])
    m = sub.add_parser("merge"); m.add_argument("--in-dir", required=True)
    m.add_argument("--out", default=str(CLOSURES))
    m.add_argument("--allow-failures", action="store_true")
    m.add_argument("--partial", action="store_true")
    c = sub.add_parser("check"); c.add_argument("--in-dir", required=True)
    c.add_argument("--partial", action="store_true")
    af = sub.add_parser("autofix")
    af.add_argument("--in-dir", required=True)
    af.add_argument("--partial", action="store_true")
    af.add_argument("--out", default=str(CLOSURES))
    ar = sub.add_parser("autofix-report")
    ar.add_argument("--job", required=True)
    # Not required: a merge step that crashed leaves the output empty, and
    # that has to reach the table as a status rather than as a usage error.
    ar.add_argument("--status", default="")
    sub.add_parser("canonical")
    pr = sub.add_parser("prune")
    pr.add_argument("--out", default=str(CLOSURES))
    s = sub.add_parser("select")
    s.add_argument("--files", nargs="*"); s.add_argument("--diff")
    s.add_argument("--json", action="store_true")
    s.add_argument("--workdir")
    f = sub.add_parser("affected")
    f.add_argument("--files", nargs="*"); f.add_argument("--diff")
    # A git-produced list, read from a file rather than the command line: a
    # workflow passing `--files $(cat ...)` splits paths on whitespace and
    # loses a long diff to ARG_MAX.
    f.add_argument("--files-from")
    f.add_argument("--json", action="store_true")
    f.add_argument("--workdir")
    ch = sub.add_parser("changed")  # THE changed-file list every lane reads
    ch.add_argument("--base", required=True); ch.add_argument("--head", required=True)
    ch.add_argument("--two-dot", action="store_true")
    rr = sub.add_parser("replay-reach")  # `replay=true|false`, for $GITHUB_OUTPUT
    rr.add_argument("--files-from", required=True)
    sr = sub.add_parser("setup-outcomes-reach")  # `setup_outcomes=true|false`, for $GITHUB_OUTPUT
    sr.add_argument("--files-from", required=True)
    lp = sub.add_parser("lane-plan")
    # Exactly one of the two inputs: the scoped arm's selected list from a
    # file, or the full arm's derived recording set (round-9 C1).
    lp.add_argument("--scripts-from")
    lp.add_argument("--all-scripts", action="store_true")
    lp.add_argument("--lanes", type=int)
    lp.add_argument("--out-dir", required=True)
    for name in ("shard-plan", "shard-receipt", "shard-join"):
        sp = sub.add_parser(name)
        roster = sp.add_mutually_exclusive_group(required=True)
        roster.add_argument("--scripts-from")
        roster.add_argument("--all-scripts", action="store_true")
        if name != "shard-join":
            sp.add_argument("--shard", required=name == "shard-receipt")
        if name != "shard-receipt":
            sp.add_argument("--of", type=int, help="force the count; only the tests do")
        if name == "shard-plan":
            sp.add_argument("--count", action="store_true")
            continue
        sp.add_argument("--out-dir", required=True)
        if name == "shard-receipt":
            sp.add_argument("--from", dest="from_dir", type=Path)
            continue
        sp.add_argument("--in-dir", required=True)
        sp.add_argument("--tree", required=True)
        sp.add_argument("--matrix", default="")
    nr = sub.add_parser("not-run"); nr.add_argument("--workdir", required=True)
    cs = sub.add_parser("coverage-split")
    cs.add_argument("--plan", required=True)
    cs.add_argument("--reuse-dir", required=True)
    csh = sub.add_parser("coverage-shards")
    csh.add_argument("--walls", type=Path)
    csh.add_argument("--of", type=int, help="force the count; only the tests do")
    csh.add_argument("--shard")
    csh.add_argument("--receipt", type=Path)
    csh.add_argument("--join", type=Path)
    csh.add_argument("--out-dir", type=Path)
    ct = sub.add_parser("coverage-trust")
    ct.add_argument("--reuse-dir", required=True)
    ct.add_argument("--expect", required=True)
    csum = sub.add_parser("coverage-summary")
    csum.add_argument("scripts_tsv")
    pc = sub.add_parser("proof-consume")
    pc.add_argument("--expect-tree", required=True)
    pc.add_argument("--in-dir", required=True)
    sub.add_parser("show")
    sub.add_parser("no-copies")
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "record":
        return record(a.script, Path(a.out_dir), a.args)
    if a.cmd == "merge":
        return merge(Path(a.in_dir), Path(a.out), a.allow_failures,
                      partial=a.partial)
    if a.cmd == "check":
        return check(Path(a.in_dir), a.partial)
    if a.cmd == "autofix":
        return _autofix_cmd(Path(a.in_dir), Path(a.out), a.partial)
    if a.cmd == "autofix-report":
        return _autofix_report_cmd(a.job, a.status)
    if a.cmd == "prune":
        return prune(Path(a.out))
    if a.cmd == "canonical":
        return canonical()
    if a.cmd == "coverage-split":
        return coverage_split_cli(Path(a.plan), Path(a.reuse_dir))
    if a.cmd == "coverage-shards":
        return _coverage_shards_cmd(a)
    if a.cmd == "coverage-trust":
        return coverage_trust_cli(Path(a.reuse_dir), a.expect)
    if a.cmd == "coverage-summary":
        print(coverage_summary(Path(a.scripts_tsv)))
        return 0
    if a.cmd == "proof-consume":
        return proof_consume(a.expect_tree, Path(a.in_dir))
    if a.cmd == "not-run":
        return _not_run_cmd(Path(a.workdir))
    if a.cmd == "lane-plan":
        if (a.scripts_from is not None) == a.all_scripts:
            print("lane-plan: give exactly one of --scripts-from and "
                  "--all-scripts", file=sys.stderr)
            return 2
        return _lane_plan_cmd(_roster(a), Path(a.out_dir), a.lanes)
    if a.cmd == "shard-plan":
        return _shard_plan_cmd(_roster(a), a.of, a.count, a.shard)
    if a.cmd == "shard-receipt":
        return shard_receipt(_roster(a), a.shard, Path(a.out_dir), a.from_dir)
    if a.cmd == "shard-join":
        return shard_join(_roster(a), a.tree, Path(a.in_dir), Path(a.out_dir), a.of, a.matrix)
    if a.cmd == "no-copies":
        return no_copies()
    if a.cmd == "selftest":
        return selftest()
    if a.cmd == "show":
        print(CLOSURES.read_text())
        return 0
    if a.cmd == "changed":
        print("\n".join(changed_between(a.base, a.head, dots=".." if a.two_dot else "...")))
        return 0
    if a.cmd == "replay-reach":
        run, why = replay_decision([l.strip() for l in Path(a.files_from).read_text().splitlines()
                                    if l.strip()])
        print(why, file=sys.stderr)
        print(f"replay={'true' if run else 'false'}")
        return 0
    if a.cmd == "setup-outcomes-reach":
        run, why = setup_outcomes_decision([l.strip() for l in Path(a.files_from).read_text().splitlines()
                                            if l.strip()])
        print(why, file=sys.stderr)
        print(f"setup_outcomes={'true' if run else 'false'}")
        return 0
    if a.cmd == "affected":
        files = list(a.files or [])
        if a.files_from:
            files += [l.strip() for l in
                      Path(a.files_from).read_text().splitlines() if l.strip()]
        if a.diff:
            files += changed_files(a.diff)
        plan = affected(sorted(set(files)))
        if a.workdir:
            write_affected(plan, Path(a.workdir))
        if a.json:
            print(json.dumps(plan, indent=1))
        else:
            print_affected(plan)
        # "nothing affected" is an answer, not an error: the workflow reads the
        # decision, and a non-zero exit here would read as a broken check.
        return 0
    files = list(a.files or [])
    if a.diff:
        files += changed_files(a.diff)
    plan = select(sorted(set(files)), base_closures(a.diff) if a.diff else None)
    if a.workdir:
        write_plan(plan, Path(a.workdir))
    if a.json:
        print(json.dumps(plan, indent=1))
    else:
        print_plan(plan)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
