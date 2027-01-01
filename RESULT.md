Fix done: f6b9e7ec9b6e6ec9cd2055e1e032cf17511a8daf

The first pull request of step 1b is ready for its fix review. Code: `handoff-wip/r13-gate-1b`. Body and title: `BODY.md`, `TITLE.txt`. Main 8eef4ff1b8 is merged in. No pull request and no comment was made.

- Built: the names, `tools/ci/seats.py` (`me`, `name`, `ask`, `report`), and the approval's notes 1, 2, 3, 4, 6, 7, 8 and 9. Nothing refuses. No budget is raised.
- Carried to the second pull request, one line each in the body: note 5 (how the relay and the train are started is not visible from a box), note 10 (an independent verdict beside a helper's, for the owner), and the design's two checks on a local machine.
- One red in the gate, not this branch's: `tests/typing_ruler.py` reads 29 mypy errors in `custom_components/`. It reads 29 on untouched main in this box too, and the branch changes no file there. Whether main's own CI shows it was not read here. The other scripts pass.
- The gate ran one commit before the head. The last commit changes two lines in two self-tests; both were run again, and the scoped gate names no script for it.
- `prepr.sh` ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: rc 0. Red history was not read here.
- Policy text waits under `## Approval` for approval under mandate 7995383668 after the review.
