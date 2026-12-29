#!/usr/bin/env python3
"""Is a pull request's head ready for a stage: the one decision (R11-INSTR-head-readiness).

Pure: no I/O, no import of merge_train.py. merge_train.py's `Train.readiness`
gathers the facts (the head's and main's tip check runs, the ruleset, the pull
request's live head and merge state, the approval owed) and asks `decide`.

Each concluded red context at the head is classed by `class_red`:
  introduced -- not concluded red at main's tip (a PR_ONLY context, which main
                never carries, included), or a self-test step merge_train.py's
                `introduced_at` finds introduced;
  inherited  -- the same name concluded red in main's tip's latest completed run;
  unread     -- the head's run was cancelled, or main's reading is absent,
                cancelled or unreadable.
Inherited is claimed per context name only: a head adding a failure inside a
context main also fails reads inherited, so row R also asks for the name in the
body's `## Red checks`.

`decide` walks TABLE top-down; the first condition that holds answers, one cell
per stage. Row R ("inherited-named") is waived at `review` and `verdict`
(dev/programme/RULINGS.md, 2026-12-22) without masking unnamed inherited reds,
`unread` reds, `pending` checks, or `approval`; `train` and `merge` refuse.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field

STAGES = ("review", "verdict", "train", "merge")
INTRODUCED, INHERITED, UNREAD = "introduced", "inherited", "unread"
READY, PENDING, NOT_READY = "ready", "pending", "not-ready"
WAIVE = "waive"
#: A head conclusion that reads nothing: the context was stopped, not judged.
UNREAD_HEAD = frozenset({"cancelled"})

#: Self-test-only names excluded from gate readiness on legacy `Status`/`Checks` receipts (P810, P848).
SELFTEST_ONLY_NAMES = frozenset({"governance / instrument-self-tests", "selftest"})
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
RECEIPT_LINE_RE = re.compile(r"^([A-Za-z][A-Za-z0-9 _-]*):\s*(.+?)\s*$")
#: P843 mutation proof requires an explicit anchored case-sensitive PASS token (carry dr-11).
MUTATION_PASS_RE = re.compile(r"^(?:python3?(?:\s+-I)?\s+)?(?:tests/)?mutation_table\.py\s+--base\s+[0-9a-f]{7,40}\s+PASS$")
UNCONFIRMED_MAIN_REASON = "Main SHA origin ancestry is unconfirmed"

#: (condition, {stage: (answer, cause)}). The cause of a pending answer is what
#: it waits on: "checks" (the pending names), "approval", or "claimnotes-conflict"
#: (waits=()). WAIVE continues down TABLE without short-circuiting later rows.
_NR = lambda cause: {s: (NOT_READY, cause) for s in STAGES}  # noqa: E731
TABLE = (
    ("moved", {"review": (NOT_READY, "moved"), "verdict": ("carried", "moved"),
               "train": (NOT_READY, "moved"), "merge": (NOT_READY, "moved")}),
    ("conflict", _NR("conflict")),
    ("conflict-claimnotes", {"review": (PENDING, "claimnotes-conflict"),
                             "verdict": (PENDING, "claimnotes-conflict"),
                             "train": (PENDING, "claimnotes-conflict"),
                             "merge": (NOT_READY, "conflict")}),
    ("introduced", _NR("red-introduced")),
    # R: ruling 2026-12-22 — auto-waived at review/verdict, refusing at train/merge.
    ("inherited-named", {"review": (WAIVE, None), "verdict": (WAIVE, None),
                         "train": (NOT_READY, "red-inherited"), "merge": (NOT_READY, "red-inherited")}),
    ("inherited", _NR("red-inherited")),
    ("unread", _NR("unread")),
    ("pending", {"review": (PENDING, "checks"), "verdict": (READY, None),
                 "train": (PENDING, "checks"), "merge": (PENDING, "checks")}),
    ("approval", {"review": (READY, "approval"), "verdict": (READY, "approval"),
                  "train": (PENDING, "approval"), "merge": (PENDING, "approval")}),
)


@dataclass(frozen=True)
class ReceiptResult:
    state: str  # "pass" | "fail" | "invalid" | "non-gate-only"
    pr: "int | None" = None
    head: str = ""
    main_sha: str = ""
    gate_checks: "tuple[str, ...]" = ()
    selftest_status: str = ""
    mutation_covered: bool = False
    golden_ref: str = ""
    failed_checks: "tuple[str, ...]" = ()
    reason: str = ""


def _split_checks(raw: str) -> "tuple[str, ...]":
    return tuple(c.strip() for c in raw.split(",") if c.strip())


def parse_ci_receipt(
    text: str,
    pr: int,
    expected_head: str,
    *,
    require_mutation: bool = False,
    pr_has_claims: bool = False,
    receipt_main_version: "str | None" = None,
    live_main_version: "str | None" = None,
    main_on_origin: "bool | None" = None,
) -> ReceiptResult:
    """Pure, zero-I/O, non-throwing parser for `CI-RECEIPT.md`.

    Preconditions (`main_on_origin`, `require_mutation`, `pr_has_claims`) may
    downgrade `"pass"` to `"invalid"` only; they never downgrade `"fail"`.
    """
    kv: dict[str, str] = {}
    for line in (text or "").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("## "):
            if kv:
                break
            continue
        m = RECEIPT_LINE_RE.match(line)
        if not m:
            continue
        k = m.group(1).strip().lower()
        if k in kv:
            return ReceiptResult(state="invalid", pr=pr, head=expected_head.lower(),
                                 reason=f"duplicate header: {k}")
        kv[k] = m.group(2).strip()
    pr_val = (kv.get("pr") or "").lstrip("#")
    if pr_val != str(pr):
        return ReceiptResult(state="invalid", pr=pr, head=expected_head.lower(),
                             reason=f"PR mismatch ({pr_val!r} != {pr!r})")
    head_val = (kv.get("head") or "").lower()
    exp_head = (expected_head or "").lower()
    if not HEX40_RE.match(head_val) or head_val != exp_head:
        return ReceiptResult(state="invalid", pr=pr, head=head_val,
                             reason=f"Head mismatch ({head_val!r} != {exp_head!r})")
    main_sha = (kv.get("main") or "").lower()
    if not HEX40_RE.match(main_sha):
        return ReceiptResult(state="invalid", pr=pr, head=head_val,
                             reason=f"Main SHA missing or invalid ({main_sha!r})")
    golden_ref = (kv.get("golden-ref") or main_sha).lower()
    if not HEX40_RE.match(golden_ref):
        return ReceiptResult(state="invalid", pr=pr, head=head_val, main_sha=main_sha,
                             reason=f"Golden-Ref invalid ({golden_ref!r})")
    selftest_status = (kv.get("selftest-status") or "").upper()
    if selftest_status and selftest_status not in ("PASS", "FAIL", "SKIPPED"):
        return ReceiptResult(state="invalid", pr=pr, head=head_val, main_sha=main_sha,
                             golden_ref=golden_ref,
                             reason=f"invalid Selftest-Status ({selftest_status!r})")
    has_new = "gate-status" in kv or "selftest-status" in kv
    if not has_new:
        gate_status = (kv.get("status") or "").upper()
        gate_checks = _split_checks(kv.get("checks") or "")
    else:
        gate_status = (kv.get("gate-status") or "").upper()
        gate_checks = _split_checks(kv.get("gate-checks") or "")
        if gate_status == "PASS" and (kv.get("status") or "").upper() == "FAIL":
            if selftest_status != "FAIL":
                return ReceiptResult(
                    state="fail", pr=pr, head=head_val, main_sha=main_sha,
                    gate_checks=gate_checks, selftest_status=selftest_status,
                    golden_ref=golden_ref,
                    failed_checks=_split_checks(kv.get("failed-checks") or ""),
                    reason="Status: FAIL contradicts Gate-Status: PASS without Selftest-Status: FAIL",
                )
    if gate_checks and all(c in SELFTEST_ONLY_NAMES for c in gate_checks):
        return ReceiptResult(state="non-gate-only", pr=pr, head=head_val,
                             main_sha=main_sha, gate_checks=gate_checks,
                             golden_ref=golden_ref,
                             reason="Checks lists self-test-only entries")
    if gate_status not in ("PASS", "FAIL"):
        return ReceiptResult(state="invalid", pr=pr, head=head_val, main_sha=main_sha,
                             golden_ref=golden_ref,
                             reason=f"invalid Gate-Status ({gate_status!r})")
    if not gate_checks:
        return ReceiptResult(state="invalid", pr=pr, head=head_val, main_sha=main_sha,
                             golden_ref=golden_ref,
                             reason="Gate-Checks header is empty")
    failed_checks = _split_checks(kv.get("failed-checks") or "")
    mut_raw = kv.get("mutation-check") or ""
    mutation_covered = ("tests / mutation" in gate_checks) or bool(MUTATION_PASS_RE.match(mut_raw))
    state = "pass" if gate_status == "PASS" else "fail"
    reason = ""
    if state == "pass":
        if failed_checks:
            state = "invalid"
            reason = f"Gate-Status: PASS contradicts non-empty Failed-Checks ({', '.join(failed_checks)})"
        elif main_on_origin is not True:
            state = "invalid"
            reason = "Main SHA is not an ancestor of origin/main" if main_on_origin is False else UNCONFIRMED_MAIN_REASON
        elif require_mutation and not mutation_covered:
            state = "invalid"
            reason = "custom_components touched without tests / mutation or mutation_table.py --base <sha> PASS"
        elif pr_has_claims:
            rmv = (receipt_main_version or "").strip()
            lmv = (live_main_version or "").strip()
            if not rmv or not lmv or rmv != lmv:
                state = "invalid"
                reason = f"PR carries claims and VERSION changed or unreadable ({rmv!r} vs {lmv!r})"
    return ReceiptResult(
        state=state, pr=pr, head=head_val, main_sha=main_sha,
        gate_checks=gate_checks, selftest_status=selftest_status,
        mutation_covered=mutation_covered, golden_ref=golden_ref,
        failed_checks=failed_checks, reason=reason,
    )


def class_red(name: str, head: str, main: "dict | None", pr_only=()) -> str:
    """The class of <name>, concluded red at the head with conclusion <head>;
    <main> maps a context name to its conclusion in main's tip's latest
    completed run ("green", "red" or "cancelled"), None when unreadable."""
    if head in UNREAD_HEAD:
        return UNREAD
    if name in pr_only:
        return INTRODUCED
    if main is None or name not in main or main[name] not in ("green", "red"):
        return UNREAD
    return INHERITED if main[name] == "red" else INTRODUCED


def named_in(body: str, names) -> frozenset:
    """The names among <names> that <body>'s `## Red checks` section mentions:
    row R's "named in the body" (Facts.named)."""
    m = re.search(r"^## Red checks[ \t]*\n(.*?)(?=^## |\Z)", body or "", re.M | re.S)
    return frozenset(n for n in names if m and n in m.group(1))


