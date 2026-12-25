#!/usr/bin/env python3
"""Fold an audit round into dev/audit/config/bugclasses.json, and check the register.

  fold_ledger.py fold  --round N [--root DIR] [--dry-run]
  fold_ledger.py check [--root DIR] [--ledger FILE] [--judge FILE ...]
  fold_ledger.py refresh [--root DIR]
  fold_ledger.py sync [--root DIR]
  fold_ledger.py yield [--root DIR] [--ref REF] [--instances]
  fold_ledger.py --self-test

`fold` is run by .claude/workflows/audit-verify.js after the class sweep. It
reads dev/audit/rounds/round<N>/JUDGE.json and every sweep-<class>.json beside it
and appends, to each survivor's class, `R<N> <finding id>`, and, for each sweep
seam marked `beyond_finding: true`, `R<N> sw:<file>::<symbol>`. A seam marked
false is the judged site itself and counts nowhere. It recomputes rounds,
per_round, total, max_per_round and trigger, prints both terms of every class's
N for the round (judged, beyond_finding), and refuses:
  - a survivor with no class, or a sweep seam with no boolean beyond_finding;
  - a survivor or a sweep whose class the ledger lacks and no `nearest` and
    `differs` (a class id in the ledger, and why it is not that class)
    accompany: a class is a mechanism, never a site, and is minted only after
    comparing it with the nearest existing one (judge.md step 6);
  - a survivor already placed in another class.
Two classes minted in one round with one `nearest` are counted as one class for
the trigger. A new id also lands in finding.schema.json's class_guess enum,
which check-wave-script.mjs holds equal to the ledger, and fold then runs
`sync`.

`sync` writes the schema's third and fourth readers, the generated block of
.claude/workflows/audit-find.js (R10-TICK g, i): CLASS_GUESS, intake's class
check, and FINDING_REPORT, the schema with its $refs inlined, which the finder
is handed as its return schema, so the enums and types intake validates reach
the finder at return. The workflow runtime has no filesystem, so the driver
cannot read the file itself. agreement.mjs's finding-class-id and
finder-report-form pairs refuse a block that parts from the schema; `sync`
after a hand edit of the schema is the repair.

`check` runs in the wave-script lane of governance.yml. It reads the register
once and runs each cited detector's `--self-test` (UNCONTROLLED), so its time
is mostly theirs. It refuses, printing one line each:
  UNPLACED/DOUBLE     an in-tree judge survivor (dev/audit/rounds/round*/JUDGE.json,
                      verdict verified or weakened) in no class, or in two;
  UNPARSED            an instance that is not `R<n> <id>`;
  STATUS              a status `_status` does not define, `open` with a
                      detector, `detector` without one, or `barriered`
                      without a barrier;
  UNCONTROLLED        a `.py` under dev/audit/ that a `detector` names, however
                      the text prefixes it, whose `--self-test` (run under
                      `python3 -I`, 60 s) does not exit 0 printing exactly one
                      `RESULT self_test planted=<n> null=<n>` line with planted
                      at least 1 and null 0: a zero count does not
                      tell a clean tree from a dead program;
  DRIFT               rounds, per_round, total, max_per_round or trigger that
                      is not what the instances and status derive (derived, never
                      carried); `refresh` rewrites them, after a barrier PR moves
                      a class's status, say;
  OWED                a class that met an adopted trigger (defect-root-cause.md:
                      >=3 in one round, >=3 over three consecutive rounds, >=5
                      while not barriered, or any instance of a barriered
                      class) and carries neither a barrier nor an rca whose
                      document is in dev/audit/rca;
  OWNER-ONLY          a record of a dimension whose dev/audit/config/scopes.json
                      entry carries `owner_only: true`: a verdict of any kind in
                      an in-tree JUDGE.json, a class instance, or an
                      `_unclassified` row. Such a dimension publishes nothing,
                      so the line names the file or the class and the
                      dimension, never the id; `fold` refuses the same round
                      before it writes;
  DANGLING            an `in_tree_home` that is not an existing file under
                      dev/audit/rca (UNKNOWN-RCA: a cited rca not in `_rca`);
  RCA-SHAPE           an `_rca` entry whose `process_state` names no (a)-(d)
                      state (and `parts_missing` does not list `process_state`),
                      whose `countermeasure` is empty (and `parts_missing` does
                      not list `countermeasure` or `countermeasure_or_refusal`),
                      or whose `in_tree_home` doc lacks that lettered state or
                      lacks a cause/countermeasure mention;
  MISSING-PATH        a path-shaped token of a class's `barrier` or `detector`
                      that does not resolve at the root: a token is path-shaped
                      only when its first segment is a tracked top-level
                      directory, so a PR label (`F3.1/F3.2`) or a ref
                      (`handoff/r9-rca-p1@0ade2456`) is not one; a `:line`,
                      `::symbol` or `@sha` suffix is dropped before the lookup;
  UNLINKED-RULE       a rule file (dev/governance/rules/*.md, CLAUDE.md, AGENTS.md)
                      that no class's `rules` names and `_unlinked_rules` gives
                      no reason for, or that has both: a rule names the class
                      it bars, or the register says why it bars none;
  BAD-BASELINE        a `_round_baselines` value that is no full SHA, or a key
                      that is no round holding an instance;
  UNRECORDED-BARRIER  a class with an rca document in dev/audit/rca, a null
                      barrier and no `barrier_refusal`, while a tests/ script
                      names the class id: a barrier shipped there is named as
                      the class's barrier, or the refusal says why it does not
                      qualify under `_status`.
`yield` (card E11-N-RULE-YIELD; decision 0018 section 3 scores a rule by "its
bug class's instances after the rule merged") is report-only and derives
every date from git at `--ref` (default HEAD), storing none: the instance
grammar and each of its readers stay as they are.
  - An instance of a round in `_round_baselines` is dated by the commit that
    round was judged at: the defect was in that tree, so the merge that
    introduced it is no later. A baseline REF does not reach refuses. The map
    holds the rounds judged before the ledger existed, whose instances the
    ledger recorded in bulk long after.
  - Any other instance's date is the committer time of the first first-parent commit
    of REF whose ledger adds the instance string, read from one `git log -p`
    walk that follows the ledger's own renames. A `non_round_instances` row
    is dated by what it leads with: a pull request's first-parent merge
    (`#N`, by that merge's subject), a release tag or a SHA. One leading with
    anything else, an issue number included, is `undated`, counted and never
    dropped.
  - Every date is an upper bound on the introducing merge: the instance was
    in the tree by then. So `after` can count a defect older than its rule,
    and `before` never counts one the rule failed to bar.
  - A rule's date is its first add under `git log --follow
    --diff-filter=A`, not the add at its present path: a rule moved between
    directories existed before the move. `--follow` traces a copy as well
    as a rename, and that is the design choice here, not an accident: the
    rules came to dev/governance/rules/ as copies of `.claude/rules/`,
    which stayed behind as the generated copy, so a renames-only walk
    would stop at that move and date every rule by it. The cost is a rule
    drafted from another file taking that file's date, so a row whose date
    comes from another path names it (`as <path>`).
  - A class names its rules in `rules`, a list of paths (empty is a value),
    each of which `check` resolves (MISSING-PATH). The rule rows are the
    files of dev/governance/rules/ at REF, CLAUDE.md and AGENTS.md where
    REF has them, and any other path a class names.
It prints one `RULE <path> added <date> [as <first path>] classes <ids>:
before B after A undated U` row per rule, an instance recorded in the commit that adds the
rule or earlier counting before; `unread` in place of the counts when no
class names the rule, never 0, which decision 0018 would read as a rule to
remove; `--instances` adds one `INSTANCE <class> <instance> <date>` row
each. A shallow repository refuses: its history starts where the clone was
cut, so every date read off it would be the cut's.

The default root is the repository this file lives in. The wave-script lane runs
the branch's own copy of this file, not a pinned one, so a branch could edit the
grader it is graded by; the only protection is ownership (CODEOWNERS names it).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

SURVIVES = ("verified", "weakened")
CLASS_ID = re.compile(r"^(?:[PI]\d+|N-[a-z0-9]+(?:-[a-z0-9]+)*)$")
INSTANCE = re.compile(r"^R(\d+) (\S+)$")
RCA_DIR = "dev/audit/rca"
LEDGER = "dev/audit/config/bugclasses.json"
SCHEMA = "dev/audit/config/finding.schema.json"
FIND_WORKFLOW = ".claude/workflows/audit-find.js"
SCOPES = "dev/audit/config/scopes.json"
DIM_OF = re.compile(r"^(D(?:[0-9]+|X0))(?:[-.]|$)")
BLOCK_BEGIN = "// FINDING-SCHEMA:BEGIN"
BLOCK_END = "// FINDING-SCHEMA:END"
RULES_DIR = "dev/governance/rules"
RULE_FILES = ("CLAUDE.md", "AGENTS.md")
SELF_TEST_TIMEOUT_S = 60
SELF_TEST_RESULT = re.compile(r"RESULT self_test planted=(\d+) null=(\d+)")
#: A detector's program wherever the text names it: `./`, `$PWD/`, `--tool=`.
AUDIT_PROGRAM = re.compile(r"(?<![\w-])dev/audit/[\w./-]*?\.py(?![\w/-])")
#: The statuses `_status` defines.
STATUSES = ("open", "detector", "barriered", "prototype-only")
LEADING_PR = re.compile(r"^#(\d+)\b")
LEADING_TAG = re.compile(r"^(v\d+\.\d+\.\d+)(?![\w.])")
MERGED_PR = re.compile(r"^Merge pull request #(\d+) from |\(#(\d+)\)$")
LEADING_SHA = re.compile(r"^([0-9a-f]{7,40})\b")
FULL_SHA = re.compile(r"[0-9a-f]{40}")
BASELINES = "_round_baselines"
UNLINKED = "_unlinked_rules"
JSON_STRING = re.compile(r'"(?:[^"\\]|\\.)*"')
STATE_RANGE = re.compile(r"\([a-d]\)\s*[-\u2013]\s*\([a-d]\)", re.I)
STATE_LETTER = re.compile(r"(?:^|[\s:;,(*])\(([a-d])\)(?![\w])", re.I)
DOC_STATE_LETTER = re.compile(
    r"(?:^|[\s:;,(*])\(([a-d])\)(?![\w])|\bstate\s*[:=]?\s*\(?([a-d])\)?(?![\w])", re.I)
CAUSE_WORD = re.compile(r"\bcause\b|root[- ]cause", re.I)
CM_WORD = re.compile(r"countermeasure|no countermeasure|build[s]? nothing|refus|barrier", re.I)


def classes(led):
    return {k: v for k, v in led.items() if not k.startswith("_")}


def parse(s):
    m = INSTANCE.match(s) if isinstance(s, str) else None
    return (int(m.group(1)), m.group(2)) if m else None


def derive(entry):
    per = {}
    for s in entry.get("instances", []):
        p = parse(s)
        if p:
            per[p[0]] = per.get(p[0], 0) + 1
    return {"rounds": sorted(per), "per_round": {f"R{r}": per[r] for r in sorted(per)},
            "total": sum(per.values()), "max_per_round": max(per.values(), default=0)}


def _group_counts(led, cid):
    """Per-round counts for the trigger: the class's own, plus those of classes
    minted in the same round with the same nearest class (counted as one)."""
    me = led[cid]
    ids = [cid]
    if me.get("minted") and me.get("nearest_existing"):
        ids = [k for k, v in classes(led).items()
               if v.get("minted") == me["minted"] and v.get("nearest_existing") == me["nearest_existing"]]
    per = {}
    for k in ids:
        for r, n in derive(led[k])["per_round"].items():
            per[int(r[1:])] = per.get(int(r[1:]), 0) + n
    return per


def trigger(led, cid, last):
    per = _group_counts(led, cid)
    cnt = [per.get(r, 0) for r in range(1, max(last, 3) + 1)]
    status = led[cid].get("status")
    total = sum(cnt)
    return {"per_round": max(cnt) >= 3,
            "cross_round": any(sum(cnt[i:i + 3]) >= 3 for i in range(len(cnt) - 2)) or (total >= 5 and status != "barriered"),
            "barriered_any": status == "barriered" and total >= 1,
            "class_rca_on_record": any(led.get("_rca", {}).get(r, {}).get("level") == "class" for r in led[cid].get("rca", []))}


def last_round(led):
    return max([r for e in classes(led).values() for r in derive(e)["rounds"]] or [0])


def _has(v):
    return v not in (None, "", "None")


def settle(led):
    """Write every derived field from the instances (and a status that moved)."""
    last = last_round(led)
    for e in classes(led).values():
        e.update(derive(e))
    for cid, e in classes(led).items():
        e["trigger"] = trigger(led, cid, last)


def rule_links(led):
    """{rule path: [the classes naming it]}."""
    linked = {}
    for cid, e in classes(led).items():
        for r in e.get("rules", []):
            linked.setdefault(r, []).append(cid)
    return linked


def round_baselines(led):
    """{round: SHA} the ledger records; a `_note` is not a round."""
    return {k: v for k, v in led.get(BASELINES, {}).items() if not k.startswith("_")}


def rule_records(root, led):
    """One line per rule file at root with neither a class nor a reason, or with both, and per baseline that is no
    full SHA of a round the ledger holds."""
    out = []
    linked, reasons = rule_links(led), led.get(UNLINKED, {})
    here = [f"{RULES_DIR}/{os.path.basename(f)}" for f in glob.glob(os.path.join(root, RULES_DIR, "*.md"))]
    here += [f for f in RULE_FILES if os.path.isfile(os.path.join(root, f))]
    for r in sorted(here):
        if r in linked and r in reasons:
            out.append(f"UNLINKED-RULE: {r} has a reason in {UNLINKED} and class {', '.join(linked[r])} names it")
        elif r not in linked and not str(reasons.get(r) or "").strip():
            out.append(f"UNLINKED-RULE: {r} is named by no class's rules, and {UNLINKED} gives no reason")
    out += [f"MISSING-PATH: {UNLINKED} cites {r}, which is not at {root}" for r in reasons if not os.path.exists(os.path.join(root, r))]
    held = {f"R{r}" for e in classes(led).values() for r in derive(e)["rounds"]}
    out += [f"BAD-BASELINE: {BASELINES}.{k} is {v!r}: a round holding an instance, and the full SHA it was judged at"
            for k, v in round_baselines(led).items() if k not in held or not FULL_SHA.fullmatch(str(v))]
    return out


def write_ledger(path, led):
    """The register as every writer leaves it: tools/merge/ledger_merge.py writes the same bytes."""
    with open(path, "w") as f:
        f.write(json.dumps(led, indent=2, ensure_ascii=False) + "\n")


def refresh(root):
    lp = os.path.join(root, LEDGER)
    led = json.load(open(lp))
    settle(led)
    write_ledger(lp, led)
    return 0


def owner_only(root):
    """The dimensions `root`'s scopes.json declares owner-only (`owner_only: true`): the one declaration.
    A tree with no scopes.json declares none."""
    try:
        table = json.load(open(os.path.join(root, SCOPES)))
    except (OSError, ValueError):
        return set()
    return {d for d, e in table.items() if isinstance(e, dict) and e.get("owner_only") is True} if isinstance(table, dict) else set()


def owner_only_dim(text, dims):
    """The owner-only dimension a finding id, a seat or a step names, or None."""
    m = DIM_OF.match(str(text or ""))
    return m.group(1) if m and m.group(1) in dims else None


def owner_only_records(root, led, judge_files=None):
    """One line per place the tree holds a record of an owner-only dimension: where and which dimension, never the id."""
    dims = owner_only(root)
    out = set()
    files = judge_files if judge_files is not None else sorted(glob.glob(os.path.join(root, "dev/audit/rounds/round*/JUDGE.json")))
    for f in files:
        for v in json.load(open(f)).get("verdicts", []):
            for d in {owner_only_dim(v.get(k), dims) for k in ("id", "into", "scope", "step", "dimension")} - {None}:
                out.add(f"OWNER-ONLY: {os.path.relpath(f, root)} holds a verdict of {d}, an owner-only dimension: no tree carries one")
    for cid, e in classes(led).items():
        for s in e.get("instances", []):
            p = parse(s)
            d = owner_only_dim(p[1], dims) if p else None
            if d:
                out.add(f"OWNER-ONLY: class {cid} holds an instance of {d}, an owner-only dimension: no tree carries one")
    for u in led.get("_unclassified", []):
        d = owner_only_dim(u.get("finding_id"), dims)
        if d:
            out.add(f"OWNER-ONLY: _unclassified holds a row of {d}, an owner-only dimension: no tree carries one")
    return sorted(out)


def survivors(root, judge_files=None):
    """{(round, id): file} of every judge survivor in the tree."""
    out = {}
    files = judge_files if judge_files is not None else sorted(glob.glob(os.path.join(root, "dev/audit/rounds/round*/JUDGE.json")))
    for f in files:
        j = json.load(open(f))
        for v in j.get("verdicts", []):
            if v.get("verdict") in SURVIVES:
                out[(int(j["round"]), v["id"])] = f
    return out


def status_violations(led):
    for cid, e in classes(led).items():
        s = e.get("status")
        if s not in STATUSES:
            yield f"STATUS: {cid} has status {s!r}, which is none of {', '.join(STATUSES)}"
        elif s == "open" and _has(e.get("detector")):
            yield f"STATUS: {cid} is open and names a detector"
        elif s in ("detector", "barriered") and not _has(e.get("detector" if s == "detector" else "barrier")):
            yield f"STATUS: {cid} is {s} and names no {'detector' if s == 'detector' else 'barrier'}"


def uncontrolled(root, path):
    """Why the program at `path` does not prove its own detection, or None."""
    try:
        r = subprocess.run([sys.executable, "-I", os.path.abspath(os.path.join(root, path)), "--self-test"],
                           cwd=root, capture_output=True, text=True, timeout=SELF_TEST_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return f"ran over {SELF_TEST_TIMEOUT_S} s"
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("RESULT self_test")]
    m = SELF_TEST_RESULT.fullmatch(lines[0]) if len(lines) == 1 else None
    if r.returncode == 0 and m and int(m.group(1)) >= 1 and int(m.group(2)) == 0:
        return None
    return f"gave rc {r.returncode} and {'; '.join(lines) or 'no RESULT self_test line'}"


def check(root, ledger_path=None, judge_files=None):
    led = json.load(open(ledger_path or os.path.join(root, LEDGER)))
    bad = []
    where = {}
    for cid, e in classes(led).items():
        for s in e.get("instances", []):
            p = parse(s)
            if p is None:
                bad.append(f"UNPARSED: {cid} instance {s!r} is not 'R<n> <id>'")
            else:
                where.setdefault(p, []).append(cid)
    for u in led.get("_unclassified", []):
        if _has(u.get("reason")):
            where.setdefault((int(u["round"][1:]), u["finding_id"]), []).append("_unclassified")
    bad += owner_only_records(root, led, judge_files)
    surv = survivors(root, judge_files)
    for (r, i), f in sorted(surv.items()):
        if owner_only_dim(i, owner_only(root)):
            continue  # refused above, by dimension: an UNPLACED line would print its id
        w = where.get((r, i), [])
        if not w:
            bad.append(f"UNPLACED: R{r} {i} ({os.path.relpath(f, root)}) is in no class")
        elif len(w) > 1:
            bad.append(f"DOUBLE: R{r} {i} is in {', '.join(w)}")
    last = last_round(led)
    for cid, e in classes(led).items():
        want = derive(e)
        for k, v in want.items():
            if e.get(k) != v:
                bad.append(f"DRIFT: {cid}.{k} is {e.get(k)!r}, the instances derive {v!r}")
        t = trigger(led, cid, last)
        for k, v in t.items():
            if e.get("trigger", {}).get(k) != v:
                bad.append(f"DRIFT: {cid}.trigger.{k} is {e.get('trigger', {}).get(k)!r}, derived {v!r} (fold_ledger.py refresh)")
        rcas = e.get("rca", [])
        for r in rcas:
            if r not in led.get("_rca", {}):
                bad.append(f"UNKNOWN-RCA: {cid} cites {r}, which _rca does not index")
        met = t["per_round"] or t["cross_round"] or t["barriered_any"]
        home = [r for r in rcas if _intree(root, led.get("_rca", {}).get(r, {}).get("in_tree_home"))]
        if met and not _has(e.get("barrier")) and not home:
            bad.append(f"OWED: {cid} met a trigger ({_why(t)}) and has no barrier and no rca document in {RCA_DIR}")
    tops = _tops(root)
    for cid, e in classes(led).items():
        cited = [(fld, tok) for fld in ("barrier", "detector") for tok in path_tokens(e.get(fld), tops)]
        for fld, tok in cited + [("rules", r) for r in e.get("rules", [])]:
            if not os.path.exists(os.path.join(root, tok)):
                bad.append(f"MISSING-PATH: {cid}.{fld} cites {tok}, which is not at {root}")
        for prog in dict.fromkeys(AUDIT_PROGRAM.findall(e.get("detector") or "")):
            if ("detector", prog) in cited and not os.path.exists(os.path.join(root, prog)):
                continue  # MISSING-PATH has said it
            why = uncontrolled(root, prog)
            if why:
                bad.append(f"UNCONTROLLED: {cid}.detector cites {prog}, whose --self-test {why}")
    bad += status_violations(led)
    bad += rule_records(root, led)
    arms = _test_scripts(root)
    for cid, e in classes(led).items():
        home = [r for r in e.get("rca", []) if _intree(root, led.get("_rca", {}).get(r, {}).get("in_tree_home"))]
        if home and not _has(e.get("barrier")) and not _has(e.get("barrier_refusal")):
            named = sorted(f for f, words in arms.items() if cid in words)
            if named:
                bad.append(f"UNRECORDED-BARRIER: {cid} has an rca in {RCA_DIR} and no barrier or barrier_refusal, "
                           f"while {', '.join(named)} name it")
    for r, e in led.get("_rca", {}).items():
        h = e.get("in_tree_home")
        if h is not None and not _intree(root, h):
            bad.append(f"DANGLING: _rca[{r}].in_tree_home {h!r} is not a file under {RCA_DIR}")
    bad += _rca_shape_violations(root, led)
    n = sum(derive(e)["total"] for e in classes(led).values())
    print(f"fold_ledger: {len(classes(led))} classes, {n} instances, {len(surv)} in-tree judge survivors "
          f"(rounds {sorted({r for r, _ in surv})}), {len(led.get('_rca', {}))} rca entries")
    for b in bad:
        print(b)
    print(f"fold_ledger: {len(bad)} violation(s)")
    return 1 if bad else 0


def _state_letters(text, pat):
    cleaned = STATE_RANGE.sub("", str(text or ""))
    out = set()
    for m in pat.finditer(cleaned):
        for grp in m.groups():
            if grp:
                out.add(grp.lower())
    return out


def _rca_shape_violations(root, led):
    """RCA-SHAPE violations across `_rca` and each existing `in_tree_home` doc."""
    bad = []
    for r, e in sorted(led.get("_rca", {}).items()):
        pm = e.get("parts_missing") or []
        pm_set = set(pm) if isinstance(pm, list) else set()
        letters = _state_letters(e.get("process_state"), STATE_LETTER)
        if not letters and "process_state" not in pm_set:
            bad.append(f"RCA-SHAPE: _rca[{r}].process_state names no (a)-(d) state "
                       "and parts_missing does not list 'process_state'")
        if not _has(e.get("countermeasure")) and not (pm_set & {"countermeasure", "countermeasure_or_refusal"}):
            bad.append(f"RCA-SHAPE: _rca[{r}].countermeasure is empty "
                       "and parts_missing does not list 'countermeasure' or 'countermeasure_or_refusal'")
        h = e.get("in_tree_home")
        if _intree(root, h):
            text = open(os.path.join(root, h), encoding="utf-8", errors="replace").read()
            if letters:
                missing = sorted(letters - _state_letters(text, DOC_STATE_LETTER))
                if missing:
                    lbl = ", ".join(f"({c})" for c in missing)
                    bad.append(f"RCA-SHAPE: _rca[{r}] names state(s) {lbl} absent from {h}")
            if not CAUSE_WORD.search(text) and "cause" not in pm_set:
                bad.append(f"RCA-SHAPE: _rca[{r}] doc {h} names no cause")
            if not CM_WORD.search(text) and not (pm_set & {"countermeasure", "countermeasure_or_refusal"}):
                bad.append(f"RCA-SHAPE: _rca[{r}] doc {h} names no countermeasure or refusal")
    return bad


def _tops(root):
    """The tracked top-level directories at root (its directories, outside git)."""
    try:
        out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, check=True).stdout.split()
        if out and os.path.realpath(subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"], capture_output=True,
                                                   text=True, check=True).stdout.strip()) == os.path.realpath(root):
            return {f.split("/")[0] for f in out if "/" in f}
    except (OSError, subprocess.CalledProcessError):
        pass
    return {d for d in os.listdir(root) if d != ".git" and os.path.isdir(os.path.join(root, d))}


def path_tokens(text, tops):
    """The repository paths a barrier or detector text cites (see MISSING-PATH)."""
    out = []
    for t in re.split(r"[\s,;()\[\]`'\"]+", text or ""):
        t = re.split(r"::|:\d|@", t)[0].rstrip(".:")
        if "/" in t and t.split("/")[0] in tops and t not in out:
            out.append(t)
    return out


def _test_scripts(root):
    out = {}
    for f in sorted(glob.glob(os.path.join(root, "tests", "*"))):
        if f.endswith((".py", ".mjs", ".sh")) and os.path.isfile(f):
            # its words, a class id being one: `N-log-flooding` is not `N-log-flood`
            out[os.path.relpath(f, root)] = set(re.split(r"[^A-Za-z0-9-]+", open(f, encoding="utf-8", errors="replace").read()))
    return out


def _intree(root, rel):
    return bool(rel) and rel.startswith(RCA_DIR + "/") and os.path.isfile(os.path.join(root, rel))


def _why(t):
    return ", ".join(k for k in ("per_round", "cross_round", "barriered_any") if t[k])


def _git(root, *args, check=True):
    """git's stdout at root; a failing call refuses with git's own words (check=False: None)."""
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    if r.returncode and check:
        raise SystemExit(f"fold_ledger: git {' '.join(args[:2])} failed at {root}: {r.stderr.strip()[:200]}")
    return None if r.returncode else r.stdout


def instance_dates(root, ref):
    """{string: committer time} for every JSON string a first-parent commit of ref added to the
    ledger, at the oldest such commit, the ledger followed through its renames."""
    log = _git(root, "log", "--follow", "--first-parent", "--diff-merges=first-parent", "-p", "--format=%x00%ct", ref, "--", LEDGER)
    dates = {}
    for chunk in log.split("\0")[1:]:
        stamp, _, patch = chunk.partition("\n")
        for line in patch.splitlines():
            if line.startswith("+") and not line.startswith("+++"):
                for lit in JSON_STRING.findall(line):
                    # the walk runs newest first, so the oldest add is the one left standing
                    dates[json.loads(lit)] = int(stamp)
    return dates


def baseline_dates(root, ref, led):
    """{round: committer time} of each recorded baseline; one ref does not reach refuses."""
    out = {}
    for name, sha in round_baselines(led).items():
        if _git(root, "merge-base", "--is-ancestor", str(sha), ref, check=False) is None:
            raise SystemExit(f"fold_ledger: {BASELINES}.{name} is {sha!r}, no commit {ref} reaches: its instances have no date")
        out[name] = int(_git(root, "show", "-s", "--format=%ct", f"{sha}^{{commit}}"))
    return out


def merged_prs(root, ref):
    """{pull request number: committer time} of each first-parent merge or squash of ref, by its subject."""
    out = {}
    for line in _git(root, "log", "--first-parent", "--format=%ct %s", ref).splitlines():
        stamp, _, subject = line.partition(" ")
        m = MERGED_PR.search(subject)
        if m:
            out[m.group(1) or m.group(2)] = int(stamp)
    return out


def row_date(root, row, prs):
    """A non_round_instances row's date: the merge of the pull request, the release or the commit it leads with, else None."""
    m = LEADING_PR.match(row)
    if m:
        return prs.get(m.group(1))
    tag, sha = LEADING_TAG.match(row), LEADING_SHA.match(row)
    if not (tag or sha):
        return None
    name = f"refs/tags/{tag.group(1)}" if tag else sha.group(1)
    stamp = _git(root, "show", "-s", "--format=%ct", f"{name}^{{commit}}", check=False)
    return int(stamp) if stamp else None


