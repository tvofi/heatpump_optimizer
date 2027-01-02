#!/bin/bash
# PreToolUse on Edit|Write|MultiEdit|NotebookEdit.
#
# WHAT IT REFUSES, and why each is here rather than in prose. Every one of these
# is a rule the corpus already states and nothing enforced at the moment it is
# broken -- the cheapest detector for "a branch moved VERSION" was the release
# stamp, which is forty minutes and one merge away.
#
#   VERSION, manifest.json (any edit), RELEASE_NOTES.md, off `main`
#       CLAUDE.md rule 4: versions are assigned after the merge by
#       tools/release/stamp.py. On `main` the stamp itself does this, so the
#       branch check is the whole condition.
#   .claude/rules/**, .cursor/rules/**, .agents/skills/**, .agents/hooks.json
#       Generated from dev/governance/rules/, .claude/skills/, or
#       .claude/settings.json by tools/policy/rules_sync.mjs and byte-compared
#       by --check. A hand edit is reverted by the next generation and fails CI
#       in between; edit the canonical source instead.
#
# IT FAILS OPEN. Anything this script cannot parse, resolve or understand exits
# 0. A hook that guesses wrong blocks every seat in the repository on a file it
# misread, and the checks it stands in for all still run in CI. Exit 2 is
# reserved for a path this script has positively identified.
#
#   .claude/hooks/pre-edit.sh --self-test
#
set -uo pipefail

SELF_TEST=0
[ "${1:-}" = "--self-test" ] && SELF_TEST=1

# The payload is JSON on stdin: {"tool_name": "...", "tool_input": {"file_path": "..."}}.
# Parsed with python3 rather than a regex, because a file path containing a
# quote or a backslash is escaped in the JSON and a regex would take the escape
# as the path.
# THE PAYLOAD ARRIVES AS AN ARGUMENT, NOT ON STDIN, and the first draft of this
# file got that wrong in a way worth keeping the note for: `python3 - <<'PY'`
# makes the HEREDOC stdin, so `json.load(sys.stdin)` read the end of its own
# program, threw, and fell open. Every refusal was inert. The self-test's four
# refusal cases failed on the first run; its nine ALLOW cases all passed, and
# passed vacuously. A null control cannot see this class -- only the direction
# that demands an answer can.
# The program itself is the comment block below, read back with sed. A
# here-document in decide() is what python reported as an unterminated string
# at the continued print; the shell does not parse that block.
# HPO_PRE_EDIT_PY
# import json, sys, os
# branch = sys.argv[1]
# try:
#     payload = json.loads(sys.argv[2])
# except Exception:
#     sys.exit(0)                      # unparseable -- fail open
# ti = payload.get("tool_input") or {}
# if not isinstance(ti, dict):
#     sys.exit(0)
# p = ti.get("file_path") or ti.get("notebook_path") or ""
# if not isinstance(p, str) or not p:
#     sys.exit(0)
# root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
# try:
#     rel = os.path.relpath(os.path.realpath(p), os.path.realpath(root))
# except Exception:
#     sys.exit(0)
# if rel.startswith(".."):
#     sys.exit(0)                      # outside the repository -- not ours to judge
# rel = rel.replace(os.sep, "/")
#
# STAMPED = ("VERSION", "custom_components/heatpump_optimizer/manifest.json")
# if rel in STAMPED and branch != "main":
#     print(f"{rel} is assigned after the merge by tools/release/stamp.py, and this "
#           f"branch is '{branch}'. CLAUDE.md rule 4. The stamp refuses a branch that "
#           f"moved it, which is a forty-minute way to learn this.")
#     sys.exit(1)
#
# if rel == "RELEASE_NOTES.md" and branch != "main":
#     # Only the HEADING is stamped; a branch may add body lines under an
#     # existing one. So this reads what is being written rather than the path.
#     # Edit, Write and NotebookEdit carry the text at the top level; MultiEdit
#     # carries it in edits[*].new_string. One entry per line, so a heading in a
#     # later edit is still at the start of a line. A malformed edits value is
#     # skipped, which fails open.
#     parts = [str(v) for k, v in ti.items()
#              if k in ("new_string", "content", "new_source")]
#     edits = ti.get("edits")
#     if isinstance(edits, list):
#         parts += [str(e.get("new_string", "")) for e in edits if isinstance(e, dict)]
#     text = "\n".join(parts)
#     if any(l.lstrip().startswith("## ") for l in text.splitlines()):
#         print("RELEASE_NOTES.md's version heading is written by "
#               "tools/release/stamp.py after the merge, and this branch is "
#               f"'{branch}'. CLAUDE.md rule 4. Body lines under an existing "
#               "heading are fine; a new `## ` heading is not.")
#         sys.exit(1)
#
# if rel.startswith((".claude/rules/", ".cursor/rules/")):
#     print(f"{rel} is GENERATED from dev/governance/rules/ by "
#           "node tools/policy/rules_sync.mjs, and byte-compared by --check. "
#           "Edit the dev/governance/rules/ source and regenerate; a hand edit "
#           "here is reverted by the next generation and fails `policy-docs` in between.")
#     sys.exit(1)
# if rel.startswith(".agents/skills/") or rel == ".agents/hooks.json":
#     print(f"{rel} is GENERATED by node tools/policy/rules_sync.mjs and "
#           "byte-compared by --check. Edit the canonical source under "
#           "dev/governance/rules/, .claude/skills/, or .claude/settings.json "
#           "and regenerate; a hand edit here is reverted by the next "
#           "generation and fails `policy-docs` in between.")
#     sys.exit(1)
# HPO_PRE_EDIT_PY_END

