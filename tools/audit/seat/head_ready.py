#!/usr/bin/env python3
"""Is a pull request's head ready for a stage: the one decision (R11-INSTR-head-readiness).

Pure: no I/O, no import of merge_train.py. merge_train.py's `Train.readiness`
gathers the facts (the head's and main's tip check runs, the ruleset, the pull
request's live head and merge state, the approval owed) and asks `decide`.

Each concluded red context at the head is classed by `class_red`:
  introduced -- not concluded red at main's tip (a PR_ONLY context, which main
                never carries, included), or an introduced self-test step;
  inherited  -- the same name concluded red in main's tip's latest completed run;
  unread     -- the head's run was cancelled, or main's reading is absent,
                cancelled or unreadable.
Inherited is claimed per context name only: a head adding a failure inside a
context main also fails reads inherited, so row R also asks for the name in the
body's `## Red checks`.

`decide` walks TABLE top-down; the first condition that holds answers, one cell
per stage. Row R ("inherited-named") is the owner's open ruling (design
section 3): either answer is one edit of its two cells.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field

STAGES = ("review", "verdict", "train", "merge")
INTRODUCED, INHERITED, UNREAD = "introduced", "inherited", "unread"
READY, PENDING, NOT_READY = "ready", "pending", "not-ready"
#: A head conclusion that reads nothing: the context was stopped, not judged.
UNREAD_HEAD = frozenset({"cancelled"})

#: (condition, {stage: (answer, cause)}). The cause of a pending answer is what
#: it waits on: "checks" (the pending names) or "approval".
_NR = lambda cause: {s: (NOT_READY, cause) for s in STAGES}  # noqa: E731
TABLE = (
    ("moved", {"review": (NOT_READY, "moved"), "verdict": ("carried", "moved"),
               "train": (NOT_READY, "moved"), "merge": (NOT_READY, "moved")}),
    ("conflict", _NR("conflict")),
    ("introduced", _NR("red-introduced")),
    # R: the owner's ruling owed (design section 3); today both cells refuse.
    ("inherited-named", {"review": (NOT_READY, "red-inherited"), "verdict": (NOT_READY, "red-inherited"),
                         "train": (NOT_READY, "red-inherited"), "merge": (NOT_READY, "red-inherited")}),
    ("inherited", _NR("red-inherited")),
    ("unread", _NR("unread")),
    ("pending", {"review": (PENDING, "checks"), "verdict": (READY, None),
                 "train": (PENDING, "checks"), "merge": (PENDING, "checks")}),
    ("approval", {"review": (READY, "approval"), "verdict": (READY, "approval"),
                  "train": (PENDING, "approval"), "merge": (PENDING, "approval")}),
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


@dataclass(frozen=True)
class Answer:
    stage: str
    answer: str
    cause: "str | None"
    waits: "tuple[str, ...]"
    reds: "dict[str, str]"

    def suffix(self) -> str:
        """The words `classify --stage` appends to its line."""
        reds = " ".join(f"{n}={c}" for n, c in sorted(self.reds.items())) or "none"
        return f"stage: {self.stage} {self.answer} cause: {self.cause or 'none'} reds: {reds}"


def _holds(cond: str, f: Facts) -> bool:
    req = f.required_reds.values()
    return {
        "moved": f.asked != f.live,
        "conflict": f.merge_state == "DIRTY",
        "introduced": INTRODUCED in req,
        "inherited-named": any(c == INHERITED and n in f.named for n, c in f.required_reds.items()),
        "inherited": INHERITED in req,
        "unread": UNREAD in req,
        "pending": bool(f.pending),
        "approval": bool(f.approval),
    }[cond]


def decide(f: Facts, stage: str, table=TABLE) -> Answer:
    """The stage's answer over <f>: the first row of <table> that holds, else
    ready. Non-required reds never decide; they are named with their class.
    At verdict a moved head that is carried is judged on (the facts describe
    the live head); one not carried is moved."""
    if stage not in STAGES:
        raise ValueError(f"stage {stage!r} is not one of {', '.join(STAGES)}")
    reds = {**f.other_reds, **f.required_reds}
    for cond, cells in table:
        if not _holds(cond, f):
            continue
        answer, cause = cells[stage]
        if answer == "carried":
            if f.carried:
                continue
            answer = NOT_READY
        waits = tuple(f.pending) if cause == "checks" else ("approval",) if answer == PENDING else ()
        return Answer(stage, answer, cause, waits, reds)
    return Answer(stage, READY, None, (), reds)


def _self_test() -> int:
    fails: list = []
    ran = [0]

    def check(name, ok):
        ran[0] += 1
        print(f"{'ok' if ok else 'FAIL'}  {name}")
        if not ok:
            fails.append(name)

    H, M = "a" * 40, "b" * 40
    flipped = tuple((c, {**cells, "review": (READY, None), "verdict": (READY, None)})
                    if c == "inherited-named" else (c, cells) for c, cells in TABLE)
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
    check("A table: an inherited, named required red is not ready at every stage today (row R), "
          "and ready at review and verdict with row R flipped, train and merge unmoved",
          all(decide(inh, s).answer == NOT_READY for s in STAGES)
          and decide(inh, "verdict", flipped).answer == READY and decide(inh, "review", flipped).answer == READY
          and decide(inh, "train", flipped).cause == "red-inherited")
    check("A table null: an introduced required red is not ready at every stage under both values of row R",
          all(decide(intro, s, t).answer == NOT_READY and decide(intro, s, t).cause == "red-introduced"
              for s in STAGES for t in (TABLE, flipped)))
    check("A table: an inherited red not named in the body stays not ready under the flipped row R",
          decide(Facts(H, H, required_reds={"tests": INHERITED}), "verdict", flipped).answer == NOT_READY)
    check("A unread: a required red with main unread is not ready: unread at every stage; introduced wins over it",
          all(decide(Facts(H, H, required_reds={"t": UNREAD}), s).cause == "unread" for s in STAGES)
          and decide(Facts(H, H, required_reds={"t": UNREAD, "u": INTRODUCED}), "merge").cause == "red-introduced")
    pend = Facts(H, H, pending=("tests",))
    check("pending: review, train and merge wait on the names; verdict is ready (classify rc 3 posts today)",
          [decide(pend, s).answer for s in STAGES] == [PENDING, READY, PENDING, PENDING]
          and decide(pend, "review").waits == ("tests",))
    appr = Facts(H, H, approval="1 budget raise(s)")
    check("approval: ready at review and verdict, pending on approval at train and merge",
          [decide(appr, s).answer for s in STAGES] == [READY, READY, PENDING, PENDING]
          and decide(appr, "train").waits == ("approval",))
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