@dataclass(frozen=True)
class Facts:
    asked: str
    live: str
    merge_state: str = ""
    required_reds: "dict[str, str]" = field(default_factory=dict)  # name -> class
    other_reds: "dict[str, str]" = field(default_factory=dict)  # non-required, name -> class
    pending: "tuple[str, ...]" = ()  # judged required contexts not concluded
    approval: "str | None" = None  # approval_owed's reason; its reds are not in required_reds
    named: frozenset = frozenset()  # names the body's `## Red checks` answers
    carried: bool = False  # the asked head is carried to the live head (bus carry_head)
    claimnotes_only_dirty: bool = False
    unit_reds: "dict[str, str] | None" = None
    unit_pending: "tuple[str, ...] | None" = None
    ciproxy_state: str = "none"  # "none" | "pass" | "fail" | "invalid" | "non-gate-only"
    ciproxy_ref: "str | None" = None
    ciproxy_head: "str | None" = None
    ciproxy_carried_from: "str | None" = None
    ciproxy_reds: "dict[str, str]" = field(default_factory=dict)
    ciproxy_lane: bool = False
    ciproxy_ignored: bool = False
    red_sources: "dict[str, str]" = field(default_factory=dict)
    notes: "tuple[str, ...]" = ()


@dataclass(frozen=True)
class Answer:
    stage: str
    answer: str
    cause: "str | None"
    waits: "tuple[str, ...]"
    reds: "dict[str, str]"
    ci_source: str = "none"
    reds_detail: "dict[str, dict[str, str]]" = field(default_factory=dict)
    gating_set: str = "ruleset"

    def suffix(self) -> str:
        """The words `classify --stage` appends to its line."""
        reds = " ".join(f"{n}={c}" for n, c in sorted(self.reds.items())) or "none"
        return f"stage: {self.stage} {self.answer} cause: {self.cause or 'none'} reds: {reds}"