def rule_date(root, ref, path):
    """(committer time, path) of the rule's first add under `--follow` (a rename or a copy is traced
    to its source); (None, path) when ref never added it."""
    adds = _git(root, "log", "--follow", "--diff-filter=A", "--format=%ct", "--name-only", ref, "--", path).split("\n")
    adds = [x for x in adds if x]
    return (int(adds[-2]), adds[-1]) if adds else (None, path)


def _iso(t):
    import datetime
    return "undated" if t is None else datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rule_yield(root, ref="HEAD", instances=False):
    if _git(root, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise SystemExit(f"fold_ledger: {root} is a shallow repository: its history starts at the cut, so no date read "
                         "off it is an instance's or a rule's (git fetch --unshallow)")
    led = json.loads(_git(root, "show", f"{ref}:{LEDGER}"))
    added = instance_dates(root, ref)
    judged_at = baseline_dates(root, ref, led)
    prs = merged_prs(root, ref)
    by_baseline = 0
    dated = {}
    for cid, e in classes(led).items():
        dated[cid] = [(s, judged_at.get(s.split(" ")[0], added.get(s))) for s in e.get("instances", [])]
        by_baseline += sum(s.split(" ")[0] in judged_at for s in e.get("instances", []))
        dated[cid] += [(s, row_date(root, s, prs)) for s in e.get("non_round_instances", [])]
    if instances:
        for cid, rows in dated.items():
            for s, t in rows:
                print(f"INSTANCE {cid} {s} {_iso(t)}")
    linked = rule_links(led)
    rules = _git(root, "ls-tree", "--name-only", ref, RULES_DIR + "/").split()
    rules += [f for f in RULE_FILES if _git(root, "cat-file", "-e", f"{ref}:{f}", check=False) is not None]
    for r in sorted(set(rules) | set(linked)):
        t, first = rule_date(root, ref, r)
        head = f"RULE {r} added {_iso(t)}" + (f" as {first}" if first != r else "")
        if r not in linked:
            print(f"{head} unread")
            continue
        rows = [x for cid in linked[r] for x in dated[cid]]
        after = sum(1 for _, x in rows if x is not None and t is not None and x > t)
        undated = sum(1 for _, x in rows if x is None or t is None)
        print(f"{head} classes {','.join(linked[r])}: before {len(rows) - after - undated} after {after} undated {undated}")
    every = [t for rows in dated.values() for _, t in rows]
    print(f"fold_ledger yield at {_git(root, 'rev-parse', '--short=12', ref).strip()}: {len(set(rules) | set(linked))} rule(s), "
          f"{len(linked)} linked; {len(every)} instance(s), {sum(t is not None for t in every)} dated ({by_baseline} by a round baseline), {every.count(None)} undated")
    return 0


def fold(root, rnd, dry=False):
    d = os.path.join(root, f"dev/audit/rounds/round{rnd}")
    jp = os.path.join(d, "JUDGE.json")
    lp = os.path.join(root, LEDGER)
    raw = open(lp).read()
    led = json.loads(raw)
    j = json.load(open(jp))
    if int(j.get("round", -1)) != rnd:
        raise SystemExit(f"REFUSE: {jp} is round {j.get('round')}, not {rnd}")
    private = owner_only_records(root, led, [jp])
    if private:
        raise SystemExit("REFUSE: " + "; ".join(private) + " (nothing written)")
    surv = [v for v in j.get("verdicts", []) if v.get("verdict") in SURVIVES]
    new = {}
    for v in surv:
        c = v.get("class")
        if not c:
            raise SystemExit(f"REFUSE: survivor {v['id']} has no class")
        if c in classes(led) or c in new:
            if c in new:
                new[c].append(v)
            continue
        new[c] = [v]
    for c, vs in new.items():
        got = {k: next((v[k] for v in vs if str(v.get(k, "")).strip()), "") for k in ("class_mechanism", "nearest", "differs")}
        if not CLASS_ID.match(c):
            raise SystemExit(f"REFUSE: class {c!r} is not in the ledger and is not a well-formed new id (P<n>, I<n> or N-<name>)")
        if not got["nearest"] or not got["differs"]:
            raise SystemExit(f"REFUSE: new class {c} (survivors {[v['id'] for v in vs]}) carries no nearest and differs: "
                             "name the closest existing class and the mechanism difference, or place the finding in it")
        if got["nearest"] not in classes(led):
            raise SystemExit(f"REFUSE: new class {c} names nearest {got['nearest']!r}, which the ledger does not have")
        if not got["class_mechanism"]:
            raise SystemExit(f"REFUSE: new class {c} carries no class_mechanism")
        led[c] = {"kind": vs[0].get("class_kind") or led[got["nearest"]].get("kind", "production"),
                  "mechanism": got["class_mechanism"], "rounds": [], "instances": [], "per_round": {}, "total": 0,
                  "max_per_round": 0, "detector": None, "barrier": None, "status": "open",
                  "nearest_existing": got["nearest"], "mechanism_difference": got["differs"], "minted": f"R{rnd}",
                  "aliases": [], "rca": [], "rules": [], "rca_planned": [], "trigger": {}}
    placed = {}
    for cid, e in classes(led).items():
        for s in e["instances"]:
            placed.setdefault(parse(s), cid)
    added = {}

    def put(cid, inst, kind):
        p = parse(inst)
        if p in placed:
            if placed[p] != cid:
                raise SystemExit(f"REFUSE: {inst} is already in {placed[p]}, and this round puts it in {cid}")
            return
        placed[p] = cid
        led[cid]["instances"].append(inst)
        added.setdefault(cid, {"judged": 0, "beyond_finding": 0})[kind] += 1

    for v in sorted(surv, key=lambda v: v["id"]):
        put(v["class"], f"R{rnd} {v['id']}", "judged")
    for sp in sorted(glob.glob(os.path.join(d, "sweep-*.json"))):
        s = json.load(open(sp))
        cid = s.get("class")
        if cid not in classes(led):
            raise SystemExit(f"REFUSE: {os.path.basename(sp)} sweeps class {cid!r}, which is in no class of the ledger")
        for it in s.get("instance_list", []):
            if not isinstance(it.get("beyond_finding"), bool):
                raise SystemExit(f"REFUSE: {os.path.basename(sp)} seam {it.get('file')}::{it.get('symbol')} has no boolean beyond_finding")
            if it["beyond_finding"]:
                put(cid, f"R{rnd} " + f"sw:{it['file']}::{it['symbol']}".replace(" ", "_"), "beyond_finding")
    settle(led)
    print(f"fold_ledger: round {rnd}: {sum(a['judged'] for a in added.values())} judged survivor(s) and "
          f"{sum(a['beyond_finding'] for a in added.values())} beyond_finding seam(s) folded into {len(added)} class(es)")
    for cid in sorted(added):
        a = added[cid]
        print(f"  {cid}: judged {a['judged']} + beyond_finding {a['beyond_finding']} = N {a['judged'] + a['beyond_finding']} "
              f"(round total {derive(led[cid])['per_round'].get(f'R{rnd}', 0)}){' NEW (nearest ' + led[cid]['nearest_existing'] + ')' if cid in new else ''}")
    if dry:
        return 0
    write_ledger(lp, led)
    if new:
        sp = os.path.join(root, SCHEMA)
        txt = open(sp).read()
        m = re.search(r'("class_guess": \{"enum": )(\[[^\]]*\])', txt)
        ids = json.loads(m.group(2))
        ids = [i for i in ids if i != "new"] + [c for c in new if c not in ids] + ["new"]
        open(sp, "w").write(txt[:m.start(2)] + json.dumps(ids) + txt[m.end(2):])
    sync(root)
    return 0


def _inline(node, defs):
    """The schema with every `{"$ref": "#/definitions/x"}` replaced by x."""
    if isinstance(node, dict):
        if set(node) == {"$ref"}:
            ref = node["$ref"]
            if not ref.startswith("#/definitions/") or ref.split("/")[-1] not in defs:
                raise SystemExit(f"REFUSE: {SCHEMA} has a $ref this inliner cannot follow: {ref!r}")
            return _inline(defs[ref.split("/")[-1]], defs)
        return {k: _inline(v, defs) for k, v in node.items() if k not in ("$schema", "definitions")}
    if isinstance(node, list):
        return [_inline(v, defs) for v in node]
    return node


def _class_enum(schema):
    ids = schema.get("definitions", {}).get("finding", {}).get("properties", {}).get("class_guess", {}).get("enum")
    if not ids:
        raise SystemExit(f"REFUSE: {SCHEMA} has no definitions.finding class_guess enum")
    bad = [i for i in ids if not re.fullmatch(r"[A-Za-z0-9-]+", i)]
    if bad:
        raise SystemExit(f"REFUSE: class ids {bad} carry a character CLASS_GUESS would have to escape")
    return sorted(ids)


def finder_block(schema):
    """The generated lines between the markers, from the parsed schema."""
    return (f"const CLASS_GUESS = /^(({'|'.join(_class_enum(schema))}))$/\n"
            f"const FINDING_REPORT = {json.dumps(_inline(schema, schema.get('definitions', {})), ensure_ascii=False)}\n")


def sync(root):
    """Rewrite audit-find.js's generated block from the schema; 1 when it moved."""
    wp = os.path.join(root, FIND_WORKFLOW)
    src = open(wp).read()
    b, e = src.find(BLOCK_BEGIN), src.find(BLOCK_END)
    if b < 0 or e < b:
        raise SystemExit(f"REFUSE: {FIND_WORKFLOW} has no {BLOCK_BEGIN} .. {BLOCK_END} block to write")
    start = src.index("\n", b) + 1
    body = finder_block(json.load(open(os.path.join(root, SCHEMA))))
    if src[start:e] == body:
        print(f"fold_ledger: {FIND_WORKFLOW} already carries {SCHEMA}")
        return 0
    open(wp, "w").write(src[:start] + body + src[e:])
    print(f"fold_ledger: wrote {FIND_WORKFLOW}'s CLASS_GUESS and FINDING_REPORT from {SCHEMA}")
    return 1


def _plant(root, ledger, judge=None, sweep=None, docs=()):
    os.makedirs(os.path.join(root, RCA_DIR), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.join(root, LEDGER)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.join(root, SCHEMA)), exist_ok=True)
    os.makedirs(os.path.join(root, "dev/audit/rounds/round2"), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.join(root, FIND_WORKFLOW)), exist_ok=True)
    json.dump(ledger, open(os.path.join(root, LEDGER), "w"), indent=2, ensure_ascii=False)
    open(os.path.join(root, SCHEMA), "w").write(PLANT_SCHEMA)
    open(os.path.join(root, FIND_WORKFLOW), "w").write(f"const a = 1\n{BLOCK_BEGIN} -- generated\nconst CLASS_GUESS = /stale/\n{BLOCK_END}\nconst b = 2\n")
    if judge is not None:
        json.dump(judge, open(os.path.join(root, "dev/audit/rounds/round2/JUDGE.json"), "w"))
    if sweep is not None:
        json.dump(sweep, open(os.path.join(root, "dev/audit/rounds/round2/sweep-P1.json"), "w"))
    for dname in docs:
        open(os.path.join(root, RCA_DIR, dname), "w").write("# rca\nCause: x.\nProcess state: (c).\nCountermeasure: refusal.\n")