decide() { # $1 branch, $2 the raw payload; stdout: a refusal message, or nothing
  # The program is the marked comment block above, not a here-document.
  # policy_lint --hooks failed this script with python's "unterminated string
  # literal" at the continued print inside a here-document, and the same
  # program on disk compiles. The block is comments, so the shell does not
  # parse it; sed strips one marker and python compiles the bytes on disk.
  sed -n '/^# HPO_PRE_EDIT_PY$/,/^# HPO_PRE_EDIT_PY_END$/{
    /^# HPO_PRE_EDIT_PY$/d
    /^# HPO_PRE_EDIT_PY_END$/d
    s/^# //
    s/^#$//
    p
  }' "$0" | python3 - "$1" "$2"
}


if [ "$SELF_TEST" = 1 ]; then
  # A check that cannot be shown failing does not merge. Each case drives
  # `decide` with a payload and asserts whether it produced a refusal -- and the
  # null controls are half the point: a hook that refuses everything is not a
  # working hook, it is a broken repository.
  pass=0; fail=0
  st() { # want(refuse|allow), branch, payload, label
    out=$(decide "$2" "$3")
    got=allow; [ -n "$out" ] && got=refuse
    if [ "$got" = "$1" ]; then pass=$((pass+1)); printf '  ok   %s\n' "$4"
    else fail=$((fail+1)); printf '  FAIL %s (got %s, wanted %s)\n' "$4" "$got" "$1"; fi
  }
  R=$(pwd)
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/VERSION\"}}"                                   "VERSION on a branch is refused"
  st allow  main    "{\"tool_input\":{\"file_path\":\"$R/VERSION\"}}"                                   "VERSION on main is allowed (the stamp runs there)"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/custom_components/heatpump_optimizer/manifest.json\"}}" "the manifest on a branch is refused"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/.cursor/rules/gate-scoping.mdc\"}}"            "a generated Cursor rule is refused"
  st refuse main    "{\"tool_input\":{\"file_path\":\"$R/.cursor/rules/gate-scoping.mdc\"}}"            "and on main too -- generation is not branch-dependent"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/.agents/skills/steward/SKILL.md\"}}"           "a generated Antigravity skill is refused"
  st refuse main    "{\"tool_input\":{\"file_path\":\"$R/.agents/skills/policy-rules/SKILL.md\"}}"      "and generated Antigravity skills on main too"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/.agents/hooks.json\"}}"                        "generated Antigravity hooks.json is refused"
  st allow  feature "{\"tool_input\":{\"file_path\":\"$R/.agents/notes.md\"}}"                          "a non-generated path under .agents/ is allowed (null control)"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"new_string\":\"## v9.9.9\\n\"}}" "a new RELEASE_NOTES heading on a branch is refused"
  st allow  feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"new_string\":\"- a body line\\n\"}}" "a body line under an existing heading is allowed"
  # One refuse row per text key, each in its own tool's payload shape.
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"content\":\"## v9.9.9\\n\"}}" "a Write that carries a new heading is refused"
  st refuse feature "{\"tool_input\":{\"notebook_path\":\"$R/RELEASE_NOTES.md\",\"new_source\":\"## v9.9.9\\n\"}}" "a NotebookEdit that carries a new heading is refused"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"new_string\":\"  ## v9.9.9\\n\"}}" "an indented heading is refused"
  st allow  main    "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"new_string\":\"## v9.9.9\\n\"}}" "a new heading on main is allowed (null control)"
  # MultiEdit carries its text in tool_input.edits[*].new_string, which the
  # Edit/Write fields do not name; the matcher admits it, so the heading rule
  # must read it (round-10 D11-s1-01: one of sixteen seams escaped).
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"edits\":[{\"old_string\":\"x\",\"new_string\":\"## v9.9.9\\n\"}]}}" "a MultiEdit that writes a new RELEASE_NOTES heading is refused"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"edits\":[{\"old_string\":\"a\",\"new_string\":\"- body\"},{\"old_string\":\"b\",\"new_string\":\"## v9.9.9\\n\"}]}}" "a heading in a LATER edit is refused (one value per line, not one joined line)"
  st allow  feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"edits\":[{\"old_string\":\"x\",\"new_string\":\"- a body line\\n\"}]}}" "a MultiEdit body line is allowed (null control)"
  st allow  feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"edits\":\"not a list\"}}" "a malformed edits value fails OPEN"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"edits\":[7,{\"new_string\":\"## v9.9.9\\n\"}]}}" "a non-object entry does not hide a heading beside it"
  st allow  feature "{\"tool_input\":{\"file_path\":\"$R/RELEASE_NOTES.md\",\"edits\":[7,null,{\"new_string\":5}]}}" "non-object edits entries fail OPEN"
  st refuse feature "{\"tool_input\":{\"file_path\":\"$R/.claude/rules/gate-scoping.md\"}}"             "a generated Claude rule is refused"
  st refuse main    "{\"tool_input\":{\"file_path\":\"$R/.claude/rules/gate-scoping.md\"}}"             "and generated Claude rules on main too"
  st allow  feature "{\"tool_input\":{\"file_path\":\"$R/dev/governance/rules/gate-scoping.md\"}}"      "the SOURCE rule under dev/governance/rules/ is allowed (null control)"
  st allow  feature "{\"tool_input\":{\"file_path\":\"$R/custom_components/heatpump_optimizer/const.py\"}}" "ordinary production code is allowed (null control)"
  st allow  feature '{"tool_input":{"file_path":"/etc/passwd"}}'                                        "a path outside the repository is not ours to judge"
  st allow  feature 'not json at all'                                                                   "an unparseable payload fails OPEN"
  st allow  feature '{"tool_input":{}}'                                                                 "a payload with no path fails OPEN"
  st allow  feature '{"tool_input":[]}'                                                                 "a payload whose tool_input is not an object fails OPEN"
  # AND THE SCRIPT ITSELF, end to end, over its real stdin. Every case above
  # drives `decide`; none of them touches the wrapper that reads the payload,
  # asks git for the branch and turns a message into an exit status -- which is
  # exactly where this hook was inert while the cases above all passed. Five
  # branch-independent cases cover generated refusals and one allow (plus more below); none needs a test
  # seam in production code: a generated file is refused on every branch, and
  # production code is allowed on every branch.
  # Absolute, as settings.json calls it: decide reads its program from $0 after the cd.
  SELF=$(cd "$(dirname -- "$0")" && pwd)/$(basename -- "$0")
  e2e() { # want-rc, payload, label
    CLAUDE_PROJECT_DIR="$R" bash "$SELF" >/dev/null 2>&1 <<<"$2"
    local got=$?
    if [ "$got" -eq "$1" ]; then pass=$((pass+1)); printf '  ok   %s\n' "$3"
    else fail=$((fail+1)); printf '  FAIL %s (rc %s, wanted %s)\n' "$3" "$got" "$1"; fi
  }
  e2e 2 "{\"tool_input\":{\"file_path\":\"$R/.claude/rules/gate-scoping.md\"}}" "END TO END: a generated Claude rule exits 2"
  e2e 2 "{\"tool_input\":{\"file_path\":\"$R/.cursor/rules/gate-scoping.mdc\"}}" "END TO END: a generated Cursor rule exits 2"
  e2e 2 "{\"tool_input\":{\"file_path\":\"$R/.agents/skills/steward/SKILL.md\"}}" "END TO END: a generated Antigravity skill exits 2"
  e2e 2 "{\"tool_input\":{\"file_path\":\"$R/.agents/hooks.json\"}}" "END TO END: generated Antigravity hooks.json exits 2"
  e2e 0 "{\"tool_input\":{\"file_path\":\"$R/custom_components/heatpump_optimizer/const.py\"}}" "END TO END: production code exits 0 (null control)"

  # AND THE CASE THAT SAYS WHICH EMPTY ANSWER IT IS. A `git` that cannot answer
  # is not a branch that is not `main`. Before the exit status was read, this
  # case exited 2: the hook failed CLOSED on the stamped paths for anyone whose
  # box could not run git, which is the reasoning this file's header rejects. A
  # stub on PATH is used rather than emptying PATH, because `decide` needs
  # python3 and an empty PATH would test something else.
  G=$(mktemp -d)
  if [ -n "$G" ]; then
    printf '#!/bin/sh\nexit 127\n' >"$G/git"; chmod +x "$G/git"
    # A here-string, not a pipe: this path exits before reading stdin, and a
    # piped printf losing that race exits 141 (stop-selfcheck.sh, R11-HOTFIX-STOP-SELFCHECK).
    PATH="$G:$PATH" CLAUDE_PROJECT_DIR="$R" bash "$0" >/dev/null 2>&1 \
      <<<"{\"tool_input\":{\"file_path\":\"$R/VERSION\"}}"
    nogit_rc=$?
    if [ "$nogit_rc" -eq 0 ]; then pass=$((pass+1))
      printf '  ok   END TO END: a git that cannot answer fails OPEN, not as not-main\n'
    else fail=$((fail+1))
      printf '  FAIL END TO END: a git that cannot answer fails OPEN (rc %s, wanted 0)\n' "$nogit_rc"; fi
    rm -rf "$G"
  else
    printf '  SKIP END TO END: no temporary directory for the git stub\n'
  fi

  # A detached HEAD is not main, and a path through a symlink is still ours.
  D=$(mktemp -d)
  if [ -n "$D" ] && . "$(dirname -- "$0")/../../tests/throwaway_git.sh" && throwaway_git_env &&
      throwaway_git_init "$D/r" -q 2>/dev/null; then
    printf 'v\n' >"$D/r/VERSION"; git -C "$D/r" add VERSION
    git -C "$D/r" -c user.email=t@t -c user.name=t commit -qm seed
    git -C "$D/r" checkout -q --detach
    ln -s "$D/r" "$D/link"
    R="$D/r"
    e2e 2 "{\"tool_input\":{\"file_path\":\"$D/r/VERSION\"}}" "END TO END: VERSION on a detached HEAD exits 2"
    e2e 2 "{\"tool_input\":{\"file_path\":\"$D/link/VERSION\"}}" "END TO END: VERSION through a symlink exits 2"
    R="$D/absent"; cd "$D/r"
    e2e 0 "{\"tool_input\":{\"file_path\":\"$R/VERSION\"}}" "END TO END: a project dir that does not exist fails OPEN"
  else
    fail=$((fail+1)); printf '  FAIL END TO END: no scratch repository could be built\n'
  fi
  rm -rf "${D:?}"

  printf '\n%s passed, %s failed\n' "$pass" "$fail"
  [ "$fail" -eq 0 ] || exit 2
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
# READ THE EXIT STATUS, not just the output. `git branch --show-current`
# answers with an EMPTY string on a detached HEAD -- a real answer, and
# "not main" is the right reading of it. It also produces an empty string
# when it could not answer at all: no git on PATH, or not a repository. Those
# are different facts, and collapsing them made this hook fail CLOSED on the
# three stamped paths whenever git was absent, refusing an edit on the exact
# reasoning this file's header rejects -- blocking a seat on a fact about its
# box. Same shape as #622, where a git command's stdout was read without ever
# reading its returncode. The stamp still refuses a branch that moved VERSION,
# so failing open here loses no enforcement.
if BRANCH=$(git branch --show-current 2>/dev/null); then
  BRANCH=${BRANCH:-DETACHED}
else
  exit 0
fi
PAYLOAD=$(cat)
# NO `|| exit 0` HERE, and that is not a style choice. `decide` exits 1 when it
# has decided to refuse, so `MSG=$(decide ...) || exit 0` swallowed every
# refusal and this hook was inert in production while its self-test reported
# 13 passed -- the second time in this one file that the tested helper was
# right and the untested wrapper around it was not. The verdict is the OUTPUT;
# a crash produces none, which is the fail-open path.
MSG=$(decide "$BRANCH" "$PAYLOAD")
if [ -n "$MSG" ]; then
  printf 'pre-edit: %s\n' "$MSG" >&2
  exit 2
fi
exit 0