def verdict_payload(pr: int, f: Facts, ans: Answer, word: str, exit_code: int) -> dict:
    """Schema-1 JSON verdict emitted by `merge_train.py classify --json`."""
    has_cp = (not f.ciproxy_ignored) and f.ciproxy_state != "none"
    return {
        "schema": 1,
        "pr": pr,
        "asked": f.asked,
        "live": f.live,
        "stage": ans.stage,
        "word": word,
        "answer": ans.answer,
        "cause": ans.cause or "none",
        "exit_code": exit_code,
        "ci_source": ans.ci_source,
        "receipt_ref": f.ciproxy_ref if has_cp else None,
        "receipt_head": f.ciproxy_head if has_cp else None,
        "carried_from": f.ciproxy_carried_from if has_cp else None,
        "waits": list(ans.waits),
        "reds": ans.reds_detail,
        "gating_set": ans.gating_set,
        "notes": list(f.notes),
    }


def _active_sets(f: Facts, stage: str) -> "tuple[dict[str, str], tuple[str, ...], str]":
    if stage in ("review", "verdict") and f.unit_reds is not None:
        pend = f.pending if f.unit_pending is None else f.unit_pending
        return f.unit_reds, pend, "units"
    return f.required_reds, f.pending, "ruleset"


def _build_reds(f: Facts, active_reds: "dict[str, str]", cp_eff: str) -> "tuple[dict[str, str], dict[str, dict[str, str]]]":
    reds = {**f.other_reds, **active_reds}
    detail: dict[str, dict[str, str]] = {}
    for n, c in reds.items():
        detail[n] = {"class": c, "source": f.red_sources.get(n, "github")}
    if cp_eff == "fail":
        cp_items = f.ciproxy_reds or {"ciproxy": INTRODUCED}
        for n, c in cp_items.items():
            if n in detail:
                detail[n] = {"class": INTRODUCED if INTRODUCED in (detail[n]["class"], c) else c, "source": "both"}
                reds[n] = detail[n]["class"]
            else:
                detail[n] = {"class": c, "source": "ciproxy"}
                reds[n] = c
    return reds, detail