PLANT_SCHEMA = ('{"type": "object", "required": ["findings"], "properties": {"findings": {"type": "array", "items": {"$ref": "#/definitions/finding"}}},\n'
                ' "definitions": {"finding": {"type": "object", "properties": {"class_guess": {"enum": ["P1", "P2", "new"], "description": "x"}}}}}\n')


def _entry(insts, **kw):
    e = {"kind": "production", "mechanism": "m", "instances": list(insts), "status": "open", "barrier": None, "rca": [],
         "rounds": [], "per_round": {}, "total": 0, "max_per_round": 0, "trigger": {}}
    e.update(kw)
    return e


def _settle(led):
    settle(led)
    return led


def self_test():
    """Each refusal on a planted shape, and the null control that it stays quiet on a clean one."""
    fails = []

    def expect(name, ok):
        print(("ok   " if ok else "FAIL ") + name)
        if not ok:
            fails.append(name)

    def run_check(led, judge=None, docs=()):
        with tempfile.TemporaryDirectory() as t:
            _plant(t, led, judge, docs=docs)
            import io
            import contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = check(t)
            return rc, buf.getvalue()

    briefs = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "dev", "governance", "dimensions", "*.md")))
    expect(f"DIM_OF reads the dimension of every brief's finding id, seat and step ({len(briefs)} briefs), and no near-miss",
           len(briefs) > 1 and all(owner_only_dim(x, {d}) == d for d in briefs for x in (f"{d}-s1-01", f"{d}-s1", f"{d}.M1"))
           and not any(owner_only_dim(x, {"DX0"}) for x in ("DX01-s1-01", "DXO-s1", "xDX0-01")))
    J = {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P1"}, {"id": "D1-02", "verdict": "refuted"}]}
    clean = _settle({"P1": _entry(["R2 D1-01"]), "P2": _entry(["R1 D2-01"]), "_rca": {}, "_unclassified": [], "_excluded": []})
    rc, out = run_check(clean, J)
    expect("null control: a ledger placing its survivor once, with nothing owed, passes", rc == 0 and "0 violation" in out)
    rc, out = run_check(_settle({"P1": _entry([]), "_rca": {}}), J)
    expect("a judge survivor in no class is UNPLACED (a refuted verdict is not one)", rc == 1 and "UNPLACED: R2 D1-01" in out and "D1-02" not in out)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01"]), "P2": _entry(["R2 D1-01"]), "_rca": {}}), J)
    expect("a survivor in two classes is DOUBLE", "DOUBLE: R2 D1-01" in out)
    rc, out = run_check({**clean, "P1": {**clean["P1"], "total": 9}}, J)
    expect("a carried total that the instances do not derive is DRIFT", "DRIFT: P1.total" in out)
    stale = _settle({"P1": _entry(["R2 D1-01"], rca=[]), "_rca": {}})
    stale["P1"]["status"] = "barriered"
    stale["P1"]["barrier"] = "a check"
    rc, out = run_check(stale, J)
    with tempfile.TemporaryDirectory() as t:
        _plant(t, stale, J)
        refresh(t)
        import io
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            rc2 = check(t)
    with tempfile.TemporaryDirectory() as t:
        _plant(t, dict(clean, _status="g\u00e4llt"))
        refresh(t)
        text = open(os.path.join(t, LEDGER)).read()
        expect("refresh ends the register with one newline, as the merge driver writes it (D5-s6-01)",
               text == json.dumps(json.loads(text), indent=2, ensure_ascii=False) + "\n")
    expect("a status moved by a barrier PR leaves the carried trigger stale (DRIFT), and refresh clears it", "DRIFT: P1.trigger.barriered_any" in out and rc2 == 0)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01", "R2 a", "R2 b"]), "_rca": {}}), J)
    expect("three instances in one round with no barrier and no rca is OWED", "OWED: P1" in out)
    owed = _settle({"P1": _entry(["R2 D1-01", "R2 a", "R2 b"], rca=["X"]),
                    "_rca": {"X": {"level": "class", "in_tree_home": f"{RCA_DIR}/X.md",
                                   "process_state": "(c)", "countermeasure": "refusal", "parts_missing": []}}})
    rc, out = run_check(owed, J, docs=("X.md",))
    expect("an rca whose document is in the rca directory answers it", rc == 0)
    rc, out = run_check(owed, J)
    expect("the same rca with its document missing is DANGLING and the class OWED", "DANGLING: _rca[X]" in out and "OWED: P1" in out)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01", "R2 a", "R2 b"], barrier="a check"), "_rca": {}}), J)
    expect("a barrier answers it", rc == 0)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01", "R1 a", "R3 b"]), "_rca": {}}), J)
    expect("three over three consecutive rounds (1,1,1) met the cross-round arm", "cross_round" in out and "OWED: P1" in out)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01", "R1 a", "R5 b"]), "_rca": {}}), J)
    expect("null control: three instances spread over rounds 1, 2 and 5 meet neither arm", rc == 0)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01", "R4 a", "R6 b", "R8 c", "R9 d"]), "_rca": {}}), J)
    expect("five instances in an open class meet the total arm", "OWED: P1" in out)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01", "R4 a", "R6 b", "R8 c", "R9 d"], status="barriered"), "_rca": {}}), J)
    expect("a barriered class is owed from its first instance (barrier_any)", "OWED: P1" in out)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01"], rca=["Y"]), "_rca": {}}), J)
    expect("a cited rca that _rca does not index is UNKNOWN-RCA", "UNKNOWN-RCA: P1 cites Y" in out)
    noreason = _settle({"P1": _entry([]), "_rca": {}, "_unclassified": [{"round": "R2", "finding_id": "D1-01", "reason": ""}]})
    rc, out = run_check(noreason, J)
    expect("a survivor placed in _unclassified with no reason is UNPLACED", "UNPLACED: R2 D1-01" in out)
    withreason = _settle({"P1": _entry([]), "_rca": {}, "_unclassified": [{"round": "R2", "finding_id": "D1-01", "reason": "fits no class"}]})
    rc, out = run_check(withreason, J)
    expect("null control: the same placement with a reason counts as placed", rc == 0)
    outside = _settle({"P1": _entry(["R2 D1-01"], rca=["Z"]),
                       "_rca": {"Z": {"level": "class", "in_tree_home": "tools/audit/elsewhere.md",
                                      "process_state": "(c)", "countermeasure": "refusal", "parts_missing": []}}})
    with tempfile.TemporaryDirectory() as t:
        _plant(t, outside, J)
        os.makedirs(os.path.join(t, "tools/audit"), exist_ok=True)
        open(os.path.join(t, "tools/audit/elsewhere.md"), "w").write("# not an rca\n")
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            check(t)
    expect("an in_tree_home that is an existing file outside the rca directory is DANGLING", "DANGLING: _rca[Z]" in buf.getvalue())
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01", "bad"]), "_rca": {}}), J)
    expect("an instance that is not R<n> <id> is UNPARSED", "UNPARSED: P1" in out)
    twin = _settle({"P1": _entry(["R2 D1-01"], nearest_existing="P2", minted="R2"), "P3": _entry(["R2 a", "R2 b"], nearest_existing="P2", minted="R2"),
                    "P2": _entry([]), "_rca": {}})
    rc, out = run_check(twin, J)
    expect("two ids minted in one round with one nearest are counted as one: 1 + 2 meets the trigger, in each", "OWED: P1" in out and "OWED: P3" in out)
    rc, out = run_check(_settle({"P1": _entry(["R2 D1-01"], nearest_existing="P2", minted="R2"), "P3": _entry(["R2 a", "R2 b"], nearest_existing="P1", minted="R2"),
                                 "P2": _entry([]), "_rca": {}}), J)
    expect("null control: different nearest classes are separate", rc == 0)

    # MISSING-PATH: a barrier token under a tracked top-level directory resolves
    # or is refused; a slash-and-dot PR label and a ref are not paths (null controls).
    def run_tree(led, files=()):
        with tempfile.TemporaryDirectory() as t:
            _plant(t, led, J)
            for rel, body in files:
                os.makedirs(os.path.dirname(os.path.join(t, rel)), exist_ok=True)
                open(os.path.join(t, rel), "w").write(body)
            import io
            import contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = check(t)
            return rc, buf.getvalue()
    gone = _settle({"P1": _entry(["R2 D1-01"], barrier="run tests/gone.py (F3.1/F3.2, handoff/r9-rca-p1@0ade2456)",
                                 detector="node tests/here.mjs:12", status="detector"), "_rca": {}})
    rc, out = run_tree(gone, [("tests/here.mjs", "//\n")])
    expect("a barrier citing a path absent at the root is MISSING-PATH", "MISSING-PATH: P1.barrier cites tests/gone.py" in out)
    rc, out = run_tree(gone, [("tests/here.mjs", "//\n"), ("tests/gone.py", "#\n")])
    expect("null control: present paths pass, and F3.1/F3.2 and handoff/r9-rca-p1@0ade2456 are not path-shaped",
           rc == 0 and "MISSING-PATH" not in out)
    rc, out = run_tree(gone, [("tests/gone.py", "#\n")])
    expect("a detector path is resolved the same way, its :line suffix dropped", "MISSING-PATH: P1.detector cites tests/here.mjs" in out)
    # UNCONTROLLED: a detector program under dev/audit/ proves itself; the stub is the null.
    stub = "dev/audit/stub.py"
    cites = _settle({"P1": _entry(["R2 D1-01"], status="detector", detector=f"python3 -I {stub} since <iso>"), "_rca": {}})

    def says(planted, null, rc=0):
        return (f"import sys\nif sys.argv[1:] == ['--self-test']:\n    print('RESULT self_test planted={planted} null={null}')\n"
                f"    sys.exit({rc})\n")

    rc, out = run_tree(cites, [(stub, says(1, 0))])
    expect("null control: a detector whose --self-test finds its plant and nothing on its null passes", rc == 0 and "0 violation" in out)
    for what, body in (("gutted: it prints nothing and exits 0", ""), ("planted=0", says(0, 0)), ("null=1", says(1, 1)),
                       ("rc 1", says(1, 0, 1))):
        rc, out = run_tree(cites, [(stub, body)])
        expect(f"a detector {what} is UNCONTROLLED, by class and program",
               rc == 1 and f"UNCONTROLLED: P1.detector cites {stub}" in out and "1 violation" in out)
    global SELF_TEST_TIMEOUT_S
    real, SELF_TEST_TIMEOUT_S = SELF_TEST_TIMEOUT_S, 0.5
    try:
        rc, out = run_tree(cites, [(stub, "import time\ntime.sleep(5)\n" + says(1, 0))])
    finally:
        SELF_TEST_TIMEOUT_S = real
    expect("a --self-test over the time limit is UNCONTROLLED, however it would have ended",
           rc == 1 and "UNCONTROLLED: P1.detector" in out and "ran over" in out)
    two = says(1, 0).replace("    sys.exit(0)", "    print('RESULT self_test planted=0 null=3')\n    sys.exit(0)")
    rc, out = run_tree(cites, [(stub, two)])
    expect("a detector printing two RESULT self_test lines is UNCONTROLLED", rc == 1 and f"UNCONTROLLED: P1.detector cites {stub}" in out)

    def naming(form):
        return _settle({"P1": _entry(["R2 D1-01"], status="detector", detector=f"python3 {form} since <iso>"), "_rca": {}})

    for form in (f"./{stub}", f"$PWD/{stub}", f"--tool={stub}"):
        rc, out = run_tree(naming(form), [(stub, "")])
        expect(f"a dead detector named as {form} is UNCONTROLLED", rc == 1 and f"UNCONTROLLED: P1.detector cites {stub}" in out)
        rc, out = run_tree(naming(form))
        expect(f"an absent detector named as {form} is UNCONTROLLED", rc == 1 and f"UNCONTROLLED: P1.detector cites {stub}" in out)
    rc, out = run_tree(naming(stub))
    expect("an absent detector in its plain form is MISSING-PATH, said once", "MISSING-PATH" in out and "UNCONTROLLED" not in out)
    rc, out = run_tree(naming(f"./tests/dead.py {stub}c my{stub}"), [("tests/dead.py", ""), (stub + "c", "")])
    expect("null control: a .py outside dev/audit/, a .pyc and another tree's name are not run", "UNCONTROLLED" not in out)
    # STATUS: the status and the fields it claims agree.
    for what, kw in (("open with a detector", {"status": "open", "detector": "a command"}),
                     ("detector without one", {"status": "detector"}),
                     ("barriered without a barrier", {"status": "barriered", "detector": "a command"}),
                     ("an undefined status", {"status": "closed"})):
        rc, out = run_tree(_settle({"P1": _entry(["R2 D1-01"], **kw), "_rca": {}}))
        expect(f"{what} is refused as STATUS", rc == 1 and "STATUS: P1" in out)
    rc, out = run_tree(_settle({"P1": _entry(["R2 D1-01"], status="prototype-only"), "_rca": {}}))
    expect("null control: prototype-only with no detector is a defined status", rc == 0 and "STATUS" not in out)
    # UNRECORDED-BARRIER: an rca on record, a null barrier and a tests/ arm naming the class.
    doc = {"X": {"level": "class", "in_tree_home": f"{RCA_DIR}/X.md",
                 "process_state": "(c)", "countermeasure": "refusal", "parts_missing": []}}
    doc_md = "# rca\nCause: x.\nProcess state: (c).\nCountermeasure: refusal.\n"
    arm = ("tests/entities.py", "R.check('N-log-flood barrier: every site latched', ok)\n")
    unrec = _settle({"N-log-flood": _entry(["R2 D1-01"], rca=["X"]), "N-order-coupling": _entry(["R2 a"]), "_rca": doc})
    rc, out = run_tree(unrec, [arm, (f"{RCA_DIR}/X.md", doc_md)])
    expect("a class whose rca is in the tree, with a null barrier while a tests/ arm names it, is UNRECORDED-BARRIER",
           "UNRECORDED-BARRIER: N-log-flood" in out and "N-order-coupling" not in out)
    named = _settle({"N-log-flood": _entry(["R2 D1-01"], rca=["X"], barrier="tests/entities.py 'N-log-flood barrier'"),
                     "N-order-coupling": _entry(["R2 a"]), "_rca": doc})
    rc, out = run_tree(named, [arm, (f"{RCA_DIR}/X.md", doc_md)])
    expect("null control: the arm named as its barrier passes, and a class with no rca and no arm stays unflagged", rc == 0)
    refused = _settle({"N-log-flood": _entry(["R2 D1-01"], rca=["X"], barrier_refusal="the arm pins instances only"), "_rca": doc})
    rc, out = run_tree(refused, [arm, (f"{RCA_DIR}/X.md", doc_md)])
    expect("and a recorded barrier_refusal answers it", rc == 0)
    rc, out = run_tree(unrec, [("tests/entities.py", "R.check('N-log-flooding is another word', ok)\n"), (f"{RCA_DIR}/X.md", doc_md)])
    expect("null control: a longer id containing the class id is not the class", "UNRECORDED-BARRIER" not in out)

    def run_fold(led, judge, sweep=None, rnd=2):
        with tempfile.TemporaryDirectory() as t:
            _plant(t, led, judge, sweep)
            try:
                import io
                import contextlib
                with contextlib.redirect_stdout(io.StringIO()):
                    fold(t, rnd)
                return None, json.load(open(os.path.join(t, LEDGER))), open(os.path.join(t, SCHEMA)).read(), open(os.path.join(t, LEDGER)).read()
            except SystemExit as e:
                return str(e), None, None, None
            except Exception as e:  # a crash is not a refusal: the expectation below fails on it
                return f"CRASH {e!r}", None, None, None

    base = _settle({"P1": _entry([]), "P2": _entry(["R1 D2-01"]), "_rca": {}})
    jv = {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P1"}, {"id": "D1-02", "verdict": "weakened", "class": "P1"},
                                  {"id": "D1-03", "verdict": "refuted", "class": "P1"}]}
    sw = {"class": "P1", "instance_list": [{"file": "a.py", "symbol": "f", "beyond_finding": True}, {"file": "b.py", "symbol": "g", "beyond_finding": False}]}
    err, led, _, raw = run_fold(base, jv, sw)
    expect("fold appends each survivor and each beyond_finding seam, and not a refuted verdict or a judged-site seam",
           err is None and led["P1"]["instances"] == ["R2 D1-01", "R2 D1-02", "R2 sw:a.py::f"] and led["P1"]["total"] == 3 and led["P1"]["per_round"] == {"R2": 3})
    expect("fold ends the register with one newline (D5-s6-01)", bool(raw) and raw.endswith("}\n"))
    expect("and recomputes the trigger it feeds: P1 now has three in round 2", led and led["P1"]["trigger"]["per_round"] is True)
    with tempfile.TemporaryDirectory() as t:
        _plant(t, base, jv, sw)
        import io
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            fold(t, 2)
            a = open(os.path.join(t, LEDGER)).read()
            fold(t, 2)
            b = open(os.path.join(t, LEDGER)).read()
    expect("folding the same round twice changes nothing (idempotent, byte for byte)", a == b)
    err, *_ = run_fold(base, {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P7"}]})
    expect("a survivor whose class the ledger lacks, with no nearest and differs, is refused", err and "no nearest and differs" in err)
    err, *_ = run_fold(base, {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P7", "class_mechanism": "m", "nearest": "P2"}]})
    expect("nearest without differs is refused", err and "no nearest and differs" in err)
    err, *_ = run_fold(base, {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P7", "class_mechanism": "m", "nearest": "P99", "differs": "d"}]})
    expect("a nearest the ledger does not have is refused", err and "P99" in err)
    err, *_ = run_fold(base, {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "site-7", "class_mechanism": "m", "nearest": "P2", "differs": "d"}]})
    expect("an id that is not P<n>, I<n> or N-<name> is refused", err and "well-formed" in err)
    err, led, schema, _ = run_fold(base, {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P7", "class_mechanism": "m7", "nearest": "P2", "differs": "d"}]})
    expect("a new class with nearest and differs is minted, marked, and lands in the schema enum before 'new'",
           err is None and led["P7"]["nearest_existing"] == "P2" and led["P7"]["minted"] == "R2" and '"P7", "new"' in schema)
    expect("a minted class names no rule yet: its rules list is empty, a value yield reads", err is None and led["P7"]["rules"] == [])
    err, *_ = run_fold(base, {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified"}]})
    expect("a survivor with no class is refused", err and "has no class" in err)
    err, *_ = run_fold(base, jv, {"class": "P1", "instance_list": [{"file": "a.py", "symbol": "f"}]})
    expect("a sweep seam with no boolean beyond_finding is refused (the unit of count is a field, not a phrase)", err and "beyond_finding" in err)
    err, *_ = run_fold(_settle({"P1": _entry([]), "P2": _entry(["R2 D1-01"]), "_rca": {}}), jv)
    expect("a survivor already in another class is refused", err and "already in P2" in err)

    # R10-TICK (g, i): the schema's two readers in the find workflow are written by the fold, never by hand.
    def run_sync(led, judge, wf=None):
        with tempfile.TemporaryDirectory() as t:
            _plant(t, led, judge)
            if wf is not None:
                open(os.path.join(t, FIND_WORKFLOW), "w").write(wf)
            import io
            import contextlib
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    fold(t, 2)
                    first = open(os.path.join(t, FIND_WORKFLOW)).read()
                    again = sync(t)
                except SystemExit as e:
                    return str(e), None, None
            return None, first, again

    mint = {"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P7", "class_mechanism": "m7", "nearest": "P2", "differs": "d"}]}
    err, wf, again = run_sync(base, mint)
    expect("a minted class reaches audit-find.js's CLASS_GUESS, the intake's third reader of the enum",
           err is None and "\nconst CLASS_GUESS = /^((P1|P2|P7|new))$/\n" in wf)
    rep = json.loads(wf.split("const FINDING_REPORT = ", 1)[1].split("\n", 1)[0]) if wf and "const FINDING_REPORT = " in wf else {}
    expect("and FINDING_REPORT, the schema with its $ref inlined: the finder's return schema carries the new enum",
           rep.get("properties", {}).get("findings", {}).get("items", {}).get("properties", {}).get("class_guess", {}).get("enum") == ["P1", "P2", "P7", "new"]
           and "definitions" not in rep and "$ref" not in json.dumps(rep))
    expect("the lines outside the block are kept, and a second sync changes nothing (idempotent)",
           wf is not None and wf.startswith("const a = 1\n") and wf.endswith(f"{BLOCK_END}\nconst b = 2\n") and again == 0)
    err, wf, _ = run_sync(base, jv)
    expect("null control: a fold that mints nothing still writes the block from the unchanged enum",
           err is None and "\nconst CLASS_GUESS = /^((P1|P2|new))$/\n" in wf)
    err, *_ = run_sync(base, mint, wf="const a = 1\n")
    expect("a workflow with no generated block is refused, never skipped", err and "no // FINDING-SCHEMA:BEGIN" in err)

    # OWNER-ONLY (row P4 of the owner-only channel). The dimension, the finding number and the
    # nonce are drawn per run: no fixed id of an owner-only dimension sits in this file.
    import contextlib
    import io
    import secrets
    odim, nn, nonce = f"D{200 + secrets.randbelow(700)}", f"{secrets.randbelow(100):02d}", secrets.token_hex(12)

    def owned(flag, dim, verdict="verified", ledger=None, mode="check"):
        """check or fold over a tree whose scopes declare `odim` by `flag` and whose JUDGE.json holds one verdict of `dim`."""
        fid = f"{dim}-s1-{nn}"
        jv = {"round": 2, "verdicts": [{"id": fid, "verdict": verdict, "class": "P1", "note": nonce, "title": nonce}]}
        led = ledger(fid) if ledger else _settle({"P1": _entry([f"R2 {fid}"] if mode == "check" and verdict in SURVIVES else []),
                                                  "_rca": {}, "_unclassified": [], "_excluded": []})
        with tempfile.TemporaryDirectory() as t:
            _plant(t, led, jv)
            os.makedirs(os.path.dirname(os.path.join(t, SCOPES)), exist_ok=True)
            json.dump({"_note": ["x"], "D15": {"seats": {}}, odim: {"seats": {}, **({} if flag is None else {"owner_only": flag})}},
                      open(os.path.join(t, SCOPES), "w"))
            before = open(os.path.join(t, LEDGER)).read()
            buf, err = io.StringIO(), ""
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                try:
                    rc = check(t) if mode == "check" else fold(t, 2)
                except SystemExit as e:
                    rc, err = 1, str(e)
            return rc, buf.getvalue() + err, fid, open(os.path.join(t, LEDGER)).read() != before

    rc, out, fid, _ = owned(True, odim)
    expect("check refuses a judge verdict of an owner-only dimension, naming the file and the dimension and never the id or its text",
           rc == 1 and "OWNER-ONLY: dev/audit/rounds/round2/JUDGE.json holds a verdict of " + odim in out
           and fid not in out and nonce not in out and "UNPLACED" not in out)
    rc, out, fid, _ = owned(True, odim, ledger=lambda f: _settle({"P1": _entry([]), "_rca": {}, "_unclassified": []}))
    expect("...and a survivor of one that no class holds is not listed UNPLACED under its id",
           rc == 1 and "OWNER-ONLY" in out and fid not in out and "UNPLACED" not in out)
    rc, out, fid, _ = owned(True, odim, verdict="refuted")
    expect("...whatever the verdict: a refuted one is a record too", rc == 1 and "OWNER-ONLY" in out and fid not in out)
    rc, out, fid, _ = owned(True, "D15", ledger=lambda f: _settle({"P1": _entry([f"R2 {f}", f"R1 {odim}-{nn}"]), "_rca": {},
                                                                   "_unclassified": [{"round": "R1", "finding_id": f"{odim}-s2-{nn}", "reason": "r"}]}))
    expect("...and a class instance or an _unclassified row of one, by class and by dimension",
           rc == 1 and f"OWNER-ONLY: class P1 holds an instance of {odim}" in out and f"OWNER-ONLY: _unclassified holds a row of {odim}" in out
           and f"{odim}-{nn}" not in out and f"{odim}-s2-{nn}" not in out)
    rc, out, fid, wrote = owned(True, odim, mode="fold")
    expect("fold refuses the round before it writes, by the same line",
           rc == 1 and "REFUSE: OWNER-ONLY:" in out and not wrote and fid not in out and nonce not in out)
    for label, flag in (("removed", None), ("false", False)):
        rc, out, fid, _ = owned(flag, odim)
        expect(f"null control: the same record with the flag {label} passes check", rc == 0 and "OWNER-ONLY" not in out and "0 violation" in out)
    rc, out, fid, _ = owned(True, "D15")
    rc2, out2, fid2, wrote2 = owned(True, "D15", mode="fold")
    expect("null control: a D15 record beside an owner-only dimension passes check, and fold writes it",
           rc == 0 and "0 violation" in out and rc2 == 0 and wrote2 and "OWNER-ONLY" not in out2)
    # RCA-SHAPE (#4637): defect-root-cause.md owes cause, lettered state (a)-(d), and countermeasure/refusal.
    ok_doc = "# rca\nCause: x.\nProcess state: (c).\nCountermeasure: refusal.\n"
    def rca_case(entry, doc_text=ok_doc):
        led = _settle({"P1": _entry(["R2 D1-01"], rca=["R1"]), "_rca": {"R1": entry}})
        return run_tree(led, [(f"{RCA_DIR}/R1.md", doc_text)] if doc_text is not None else [])
    ok_e = {"level": "class", "in_tree_home": f"{RCA_DIR}/R1.md", "process_state": "(c) followed",
            "countermeasure": "built: check", "parts_missing": []}
    rc, out = rca_case(ok_e)
    expect("RCA-SHAPE null control: lettered process_state, countermeasure and matching doc pass",
           rc == 0 and "RCA-SHAPE" not in out)
    for label, bad_e in (
            ("blank process_state", {**ok_e, "process_state": ""}),
            ("unlettered process_state", {**ok_e, "process_state": "unlettered"}),
            ("see-doc process_state", {**ok_e, "process_state": "see doc"}),
            ("range (a)-(d) process_state", {**ok_e, "process_state": "(a)-(d)"}),
            ("wrong key 'state' in parts_missing", {**ok_e, "process_state": "zzz", "parts_missing": ["state"]}),
            ("missing countermeasure", {**ok_e, "countermeasure": None})):
        rc, out = rca_case(bad_e)
        expect(f"RCA-SHAPE refuses {label}", rc == 1 and "RCA-SHAPE: _rca[R1]" in out)
    rc, out = rca_case({**ok_e, "process_state": None, "parts_missing": ["process_state"]})
    expect("RCA-SHAPE null control: null process_state declared in parts_missing passes",
           rc == 0 and "RCA-SHAPE" not in out)
    rc, out = rca_case({**ok_e, "countermeasure": None, "parts_missing": ["countermeasure_or_refusal"]})
    expect("RCA-SHAPE null control: null countermeasure declared in parts_missing passes",
           rc == 0 and "RCA-SHAPE" not in out)
    rc, out = rca_case({**ok_e, "process_state": "C-A (c): x; C-B (d): y"},
                       "# rca\nCause: x.\nProcess state: (c) and (d).\nCountermeasure: built.\n")
    expect("RCA-SHAPE null control: multi-cause lettered states matching doc pass",
           rc == 0 and "RCA-SHAPE" not in out)
    rc, out = rca_case(ok_e, "# rca\nCause: x.\nCountermeasure: refusal.\n")
    expect("RCA-SHAPE refuses an in_tree_home doc stripped of the _rca entry's lettered state",
           rc == 1 and "RCA-SHAPE: _rca[R1]" in out and "(c)" in out)
    rc, out = rca_case({**ok_e, "process_state": None, "parts_missing": ["process_state"]}, "# rca\n")
    expect("RCA-SHAPE refuses a truncated in_tree_home doc lacking cause/countermeasure",
           rc == 1 and "RCA-SHAPE: _rca[R1]" in out)
    # one planted document per guard: a document lacking both parts lets either guard mask the other
    rc, out = rca_case(ok_e, "# rca\nProcess state: (c).\nCountermeasure: refusal.\n")
    expect("RCA-SHAPE refuses an in_tree_home doc that names no cause",
           rc == 1 and "names no cause" in out and "names no countermeasure" not in out)
    rc, out = rca_case(ok_e, "# rca\nCause: x.\nProcess state: (c).\n")
    expect("RCA-SHAPE refuses an in_tree_home doc that names no countermeasure or refusal",
           rc == 1 and "names no countermeasure or refusal" in out and "names no cause" not in out)
    _self_test_yield(expect)
    return 1 if fails else 0


def _self_test_yield(expect):
    """`yield` over a planted history: the dates it derives, each row, and its null controls."""
    import contextlib
    import datetime
    import io
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_init
    body = lambda word: "".join(f"{word} line {i}\n" for i in range(40))
    day = lambda n: f"2026-01-{n:02d}T00:00:00Z"
    stamp = lambda n: int(datetime.datetime(2026, 1, n, tzinfo=datetime.timezone.utc).timestamp())
    with tempfile.TemporaryDirectory() as t:
        env = throwaway_git_init(t, "-q", "-b", "main")

        def g(*a, d=None):
            e = {**env, **({"GIT_COMMITTER_DATE": d, "GIT_AUTHOR_DATE": d} if d else {})}
            return subprocess.run(["git", "-C", t, *a], capture_output=True, text=True, check=True, env=e).stdout.strip()

        def put(rel, text):
            os.makedirs(os.path.dirname(os.path.join(t, rel)) or t, exist_ok=True)
            open(os.path.join(t, rel), "w").write(text)

        def commit(msg, d):
            g("add", "-A")
            g("commit", "-q", "-m", msg, d=d)
            return g("rev-parse", "HEAD")

        def ledger(path, **cls):
            put(path, json.dumps({**cls, "_rca": {}}, indent=2))

        R = RULES_DIR
        old = "first/ledger.json"
        # day 1: the rule under another directory, the copy decoy's source, the ledger at its first path.
        put("notes/rule.md", body("rule"))
        put("old/twin-src.md", body("twin"))
        put("CLAUDE.md", body("claude"))
        ledger(old, C=_entry([]), Q=_entry(["R9 Q-1"]))
        commit("day 1", day(1))
        # day 2 on a side branch, merged on day 3: the instance lands on the first parent at the merge.
        g("checkout", "-q", "-b", "side")
        ledger(old, C=_entry(["R9 X-1"]), Q=_entry(["R9 Q-1"]))
        side = commit("X-1 on the side branch (#8)", day(2))
        g("checkout", "-q", "main")
        g("merge", "-q", "--no-ff", "-m", "Merge pull request #1 from x/side", "side", d=day(3))
        # day 4: the ledger moves to its present path, byte for byte.
        os.makedirs(os.path.join(t, os.path.dirname(LEDGER)))
        g("mv", old, LEDGER)
        commit("move the ledger", day(4))
        # day 5: the rule moves into the rules directory; a copy of a file that stays, and two fresh rules, are added.
        os.makedirs(os.path.join(t, R))
        g("mv", "notes/rule.md", f"{R}/rule.md")
        put(f"{R}/twin.md", body("twin"))
        put(f"{R}/late.md", body("late"))
        put(f"{R}/unlinked.md", body("unlinked"))
        links = dict(rules=[f"{R}/rule.md", f"{R}/twin.md", f"{R}/late.md"])
        ledger(LEDGER, C=_entry(["R9 X-1"], **links), Q=_entry(["R9 Q-1"]))
        d5 = commit("move the rule", day(5))
        # day 6: a second instance, two non-round rows (one by SHA, one with none) and a rule added with them.
        put(f"{R}/same.md", body("same"))
        links["rules"].append(f"{R}/same.md")
        ledger(LEDGER, C=_entry(["R9 X-1", "R9 X-2"], non_round_instances=[f"{side[:9]} a red", "#12 no sha", "deadbeef0 gone"], **links),
               Q=_entry(["R9 Q-1"]))
        commit('Revert "Merge pull request #9 from x/y"', day(6))
        # day 7: a rule linked to a class whose only instance is older than it.
        put(f"{R}/quiet.md", body("quiet"))
        g("tag", "v1.0.0", side)
        g("branch", "v1.0.1", side)
        ledger(LEDGER, C=_entry(["R9 X-1", "R9 X-2", "R5 X-3"], non_round_instances=[f"{side[:9]} a red", "#12 no sha", "deadbeef0 gone"], **links),
               Q=_entry(["R9 Q-1"], rules=[f"{R}/quiet.md"]))
        commit("quiet names #3 and (#4) inside (#7)", day(7))

        def run(*argv, root=t):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:
                    rc = main(["yield", "--root", root, *argv])
                except SystemExit as exc:
                    rc = exc.code
            return rc, buf.getvalue()

        rc, out = run("--ref", d5)
        expect("yield: an instance recorded after the rule's first add under another directory reads after 1 "
               "(the add at the rule's present path, day 5, would read before 1)",
               rc == 0 and f"RULE {R}/rule.md added {day(1)} as notes/rule.md classes C: before 0 after 1 undated 0\n" in out)
        rc, out = run("--instances")
        rows = dict(l[5:].split(" added ", 1) for l in out.splitlines() if l.startswith("RULE "))
        expect("yield: an instance is dated at the first-parent commit that first holds it: the merge (day 3), "
               "never the side commit (day 2), and through the ledger's own move",
               f"INSTANCE C R9 X-1 {day(3)}\n" in out and f"INSTANCE C R9 X-2 {day(6)}\n" in out
               and f"INSTANCE C R5 X-3 {day(7)}\n" in out
               and f"INSTANCE Q R9 Q-1 {day(1)}\n" in out)
        expect("yield: a non-round row is dated by its own SHA's commit; one naming no commit, or a SHA the repository "
               "lacks, is undated, never dropped and never a refusal",
               f"INSTANCE C {side[:9]} a red {day(2)}\n" in out and "INSTANCE C #12 no sha undated\n" in out
               and "INSTANCE C deadbeef0 gone undated\n" in out)
        expect("yield: a path the history never added has no date", rule_date(t, "HEAD", "no/such.md") == (None, "no/such.md"))
        expect("yield: every instance at or before the rule's add is before, each later one after",
               rows.get(f"{R}/rule.md") == f"{day(1)} as notes/rule.md classes C: before 0 after 4 undated 2"
               and rows.get(f"{R}/late.md") == f"{day(5)} classes C: before 2 after 2 undated 2")
        expect("yield: a rule copied from a file that stays is dated at that file's add (a design choice: the rules "
               "directory was itself copied), and the row names the path the date came from",
               rows.get(f"{R}/twin.md") == f"{day(1)} as old/twin-src.md classes C: before 0 after 4 undated 2")
        expect("yield: an instance recorded in the commit that adds the rule is before it",
               rows.get(f"{R}/same.md") == f"{day(6)} classes C: before 3 after 1 undated 2")
        expect("yield, the null control: a linked rule with no later instance reads after 0",
               rows.get(f"{R}/quiet.md") == f"{day(7)} classes Q: before 1 after 0 undated 0")
        expect("yield: a rule no class names reads unread, never 0; CLAUDE.md is a rule row, an absent AGENTS.md is none",
               rows.get(f"{R}/unlinked.md") == f"{day(5)} unread" and rows.get("CLAUDE.md") == f"{day(1)} unread"
               and "AGENTS.md" not in rows and len(rows) == 7)
        expect("yield: the closing line counts the rules, the linked ones and the instances it dated",
               out.rstrip().endswith("7 rule(s), 5 linked; 7 instance(s), 5 dated (0 by a round baseline), 2 undated"))
        rc, out = run(root=os.path.join(t, "nowhere"))
        expect("yield outside a repository refuses", rc not in (0, None) and "RULE" not in out)
        with tempfile.TemporaryDirectory() as c:
            throwaway_git_clone(f"file://{t}", c, "-q", "--depth", "1")
            rc, out = run(root=c)
            expect("yield on a shallow clone refuses, never a date read off a truncated history",
                   "shallow" in str(rc) and "RULE" not in out)
        src = merged_prs(t, "HEAD")
        expect("yield: a non-round row is dated by the pull request or the release tag it leads with, never by an issue number, "
               "a number inside a subject, a side branch's or a revert's, a longer number or word, or a branch named like a tag",
               [row_date(t, x, src) == want for x, want in (
                   ("#1 a red", stamp(3)), ("#7: a squash", stamp(7)), ("v1.0.0 bug 2", stamp(2)), (f"{side[:9]} a red", stamp(2)),
                   ("#3 x", None), ("#4 x", None), ("#12 x", None), ("#77 x", None), ("#7a x", None), ("#8 x", None), ("#9 x", None), ("v1.0.1 x", None), ("v1.0.0.1 x", None),
                   ("see #1", None), ("H1 x", None), ("", None))] == [True] * 16)
        # day 8: round 5's baseline is day 1's commit, round 9 declares none.
        d1 = g("rev-list", "--max-parents=0", "HEAD")
        led = json.load(open(os.path.join(t, LEDGER)))

        def rounds(entry, d=None):
            put(LEDGER, json.dumps({**led, "_round_baselines": entry}, indent=2))
            return commit("baselines", d) if d else None

        base8 = rounds({"_note": "n", "R5": d1}, day(8))
        rc, out = run("--instances")
        rows = dict(l[5:].split(" added ", 1) for l in out.splitlines() if l.startswith("RULE "))
        expect("yield: an instance of a round with a recorded baseline is dated by that commit, not by the ledger's back-fill (day 7), "
               "so it counts before a rule added between the two",
               f"INSTANCE C R5 X-3 {day(1)}\n" in out and rows.get(f"{R}/late.md") == f"{day(5)} classes C: before 3 after 1 undated 2"
               and "5 dated (1 by a round baseline), 2 undated" in out)
        expect("yield, the null control: a round with no recorded baseline keeps the ledger's date",
               f"INSTANCE C R9 X-1 {day(3)}\n" in out and f"INSTANCE C R9 X-2 {day(6)}\n" in out)
        rounds({"R5": side}, day(9))
        rc, out = run("--instances")
        expect("yield: a baseline is a commit the ref holds, on a side branch too", f"INSTANCE C R5 X-3 {day(2)}\n" in out)
        g("checkout", "-q", "--orphan", "elsewhere")
        stray = commit("unreachable", day(1))
        g("checkout", "-q", "main")
        for label, bad in (("the ref does not reach", stray), ("the repository lacks", "0" * 39 + "1")):
            rounds({"R5": bad}, day(10))
            rc, out = run()
            expect(f"yield: a recorded baseline {label} refuses, never the ledger's date in its place",
                   "R5" in str(rc) and "RULE" not in out)

        def checked(**extra):
            put(LEDGER, json.dumps({**json.loads(json.dumps(led)), **extra}, indent=2))
            refresh(t)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = check(t)
            return rc, buf.getvalue()

        reasons = {"CLAUDE.md": "an index", f"{R}/unlinked.md": "bars no recorded class"}
        rc, out = checked(_unlinked_rules=reasons, _round_baselines={"_note": "n", "R5": base8})
        expect("check: a class's rules that are files at the root pass, with every other rule's reason recorded", rc == 0 and "0 violation" in out)
        rc, out = checked(_unlinked_rules={"CLAUDE.md": "an index"})
        expect("check: a rule no class names and no reason covers is UNLINKED-RULE, and only that one",
               rc == 1 and f"UNLINKED-RULE: {R}/unlinked.md" in out and "1 violation" in out)
        rc, out = checked(_unlinked_rules={**reasons, "CLAUDE.md": " "})
        expect("check: a blank reason is none", rc == 1 and "UNLINKED-RULE: CLAUDE.md" in out and "1 violation" in out)
        rc, out = checked(_unlinked_rules={**reasons, f"{R}/rule.md": "stale"})
        expect("check: a rule both linked and given a reason for no link is UNLINKED-RULE",
               rc == 1 and f"UNLINKED-RULE: {R}/rule.md" in out and "class C names it" in out and "1 violation" in out)
        rc, out = checked(_unlinked_rules={**reasons, f"{R}/gone.md": "stale"})
        expect("check: a reason for a rule that is no file at the root is MISSING-PATH",
               rc == 1 and f"MISSING-PATH: _unlinked_rules cites {R}/gone.md" in out and "1 violation" in out)
        for key, val in (("R5", base8[:9]), ("R5", base8 + "0"), ("R5", base8.upper()), ("R5", None), ("R05", base8), ("5", base8), ("R3", base8)):
            rc, out = checked(_unlinked_rules=reasons, _round_baselines={key: val})
            expect(f"check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE ({key}: {str(val)[:9]}, {len(str(val))} characters)",
                   rc == 1 and f"BAD-BASELINE: _round_baselines.{key}" in out and "1 violation" in out)
        os.remove(os.path.join(t, R, "late.md"))
        rc, out = checked(_unlinked_rules=reasons)
        expect("check: a rules entry that is no file at the root is MISSING-PATH",
               rc == 1 and f"MISSING-PATH: C.rules cites {R}/late.md" in out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", nargs="?", choices=("fold", "check", "refresh", "sync", "yield"))
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    ap.add_argument("--round", type=int)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ledger")
    ap.add_argument("--judge", action="append")
    ap.add_argument("--ref", default="HEAD", help="yield: the commit whose ledger, rules and history are read")
    ap.add_argument("--instances", action="store_true", help="yield: also print each instance with its date")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.mode == "check":
        return check(a.root, a.ledger, a.judge)
    if a.mode == "refresh":
        return refresh(a.root)
    if a.mode == "sync":
        sync(a.root)
        return 0
    if a.mode == "yield":
        return rule_yield(a.root, a.ref, a.instances)
    if a.mode == "fold" and a.round:
        return fold(a.root, a.round, a.dry_run)
    ap.error("a mode (fold --round N, check, refresh, sync or yield) or --self-test")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