def _holds(cond: str, f: Facts, active_reds: "dict[str, str]", active_pending: "tuple[str, ...]",
           cp_eff: str, waive_named: bool) -> bool:
    req = active_reds.values()
    if cond == "moved":
        return f.asked != f.live
    if cond == "conflict":
        return f.merge_state == "DIRTY" and not f.claimnotes_only_dirty
    if cond == "conflict-claimnotes":
        return f.merge_state == "DIRTY" and f.claimnotes_only_dirty
    if cond == "introduced":
        return INTRODUCED in req or cp_eff == "fail"
    if cond == "inherited-named":
        return any(c == INHERITED and n in f.named for n, c in active_reds.items())
    if cond == "inherited":
        if waive_named:
            return any(c == INHERITED and n not in f.named for n, c in active_reds.items())
        return INHERITED in req
    if cond == "unread":
        return UNREAD in req
    if cond == "pending":
        return bool(active_pending)
    if cond == "approval":
        return bool(f.approval)
    raise KeyError(cond)


def _ci_source(cond: "str | None", answer: str, cause: "str | None",
               active_reds: "dict[str, str]", active_pending: "tuple[str, ...]",
               cp_eff: str, f: Facts, waived_named: bool) -> str:
    gh_has_red = (any(c != INHERITED or n not in f.named for n, c in active_reds.items())
                  if waived_named else bool(active_reds))
    gh_green = not active_pending and not gh_has_red
    if cond == "introduced":
        gh_intro = INTRODUCED in active_reds.values()
        cp_fail = cp_eff == "fail"
        return "both" if (gh_intro and cp_fail) else "ciproxy" if cp_fail else "github"
    if answer == READY and cause in (None, "approval"):
        if cp_eff == "pass" and gh_green:
            return "both"
        if cp_eff == "pass":
            return "ciproxy"
        return "github" if gh_green else "none"
    if cond in ("inherited-named", "inherited", "unread"):
        return "github"
    return "none"


def decide(f: Facts, stage: str, table=TABLE) -> Answer:
    """The stage's answer over <f>: the first row of <table> that holds, else
    ready. Non-required reds never decide; they are named with their class.
    At verdict a moved head that is carried is judged on (the facts describe
    the live head); one not carried is moved."""
    if stage not in STAGES:
        raise ValueError(f"stage {stage!r} is not one of {', '.join(STAGES)}")
    active_reds, active_pending, gating_set = _active_sets(f, stage)
    cp_eff = "none" if f.ciproxy_ignored else f.ciproxy_state
    reds, detail = _build_reds(f, active_reds, cp_eff)
    waived_named = False
    for cond, cells in table:
        if not _holds(cond, f, active_reds, active_pending, cp_eff, waived_named):
            continue
        answer, cause = cells[stage]
        if answer == "carried":
            if f.carried:
                continue
            answer = NOT_READY
        if answer == WAIVE:
            if cond == "inherited-named":
                waived_named = True
            continue
        if cond == "pending" and cp_eff == "pass":
            if stage == "review" or (stage in ("train", "merge") and f.ciproxy_lane):
                continue
        waits = (tuple(active_pending) if cause == "checks"
                 else ("approval",) if cause == "approval" and answer == PENDING else ())
        src = _ci_source(cond, answer, cause, active_reds, active_pending, cp_eff, f, waived_named)
        return Answer(stage, answer, cause, waits, reds, src, detail, gating_set)
    src = _ci_source(None, READY, None, active_reds, active_pending, cp_eff, f, waived_named)
    return Answer(stage, READY, None, (), reds, src, detail, gating_set)


def _self_test() -> int:
    fails: list = []
    ran = [0]

    def check(name, ok):
        ran[0] += 1
        print(f"{'ok' if ok else 'FAIL'}  {name}")
        if not ok:
            fails.append(name)

    H, M = "a" * 40, "b" * 40
    refusing_r = tuple((c, _NR("red-inherited")) if c == "inherited-named" else (c, cells) for c, cells in TABLE)
    main = {"tests": "red", "lint": "green", "gone": "cancelled"}
    check("class: red at head and at main's tip is inherited; green at main's tip is introduced",
          class_red("tests", "failure", main) == INHERITED and class_red("lint", "failure", main) == INTRODUCED)
    check("class: main unreadable, the name absent or cancelled at main, or the head cancelled, is unread; "
          "a PR_ONLY name is introduced whatever main reads",
          class_red("tests", "failure", None) == UNREAD and class_red("new", "failure", main) == UNREAD
          and class_red("gone", "failure", main) == UNREAD and class_red("lint", "cancelled", main) == UNREAD
          and class_red("pr-contract", "failure", None, ("pr-contract",)) == INTRODUCED)
    inh = Facts(H, H, required_reds={"tests": INHERITED}, named=frozenset({"tests"}))
    intro = Facts(H, H, required_reds={"tests": INTRODUCED}, named=frozenset({"tests"}))
    check("A table (ruling 2026-12-22): inherited-named is waived at review and verdict, refuses at train and merge; "
          "null control refusing table refuses all stages",
          decide(inh, "review").answer == READY and decide(inh, "verdict").answer == READY
          and decide(inh, "train").answer == NOT_READY and decide(inh, "train").cause == "red-inherited"
          and decide(inh, "merge").answer == NOT_READY and decide(inh, "merge").cause == "red-inherited"
          and all(decide(inh, s, refusing_r).answer == NOT_READY for s in STAGES))
    check("A table (ruling 2026-12-22): inherited-named does not mask unnamed inherited, unread, pending, or approval",
          decide(Facts(H, H, required_reds={"tests": INHERITED, "lint": INHERITED}, named=frozenset({"tests"})), "review").cause == "red-inherited"
          and decide(Facts(H, H, required_reds={"tests": INHERITED, "u": UNREAD}, named=frozenset({"tests"})), "review").cause == "unread"
          and decide(Facts(H, H, required_reds={"tests": INHERITED}, named=frozenset({"tests"}), pending=("p",)), "review").answer == PENDING
          and decide(Facts(H, H, required_reds={"tests": INHERITED}, named=frozenset({"tests"}), approval="1 raise"), "verdict").cause == "approval")
    check("A table null: an introduced required red is not ready at every stage under both tables",
          all(decide(intro, s, t).answer == NOT_READY and decide(intro, s, t).cause == "red-introduced"
              for s in STAGES for t in (TABLE, refusing_r)))
    check("A table: an inherited red not named in the body stays not ready at every stage",
          all(decide(Facts(H, H, required_reds={"tests": INHERITED}), s).answer == NOT_READY for s in STAGES))
    check("A unread: a required red with main unread is not ready: unread at every stage; introduced wins over it",
          all(decide(Facts(H, H, required_reds={"t": UNREAD}), s).cause == "unread" for s in STAGES)
          and decide(Facts(H, H, required_reds={"t": UNREAD, "u": INTRODUCED}), "merge").cause == "red-introduced")
    pend = Facts(H, H, pending=("tests",))
    check("pending: review, train and merge wait on the names; verdict is ready (classify rc 3 posts today)",
          [decide(pend, s).answer for s in STAGES] == [PENDING, READY, PENDING, PENDING]
          and decide(pend, "review").waits == ("tests",)
          and decide(pend, "verdict").ci_source == "none")
    appr = Facts(H, H, approval="1 budget raise(s)")
    check("approval: ready at review and verdict, pending on approval at train and merge",
          [decide(appr, s).answer for s in STAGES] == [READY, READY, PENDING, PENDING]
          and decide(appr, "train").waits == ("approval",)
          and decide(appr, "merge").waits == ("approval",)
          and decide(appr, "review").waits == ())
    other = Facts(H, H, merge_state="UNSTABLE", other_reds={"composed-proof": INHERITED})
    check("a non-required red decides nothing, at UNSTABLE included, and is named with its class",
          all(decide(other, s).answer == READY for s in STAGES)
          and "reds: composed-proof=inherited" in decide(other, "merge").suffix())
    check("moved: not ready at review, train, merge; at verdict judged when carried, else moved",
          all(decide(Facts(H, M), s).cause == "moved" for s in STAGES)
          and decide(Facts(H, M, carried=True), "verdict").answer == READY
          and decide(Facts(H, M, carried=True), "review").cause == "moved")
    check("conflict: DIRTY is not ready: conflict at every stage; green and clean is ready",
          all(decide(Facts(H, H, merge_state="DIRTY"), s).cause == "conflict" for s in STAGES)
          and all(decide(Facts(H, H, merge_state="CLEAN"), s).answer == READY for s in STAGES))
    cn = Facts(H, H, merge_state="DIRTY", claimnotes_only_dirty=True)
    check("dr-8 conflict-claimnotes: pending with waits=() at review/verdict/train, not-ready conflict at merge",
          [decide(cn, s).answer for s in STAGES] == [PENDING, PENDING, PENDING, NOT_READY]
          and [decide(cn, s).cause for s in STAGES] == ["claimnotes-conflict"] * 3 + ["conflict"]
          and all(decide(cn, s).waits == () for s in STAGES))
    # ciproxy interaction matrix (#4301 null control, #4295 PASS, invalid, non-gate-only, HPO_IGNORE_CIPROXY)
    cp_fail = Facts(H, H, ciproxy_state="fail", ciproxy_reds={"tests / fast": INTRODUCED})
    cp_both = Facts(H, H, required_reds={"tests / fast": INTRODUCED}, ciproxy_state="fail",
                    ciproxy_reds={"tests / fast": INTRODUCED})
    gh_intro = Facts(H, H, required_reds={"tests / fast": INTRODUCED}, ciproxy_state="pass")
    check("dr-10 row 4 ci_source: ciproxy-only fail -> ciproxy (#4301), both -> both, gh-only -> github; GH red beats ciproxy PASS",
          all(decide(cp_fail, s).answer == NOT_READY and decide(cp_fail, s).ci_source == "ciproxy" for s in STAGES)
          and all(decide(cp_both, s).answer == NOT_READY and decide(cp_both, s).ci_source == "both" for s in STAGES)
          and all(decide(gh_intro, s).answer == NOT_READY and decide(gh_intro, s).ci_source == "github" for s in STAGES)
          and decide(cp_fail, "review").reds_detail["tests / fast"] == {"class": INTRODUCED, "source": "ciproxy"}
          and decide(cp_both, "review").reds_detail["tests / fast"] == {"class": INTRODUCED, "source": "both"})
    cp_pass_pend = Facts(H, H, pending=("tests / coverage",), ciproxy_state="pass", ciproxy_ref="refs/heads/probe/ci-4295-aaaaaaaa")
    cp_pass_lane = Facts(H, H, pending=("tests / coverage",), ciproxy_state="pass", ciproxy_lane=True)
    cp_pass_green = Facts(H, H, ciproxy_state="pass")
    check("#4295 ciproxy PASS: ready at review/verdict over pending GH; pending at train/merge unless ciproxy_lane=True; ci_source accurate",
          decide(cp_pass_pend, "review").answer == READY and decide(cp_pass_pend, "review").ci_source == "ciproxy"
          and decide(cp_pass_pend, "verdict").answer == READY and decide(cp_pass_pend, "verdict").ci_source == "ciproxy"
          and decide(cp_pass_pend, "train").answer == PENDING and decide(cp_pass_pend, "merge").answer == PENDING
          and decide(cp_pass_lane, "train").answer == READY and decide(cp_pass_lane, "merge").answer == READY
          and decide(cp_pass_lane, "merge").ci_source == "ciproxy"
          and decide(cp_pass_green, "merge").ci_source == "both"
          and decide(Facts(H, H), "merge").ci_source == "github")
    check("invalid/non-gate-only behave as absent; ciproxy PASS never bypasses approval, conflict, inherited, or unread",
          decide(Facts(H, H, pending=("x",), ciproxy_state="invalid"), "review").answer == PENDING
          and decide(Facts(H, H, pending=("x",), ciproxy_state="non-gate-only"), "review").answer == PENDING
          and decide(Facts(H, H, approval="1 raise", ciproxy_state="pass"), "train").cause == "approval"
          and decide(Facts(H, H, required_reds={"x": INHERITED}, ciproxy_state="pass"), "review").cause == "red-inherited"
          and decide(Facts(H, H, required_reds={"x": UNREAD}, ciproxy_state="pass"), "review").cause == "unread"
          and decide(Facts(H, H, merge_state="DIRTY", ciproxy_state="pass"), "review").cause == "conflict")
    check("dr-4 ciproxy_ignored ignores both PASS and FAIL",
          decide(Facts(H, H, pending=("x",), ciproxy_state="pass", ciproxy_ignored=True), "review").answer == PENDING
          and decide(Facts(H, H, ciproxy_state="fail", ciproxy_ignored=True), "review").answer == READY
          and verdict_payload(7, Facts(H, H, ciproxy_state="fail", ciproxy_ref="r", ciproxy_ignored=True),
                              decide(Facts(H, H, ciproxy_state="fail", ciproxy_ignored=True), "review"), "GREEN", 0)["receipt_ref"] is None)
    uf = Facts(H, H, required_reds={"tests / mutation": INTRODUCED}, unit_reds={}, unit_pending=())
    check("gating_set: review/verdict judge unit_reds/unit_pending; train/merge judge required_reds/pending",
          decide(uf, "review").answer == READY and decide(uf, "review").gating_set == "units"
          and decide(uf, "train").answer == NOT_READY and decide(uf, "train").gating_set == "ruleset")
    # parse_ci_receipt (pure, zero I/O, dr-11)
    base_rcpt = f"PR: #42\nHead: {H}\nMain: {M}\nGate-Status: PASS\nGate-Checks: tests / fast\n"
    check("parse_ci_receipt: valid PASS, Selftest-Status FAIL ignored with Status FAIL, Status FAIL without Selftest-Status FAIL fails closed",
          parse_ci_receipt(base_rcpt, 42, H, main_on_origin=True).state == "pass"
          and parse_ci_receipt(base_rcpt + "Selftest-Status: FAIL\nStatus: FAIL\n", 42, H, main_on_origin=True).state == "pass"
          and parse_ci_receipt(base_rcpt + "\n## Output\nStatus: PASS\nStatus: FAIL\n", 42, H, main_on_origin=True).state == "pass"
          and parse_ci_receipt(base_rcpt + "Status: FAIL\n", 42, H, main_on_origin=True).state == "fail"
          and parse_ci_receipt(base_rcpt + "PR: #42\n", 42, H, main_on_origin=True).state == "invalid")
    legacy_st = f"PR: #42\nHead: {H}\nMain: {M}\nStatus: PASS\nChecks: governance / instrument-self-tests, selftest\n"
    legacy_ok = f"PR: #42\nHead: {H}\nMain: {M}\nStatus: PASS\nChecks: tests / fast\n"
    new_st = f"PR: #42\nHead: {H}\nMain: {M}\nGate-Status: PASS\nGate-Checks: governance / instrument-self-tests, selftest\n"
    check("parse_ci_receipt: legacy and new-format non-gate-only detection",
          parse_ci_receipt(legacy_st, 42, H, main_on_origin=True).state == "non-gate-only"
          and parse_ci_receipt(new_st, 42, H, main_on_origin=True).state == "non-gate-only"
          and parse_ci_receipt(legacy_ok, 42, H, main_on_origin=True).state == "pass")
    check("dr-11 parse_ci_receipt: main_on_origin=False/None, Failed-Checks on PASS, anchored Mutation-Check PASS; never downgrades fail",
          parse_ci_receipt(base_rcpt, 42, H, main_on_origin=False).state == "invalid"
          and parse_ci_receipt(base_rcpt, 42, H, main_on_origin=None).state == "invalid"
          and parse_ci_receipt(base_rcpt + "Failed-Checks: tests / fast\n", 42, H, main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt, 42, H, require_mutation=True, main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt + "Mutation-Check: mutation_table.py --base abcdef1\n", 42, H, require_mutation=True, main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt + "Mutation-Check: mutation_table.py --base abcdef1 pass\n", 42, H, require_mutation=True, main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt + "Mutation-Check: mutation_table.py --base abcdef1 FAIL\n", 42, H, require_mutation=True, main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt + "Mutation-Check: mutation_table.py --base abcdef1 FAIL; note: expected mutation_table.py --base abcdef1 PASS\n", 42, H, require_mutation=True, main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt + "Mutation-Check: mutation_table.py --base abcdef1 SKIPPED\n", 42, H, require_mutation=True, main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt + "Mutation-Check: mutation_table.py --base abcdef1 PASS\n", 42, H, require_mutation=True, main_on_origin=True).state == "pass"
          and parse_ci_receipt(base_rcpt + "Mutation-Check: python3 -I tests/mutation_table.py --base abcdef1 PASS\n", 42, H, require_mutation=True, main_on_origin=True).state == "pass"
          and parse_ci_receipt(base_rcpt.replace("tests / fast", "tests / mutation"), 42, H, require_mutation=True, main_on_origin=True).state == "pass"
          and parse_ci_receipt(base_rcpt, 42, H, pr_has_claims=True, receipt_main_version="1.0", live_main_version="1.0", main_on_origin=None).state == "invalid"
          and parse_ci_receipt(base_rcpt, 42, H, pr_has_claims=True, receipt_main_version="1.0", live_main_version="1.1", main_on_origin=True).state == "invalid"
          and parse_ci_receipt(base_rcpt, 42, H, pr_has_claims=True, receipt_main_version="1.0", live_main_version="1.0", main_on_origin=True).state == "pass"
          and parse_ci_receipt(base_rcpt.replace("PASS", "FAIL"), 42, H, require_mutation=True, main_on_origin=False).state == "fail")
    body = "## Head\n\nfast\n\n## Red checks\n\n- tests: main's own\n\n## Figures\n\nlint\n"
    check("named_in: a name under `## Red checks` is named; one only under another heading, or with no such "
          "section, is not (null)",
          named_in(body, ["tests", "lint", "fast"]) == {"tests"} and named_in("tests", ["tests"]) == frozenset())
    try:
        decide(Facts(H, H), "land")
        check("an unknown stage raises", False)
    except ValueError:
        check("an unknown stage raises", True)
    print(f"head_ready self-test: {ran[0]} checks, {len(fails)} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(_self_test())
    print("usage: head_ready.py --self-test", file=sys.stderr)
    sys.exit(2)
