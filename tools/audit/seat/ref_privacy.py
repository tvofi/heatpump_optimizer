#!/usr/bin/env python3
"""Name a local path for publication, and refuse a push that would publish the host.

    python3 -I tools/audit/seat/ref_privacy.py slug <path> [--root NAME=DIR]...
    python3 -I tools/audit/seat/ref_privacy.py path <path>      (~/-relative for a posted text)
    python3 -I tools/audit/seat/ref_privacy.py body-lines <file> (rc 1: the lines a post would refuse)
    python3 -I tools/audit/seat/ref_privacy.py guard --ref <ref> [--message <text>]...
                                                     [--commits <rev> [--over <base>] [--strict] [-C <dir>]]
    python3 -I tools/audit/seat/ref_privacy.py scrub [--write] <file>...  (this host's spans, in place)
    python3 -I tools/audit/seat/ref_privacy.py --check [--ref <commit>]
    python3 -I tools/audit/seat/ref_privacy.py --self-test

WHY THIS EXISTS (#2310). wt_sync.sh named its `wip-sync/<slug>` refs after the
worktree's absolute path with only a `$HOME/` prefix stripped. A worktree that
was a session scratch under the temp root lay outside the home directory, and
the scratch's own name spells the home path with `/` turned to `-`. So the refs
kept the account name, and the uid in the temp root's name, in 70 remote ref
names and their snapshot commit messages. The owner's ruling: it never recurs.
This file is the one owner of that concern, in three parts.

SLUG. `slug(path, roots)` is the only way an instrument turns a local path into
a ref component. A path under a named root (wt_sync.sh names the repository's
main checkout `repo`) is `<name>-<path below it>`; any other path is
`ext-<leaf>-<hash>`: the leaf directory's name and the first 8 hex digits of the
sha256 of the resolved path. It is stable for one path, distinct for two
sharing a leaf, and recoverable to a path only by guessing that path whole. The
result is checked like a ref name below; a candidate that leaks falls back to
`ext-<hash>`, so no input yields a leaking slug. Each run of characters outside
`[A-Za-z0-9_]` becomes one `-`, trimmed at both ends: always a valid ref component.

GUARD. `refusal(ref, messages)` returns why a push would publish the host, or
None. Every instrument that composes a ref name or a commit message from a value
it does not fix itself calls it before `git push`; the `guard` subcommand is the
shell callers' form. The `--commits <rev>` flag adds the message, and the author and
committer email, of every commit under <rev> that no remote-tracking ref already
holds. These are the ones the push publishes for the first time. `--over
<base>` widens that to every commit under <rev> that <base> does not hold, so a
commit first published on another ref (a ci-probe/* or handoff/* push) is
judged when a pull request carries it (R10-FLY-NO-FOOTERS-PUSH-PATHS). A refusal
names its class and where, never the matched text. Text is judged as written
and URL-decoded once (`%2FUsers%2F<name>`). The classes, judged against the
host's own identity (`Identity.of_host`: $HOME, its resolved path, the passwd
home; $USER, $LOGNAME, the passwd name, the home's basename; the uid; the
hostname):
  home-directory  a home directory as a whole path, never inside a longer
                  segment (case-folded: macOS paths are);
  account-name    an account name as a whole word -- bounded by characters
                  outside [A-Za-z0-9], so `-Users-<name>-` counts;
  uid             `claude-<uid>`, the session temp root's name;
  scratch-root    `tmp/claude-<digits>`, `/` or `-` separated: ANY host's
                  session temp root, the shape the 70 refs carried;
  host-path       `/Users/<x>` or `/home/<x>`, a macOS per-user temp
                  (`/var/folders/`), or the dash-mangled `Users-<x>` form;
  unpublishable   (ref names and slugs only) a character outside
                  [A-Za-z0-9._/-];
  host-email      (author and committer emails only) a private-use domain
                  (`.local`, `.lan`, `.internal`, ...) or this host's own
                  name -- git's default identity is <user>@<hostname>.
  unnumbered-email  (author and committer emails only, P408) an address outside
                  the attributable grammar: `<digits>+<login>@users.noreply.github.com`
                  (the seat's 70032254+tvofi included), `[<digits>+]<name>[bot]@users.noreply.github.com`,
                  `noreply@github.com` as committer only, and an adopted
                  contributor's own address named by `--adopt-email <addr>`
                  (an author only). GitHub credits an unnumbered login to
                  whoever holds it; a placeholder (`t@t`, `seat@users.noreply...`)
                  credits nobody right. History is not rewritten; only added commits are judged.
  owner-only-id   a finding id of a dimension whose dev/audit/config/scopes.json
                  entry carries `owner_only: true` (`D<k>-<nn>` or
                  `D<k>-s<n>-<nn>`, any case): such a dimension publishes
                  nothing, and the id is the join key every public record
                  of a finding uses. A tripwire on that key, not a content
                  filter: its seat ids and its name stay public, and a
                  finding described without its id is not caught. The set
                  is read from this checkout's scopes.json; one that cannot
                  be read declares none.
Commit messages, and comment bodies, are judged on ATTRIBUTION's classes too
(a session link, a session or co-author trailer, the generated-by footer): no
host's identity, but the owner's ban on a tool's attribution (2026-10-22). The
guard judges only what the push publishes first, or what a pull request adds
over `--over`, so main's history is never charged.
The accounts `root`, `runner` and `user`, and names under three characters, are
not judged. The first three are the fixed accounts of a container, the
CI runner and the cloud seat image, public by construction. A shorter name
would refuse ordinary words.

THE HOST-PATH GRAMMAR is this module's: `HOME_DIR`, `PUBLIC_ACCOUNTS`,
`CLOUD_ROOTS`. tmp_paths.py imports them. The two apply one grammar to two
questions: here, whether a name PUBLISHES a host (a public account's home does
not); there, whether a tracked script DEPENDS on one machine (any home does,
bar the cloud image's two fixed roots).

CHECK. `--check` is the class rule as a standing registry (fixer.md step 8).
It enumerates every tracked file, at <ref> through `git grep`, holding a push
site. A push site is a non-comment line on which `git` (or `$GIT`/`${GIT}`, a `g`/`rgit` wrapper, or
a Python `git`/`g`/`run`/`sh` call) is followed by the word `push`. It is also
a continuation line opening `push` with a push option, `origin` or a variable.
Or it is a `gh api` call that writes a ref: `git/refs` or `git/tags`
with a field (`-f`, `-F`, `--field`, `--input`) or a POST/PATCH/PUT method, or
a `createRef`/`updateRef` mutation. Or it is a release that makes a tag: `gh release create`,
or `gh api .../releases` with a field or a write method. Or it
is `git send-pack`, or `gh api graphql -F query=@<file>`, whose mutation
is in a file the line does not show. The search covers `tools/`,
`.claude/workflows/` and `.github/workflows/`, less round evidence and vendored
code. Each such file must have an entry in PUSHERS below: `guarded` (the file
must call this module) or a stated reason it composes nothing a host could leak
into. A file with a site and no entry, a `guarded` entry that does not call this
module, and an entry whose file has no site are each refused, so the registry
cannot rot into an exemption. A `guarded` file must also read what it publishes
-- `--commits` on every guard call, or content_guard.py asked directly -- or
stand in UNREAD with the reason its push holds nothing to read.

CONTENT AT THE PUSH. `guard --commits` also has content_guard.py read every blob the commits hold and the base
(`--over`, else origin/main) does not; `--strict` adds the classes that only a pull request's checks would otherwise see.

CONTENT. `--check` also judges every line a diff adds to a tracked file since
the merge base with origin/main, with the classes above (round 4: the records
under dev/ and the ledger had published the home path in 128 files). A line the same diff
removes elsewhere is a move and is not charged; main's stock is not charged.
Every commit between that base and <ref> is read too (content_guard.py), so a line a
later commit of the same branch takes out is refused as well (R12-OWNER-HOME-PATH).
`scrub --write <file>...` is the remedy: this host's spans, rewritten in place.

WHAT IT DOES NOT CATCH. A push built across lines whose `push` line opens
with neither a push option, `origin` nor a variable. A `gh api` ref write
whose path and field sit on different lines. A commit written through the
Contents API (`gh api .../contents/<path>` with a `message` field), whose
message the guard never sees. A push through another wrapper
name or a git variable not named GIT. A guarded
file that gains a second, unguarded push (the registry is keyed on the file:
review owns the site). On a runner, an
account name standing alone, since a runner knows only its own. Compressed
content other than gzip (a .zip blob is judged as its compressed bytes, which
spell no path; a gzip blob is judged decompressed, `blob_text`). Text in an
encoding neither ASCII-compatible nor UTF-16. Also base64 (a path
inside an encoded run, as a .har or an HTML report embeds one, is judged as the
encoded text, which spells no path; no decoder is run, since decoding every
base64-looking run is not sound). Text encoded twice or JSON-escaped (`\\/Users\\/<x>`).
Another machine's account name, unless it sits in a `/Users/`, `/home/` or
`Users-` shape. An owner-only finding described without its id, or under an id
written with a separator other than `-`. And any owner-only id when this
checkout's scopes.json cannot be read.
"""

from __future__ import annotations

import gzip
import hashlib
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SELF = "tools/audit/seat/ref_privacy.py"
#: The fixed accounts of a container (root), the CI runner (runner) and the
#: cloud seat image (user, cloud-setup.sh): public by construction.
PUBLIC_ACCOUNTS = frozenset({"root", "runner", "user"})
#: Tool-runtime account names excluded from generic `account-name` word matching so
#: instrument and branch names stay publishable while their `/home/<name>` stays protected.
GENERIC_ACCOUNT_NAMES = frozenset({"antigravity"})
MIN_NAME = 3
HASH_HEX = 8

#: THE HOST-PATH GRAMMAR, owned here; tools/audit/seat/tmp_paths.py imports it.
#: HOME_DIR is one account's home directory, `/Users/<name>` or `/home/<name>`
#: (the name is HOME_NAME's characters); tmp_paths.py refuses every one a
#: tracked script depends on, public accounts included, bar the cloud roots.
HOME_NAME = r"[\w.-]+"
HOME_DIR = r"/(?:Users|home)/" + HOME_NAME
#: The cloud seat image's fixed roots under its public account (cloud-setup.sh):
#: the one home a tracked script may name (tmp_paths.py's `cloud` rule).
CLOUD_ACCOUNT = "user"
CLOUD_ROOTS = r"/home/" + CLOUD_ACCOUNT + r"/(?:heatpump_optimizer\b|wt/)"
#: A public account's name as a whole path segment.
_PUBLIC = r"(?:" + "|".join(sorted(PUBLIC_ACCOUNTS)) + r")"
#: What this guard refuses: a home directory that is not a public account's,
#: a macOS per-user temp, or the dash-mangled `Users-<name>` form.
_HOST_PATH = re.compile(
    r"/(?:Users|home)/(?!" + _PUBLIC + r"(?:/|$|[^\w.-]))[\w.-]"
    r"|/var/folders/"
    r"|(?<![A-Za-z0-9])Users-(?!" + _PUBLIC + r"(?:-|$|[^\w.]))[\w.]")
#: Private-use email domains: a git identity under one names a machine
#: (git's own default is <user>@<hostname>, often `.local`).
PRIVATE_EMAIL_SUFFIXES = (".local", ".localdomain", ".lan", ".internal", ".localhost", ".home.arpa")
_SCRATCH_ROOT = re.compile(r"tmp[/-]+claude-\d+(?![0-9])")
_DG = r"\." + "gemini"
_DC = r"\." + "claude"
_LOCAL_TOOL_TAIL = (
    r"~/(?:" + _DG + r"|" + _DC + r")(?:/[^\s\"'`<>()]*)?"
    r"|" + _DG + r"/(?:config|(?:antigravity(?:-(?:cli|ide))?|jetski)/(?:brain|conversations))(?:/[^\s\"'`<>()]*)?"
    r"|" + _DC + r"/(?:projects|todos|plans|settings\.local\.json|history\.jsonl)(?:/[^\s\"'`<>()]*)?"
)
_LOCAL_TOOL_PATH = re.compile(r"(?<![A-Za-z0-9_])(?:" + _LOCAL_TOOL_TAIL + r")(?![\w.-])", re.I)
_LOCAL_TOOL_SCRUB = re.compile(r"(?<![A-Za-z0-9_])(?:" + _LOCAL_TOOL_TAIL + r")", re.I)
_REF_CHARS = re.compile(r"^[A-Za-z0-9._/-]+$")
_SLUG_UNSAFE = re.compile(r"[^A-Za-z0-9_]+")


#: Homes that name no person: the no-home placeholder (Debian's `nobody`) and
#: a public account's own, the cloud seat's. A seat on one has no host identity
#: to hide; `_public_home` is the predicate.
NO_HOMES = frozenset({"/nonexistent", "/"})


def _public_home(home: str) -> bool:
    h = os.path.realpath(home) if home else ""
    return any(x.rstrip("/") in NO_HOMES or re.fullmatch(
        r"/(?:(?:Users|home)/)?" + _PUBLIC, x.rstrip("/")) is not None or x.rstrip("/") == "" for x in (home, h))


@dataclass(frozen=True)
class Identity:
    homes: tuple[str, ...]
    names: tuple[str, ...]
    uid: int | None
    hosts: tuple[str, ...] = ()
    #: Not the host's own: the owner-only dimensions of this checkout's
    #: scopes.json, carried here because every judged text already passes an
    #: Identity. Empty for an identity built by `made` without it.
    owner_only: tuple[str, ...] = ()

    @staticmethod
    def of_host() -> "Identity":
        homes, names = set(), set()
        for h in (os.environ.get("HOME", ""),):
            if h:
                homes.update({h, os.path.realpath(h)})
        for n in (os.environ.get("USER", ""), os.environ.get("LOGNAME", "")):
            names.add(n)
        uid = None
        if hasattr(os, "getuid"):
            uid = os.getuid()
            try:
                import pwd
                pw = pwd.getpwuid(uid)
                names.add(pw.pw_name)
                homes.add(pw.pw_dir)
            except (ImportError, KeyError):
                pass
        homes = {h for h in homes if not _public_home(h)}
        names.update(os.path.basename(h.rstrip("/")) for h in homes)
        import socket
        return Identity.made(homes, names, uid, {socket.gethostname()}, owner_only_dims())

    @staticmethod
    def made(homes, names, uid, hosts=(), owner_only=()) -> "Identity":
        hs = tuple(sorted({h.rstrip("/") for h in homes if h and h.rstrip("/")}))
        ns = tuple(sorted({n.casefold() for n in names
                           if len(n) >= MIN_NAME and n.casefold() not in PUBLIC_ACCOUNTS
                           and n.casefold() not in GENERIC_ACCOUNT_NAMES}))
        hn = {h.casefold().rstrip(".") for h in hosts if h}
        hn |= {h.split(".", 1)[0] for h in hn}
        return Identity(hs, ns, uid, tuple(sorted(h for h in hn if h and h != "localhost")),
                        tuple(sorted(d for d in owner_only if _DIM.fullmatch(d))))


SCOPES = "dev/audit/config/scopes.json"
_DIM = re.compile(r"D(?:[0-9]+|X0)")


def owner_only_dims(root: Path | None = None) -> tuple[str, ...]:
    """The dimensions `root`'s scopes.json declares owner-only (`owner_only: true`), the one
    declaration; () when the file cannot be read, which the docstring states as a blind spot."""
    import json
    try:
        table = json.loads(((root or ROOT) / SCOPES).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ()
    if not isinstance(table, dict):
        return ()
    return tuple(sorted(d for d, e in table.items() if isinstance(e, dict) and e.get("owner_only") is True))


def owner_only_id(text: str, dims) -> bool:
    """Whether `text` holds a finding id of one of `dims`: the dimension, an optional seat, two digits."""
    if not dims:
        return False
    return re.search(r"(?<![A-Za-z0-9])(?:" + "|".join(re.escape(d) for d in dims) + r")(?:-s[0-9]+)?-[0-9]{2}(?![0-9])",
                     text, re.I) is not None


def leaks(text: str, ident: Identity) -> list[str]:
    """The leak classes `text` or its URL-decoded form carries, in a fixed order, each once."""
    from urllib.parse import unquote
    decoded = unquote(text)
    if decoded == text:
        return _leaks(text, ident)
    both = set(_leaks(text, ident)) | set(_leaks(decoded, ident))
    return [c for c in CLASSES if c in both]


CLASSES = ("home-directory", "account-name", "uid", "scratch-root", "host-path", "owner-only-id", "local-tool-path")

#: TOOL ATTRIBUTION (R10-FLY-NO-FOOTERS, widened by R12-INSTR-REF-PRIVACY-ATTRIB / P805).
#: The owner's ruling (tvofi, 2026-10-22): "please have your seats not post claude code
#: footers, especially not with direct links to sessions". Then: "make this ban
#: persistent". .claude/settings.json's `attribution` turns the harness's own
#: lines off; these are the refusal for a seat that writes them anyway. Judged
#: on what a push or a post publishes -- a commit message, a comment body --
#: never on tracked content, since the tree names these lines to forbid them.
#: A trailer is a trailer only at the start of a line, as git reads one, so
#: prose quoting one mid-line passes. Human co-author trailers (including
#: numbered GitHub noreply addresses and ambiguous first names followed by a
#: surname or ordinary address) and repo bots stay accepted. `policy_lint.mjs`'s
#: body contract keeps the second reader (pr-contract runs only the base's
#: programs, and this file is not one). `agreement.mjs`'s `attribution` pair holds
#: the two to one answer. So both read on the same terms: ASCII case folding,
#: explicit word edges, and \r, \r\n, U+2028 and U+2029 read as \n, where
#: JavaScript's `^` and `$` open and close a line.
_TOOL_NAME = (
    r"(?:Claude|Cursor|Codex|ChatGPT|Copilot|GitHub[ \t]+Copilot|OpenAI[ \t]+Codex"
    r"|Gemini|Antigravity|Google[ \t]+Antigravity|Google[ \t]+Jules|google-labs-jules"
    r"|copilot-swe-agent|devin-ai-integration|chatgpt-codex-connector|gemini-code-assist|gemini-cli"
    r"|cursor-agent|cursoragent|Devin[ \t]+AI|Aider|Roo[ \t]*Code|Roomote|OpenCode|Windsurf|Codeium"
    r"|Qwen[ \t-]?Coder|Kilo[ \t]*Code|Factory[ \t]+Droid|Sweep[ \t]+AI|sweep-ai|ZCode"
    r"|Sourcegraph[ \t]+Cody|GPT-[0-9]+)"
)
_AMBIG_TOOL = r"(?:Devin|Jules|Cline|Cody|Amp|Kiro|Droid|Cascade|Augment)"
_TOOL_BOT_NAME = (
    r"(?:claude|copilot|cursor|codex|devin|jules|gemini|antigravity"
    r"|aider|cline|opencode|windsurf|augment|sweep|factory|qwen|zcode)[A-Za-z0-9_-]*\[bot\]"
)
#: The lookbehind names the local part's own characters, so a run is entered once,
#: at its start; _TOOL_EMAIL's narrower one leaves `%`, `[` and `]` runs quadratic.
_TOOL_EMAIL_AGENT_DOMAIN = (
    r"(?<![A-Za-z0-9._%+\[\]-])[A-Za-z0-9._%+\[\]-]+@(?:[A-Za-z0-9-]+\.)*"
    r"(?:aider\.chat|cline\.bot|roocode\.com|opencode\.ai|ampcode\.com|devin\.ai|sweep\.dev)"
)
_TOOL_EMAIL_VENDOR = (
    r"(?:noreply|no-reply|agent|bot|ai|swe-agent|claude|codex|chatgpt|cursoragent|cursor-agent"
    r"|cursor|copilot|devin|jules|gemini|antigravity|windsurf|codeium|augment|droid|cody|qwen-coder|zcode)"
    r"(?:[-_]?(?:bot|agent|ai|cli|code|swe-agent))?(?:\[bot\])?"
    r"@(?:[A-Za-z0-9-]+\.)*(?:anthropic\.com|openai\.com|chatgpt\.com|cursor\.(?:com|sh)|anysphere\.co"
    r"|cognition(?:-labs)?\.ai|cognition-labs\.com|codeium\.com|windsurf\.(?:com|ai)|augmentcode\.com"
    r"|factory\.ai|sourcegraph\.com|alibabacloud\.com|z\.ai)"
)
_TOOL_EMAIL_EXPLICIT = (
    r"(?:cursoragent|cursor-agent|copilot-swe-agent|devin-ai-integration|google-labs-jules"
    r"|chatgpt-codex-connector|gemini-code-assist|gemini-cli|claude-code|factory-droid|sweep-ai)"
    r"(?:\[bot\])?@[A-Za-z0-9.-]+"
    r"|(?:gemini|jules|antigravity)@google\.com"
    r"|copilot(?:\[bot\])?@github\.com"
)
_TOOL_EMAIL_GH_NOREPLY = (
    r"(?:[0-9]+\+)?(?:"
    r"(?:claude|claude-code|copilot|copilot-swe-agent|cursor|cursor-agent|cursoragent"
    r"|codex|chatgpt-codex-connector|devin-ai-integration|google-labs-jules"
    r"|gemini-code-assist|gemini-cli|antigravity|aider|opencode|windsurf"
    r"|codeium|augmentcode|factory-droid|sweep-ai|qwen-coder|zcode)(?:\[bot\])?"
    r"|(?:devin|jules|cline|cody|amp|kiro)\[bot\]"
    r")@users\.noreply\.github\.com"
)
_TOOL_EMAIL = (
    r"(?<![A-Za-z0-9._+-])(?:"
    + _TOOL_EMAIL_AGENT_DOMAIN
    + "|" + _TOOL_EMAIL_VENDOR
    + "|" + _TOOL_EMAIL_EXPLICIT
    + "|" + _TOOL_EMAIL_GH_NOREPLY
    + r")(?![A-Za-z0-9.-])"
)
ATTRIBUTION = (
    ("session-link",
     r"(?<![A-Za-z0-9-])(?:"
     r"claude\.ai/code/session_"
     r"|cursor\.com/agents/[A-Za-z0-9_]"
     r"|chatgpt\.com/(?:codex/tasks|share)/[A-Za-z0-9_]"
     r"|chatgpt\.com/s/t_[A-Za-z0-9_]"
     r"|codex\.openai\.com/tasks/[A-Za-z0-9_]"
     r"|devin\.ai/sessions/[A-Za-z0-9_]"
     r"|jules\.google\.com/(?:session|task)s?/[A-Za-z0-9_]"
     r"|opencode\.ai/s/[A-Za-z0-9_]"
     r"|ampcode\.com/threads/[A-Za-z0-9_]"
     r"|factory\.ai/sessions/[A-Za-z0-9_]"
     r"|github\.com/copilot/tasks/[A-Za-z0-9_]"
     r"|copilot-workspace\.githubnext\.com/[A-Za-z0-9_]"
     r"|github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/tasks/[A-Za-z0-9_]"
     r")"),
    ("session-trailer",
     r"^[ \t]*(?:Claude|Cursor|Codex|ChatGPT|Copilot|Gemini|Antigravity"
     r"|Devin|Jules|Aider|Cline|OpenCode|Windsurf|Amp|Augment|ZCode)-Session[ \t]*:"),
    ("co-author-trailer",
     r"^[ \t]*Co-Authored-By[ \t]*:(?:"
     + r"[ \t]*(?:" + _TOOL_NAME + "|" + _TOOL_BOT_NAME + r")(?![A-Za-z0-9_])"
     + r"|[ \t]*" + _AMBIG_TOOL + r"(?=[ \t]*(?:\[bot\]|(?:AI|Bot|Agent|CLI|Code)(?![A-Za-z0-9_])|$))"
     + r"|[^\r\n\u2028\u2029]*" + _TOOL_EMAIL
     + r")"),
    ("generated-footer",
     r"^[^A-Za-z0-9\r\n\u2028\u2029]*Generated (?:with|by) \[?(?:"
     r"Claude(?:[ \t]+Code)?|Cursor|Codex|OpenAI[ \t]+Codex|ChatGPT|Copilot|GitHub[ \t]+Copilot"
     r"|Gemini(?:[ \t]+(?:CLI|Code[ \t]+Assist))?|Antigravity|Google[ \t]+Antigravity"
     r"|Devin|Google[ \t]+Jules|Aider|Cline|Roo[ \t]*Code|OpenCode|Windsurf"
     r"|Augment(?:[ \t]+Code)?|Amp(?:[ \t]+Code)?|Factory[ \t]+Droid|Sweep[ \t]+AI|ZCode"
     r")(?![A-Za-z0-9_])"),
)
_ATTRIBUTION = tuple((c, re.compile(p, re.I | re.M | re.A)) for c, p in ATTRIBUTION)


def attribution(text: str) -> list[str]:
    """The attribution classes `text` carries, in a fixed order."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u2028", "\n").replace("\u2029", "\n")
    return [c for c, r in _ATTRIBUTION if r.search(text)]


def _repeated_classes(src: str):
    """Every repeated character class of `src`, as (the shortest text reaching it, the class),
    and every class and literal character it reads. ValueError on syntax this does not read,
    so a new construct reddens the probe rather than leaving it unprobed."""
    contexts, classes, literals, pos = [], [], set(), 0

    def branch(lead: str) -> str:
        nonlocal pos
        text = lead
        while pos < len(src) and src[pos] not in "|)":
            if src[pos] == "(":
                opened = re.compile(r"\((?:\?(?::|=|!|<!|<=))?").match(src, pos).group()
                pos += len(opened)
                atom = group(text)[len(text):]
                if opened not in ("(", "(?:"):
                    atom = ""
                cls = None
            else:
                token = re.compile(r"\[\^?(?:\\.|[^\]\\])+\]|\\[^A-Za-z0-9]|[^\\\[.{}*+?]").match(src, pos)
                if token is None:
                    raise ValueError(f"unread syntax at {src[pos:pos + 12]!r}")
                token = token.group()
                pos += len(token)
                cls = token if token[0] == "[" else None
                if cls:
                    classes.append(cls)
                    atom = next(c for c in _PROBE_CHARS if re.match(cls, c))
                else:
                    atom = "" if token in "^$" else token[-1]
                    literals.update(atom)
            quant = src[pos:pos + 1]
            if quant and quant in "*+?":
                pos += 1
                if cls and quant != "?":
                    contexts.append((text, cls))
                if quant != "+":
                    atom = ""
            text += atom
        return text

    def group(lead: str) -> str:
        nonlocal pos
        found = [branch(lead)]
        while src[pos:pos + 1] == "|":
            pos += 1
            found.append(branch(lead))
        pos += 1
        return min(found, key=len)

    group("")
    if pos != len(src) + 1:
        raise ValueError(f"unbalanced group at {pos}")
    return contexts, classes, literals


_PROBE_CHARS = "a" + "".join(map(chr, range(33, 127))).replace("a", "") + " \t\u00e9"


def backtracking_cases(src: str) -> list[tuple[str, str]]:
    """(lead, unit) pairs whose `lead + unit * n` drives every repeated class of `src`: each
    character the class accepts, that character's kind against every other kind, and the lead
    itself. A kind is the characters the expression's classes and punctuation cannot tell apart."""
    contexts, classes, literals = _repeated_classes(src)
    kinds: dict = {}
    for c in _PROBE_CHARS:
        kinds.setdefault((c in literals and not c.isalnum() and c,
                          *(bool(re.match(k, c, re.I | re.A)) for k in classes)), c)
    cases: dict = {}
    for lead, cls in contexts:
        accepts = [c for c in _PROBE_CHARS if re.match(cls, c, re.I | re.A)]
        units = accepts + [x + y for x in kinds.values() if x in accepts for y in kinds.values() if x != y]
        cases.update(dict.fromkeys((lead, u) for u in units + [lead] * bool(lead)))
    return list(cases)


def email_leaks(email: str, ident: Identity) -> list[str]:
    """`host-email` when a git identity's domain names a machine: a private-use
    suffix, or this host's own name; `anthropic-identity` for an @anthropic.com
    address, which is a runner whose identity was never set (a seat commits as
    hpo-fixer). Any other public domain (a noreply address) passes."""
    domain = email.rsplit("@", 1)[-1].casefold().rstrip(".>")
    if (domain == "localhost" or domain.endswith(PRIVATE_EMAIL_SUFFIXES)
            or domain in ident.hosts or domain.split(".", 1)[0] in ident.hosts):
        return ["host-email"]
    if domain == "anthropic.com" or domain.endswith(".anthropic.com"):
        return ["anthropic-identity"]
    return []


#: A home directory is a whole path, never inside a longer segment on either
#: side (`roles/root-cause.md` is not the cloud seat's `/root`); after `file://`
#: or a quote, and before `/`, a full stop or punctuation, it is. Case-folded:
#: macOS paths are. scrub() rewrites exactly the spans this matches.
def _home_re(home: str) -> str:
    return r"(?<![\w.-])" + re.escape(home) + r"(?![\w-]|\.[\w-])"


def _leaks(text: str, ident: Identity) -> list[str]:
    folded, found = text.casefold(), []
    if any(re.search(_home_re(h.casefold()), folded) for h in ident.homes):
        found.append("home-directory")
    if any(re.search(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", folded) for n in ident.names):
        found.append("account-name")
    if ident.uid is not None and re.search(rf"(?<![A-Za-z0-9])claude-{ident.uid}(?![0-9])", text):
        found.append("uid")
    if _SCRATCH_ROOT.search(text):
        found.append("scratch-root")
    if _HOST_PATH.search(text):
        found.append("host-path")
    if owner_only_id(text, ident.owner_only):
        found.append("owner-only-id")
    if _LOCAL_TOOL_PATH.search(folded):
        found.append("local-tool-path")
    return found


#: The numbered noreply grammar (P408). GitHub credits `<login>@users.noreply.github.com`
#: to whichever account holds that login, so an unnumbered one credits a stranger;
#: the number pins the account. Anything outside this grammar, a placeholder
#: (`t@t`, `fixer@invalid`) or a runner default included, is refused; `noreply@github.com`
#: is the web-merge committer, so it is admitted as a committer only. The seat identity
#: (70032254+tvofi@...) is a numbered address and needs no entry of its own.
_NOREPLY = r"@users\.noreply\.github\.com"
_NUMBERED = re.compile(r"\d+\+[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?" + _NOREPLY, re.I)
_BOT = re.compile(r"(?:\d+\+)?[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?\[bot\]" + _NOREPLY, re.I)


#: What a refused seat runs to self-correct (the coordinator's ruling). A plain
#: `git config` inside a worktree writes the repository's shared config, so the
#: per-worktree form is named; `--author` fixes one commit, and a committer
#: needs the environment or `-c`.
PIN_HINT = ("ref_privacy: pin the seat identity, then re-author the commits: "
            "`git -c user.name=tvofi -c user.email=70032254+tvofi@users.noreply.github.com commit ...`, "
            "or `git commit --author='tvofi <70032254+tvofi@users.noreply.github.com>'`, "
            "or for a worktree `git config extensions.worktreeConfig true && git config --worktree user.email "
            "70032254+tvofi@users.noreply.github.com` (a plain `git config` there writes the shared repo config); "
            "then `git rebase --exec 'git commit --amend --no-edit --reset-author' <base>`.")


def email_shape(email: str, committer: bool = False, adopted=()) -> list[str]:
    """`unnumbered-email` when `email` is outside the attributable grammar, else [].
    `adopted` is an outside contributor's own address, named per adoption: it
    admits an author only, as the adopter is the committer of what it adopts."""
    e = email.strip().strip("<>")
    if (_NUMBERED.fullmatch(e) or _BOT.fullmatch(e) or (committer and e.casefold() == "noreply@github.com")
            or (not committer and e.casefold() in {a.casefold() for a in adopted})):
        return []
    return ["unnumbered-email"]


def refusal(ref: str, messages=(), ident: Identity | None = None, emails=(), adopted=()) -> str | None:
    """Why pushing `ref` with these commit messages and identities would publish the host,
    or a message carries a tool's attribution, or an identity GitHub would misattribute
    (`email_shape`), or None."""
    ident = ident or Identity.of_host()
    why = leaks(ref, ident)
    if not _REF_CHARS.match(ref):
        why.append("unpublishable")
    if why:
        return f"{', '.join(why)} in the ref name"
    for where, msg in messages:
        why = leaks(msg, ident) + attribution(msg)
        if why:
            return f"{', '.join(why)} in {where}"
    for where, email in emails:
        why = email_leaks(email, ident) or email_shape(email, "committer email" in where, adopted)
        if why:
            return f"{', '.join(why)} in {where}"
    return None


#: The classes a comment body is judged on: this host's own identity, and any
#: session temp root. A comment may quote another home (a planted fixture's
#: home under another account), so the generic host-path class is a ref-name rule only.
BODY_CLASSES = ("home-directory", "account-name", "uid", "scratch-root", "owner-only-id", "local-tool-path")


def body_refusal(text: str, ident: Identity | None = None) -> str | None:
    """Why posting this comment or review body would publish this host, or carries a
    tool's attribution, or None."""
    why = [c for c in leaks(text, ident or Identity.of_host()) if c in BODY_CLASSES] + attribution(text)
    return f"{', '.join(why)} in the body" if why else None


def body_lines(text: str, ident: Identity | None = None) -> list[str]:
    """`line <n>: <why>` for each line body_refusal refuses, or the whole body's
    refusal when no one line carries it; [] when the body would post (P76: a
    verdict refused at post for its line 15 cost a full re-review)."""
    ident = ident or Identity.of_host()
    whole = body_refusal(text, ident)
    if whole is None:
        return []
    bad = [f"line {i}: {w}" for i, ln in enumerate(text.split("\n"), 1) if (w := body_refusal(ln, ident))]
    return bad or [whole]


def home_relative(path: str, home: str | None = None) -> str:
    """A local path as a posted text names it: `~/<rest>` under the home
    directory (as written or resolved), else unchanged. A reader resolves `~`
    against its own $HOME (app_approve.sh's evidence gate)."""
    home = os.environ.get("HOME", "") if home is None else home
    for h in dict.fromkeys((home.rstrip("/"), os.path.realpath(home).rstrip("/") if home else "")):
        if h and (path == h or path.startswith(h + "/")):
            return "~" + path[len(h):]
    return path


def slug(path: str, roots=(), ident: Identity | None = None) -> str:
    """A ref component for a local path that names nothing about the host."""
    ident = ident or Identity.of_host()
    real = os.path.realpath(path)

    def clean(s: str) -> str:
        return _SLUG_UNSAFE.sub("-", s).strip("-")

    digest = hashlib.sha256(real.encode()).hexdigest()[:HASH_HEX]
    cand = None
    for name, root in roots:
        rroot = os.path.realpath(root)
        if real == rroot or real.startswith(rroot.rstrip("/") + "/"):
            cand = clean(f"{name}-{real[len(rroot):]}")
            break
    if cand is None:
        cand = clean(f"ext-{os.path.basename(real)}-{digest}")
    if refusal(cand, (), ident) is not None or not cand:
        cand = f"ext-{digest}"
    return cand


def published(rev: str, cwd: str | None = None, over: str | None = None) -> tuple[list, list]:
    """(messages, emails), each a list of (where, text), for every commit under
    `rev` that no remote-tracking ref holds: what the push publishes first. With
    `over`, every commit under `rev` that `over` does not hold instead: what a
    pull request adds over its base, wherever each commit was first published."""
    fence = ["--remotes"] if over is None else [over]
    out = subprocess.run(["git", "log", "--format=%H%x1f%ae%x1f%ce%x1f%B%x1e", rev, "--not", *fence],
                         cwd=cwd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"git log {rev} --not {fence[0]} exited {out.returncode}")
    messages, emails = [], []
    for rec in out.stdout.split("\x1e"):
        rec = rec.strip("\n")
        if rec:
            sha, ae, ce, msg = rec.split("\x1f", 3)
            messages.append((f"the message of {sha[:12]}", msg))
            emails += [(f"the author email of {sha[:12]}", ae), (f"the committer email of {sha[:12]}", ce)]
    return messages, emails


# ---------------------------------------------------------------------------
# The registry: every tracked file with a push site, and its disposition.

GUARDED = "guarded"
PUSHERS = {
    "tools/audit/seat/wt_sync.sh": (GUARDED, "the #2310 instrument: a slug from slug(), its one push guarded, content included"),
    "tools/audit/seat/body_push.sh": (GUARDED, "ref from the topic argument; the commit it publishes, read back"),
    "tools/audit/seat/content_guard.py": ("fixture", "its one push is the self-test's, into a bare repository it makes, with no "
                                          "network transport allowed; it is the content arm of the guard itself"),
    "tools/audit/seat/origin_scan.py": ("fixture", "its pushes are the self-test's, into a bare repository it makes, with no "
                                        "network transport allowed; the scan only fetches"),
    "tools/audit/seat/heartbeat.sh": (GUARDED, "the constant ref heartbeat/orchestrator, message from --message; "
                                      "its self-test pushes go to a temp bare repository"),
    "tools/audit/seat/bus.sh": (GUARDED, "_post's ref from family and number, message from the caller; "
                                "its self-test pushes go to a temp bare repository"),
    "tools/audit/seat/state_docs.py": (GUARDED, "message from --message or the regenerated names; "
                                       "its self-test pushes go to a temp bare repository"),
    "tools/audit/seat/roster_edit.py": (GUARDED, "branch and message composed from arguments; "
                                        "its self-test pushes go to a temp bare repository"),
    "tools/pr/app_push.sh": (GUARDED, "every pull request's push: the branch argument and each commit "
                             "the push publishes; its self-test pushes go to a temp bare repository"),
    "tools/pr/prepr_receipt.py": (GUARDED, "adds a refs/prepr-receipts/<tree>-<lanes>-<commit> refspec to its "
                                  "caller's push, the receipt's message through ref_privacy.refusal; its "
                                  "self-test pushes go to a temp bare repository"),
    "tools/pr/push.sh": (GUARDED, "the retired author path (decision 0011) still pushes a branch"),
    "tools/release/stamp.py": (GUARDED, "the stamp commit's message carries the --title argument"),
    "tools/audit/seat/prune_refs.py": (GUARDED, "writes archive/<branch> tags through gh api git/refs: "
                                       "a permanent name from a branch it does not fix (round 2)"),
    "tools/audit/seat/ci_probe.py": (GUARDED, "pushes only ci-probe/<name> refs, the name and the log line through "
                                     "ref_privacy.refusal; its self-test pushes go to a temp bare repository"),
    "tools/ci/record.py": (GUARDED, "the test box's testbox/<pr>/<head>/<n>: ref, message and emails through "
                           "ref_privacy.refusal, every log through content_guard.refusal"),
    "tools/ci/record_selftest.py": ("fixture", "its pushes go into the throwaway bare repository it makes"),
    "tools/pr/merge_main_bot.py": ("republishes", "pushes a merge onto a pull request's own branch, "
                                   "a name the remote already holds, under the constant SUBJECT"),
    "tools/audit/seat/merge_train.py": ("republishes", "deletes merged branches the remote already "
                                        "holds; its other push is the self-test's stub"),
    ".github/workflows/tests.yml": ("republishes", "on a runner, constant-message bot commits onto the "
                                    "pull request's own branch"),
    ".github/workflows/nightly.yml": ("republishes", "on a runner, constant-message bot commits onto "
                                      "record/autofix or main (nightly kills), moved out of tests.yml"),
    "tools/audit/seat/toolchain.py": ("republishes", "moves the constant ref toolchain/stable to a commit "
                                      "origin/main already holds; it composes no name, message or commit"),
    "tools/audit/seat/closeout.py": ("fixture", "its pushes are the self-test's, into a temp bare repository; "
                                     "the live ref writes are prune_refs.py's, which is guarded"),
    "tools/pr/app_approve.sh": ("fixture", "its pushes are the self-test's, into a temp bare repository"),
    "tools/audit/seat/batch_build_selftest.py": ("fixture", "its pushes go into the throwaway bare repository each case "
                                                 "makes; batch_build.py itself only reads refs (ls-remote, fetch)"),
    "tools/pr/app_comment.sh": ("fixture", "its pushes are the self-test's, into a temp bare repository; "
                                "the carry it tests only fetches"),
    "tools/audit/seat/ledger.py": ("fixture", "its pushes are the self-test's, into a temp bare repository; "
                                   "the ledger itself only reads refs (ls-remote, fetch)"),
    "tools/audit/seat/review_strength.py": ("fixture", "its one push is the --fetch self-test's, into a temp "
                                            "bare repository; the tool itself only fetches"),
    "tools/audit/seat/pr_args.sh": ("fixture", "its self-test's stub app_push.sh pushes the branch it is given "
                                    "into a scratch origin repository; the file pushes nothing else"),
    "tools/audit/seat/r9_rc_bus_fetchhead.sh": ("fixture", "a regression harness: every push goes to a "
                                                "temp bare repository"),
    "tools/pr/prepr.sh": ("fixture", "its pushes are the --self-test's handoff/zz-lint probe heads, into "
                          "the temp bare repository its origin is pointed at; prepr itself only reads"),
    ".github/workflows/release.yml": ("shape-checked", "`gh release create` makes the tag on origin, and the "
                                      "step before refuses any TAG not matching ^v[0-9]+\\.[0-9]+\\.[0-9]+$, "
                                      "so no host text reaches the name (round 3)"),
    "tools/policy/fragments_sync.mjs": ("fixture", "a `git push` string fed to its own lint as a fixture"),
    "tools/audit/seat/session_yield.py": ("fixture", "reads a transcript's `git push` commands as text to "
                                          "classify a refusal's outcome; its self-test's are fixture lines, "
                                          "and the module runs no git"),
    "tools/audit/seat/token_ledger.py": (GUARDED, "publish-cloud delegates remote pushes to "
                                         "cloud_dispatch.publish_tree_updates, calls ref_privacy.refusal on "
                                         "session ids, validated TSV rows and telemetry refs; its own `git push` "
                                         "calls are self-test fixtures into a throwaway bare repository"),
    "tools/policy/check-wave-script.mjs": ("fixture", "the P3 driver's assertion that the handoff "
                                            "prompt names the constant plan/r<round> push; a literal "
                                            "matched by a regex, never run"),
    "tools/audit/seat/gh_read.py": ("fixture", "its self-test's `gh api` ref-write argvs are strings fed to "
                                    "is_read, which must refuse them; the module runs no subprocess"),
    "tools/audit/seat/cloud_dispatch.py": (GUARDED, "the group path publishes dispatch/<role>-<topic> "
                                           "(a roster branch tail), ref_privacy.refusal on the ref and message; "
                                           "its reviewer prompt names probe/rev-<pr>-<nonce8> from a PR number "
                                           "and 8 hex digits, under a constant seat identity; its fixer prompt names "
                                           "handoff-wip/<topic> step pushes, judged by the seat's own guard "
                                           "like any push"),
    ".claude/workflows/audit-find.js": ("prompt", "an agent prompt naming handoff/audit-r<round>-... "
                                        "refs from round and box numbers; its owner-only prompts "
                                        "name a push only to forbid it"),
    ".claude/workflows/audit-verify.js": ("prompt", "its owner-only prompts name a push only to forbid "
                                          "it: that branch composes no ref and pushes nothing"),
    ".claude/workflows/audit-plan.js": ("prompt", "an agent prompt naming the constant plan/r<round> "
                                         "ref from the round number, and telling it to run ref_privacy's "
                                         "guard first"),
}

# A guarded file reads what its push holds (content_guard.py), or says here why the push holds nothing to read.
UNREAD = {
    "tools/audit/seat/heartbeat.sh": "its one commit is on the empty tree",
    "tools/pr/prepr_receipt.py": "the receipt it adds is a commit on the empty tree; the branch in the same push is its "
                                 "caller's, app_push.sh or body_push.sh, which reads it",
    "tools/audit/seat/prune_refs.py": "it tags commits the remote already holds; it makes none",
    "tools/audit/seat/token_ledger.py": "it publishes through cloud_dispatch.publish_tree_updates, which reads it; its own push "
                                        "lines are the self-test's, to a local origin",
}

_GH_WRITE = (r"(?:(?<![\w-])-[fF](?![\w-])|--(?:raw-)?field\b|--input\b"
             r"|(?:-X|--method)[\"',\s=]*(?:POST|PATCH|PUT)\b)")
_SITE = re.compile(
    r"(?:\b(?:git|rgit)\b|\$\{?(?i:git)\}?(?![\w]))[^\n]*?(?<![\w.-])push(?![\w-])"
    r"|\bgh\b[^\n]*?\bapi\b(?=[^\n]*git/(?:refs|tags)\b)(?=[^\n]*" + _GH_WRITE + r")"
    r"|\bgh\b[^\n]*?\bapi\b[^\n]*\b(?:createRef|updateRef)\b"
    r"|\bgit\b[^\n]*?(?<![\w.-])send-pack(?![\w-])"
    r"|\bgh\b[^\n]*?\bapi\b[^\n]*\bgraphql\b[^\n]*(?:(?<![\w-])-F|--field)[\"',\s=]*query=@"
    r"|\bgh\s+release\s+create\b"
    r"|\bgh\b[^\n]*?\bapi\b(?=[^\n]*/releases\b)(?=[^\n]*" + _GH_WRITE + r")"
    r"|(?:^|[;&|(]\s*)g\s+push\b"
    r"|^\s*push\s+(?:--(?:force|set-upstream|no-verify|delete|atomic|push-option)|-[fqu]\b|origin\b|\"?\$)"
    r"|\b(?:git|g|run|runner|sh|_git|_rg)\([^)\n]*[\"']push[\"']")
_COMMENT = re.compile(r"^\s*(?:#|//|\*)")
_GUARD_CALL = (re.compile(r"ref_privacy\.py\b"), re.compile(r"\bguard\s+--ref\b"))
_GUARD_PY = re.compile(r"\bref_privacy\.refusal\(")


def calls_guard(text: str) -> bool:
    """A shell caller names the module and runs `guard --ref`; a Python one calls refusal()."""
    return all(r.search(text) for r in _GUARD_CALL) or bool(_GUARD_PY.search(text))


_READ_PY = re.compile(r"\bcontent_guard(?:\"\))?\.(?:refusal|pushed)\(")


def reads_content(text: str) -> bool:
    """Every shell `guard --ref` call names --commits, or a Python caller asks content_guard."""
    calls = [ln for ln in text.replace("\\\n", " ").splitlines() if _GUARD_CALL[1].search(ln) and not _COMMENT.match(ln)]
    return bool(_READ_PY.search(text)) or bool(calls) and all("--commits" in ln for ln in calls)


def scope(path: str) -> bool:
    """tmp_paths.py's instrument scope (its one owner), narrowed to the pushing trees."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import tmp_paths
    if path == SELF or re.match(r"tools/audit/archscore/planted/|tools/policy/vendor/", path):
        return False
    return path.startswith(("tools/", ".claude/workflows/", ".github/workflows/")) and tmp_paths.scope(path)


def sites(lines) -> dict[str, list[int]]:
    found: dict[str, list[int]] = {}
    for path, n, text in lines:
        if scope(path) and not _COMMENT.match(text) and _SITE.search(text):
            found.setdefault(path, []).append(n)
    return found


def registry_refusals(found: dict[str, list[int]], text_of, registry=PUSHERS, unread=UNREAD) -> list[str]:
    out = []
    for path, ns in sorted(found.items()):
        if path not in registry:
            out.append(f"{path}:{ns[0]}: a push site in a file PUSHERS does not name: guard it "
                       f"(ref_privacy.py guard / ref_privacy.refusal) and register it, or register why not")
        elif registry[path][0] == GUARDED and not calls_guard(text_of(path)):
            out.append(f"{path}: registered {GUARDED} but calls no ref_privacy guard")
        elif registry[path][0] == GUARDED and reads_content(text_of(path)) == (path in unread):
            out.append(f"{path}: " + ("reads its content; drop its UNREAD entry" if path in unread else
                                      f"registered {GUARDED} but its push goes out unread: pass --commits or ask content_guard, or say why in UNREAD"))
    for path in sorted(set(registry) - set(found)):
        out.append(f"{path}: registered in PUSHERS but holds no push site; drop the entry")
    return out


# The prefilter is strict POSIX ERE, no backslash escape at all: `git grep -E`
# hands it to the platform's regcomp, and BSD's (macOS) has no `\b`, so a
# `\bpush\b` there matched nothing a GNU seat's matched (#2554). The word
# boundaries are `_SITE`'s, in Python's re on every platform; this only narrows.
_GREP_PATTERN = "push|send-pack|graphql|git/(refs|tags)|createRef|updateRef|release +create|/releases"


def grep(ref: str, root: Path = ROOT) -> list[tuple[str, int, str]]:
    out = subprocess.run(["git", "grep", "-n", "-I", "-E", _GREP_PATTERN, ref, "--",
                          "tools", ".claude/workflows", ".github/workflows"],
                         cwd=root, capture_output=True, text=True)
    if out.returncode not in (0, 1):
        raise RuntimeError(f"git grep exited {out.returncode}: {out.stderr.strip()}")
    lines = []
    for line in out.stdout.splitlines():
        _, path, n, text = line.split(":", 3)
        lines.append((path, int(n), text))
    return lines


def check(ref: str, root: Path = ROOT, registry=PUSHERS, unread=UNREAD) -> int:
    found = sites(grep(ref, root))
    if not found:
        print("ref_privacy: REFUSE: the scan found no push site at all, so it checked nothing", file=sys.stderr)
        return 1

    def text_of(path: str) -> str:
        return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=root, capture_output=True,
                              text=True, check=True).stdout

    bad = registry_refusals(found, text_of, registry, unread)
    base, added, refused = content_check(ref, root)
    bad += refused
    for line in bad:
        print(f"ref_privacy: REFUSE {line}", file=sys.stderr)
    guarded = sum(1 for p in found if registry.get(p, ("",))[0] == GUARDED)
    print(f"ref_privacy --check at {ref}: {len(found)} file(s) with a push site, {guarded} guarded, "
          f"{len(added)} line(s) added since {(base or 'nothing')[:12]} judged, {len(bad)} refused")
    return 1 if bad else 0


# ---------------------------------------------------------------------------
# Tracked content: what a diff adds is judged like a ref name (#2310's third
# part). A tracked record publishes on every clone, so a home path in an
# evidence log is the 70 refs' leak with a longer life. Only lines a diff ADDS
# are judged, against the merge base with origin/main (tmp_paths.ledger_base,
# its one owner): main's stock is not charged to every branch, and a line the
# same diff removes is a move, not an addition. The classes are CLASSES: on a
# runner the identity is a public account, so the host-path and scratch-root
# shapes are what judge there; on a seat its own home, name and uid join them.
# The remedy is `scrub`, which rewrites only this host's spans.

def content_check(ref: str, root: Path = ROOT, ident: Identity | None = None):
    """(base, added lines, refusals) for `ref` against tmp_paths.ledger_base: what --check runs."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import tmp_paths
    base = tmp_paths.ledger_base(ref, root)
    if base is None:
        print(f"ref_privacy: content SKIP -- no merge base with origin/main and no parent of {ref}")
        return None, [], []
    added = added_lines(base, ref, root)
    refused = name_refusals(added_names(base, ref, root), ident) + content_refusals(added, ident)
    if not refused:  # a line one commit adds and a later one takes out is published by the branch, and no diff shows it
        import content_guard
        refused = [f"a commit of this branch: {ln}; rebuild the branch without that commit"
                   for ln in content_guard.refusal(str(root), ref, over=base, ident=ident)]
    return base, added, refused


def added_names(base: str, ref: str, cwd: Path = ROOT) -> list[str]:
    """Every path `ref` holds that `base` did not: an added, renamed or copied file's name
    (round 3). A name publishes on every clone as surely as content: #2310 began as the
    dash-mangled home of a project directory, `-Users-<name>-...`, in a ref name."""
    got = subprocess.run(["git", "diff", "--no-renames", "--name-only", "--diff-filter=A", "-z", base, ref],
                         cwd=cwd, capture_output=True)
    if got.returncode != 0:
        raise RuntimeError(f"git diff --diff-filter=A {base[:12]} {ref} exited {got.returncode}")
    return [p for p in got.stdout.decode("utf-8", "replace").split("\0") if p]


def name_refusals(paths, ident: Identity | None = None) -> list[str]:
    """One refusal per added path whose NAME would publish a host, judged like a ref name."""
    ident = ident or Identity.of_host()
    out = []
    for i, path in enumerate(paths, 1):
        why = leaks(path, ident)
        if why:
            out.append(f"added path #{i} of `git diff --name-only --diff-filter=A`: {', '.join(why)} in the name of a file the diff adds; rename it")
    return out


#: The first two bytes of every gzip member (RFC 1952).
GZIP_MAGIC = b"\x1f\x8b"

def blob_text(data: bytes) -> str:
    """A blob as the content check reads it. A gzip blob is read decompressed
    (its compressed bytes spell no path: `git grep` and this check both missed
    the host paths a compressed record carried), or as it is when it does not
    decompress. Text is UTF-8 (undecodable bytes replaced). A blob holding a NUL
    byte has its NULs dropped and every other byte kept one-for-one (Latin-1),
    so the ASCII a binary carries reads as the guard's classes see it. That
    covers a path in an image's metadata, or UTF-16 text, whose ASCII is every
    other byte. A segment between two newlines is a "line"."""
    if data[:2] == GZIP_MAGIC:
        try:
            data = gzip.decompress(data)
        except (OSError, EOFError):
            pass
    if b"\0" in data:
        return data.replace(b"\0", b"").decode("latin-1")
    return data.decode("utf-8", "replace")


def added_lines(base: str, ref: str, cwd: Path = ROOT) -> list[tuple[str, int, str]]:
    """(path, line, text) for every line of a file `base..ref` changes whose text the
    file did not hold at `base`, less any text another changed file gave up (a move).
    Judged by line text per file, not by hunk: a reordered line is not charged, and
    no diff grammar is parsed here (the hunk header is mutation_table.py's to read).
    A blob holding a NUL byte (an image, a UTF-16 capture, any binary) is judged
    too, as `blob_text` renders it: binary content is not skipped (round 2)."""
    def run(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *a], cwd=cwd, capture_output=True)

    names = run("diff", "--no-renames", "--name-status", "-z", base, ref)
    if names.returncode != 0:
        raise RuntimeError(f"git diff {base[:12]} {ref} exited {names.returncode}")

    def lines(rev: str, path: str, present: bool) -> list[str]:
        # The diff's status names an absent side; a `git show` of one fails, and
        # git lstat()s the worktree path to word that error -- a probe of each
        # added file that selftest_scope's drift check measured on every merge.
        if not present:
            return []
        got = run("show", f"{rev}:{path}")
        return blob_text(got.stdout).splitlines() if got.returncode == 0 else []

    fields = names.stdout.decode("utf-8", "replace").split("\0")
    added, removed = [], set()
    for status, path in zip(fields[0::2], fields[1::2]):
        old, new = lines(base, path, status != "A"), lines(ref, path, status != "D")
        was, now = {t.strip() for t in old}, {t.strip() for t in new}
        removed |= was - now
        added += [(path, n, t) for n, t in enumerate(new, 1) if t.strip() not in was]
    return [(p, n, t) for p, n, t in added if t.strip() not in removed]


def content_refusals(lines, ident: Identity | None = None) -> list[str]:
    """One refusal per added line that would publish a host: where and which class, never the text."""
    ident = ident or Identity.of_host()
    out = []
    for path, n, text in lines:
        why = leaks(text, ident)
        if why:
            out.append(f"{path}:{n}: {', '.join(why)} in an added line of a tracked file; "
                       f"rewrite it with `ref_privacy.py scrub --write {path}` or drop the path")
    return out


#: macOS's per-user temp root, built rather than spelled: the content check
#: reads this file like any other, and a spelled path is what it refuses.
MAC_TEMP = "/".join(("", "var", "folders"))
TMP_ROOT = "/".join(("", "tmp"))


def scrub(text: str, ident: Identity) -> str:
    """`text` with this host's spans rewritten in place, each to a fixed placeholder:
    a session scratchpad under the host's temp root to `<scratchpad>`, any other
    path under that root to `<session-tmp>`, a macOS per-user temp to `<tmp>`, the
    home directory to `~`, and a remaining account name to `<owner-home>`. Line
    breaks are untouched, so a line count and every line number survive."""
    if ident.uid is not None:
        root = rf"(?:/private)?{TMP_ROOT}/claude-{ident.uid}(?![0-9])"
        text = re.sub(root + r"/[^/\s\"'`]+/[^/\s\"'`]+/scratchpad(?![\w-])", "<scratchpad>", text)
        text = re.sub(root, "<session-tmp>", text)
    text = re.sub(r"(?:/private)?" + MAC_TEMP + r"/[\w-]+/[\w-]+/T(?![\w-])", "<tmp>", text)
    for h in sorted(ident.homes, key=len, reverse=True):
        text = re.sub(_home_re(h), "~", text, flags=re.IGNORECASE)
    text = _LOCAL_TOOL_SCRUB.sub("<local-tool-path>", text)
    for nm in ident.names:
        text = re.sub(r"(?<![A-Za-z0-9])" + re.escape(nm) + r"(?![A-Za-z0-9])", "<owner-home>", text,
                      flags=re.IGNORECASE)
    return text


# ---------------------------------------------------------------------------
# Self-test: synthetic identity only; the host's own name is never planted.

_PROBE_LEN, _PROBE_CPU_S = 40000, 0.5


def _raises(exc, fn, *args) -> bool:
    try:
        fn(*args)
    except exc:
        return True
    return False


def _slow_cases(patterns) -> tuple[list, dict]:
    """The first case of each (name, compiled pattern) that costs _PROBE_CPU_S of CPU, and the cases run per name."""
    import signal
    import time

    def expire(_sig, _frame):
        raise TimeoutError

    slow, probed = [], {}
    prev = signal.signal(signal.SIGVTALRM, expire)
    try:
        for name, rx in patterns:
            cases = backtracking_cases(rx.pattern)
            probed[name] = len(cases)
            for lead, unit in cases:
                text = lead + (unit * _PROBE_LEN)[:_PROBE_LEN] + "!"
                start = time.process_time()
                signal.setitimer(signal.ITIMER_VIRTUAL, _PROBE_CPU_S)
                try:
                    rx.search(text)
                except TimeoutError:
                    slow.append((name, lead, unit, round(time.process_time() - start, 2)))
                    break
                finally:
                    signal.setitimer(signal.ITIMER_VIRTUAL, 0)
    finally:
        signal.signal(signal.SIGVTALRM, prev)
    return slow, probed


def self_test() -> int:
    import inspect
    import tempfile
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_env, throwaway_git_init

    passed = failed = 0

    def ok(name: str, cond: bool, detail: str = "") -> None:
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  ok   {name}")
        else:
            failed += 1
            print(f"  FAIL {name}{(': ' + detail) if detail else ''}")

    def under(*parts: str) -> str:  # planted paths are built, never spelled (tmp_paths.py)
        return "/" + "/".join(parts)

    fake_name = "exampleuser"
    fake_home = under("Users", fake_name)
    fid = Identity.made({fake_home}, {fake_name}, 4242, {"example-mbp.local"})
    scratch = under("private", "tmp", "claude-4242", f"-Users-{fake_name}-proj--wt-x", "0a1b", "scratchpad", "fix-1")

    # The defect's own instance: the old rule, `${w#$HOME/}` with non-alnum
    # mapped to '-', over a scratch path outside the home directory.
    old = re.sub(r"[^A-Za-z0-9._-]", "-", scratch.removeprefix(fake_home + "/").lstrip("/"))
    ok("the old wt_sync slug of a scratch path is refused",
       (refusal("wip-sync/" + old, (), fid) or "").startswith("account-name, uid, scratch-root, host-path"),
       str(refusal("wip-sync/" + old, (), fid)))
    s = slug(scratch, (), fid)
    ok("slug() of that path is ext-<leaf>-<hash>", re.fullmatch(r"ext-fix-1-[0-9a-f]{8}", s) is not None, s)
    ok("and passes the guard (the null control)", refusal("wip-sync/" + s, (), fid) is None)
    ok("slug() is stable for one path", slug(scratch, (), fid) == s)
    ok("and distinct for two paths sharing a leaf", slug(scratch.replace("0a1b", "0a1c"), (), fid) != s)
    leafy = f"/srv/{fake_name}-wt"
    ok("a leaf carrying the account name falls back to ext-<hash>",
       re.fullmatch(r"ext-[0-9a-f]{8}", slug(leafy, (), fid)) is not None, slug(leafy, (), fid))
    ok("a leaf named after the temp root falls back too",
       re.fullmatch(r"ext-[0-9a-f]{8}", slug("/srv/claude-4242", (), fid)) is not None)
    with tempfile.TemporaryDirectory() as td:
        real = os.path.realpath(td)
        inside = os.path.join(real, ".claude", "worktrees", "r10-x")
        ok("a path under a named root is <name>-<rest>",
           slug(inside, (("repo", real),), fid) == "repo-claude-worktrees-r10-x",
           slug(inside, (("repo", real),), fid))
    ok("--root naming the home directory still yields no leak",
       refusal(slug(fake_home + "/" + fake_name + "-wt", (("h", fake_home),), fid), (), fid) is None)

    planted = ("wip-sync/private-tmp-claude-4242--Users-exampleuser-proj", "wip-sync " + fake_home + "/proj")
    ok("a planted leaking ref name is refused", refusal(planted[0], (), fid) is not None)
    ok("a planted leaking message is refused, and named as the message",
       (refusal("wip-sync/ext-fix-1-0123abcd", (("the message", planted[1]),), fid) or "")
       .endswith("in the message"))
    ok("the clean name and message pass (the null control)",
       refusal("wip-sync/ext-fix-1-0123abcd", (("the message", "wip-sync ext-fix-1-0123abcd 2026-10-16T00:00:00Z"),),
               fid) is None)
    ok("the account name is judged as a word, not a substring",
       leaks("exampleusers and anexampleuser", fid) == [] and leaks("by EXAMPLEUSER.", fid) == ["account-name"])
    ok("the uid is judged in the temp root's shape only",
       leaks("PR #4242 at claude-42424", fid) == [] and "uid" in leaks("claude-4242", fid))
    ok("a public runner path passes", leaks(under("home", "runner", "w") + " " + under("home", "user", "r"), fid) == [])
    ok("another host's home is refused", leaks("see " + under("home", "someone", "x"), fid) == ["host-path"])
    ok("a per-user macOS temp is refused", leaks(under("private", "var", "folders", "ab", "T"), fid) == ["host-path"])
    ok("an unpublishable ref character is refused", refusal("wip-sync/a b", (), fid) == "unpublishable in the ref name")
    esc = "see %2FUsers%2F" + fake_name + "%2Fproj"
    ok("a URL-escaped home path is refused, judged decoded (round 2)",
       leaks(esc, fid) == ["home-directory", "account-name", "host-path"], str(leaks(esc, fid)))
    ok("and an escape that decodes to nothing private passes (the null control)",
       leaks("100%25 done, see %2Fsrv%2Fbuild", fid) == [])
    ok("a git identity at a private-use domain is refused (round 2)",
       email_leaks("t@" + fake_name + "s-mbp.local", fid) == ["host-email"]
       and email_leaks("t@seat.lan", fid) == ["host-email"])
    ok("and one at this host's own name, short or full",
       email_leaks("t@example-mbp", fid) == ["host-email"] and email_leaks("t@EXAMPLE-MBP.local", fid) == ["host-email"])
    ok("email_leaks (the host check) passes a noreply address, even naming the account; email_shape judges it",
       email_leaks("123+" + fake_name + "@users.noreply.github.com", fid) == []
       and email_leaks("hpo-fixer@users.noreply.github.com", fid) == [])
    ok("an @anthropic.com identity is refused, as the runner default is not a seat's",
       email_leaks("noreply@anthropic.com", fid) == ["anthropic-identity"]
       and email_leaks("x@mail.ANTHROPIC.com>", fid) == ["anthropic-identity"]
       and email_leaks("x@notanthropic.com", fid) == [])
    # P408: the attributable-identity grammar. Each refused form, each admitted form.
    refused = ["seat@users.noreply.github.com", "hpo-fixer@users.noreply.github.com",
               "noreply@users.noreply.github.com", "t@t", "x@x", "fixer@invalid", "noreply@anthropic.com",
               "hpo-author[bot]@example.com", "+tvofi@users.noreply.github.com", "70032254+@users.noreply.github.com",
               "70032254+tvofi@users.noreply.github.com.evil.test", "x70032254+tvofi@users.noreply.github.com"]
    bad = [e for e in refused if email_shape(e) != ["unnumbered-email"] or email_shape(e, True) != ["unnumbered-email"]]
    ok("every placeholder or unnumbered form is refused, as author and as committer", not bad, str(bad))
    allowed = ["70032254+tvofi@users.noreply.github.com", "476059+Bankaifan@users.noreply.github.com",
               "41898282+github-actions[bot]@users.noreply.github.com", "hpo-author[bot]@users.noreply.github.com",
               "331381602+hpo-author[bot]@users.noreply.github.com", "<70032254+tvofi@users.noreply.github.com>"]
    ok("the seat identity, a numbered login and both bot shapes pass (the null control)",
       all(email_shape(e) == [] for e in allowed), str([e for e in allowed if email_shape(e)]))
    ok("noreply@github.com passes as a committer only",
       email_shape("noreply@github.com", True) == [] and email_shape("noreply@github.com") == ["unnumbered-email"])
    ok("an adopted contributor's own address passes only when named, and only as an author",
       email_shape("jo@corp.example", False, ("JO@corp.example",)) == []
       and email_shape("jo@corp.example", True, ("jo@corp.example",)) == ["unnumbered-email"]
       and email_shape("jo@corp.example") == ["unnumbered-email"])
    ok("refusal() names the commit's field",
       "unnumbered-email in the author email of abc" in (refusal(
           "fix/x", (), fid, [("the author email of abc", "seat@users.noreply.github.com")]) or ""))
    ok("a Co-authored-by trailer is not judged, even naming an unnumbered address (the null control)",
       refusal("fix/x", [("the message of abc", "x\n\nCo-authored-by: Bankaifan <476059+Bankaifan@users.noreply.github.com>\n"
                          "Co-authored-by: A <seat@users.noreply.github.com>")], fid,
               [("the author email of abc", "70032254+tvofi@users.noreply.github.com"),
                ("the committer email of abc", "noreply@github.com")]) is None)
    bodyleak = "evidence: " + fake_home + "/.zcode/bus/verdicts/7/abc/evidence"
    ok("a comment body naming this host's home is refused (the bus evidence line)",
       (body_refusal(bodyleak, fid) or "").startswith("home-directory, account-name"), str(body_refusal(bodyleak, fid)))
    ok("and the same line home-relative passes, as does a quoted other home (the null control)",
       body_refusal("evidence: ~/.zcode/bus/verdicts/7/abc/evidence", fid) is None
       and body_refusal("planted " + under("Users", "someone", "y"), fid) is None)
    ok("home_relative: under the home is ~/<rest>; outside it, or a sibling sharing its prefix, unchanged",
       home_relative(fake_home + "/.zcode/bus/x", fake_home) == "~/.zcode/bus/x"
       and home_relative("/srv/x", fake_home) == "/srv/x" and home_relative(fake_home + "s/x", fake_home) == fake_home + "s/x")
    # R10-FLY-NO-FOOTERS: a tool's attribution in a message or a body. The
    # planted lines are built, so this file states no footer of its own.
    sess = "https://claude.ai/code/" + "session_011AbC"
    footer = {"session-link": "fix: x\n\nsee " + sess + "\n",
              "session-trailer": "fix: x\n\n" + "Claude-" + "Session: " + sess + "\n",
              "co-author-trailer": "fix: x\n\n" + "Co-Authored-" + "By: Claude Opus 5.5 <noreply@anthropic.com>\n",
              "generated-footer": "body\n\n\U0001f916 " + "Generated with [Claude Code](https://claude.com/claude-code)\n"}
    for cls, msg in footer.items():
        ok(f"a planted {cls} is its class", cls in attribution(msg), str(attribution(msg)))
        ok(f"and the guard refuses a message carrying it, naming the message ({cls})",
           (refusal("fix/x", (("the message", msg),), fid) or "").endswith("in the message"),
           str(refusal("fix/x", (("the message", msg),), fid)))
        ok(f"and a comment body carrying it ({cls})", cls in (body_refusal(msg, fid) or ""))
    ok("the comment footer, italic and linked, is the generated-footer class",
       attribution("LGTM\n\n---\n_" + "Generated by [Claude Code](https://claude.ai/code)_\n") == ["generated-footer"])
    ok("a trailer after a bare carriage return is still at a line's start",
       attribution("fix: x\r" + "Claude-" + "Session: y") == ["session-trailer"])
    plain = ("fix: an ordinary commit\n\nCloud docs: https://claude.ai/code and claude.ai/code/artifact/x; "
             "the ban names the `Claude-" + "Session:` trailer and the `Generated with Claude Code` line mid-line.\n\n"
             "Co-Authored-" + "By: Someone Else <s@example.com>\n")
    ok("an ordinary commit naming claude.ai in another sense, and quoting the trailers mid-line, passes "
       "(the null control)", attribution(plain) == [] and refusal("fix/x", (("the message", plain),), fid) is None
       and body_refusal(plain, fid) is None, str(attribution(plain)))
    ok("a ref name is not judged for attribution (the classes are a message's)",
       "session" not in (refusal("fix/claude-session-trailer", (), fid) or ""))
    # R12-INSTR-REF-PRIVACY-ATTRIB (P805): any tool's co-author trailer, session
    # link, session trailer, or generated footer; planted strings are built.
    coauth = "Co-Authored-" + "By:"
    gen_by = "Generated " + "by "
    gen_with = "Generated " + "with "
    tool_links = (
        "https://cursor.com/" + "agents/abc123",
        "https://www.cursor.com/" + "agents/bc-7f3a91d2",
        "https://chatgpt.com/" + "codex/tasks/task_e_123",
        "https://chatgpt.com/" + "share/67abc123",
        "https://chatgpt.com/" + "s/t_67abc123",
        "https://codex.openai.com/" + "tasks/t1",
        "https://app.devin.ai/" + "sessions/abc123",
        "https://jules.google.com/" + "session/12345",
        "https://jules.google.com/" + "task/12345",
        "https://opencode.ai/" + "s/ab12cd34",
        "https://ampcode.com/" + "threads/T-1234",
        "https://app.factory.ai/" + "sessions/abc123",
        "https://github.com/" + "copilot/tasks/abc123",
        "https://github.com/" + "o/r/tasks/abc123",
        "https://copilot-workspace.githubnext.com/" + "abc123",
    )
    bad_links = [u for u in tool_links if attribution("see " + u) != ["session-link"]]
    ok("widened session-link matches agent session URLs (P805)", not bad_links, str(bad_links))
    safe_links = (
        "https://cursor.com/agents",
        "https://cursor.com/agents/",
        "https://notcursor.com/agents/abc123",
        "https://myclaude.ai/code/" + "session_x",
        "https://chatgpt.com/codex",
        "https://opencode.ai/docs",
        "https://github.com/tvofi/heatpump_optimizer/pull/123",
        "https://github.com/tvofi/heatpump_optimizer/actions/runs/123",
    )
    fp_links = [u for u in safe_links if attribution("see " + u) != []]
    ok("docs, PR, and lookalike-domain URLs pass session-link (null control)", not fp_links, str(fp_links))
    tool_trailers = (
        coauth.lower() + " Cursor <cursoragent@cursor.com>",
        coauth + " Cursor",
        coauth + " Cursor Agent <me@example.com>",
        coauth + " Copilot <198982749+Copilot@users.noreply.github.com>",
        coauth + " copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>",
        coauth + " GitHub Copilot <copilot@github.com>",
        coauth + " Codex <noreply@openai.com>",
        coauth + " OpenAI Codex",
        coauth + " ChatGPT <codex-bot@openai.com>",
        coauth + " Gemini CLI <gemini@google.com>",
        coauth + " Gemini Code Assist <176961590+gemini-code-assist[bot]@users.noreply.github.com>",
        coauth + " Antigravity",
        coauth + " Google Antigravity <noreply@google.com>",
        coauth + " Devin AI <devin@cognition.ai>",
        coauth + " Devin <158243242+devin-ai-integration[bot]@users.noreply.github.com>",
        coauth + " Devin",
        coauth + " Devin[bot]",
        coauth + " Google Jules <161369871+google-labs-jules[bot]@users.noreply.github.com>",
        coauth + " Aider (sonnet) <bot@aider.chat>",
        coauth + " Cline <cline@cline.bot>",
        coauth + " Cline Bot <x@example.com>",
        coauth + " Roo Code <roomote@roocode.com>",
        coauth + " OpenCode <noreply@opencode.ai>",
        coauth + " Windsurf <noreply@codeium.com>",
        coauth + " Augment Code <noreply@augmentcode.com>",
        coauth + " Qwen-Coder <qwen-coder@alibabacloud.com>",
        coauth + " Kilo Code",
        coauth + " Factory Droid <droid@factory.ai>",
        coauth + " Sweep AI <sweep@sweep.dev>",
        coauth + " ZCode",
        coauth + " GPT-5 <noreply@openai.com>",
        coauth + " Sourcegraph Cody <cody@sourcegraph.com>",
        coauth + " Amp <amp@ampcode.com>",
        coauth + " Assistant <cursoragent@cursor.com>",
        coauth + " Helper <noreply@anthropic.com>",
        coauth + " Helper <209825114+claude[bot]@users.noreply.github.com>",
        coauth + " Helper <noreply@opencode.ai>",
        coauth + " Helper <bot@openai.com>",
        coauth + " Helper <devin@devin.ai>",
        coauth + " Helper <12345+devin[bot]@users.noreply.github.com>",
        coauth + "Cursor<cursoragent@cursor.com>",
    )
    bad_trailers = [t for t in tool_trailers if attribution("fix: x\n\n" + t) != ["co-author-trailer"]]
    ok("widened co-author-trailer matches tool accounts by name and email (P805)", not bad_trailers, str(bad_trailers))
    human_trailers = (
        coauth.lower() + " tvofi <70032254+tvofi@users.noreply.github.com>",
        coauth.lower() + " hpo-fixer <70032254+tvofi@users.noreply.github.com>",
        coauth.lower() + " Bankaifan <476059+Bankaifan@users.noreply.github.com>",
        coauth.lower() + " hpo-author[bot] <331381602+hpo-author[bot]@users.noreply.github.com>",
        coauth.lower() + " github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>",
        coauth.lower() + " dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>",
        coauth + " Devin Smith <12345+devinsmith@users.noreply.github.com>",
        coauth + " Jules Verne <12345+jverne@users.noreply.github.com>",
        coauth + " Cody Miller <12345+cmiller@users.noreply.github.com>",
        coauth + " Cline Jones <12345+cjones@users.noreply.github.com>",
        coauth + " Devin <12345+devinsmith@users.noreply.github.com>",
        coauth + " Jules <12345+jules@users.noreply.github.com>",
        coauth + " Cline <12345+cline@users.noreply.github.com>",
        coauth + " Jane Doe <jane@anthropic.com>",
        coauth + " Bob <bob@cursor.com>",
        coauth + " Cursorfan <12345+cursorfan@users.noreply.github.com>",
        coauth + " Helper <198982749+Copilot@users.noreply.github.com.evil.test>",
        coauth + " Merge Bot <noreply@github.com>",
    )
    fp_trailers = [t for t in human_trailers if attribution("fix: x\n\n" + t) != []]
    ok("human numbered noreply, repo bots, and lookalike trailers pass (P805 null control)", not fp_trailers, str(fp_trailers))
    ok("widened session-trailer matches tool session trailers and ignores generic Session:",
       attribution("fix: x\n\nCursor-" + "Session: x") == ["session-trailer"]
       and attribution("fix: x\rCodex-" + "Session: x") == ["session-trailer"]
       and attribution("fix: x\n\nAntigravity-" + "Session: x") == ["session-trailer"]
       and attribution("fix: x\n\nSession: x\nTest-" + "Session: y") == [])
    ok("widened generated-footer matches AI tool footers and ignores repo scripts (null control)",
       attribution("body\n\n\U0001f916 " + gen_with + "[Cursor](https://cursor.com)") == ["generated-footer"]
       and attribution("body\n\n" + gen_by + "GitHub Copilot") == ["generated-footer"]
       and attribution("body\n\n" + gen_with + "Codex") == ["generated-footer"]
       and attribution("body\n\n" + gen_by + "Gemini CLI") == ["generated-footer"]
       and attribution("body\n\n" + gen_with + "Antigravity") == ["generated-footer"]
       and attribution("body\n\n" + gen_by + "python3 tools/audit/seat/state_docs.py --roster-ref") == [])
    ok("a trailer split across CR never borrows a tool email from the next line",
       attribution(coauth + " Alice <alice@example.com>\rcursoragent@cursor.com") == [])
    ok("the probe's walk reaches every repeated class and refuses syntax it does not read (policy_lint.mjs pins the same)",
       _repeated_classes(r"^x(?:b[x-z]+|c)?(?<!q)[0-9]?(?=[%_]*)@[e%]+$")
       == ([("xb", "[x-z]"), ("x", "[%_]"), ("x@", "[e%]")], ["[x-z]", "[0-9]", "[%_]", "[e%]"], set("xbcq@"))
       and backtracking_cases(r"^x:[ %]*@") == [("x:", u) for u in ("%", " ", "%a", "%:", "%@", "x:")]
       and backtracking_cases(r"[!]*") == [("", "!"), ("", "!a")] and not _raises(ValueError, _repeated_classes, "a")
       and all(_raises(ValueError, _repeated_classes, bad) for bad in ("a{2}", "a+?", "a++", r"\w+", "a.b", "(a", "a)")))
    slow, probed = _slow_cases(_ATTRIBUTION)
    ok("every attribution class is probed for backtracking, one lead per repeated class",
       set(probed) == {c for c, _p in ATTRIBUTION} and min(probed.values()) > 0, str(probed))
    ok(f"attribution stays linear on {_PROBE_LEN} characters of every repeated class (no ReDoS)", not slow, str(slow))
    # The two shapes this expression has had: a class shared across an alternation, and a
    # local part wider than the lookbehind guarding it. The probe must name both.
    ok("the backtracking probe names a planted quadratic pattern (null control)",
       [s[0] for s in _slow_cases((("shared", re.compile(r"^x:[ \t]*(?:[ \t]*y|[^\r\n]*z)", re.M)),
                                   ("wider", re.compile(r"^x:[^\r\n]*(?<![a-z])[a-z%]+@", re.M))))[0]] == ["shared", "wider"])
    ok("the guard refuses a Cursor co-author trailer and session link in a message and body (P805)",
       refusal("fix/x", (("the message", "fix: x\n\n" + coauth.lower() + " Cursor <cursoragent@cursor.com>"),), fid)
       == "co-author-trailer in the message"
       and body_refusal("see " + tool_links[0], fid) == "session-link in the body")
    host = Identity.of_host()
    ok("the host identity reads a home and a hostname, and judges no public account",
       (bool(host.homes) or _public_home(os.environ.get("HOME", ""))) and bool(host.hosts) and not set(host.names) & PUBLIC_ACCOUNTS)

    # --commits: only the commits no remote-tracking ref holds are judged.
    with tempfile.TemporaryDirectory() as td:
        bare, seat = os.path.join(td, "bare"), os.path.join(td, "seat")
        throwaway_git_init(bare, "-q", "--bare", "-b", "main")
        env = throwaway_git_init(seat, "-q", "-b", "main")

        def g(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=seat, env=env, check=True, capture_output=True,
                                  text=True).stdout.strip()
        g("remote", "add", "origin", bare)
        g("commit", "-q", "--allow-empty", "-m", "base at " + fake_home + "/x")
        g("push", "-q", "origin", "main")
        g("fetch", "-q", "origin")
        g("commit", "-q", "--allow-empty", "-m", "clean local commit")
        msgs = [m for _, m in published("HEAD", seat)[0]]
        ok("--commits judges the local commit only, not the one origin holds", msgs == ["clean local commit"], str(msgs))
        g("commit", "-q", "--allow-empty", "-m", "notes in " + scratch)
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD", "-C", seat], env={**env, "HOME": fake_home, "USER": fake_name},
                           capture_output=True, text=True)
        ok("the guard CLI refuses an unpushed commit naming the scratch path, exit 3",
           r.returncode == 3 and "REFUSE" in r.stderr and scratch not in r.stderr, r.stderr.strip())
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD~1", "-C", seat], env={**env, "HOME": fake_home, "USER": fake_name},
                           capture_output=True, text=True)
        ok("and passes the same branch one commit earlier (the null control)", r.returncode == 0, r.stderr.strip())
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "no-such-rev", "-C", seat], env=env, capture_output=True, text=True)
        ok("an unreadable range refuses (fail closed), exit 2", r.returncode == 2, r.stderr.strip())
        # round 2: the identity a published commit carries is judged too
        g("reset", "-q", "--hard", "HEAD~1")
        r = subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", "clean"], cwd=seat, capture_output=True,
                           env={**env, "GIT_AUTHOR_EMAIL": "t@" + fake_name + "s-mbp.local"})
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
        ok("the guard CLI refuses an unpushed commit whose author email names a machine, exit 3",
           r.returncode == 3 and "host-email in the author email of" in r.stderr, r.stderr.strip())
        g("commit", "-q", "--amend", "--allow-empty", "--no-edit", "--reset-author")
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
        ok("and passes it re-authored to the fixture identity (the null control)", r.returncode == 0, r.stderr.strip())
        # P253/P320: the runner's default identity is refused, author or committer.
        for who in ("AUTHOR", "COMMITTER"):
            subprocess.run(["git", "commit", "-q", "--amend", "--allow-empty", "--no-edit", "--reset-author"],
                           cwd=seat, check=True, env={**env, f"GIT_{who}_NAME": "Claude", f"GIT_{who}_EMAIL": "noreply@anthropic.com"})
            r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                                "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
            ok(f"the guard CLI refuses an unpushed commit whose {who.lower()} is the runner's Claude identity, exit 3",
               r.returncode == 3 and f"anthropic-identity in the {who.lower()} email of" in r.stderr, r.stderr.strip())
            subprocess.run(["git", "commit", "-q", "--amend", "--allow-empty", "--no-edit", "--reset-author"],
                           cwd=seat, check=True, env=env)
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
        ok("and passes once re-authored (the null control)", r.returncode == 0, r.stderr.strip())
        # R10-FLY-NO-FOOTERS end to end: an unpushed commit carrying the session
        # trailer is refused, and the same trailer on a commit origin already
        # holds is history, never charged.
        # P408 end to end: author and committer are each judged; --adopt-email names one exception.
        for who in ("AUTHOR", "COMMITTER"):
            subprocess.run(["git", "commit", "-q", "--amend", "--allow-empty", "--no-edit", "--reset-author"],
                           cwd=seat, check=True, env={**env, f"GIT_{who}_NAME": "seat", f"GIT_{who}_EMAIL": "seat@users.noreply.github.com"})
            r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                                "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
            ok(f"the guard CLI refuses an unpushed commit whose {who.lower()} is an unnumbered noreply, exit 3",
               r.returncode == 3 and f"unnumbered-email in the {who.lower()} email of" in r.stderr
               and "user.email=70032254+tvofi@users.noreply.github.com" in r.stderr
               and "--worktree user.email" in r.stderr and "--author=" in r.stderr, r.stderr.strip())
            r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                                "--commits", "HEAD", "--adopt-email", "seat@users.noreply.github.com", "-C", seat],
                               env=env, capture_output=True, text=True)
            ok("and --adopt-email admits it as an author only", (r.returncode == 0) == (who == "AUTHOR"), r.stderr.strip())
            subprocess.run(["git", "commit", "-q", "--amend", "--allow-empty", "--no-edit", "--reset-author"],
                           cwd=seat, check=True, env=env)
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
        ok("and passes the numbered fixture identity (the null control)", r.returncode == 0, r.stderr.strip())
        g("commit", "-q", "--allow-empty", "-m", footer["session-trailer"])
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
        ok("the guard CLI refuses an unpushed commit carrying a session trailer, exit 3, never echoing the link",
           r.returncode == 3 and "session-link, session-trailer in the message of" in r.stderr
           and sess not in r.stderr, r.stderr.strip())
        g("push", "-q", "origin", "HEAD:main")
        g("fetch", "-q", "origin")
        g("commit", "-q", "--allow-empty", "-m", "clean commit on top")
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                            "--commits", "HEAD", "-C", seat], env=env, capture_output=True, text=True)
        ok("and passes once that commit is history origin holds (the null control: main is not charged)",
           r.returncode == 0, r.stderr.strip())
        # R10-FLY-NO-FOOTERS-PUSH-PATHS: a trailer commit first published on a
        # ci-probe/* ref is not first-published by the pull request's push, so
        # only --over <base> judges it; main's own trailer above stays uncharged.
        def guard(*a: str) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "guard", "--ref", "fix/x",
                                   *a, "-C", seat], env=env, capture_output=True, text=True)
        g("commit", "-q", "--allow-empty", "-m", footer["co-author-trailer"])
        g("push", "-q", "origin", "HEAD:refs/heads/ci-probe/x")
        g("fetch", "-q", "origin")
        r = guard("--commits", "HEAD")
        ok("a trailer commit origin holds on ci-probe/x passes the first-publish scope (the hole)",
           r.returncode == 0, r.stderr.strip())
        r = guard("--commits", "HEAD", "--over", "origin/main")
        ok("--over origin/main refuses it, exit 3", r.returncode == 3
           and "co-author-trailer in the message of" in r.stderr, r.stderr.strip())
        r = guard("--commits", "HEAD~1", "--over", "origin/main")
        ok("and passes the clean commit below it, over main's own trailer (the null control)",
           r.returncode == 0, r.stderr.strip())
        r = guard("--over", "origin/main")
        ok("--over without --commits is a usage error, exit 2", r.returncode == 2, r.stderr.strip())

    # wt_sync.sh end to end: a worktree under a planted scratch path, pushed to
    # a temp bare origin under a planted HOME and USER.
    with tempfile.TemporaryDirectory() as td:
        td = os.path.realpath(td)
        home = os.path.join(td, "Users", fake_name)
        os.makedirs(home)
        bare, main = os.path.join(td, "origin.git"), os.path.join(home, "repo")
        throwaway_git_init(bare, "-q", "--bare", "-b", "main")
        env = throwaway_git_init(main, "-q", "-b", "main")
        # python3 is this interpreter: a seat shim resolves its venv under $HOME.
        path = os.path.dirname(sys.executable) + os.pathsep + env.get("PATH", "")
        env = {**env, "HOME": home, "USER": fake_name, "LOGNAME": fake_name, "PATH": path}

        def g(*a: str, cwd: str = main) -> str:
            return subprocess.run(["git", *a], cwd=cwd, env=env, check=True, capture_output=True,
                                  text=True).stdout.strip()
        g("remote", "add", "origin", bare)
        Path(main, "f").write_text("f\n")
        g("add", "f")
        g("commit", "-q", "-m", "base")
        g("push", "-q", "origin", "main")
        wt = os.path.join(td, "claude-4242", f"-Users-{fake_name}-repo--wt", "sess", "scratchpad", "fix-9")
        g("worktree", "add", "-q", "-b", "fix-9", wt)
        Path(wt, "dirty").write_text("x\n")
        # The plant leaks by construction on every host: it names the planted
        # home, never the temp root, which is a host path on macOS
        # (/var/folders) and none on Linux (/tmp) -- the #2316 CI red.
        wt2 = os.path.join(home, "elsewhere", "fix-10")
        g("worktree", "add", "-q", "-b", "fix-10", wt2)
        planted_msg = "notes from " + wt2
        g("commit", "-q", "--allow-empty", "-m", planted_msg, cwd=wt2)
        # The content arms: a file naming the planted home; a commit that took the path out again.
        plants = {"path": "cd " + home + "/x\n", "past": "clean now\n"}
        for name, text in plants.items():
            w = os.path.join(td, "c", name)
            g("worktree", "add", "-q", "-b", name, w)
            if name == "past":
                Path(w, "n.txt").write_text(plants["path"])
                g("add", "n.txt", cwd=w)
                g("commit", "-q", "-m", "one", cwd=w)
            Path(w, "n.txt").write_text(text)
        scratch_dir, saves, state = (os.path.join(td, x) for x in ("scr", "saves", "st"))
        os.makedirs(scratch_dir)
        Path(scratch_dir, "notes").write_text(home + "\n")
        wt_cmd = ["bash", str(ROOT / "tools/audit/seat/wt_sync.sh"), "--state", state, "--scratch", scratch_dir, "--saves", saves]
        r = subprocess.run(wt_cmd, cwd=main, env=env, capture_output=True, text=True)
        kept = Path(state, "refused.txt").read_text()
        ok("wt_sync refuses each content plant, keeps it in a bundle and names its class", all(
            re.search(rf"^WT-REFUSED ext-{n}-\w+ guard rc=3 .*{c}", kept, re.M) for n, c in
            (("path", "home-directory"), ("past", "home-directory")))
            and len(list(Path(state, "bundles").glob("*.bundle"))) == 3, kept)
        everything = subprocess.run(["git", "--git-dir", bare, "log", "--all", "-p", "--format=%B"], env=env, capture_output=True, text=True).stdout
        ok("and nothing on the remote holds the planted home", home not in everything)
        ok("the scratch directory is archived here and never pushed",
           len(list(Path(saves).glob("scratch-*.tgz"))) == 1 and "notes" not in everything, r.stdout)
        refs = subprocess.run(["git", "--git-dir", bare, "for-each-ref", "refs/heads/wip-sync",
                               "--format=%(refname)%1f%(contents)%1e"], env=env, capture_output=True,
                              text=True).stdout
        pairs = [rec.strip("\n").split("\x1f", 1) for rec in refs.split("\x1e") if rec.strip()]
        wid = Identity.made({home, fake_home}, {fake_name}, 4242)
        ok("wt_sync pushed a snapshot of the dirty scratch worktree", len(pairs) >= 1,
           f"rc={r.returncode} out={r.stdout!r} err={r.stderr[-300:]!r}")
        bad = [(ref, refusal(ref.removeprefix("refs/heads/"), (("the message", msg),), wid)) for ref, msg in pairs]
        ok("no wip-sync ref name or message it pushed leaks the planted host",
           all(b is None for _, b in bad), "; ".join(f"{b}" for _, b in bad if b))
        ok("the planted message is itself a leak under the planted identity (the plant's precondition)",
           (refusal("fix-10", (("the message", planted_msg),), wid) or "").startswith("home-directory"),
           str(refusal("fix-10", (("the message", planted_msg),), wid)))
        ok("the worktree whose unpushed commit names its path is refused, not pushed",
           len(pairs) == 1 and "REFUSE" in r.stderr, f"{len(pairs)} ref(s); err={r.stderr[-300:]!r}")

        # body_push.sh, the handoff transport: its topic names the ref and the message.
        # It runs the checkout's ci_predict.py first (R10-HANDOFF-PREPR-BOUNCE M2);
        # the planted repository is no code head, so a stub predictor passes it.
        Path(main, "tools/pr").mkdir(parents=True)
        Path(main, "tools/pr/ci_predict.py").write_text("print('CI PREDICT: planted stub')\n")
        Path(td, "BODY.md").write_text("b\n")
        body_err = ""

        def body(topic: str) -> tuple[int, str]:
            nonlocal body_err
            r = subprocess.run(["bash", str(ROOT / "tools/audit/seat/body_push.sh"), topic,
                                os.path.join(td, "BODY.md")], cwd=main, env=env, capture_output=True, text=True)
            body_err = r.stderr
            return r.returncode, subprocess.run(["git", "--git-dir", bare, "for-each-ref", "refs/heads/handoff-body"],
                                                env=env, capture_output=True, text=True).stdout
        rc, heads = body("Users-" + fake_name + "-notes")
        ok("body_push refuses a topic naming a host path, and pushes nothing", rc != 0 and heads == "", f"rc={rc} {heads}")
        # R10-FLY-NO-FOOTERS-PUSH-PATHS: the commit is read back, so a session link
        # the topic carries into the message, and a machine in the identity
        # the commit was written under, refuse too (the link is built).
        rc, heads = body("claude.ai/code/" + "session_x")
        ok("body_push refuses a topic that puts a session link in the message, and pushes nothing",
           rc != 0 and heads == "" and "session-link in the message of" in body_err, f"rc={rc} {heads}")
        env_mail = env
        env = {**env, "GIT_AUTHOR_EMAIL": "t@" + fake_name + "s-mbp.local"}
        rc, heads = body("r10-mail")
        env = env_mail
        ok("body_push refuses a body commit whose author email names a machine, and pushes nothing",
           rc != 0 and heads == "" and "host-email in the author email of" in body_err, f"rc={rc} {heads}")
        rc, heads = body("r10-clean")
        ok("and pushes a clean topic (the null control)", rc == 0 and "handoff-body/r10-clean" in heads, f"rc={rc}")
        # P274: with a handoff/<topic> on origin the code head's commits over main are judged
        # before the body ref is written. The planted checkout carries no prepr.sh, so a head
        # that passes the guard fails later, on a step that is not the guard's.
        gline = "body_push: a commit of handoff/r10-id fails the push guard"
        env_id = env
        env = {**env, "GIT_AUTHOR_NAME": "Claude", "GIT_AUTHOR_EMAIL": "noreply@anthropic.com"}
        g("commit", "-q", "--allow-empty", "-m", "runner-default author")
        env = env_id
        g("push", "-q", "origin", "HEAD:refs/heads/handoff/r10-id")
        rc, heads = body("r10-id")
        ok("body_push refuses a handoff head authored by a runner default, and writes no body ref",
           rc != 0 and "handoff-body/r10-id" not in heads and gline in body_err, f"rc={rc} {heads} {body_err[-300:]!r}")
        g("commit", "-q", "--amend", "--allow-empty", "--reset-author", "-m", "re-authored")
        g("push", "-q", "-f", "origin", "HEAD:refs/heads/handoff/r10-id")
        rc, heads = body("r10-id")
        ok("and once re-authored the guard passes (the null control: any later failure is not the guard's)",
           gline not in body_err and "fails the push guard" not in body_err, f"rc={rc} {body_err[-300:]!r}")
        env = {**env, "GIT_AUTHOR_NAME": "Claude", "GIT_AUTHOR_EMAIL": "noreply@anthropic.com"}
        g("commit", "-q", "--allow-empty", "-m", "anthropic-authored, held by main")
        env = env_id
        g("push", "-q", "origin", "HEAD:main")
        g("push", "-q", "-f", "origin", "HEAD:refs/heads/handoff/r10-id")
        rc, heads = body("r10-id")
        ok("and an anthropic-authored commit origin/main already holds is not judged (the null control)",
           gline not in body_err and "fails the push guard" not in body_err, f"rc={rc} {body_err[-300:]!r}")

    # The registry, over planted lines.
    lines = [("tools/x/new.sh", 3, 'git push -q origin "$c:refs/heads/x/$slug"'),
             ("tools/x/guarded.sh", 9, '  git -C "$w" push -q origin "$ref"'),
             ("tools/x/note.sh", 1, "# git push in a comment"),
             ("tools/x/cont.sh", 4, '     push --force-with-lease=refs/heads/x:"$e" \\'),
             ("tools/x/prose.js", 4, "push the branch after the failing-test commit"),
             ("tools/x/doc.py", 9, "push --json ...`). The window is still open"),
             ("tools/x/js.mjs", 2, "out.push(git)"),
             ("tools/x/py.py", 5, '    run(["git", "push", "-q", "origin", branch])'),
             ("tools/x/gfn.py", 7, '    code, o = g(wt, "push", "-q", "origin", f"HEAD:refs/heads/{br}")'),
             ("tools/x/var.sh", 2, '"$GIT" -C "$w" push -q origin "$ref"'),
             ("tools/x/var2.sh", 2, '${GIT} push origin x'),
             ("tools/x/gitdir.sh", 2, 'cd "$GIT_DIR" && echo push done'),
             ("tools/x/ghsh.sh", 3, 'gh api "repos/$r/git/refs" -f ref="refs/tags/$t" -f sha="$s"'),
             ("tools/x/ghpy.py", 3, '["gh", "api", f"repos/{repo}/git/refs", "-f", f"ref={ref}",'),
             ("tools/x/ghpatch.sh", 3, 'gh api -X PATCH "repos/$r/git/refs/heads/$b" -F force=true'),
             ("tools/x/ghgql.sh", 3, 'gh api graphql -f query="mutation { createRef(input: $i) { ref { name } } }"'),
             ("tools/x/ghgqlf.sh", 3, 'gh api graphql -F query=@mut.graphql'),
             ("tools/x/sendpack.sh", 3, 'git send-pack origin HEAD:refs/heads/x'),
             ("tools/x/ghgqlq.sh", 3, "gh api graphql -f query='{ viewer { login } }'"),
             ("tools/x/ghread.sh", 3, 'gh api "repos/$r/git/refs/heads/$b" --jq .object.sha'),
             ("tools/x/ghdel.sh", 3, 'gh api -X DELETE "repos/$r/git/refs/heads/$b"'),
             (".github/workflows/x-rel.yml", 9, '          gh release create "${TAG}" \\'),
             ("tools/x/relapi.sh", 3, 'gh api "repos/$r/releases" -f tag_name="$t" -f target_commitish="$s"'),
             ("tools/x/relview.sh", 3, 'gh release view "$t" --json tagName'),
             ("tools/x/relget.sh", 3, 'gh api "repos/$r/releases/latest" --jq .tag_name'),
             ("tools/policy/vendor/v.js", 1, "git push"),
             (SELF, 1, "git push")]
    found = sites(lines)
    ok("the site rule finds shell and Python pushes, not comments, .push( or excluded paths",
       {"tools/x/cont.sh", "tools/x/guarded.sh", "tools/x/new.sh", "tools/x/py.py"} <= set(found),
       str(sorted(found)))
    ok("a Python wrapper call with no `git` word is a site (the g(...) arm alone: merge_train.py's shape)",
       "tools/x/gfn.py" in found)
    ok("git spelled through a variable is a site, and $GIT_DIR is not (round 2)",
       {"tools/x/var.sh", "tools/x/var2.sh"} <= set(found) and "tools/x/gitdir.sh" not in found)
    ok("a gh api ref write is a site: -f, -F, -X PATCH, a createRef mutation (round 2)",
       {"tools/x/ghsh.sh", "tools/x/ghpy.py", "tools/x/ghpatch.sh", "tools/x/ghgql.sh"} <= set(found))
    ok("and a gh api ref read or DELETE is not (the null control)",
       not {"tools/x/ghread.sh", "tools/x/ghdel.sh"} & set(found))
    ok("a query read from a file (gh api graphql -F query=@f) and git send-pack are sites",
       {"tools/x/ghgqlf.sh", "tools/x/sendpack.sh"} <= set(found))
    ok("and an inline read-only graphql query is not (the null control)", "tools/x/ghgqlq.sh" not in found)
    ok("a release that makes a tag is a site: gh release create, gh api .../releases with a field (round 3)",
       {".github/workflows/x-rel.yml", "tools/x/relapi.sh"} <= set(found))
    ok("and a release read is not (the null control)",
       not {"tools/x/relview.sh", "tools/x/relget.sh"} & set(found))
    for extra in (".github/workflows/x-rel.yml", "tools/x/relapi.sh", "tools/x/cont.sh", "tools/x/gfn.py", "tools/x/var.sh", "tools/x/var2.sh", "tools/x/ghsh.sh",
                  "tools/x/ghpy.py", "tools/x/ghpatch.sh", "tools/x/ghgql.sh",
                  "tools/x/ghgqlf.sh", "tools/x/sendpack.sh"):
        found.pop(extra, None)
    texts = {"tools/x/guarded.sh": 'RP=ref_privacy.py; "$RP" guard --ref "$ref" && git push',
             "tools/x/py.py": "import ref_privacy\nref_privacy.refusal(ref)\n",
             "tools/x/new.sh": ""}
    reg = {"tools/x/guarded.sh": (GUARDED, "t"), "tools/x/py.py": (GUARDED, "t"), "tools/x/gone.sh": ("fixture", "t")}
    unread = {"tools/x/guarded.sh": "t", "tools/x/py.py": "t"}
    bad = registry_refusals(found, texts.__getitem__, reg, unread)
    ok("an unregistered pusher is refused", any(b.startswith("tools/x/new.sh:3:") for b in bad), str(bad))
    ok("a stale entry is refused", any(b.startswith("tools/x/gone.sh:") for b in bad), str(bad))
    ok("guarded files that call the guard pass (the null control)",
       not any("guarded.sh" in b or "py.py" in b for b in bad), str(bad))
    reads = {"tools/x/guarded.sh": 'RP=ref_privacy.py; "$RP" guard --ref "$ref" \\\n  --commits "$c" && git push',
             "tools/x/py.py": "import ref_privacy\nref_privacy.refusal(ref)\ncontent_guard.refusal(repo, sha)\n"}
    both = {k: found[k] for k in reads}
    regs = {k: reg[k] for k in reads}
    ok("a guarded file that reads no content and states no reason is refused",
       [b.split(":")[0] for b in registry_refusals(both, texts.__getitem__, regs, {})] == sorted(reads))
    ok("... one stated reason clears its own file alone",
       [b.split(":")[0] for b in registry_refusals(both, texts.__getitem__, regs, {"tools/x/py.py": "t"})] == ["tools/x/guarded.sh"])
    ok("files that read what they publish pass (the null control)", registry_refusals(both, reads.__getitem__, regs, {}) == [])
    ok("one guard call of two without --commits is refused",
       len(registry_refusals(both, {**reads, "tools/x/guarded.sh": reads["tools/x/guarded.sh"] + "\nref_privacy.py guard --ref b\n"}.__getitem__, regs, {})) == 1)
    ok("a reason for a file that does read is stale, and refused", len(registry_refusals(both, reads.__getitem__, regs, {"tools/x/py.py": "t"})) == 1)
    texts["tools/x/guarded.sh"] = "# ref_privacy.py is named in a comment only\ngit push"
    ok("a guarded entry that calls no guard is refused",
       any("guarded.sh: registered guarded" in b for b in registry_refusals(found, texts.__getitem__, reg, unread)))

    # The prefilter is portable (#2554): the regcomp `git grep -E` uses is the
    # platform's, so a GNU-only escape gives a macOS seat another verdict.
    ok("the git grep prefilter carries no backslash escape, so BSD and GNU regcomp read it alike (#2554)",
       "\\" not in _GREP_PATTERN, _GREP_PATTERN)
    with tempfile.TemporaryDirectory() as td:
        env = throwaway_git_init(td, "-q", "-b", "main")
        os.makedirs(Path(td, "tools"))
        Path(td, "tools", "p.sh").write_text('git push -q origin "$ref"\n')
        Path(td, "tools", "q.sh").write_text("git pushd-like word, not a site\nout.push(git)\n")
        for a in (("add", "-A"), ("commit", "-q", "-m", "plant")):
            subprocess.run(["git", *a], cwd=td, env=env, check=True, capture_output=True)
        got = grep("HEAD", Path(td))
        ok("and it hands every line naming push to the site rule, which alone judges the word (#2554)",
           {(p, n) for p, n, _ in got} == {("tools/p.sh", 1), ("tools/q.sh", 1), ("tools/q.sh", 2)}
           and set(sites(got)) == {"tools/p.sh"}, str(got))

    # Tracked content (round 4): a diff adding a line that names a host is
    # refused, by where and class; the planted text is built, never spelled.
    with tempfile.TemporaryDirectory() as td:
        env = throwaway_git_init(td, "-q", "-b", "main")

        def g(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=td, env=env, check=True, capture_output=True,
                                  text=True).stdout.strip()
        stock = "stock log line from " + fake_home + "/old\n"
        Path(td, "rec.log").write_text("clean\n" + stock)
        kept = "kept stock line from " + fake_home + "/kept\n"  # no other file gives it up
        Path(td, "keep.log").write_text(kept)
        Path(td, "gone.log").write_text("retired line\n")  # deleted by the diff
        g("add", "-A"); g("commit", "-q", "-m", "base")
        base = g("rev-parse", "HEAD")
        Path(td, "rec.log").write_text("clean\n" + "File " + scratch + "/x.py\n")
        Path(td, "moved.log").write_text(stock)  # moved out of rec.log, not added
        Path(td, "other.log").write_text("ran at " + under("home", "someone", "w") + "\n")
        Path(td, "keep.log").write_text(kept + "edited\n")  # a changed file keeping main's stock line
        Path(td, "nul.bin").write_bytes(b"bin\0\nran at " + under("Users", "someone", "w").encode() + b"\n")
        Path(td, "u16.txt").write_bytes(("ran at " + under("Users", "someone", "w") + "\n").encode("utf-16-le"))
        Path(td, "clean.bin").write_bytes(b"\x89PNG\0\0\x01ran at ~/w\n\0")
        Path(td, "rec.json.gz").write_bytes(gzip.compress(("ran at " + under("Users", "someone", "w") + "\n").encode(), mtime=0))
        Path(td, "clean.json.gz").write_bytes(gzip.compress(b"ran at ~/w\n", mtime=0))
        Path(td, "torn.gz").write_bytes(GZIP_MAGIC + b"\x08torn, ran at ~/w\n")
        os.makedirs(Path(td, "rounds", f"-Users-{fake_name}-proj"))
        Path(td, "rounds", f"-Users-{fake_name}-proj", "x.log").write_text("ok\n")  # the leak is the NAME
        os.makedirs(Path(td, "fresh"))
        Path(td, "fresh", "ok.log").write_text("ok\n")
        Path(td, "gone.log").unlink()
        g("add", "-A"); g("commit", "-q", "-m", "plant")
        g("update-ref", "refs/remotes/origin/main", base)
        real_run, shows = subprocess.run, []

        def spy(argv, *a, **k):
            got = real_run(argv, *a, **k)
            if list(argv[:2]) == ["git", "show"]:
                shows.append((argv[2], got.returncode))
            return got
        subprocess.run = spy
        try:
            got_base, _, bad = content_check("HEAD", Path(td), fid)
        finally:
            subprocess.run = real_run
        # A failed `git show REV:path` lstat()s the worktree path to word its
        # error, so on main's push the step probed each merge's added files and
        # selftest_scope's drift check refused a new path on every merge.
        ok("the content arm never shows a side the diff says is absent (an added file at the base, "
           "a deleted one at the ref): git's error path probes the worktree",
           shows and all(rc == 0 for _, rc in shows)
           and not any(s.endswith((":moved.log", ":fresh/ok.log")) and s.startswith(base) for s, _ in shows)
           and not any(s.endswith(":gone.log") and not s.startswith(base) for s, _ in shows), str(shows))
        ok("--check's content arm judges the diff from the merge base with origin/main", got_base == base)
        planted = g("rev-parse", "HEAD")
        g("rm", "-rq", "."); g("checkout", base, "--", "."); Path(td, "fine.log").write_text("ok\n")
        g("add", "-A"); g("commit", "-q", "-m", "takes it all out again")
        _, _, hidden = content_check("HEAD", Path(td), fid)
        ok("a branch whose later commit takes the lines out is refused all the same, naming the commit's file",
           bool(hidden) and all(b.startswith("a commit of this branch: CONTENT ") for b in hidden) and any("rec.log" in b for b in hidden), str(hidden))
        ok("... and neither the path nor the account is echoed", not any(fake_name in b for b in hidden), str(hidden))
        g("checkout", "-q", "--orphan", "alone"); g("commit", "-q", "-m", "x"); alone = g("commit-tree", "HEAD^{tree}", "-p", base, "-m", "one clean commit")
        ok("null: the same tree built without those commits passes", content_check(alone, Path(td), fid)[2] == [], str(content_check(alone, Path(td), fid)[2]))
        g("checkout", "-q", "-f", planted)
        ok("and check() runs it (a pin by text, beside the --check arm below)",
           "content_check(ref, root)" in inspect.getsource(check))
        ok("a diff adding a line naming the host's scratch path is refused, by line and class",
           any(b.startswith("rec.log:2: account-name, uid, scratch-root, host-path") for b in bad), str(bad))
        ok("and one naming another machine's home, by the host-path shape a runner can see",
           any(b.startswith("other.log:1: host-path") for b in bad), str(bad))
        ok("the refusal never echoes the planted text", not any(fake_name in b for b in bad), str(bad))
        ok("a line the diff moves from another file is not charged (the null control)",
           not any(b.startswith("moved.log:") for b in bad), str(bad))
        ok("main's stock line in a changed file is not charged (the null control)",
           not any(b.startswith("keep.log:") for b in bad), str(bad))
        ok("a NUL-bearing file adding a host line is refused: binary content is judged (round 2)",
           any(b.startswith("nul.bin:") for b in bad), str(bad))
        ok("and so is UTF-16 text naming one, its NULs dropped",
           any(b.startswith("u16.txt:") for b in bad), str(bad))
        ok("a gzip blob naming one is refused: it is judged decompressed",
           any(b.startswith("rec.json.gz:1: host-path") for b in bad), str(bad))
        ok("a gzip blob naming none, and one that does not decompress, pass (the null controls)",
           not any(b.startswith(("clean.json.gz:", "torn.gz:")) for b in bad), str(bad))
        ok("a file added under a dash-mangled home is refused by its name, never echoing it (round 3)",
           any(b.startswith("added path #") and "account-name, host-path in the name" in b
               and fake_name not in b for b in bad), str(bad))
        ok("an ordinary new path passes by name and content (the null control)",
           not any(b.startswith("fresh/") for b in bad) and sum("in the name" in b for b in bad) == 1, str(bad))
        ok("a NUL-bearing file naming no host passes (the null control), and nothing else is charged",
           not any(b.startswith("clean.bin:") for b in bad) and len(bad) == 6, str(bad))
        Path(td, "rec.log").write_text("clean\n" + scrub(stock + "File " + scratch + "/x.py\n", fid))
        for f in ("moved.log", "other.log", "nul.bin", "u16.txt", "rec.json.gz",
                  f"rounds/-Users-{fake_name}-proj/x.log"):
            Path(td, f).unlink()
        g("add", "-A"); g("commit", "-q", "-m", "scrubbed")
        ok("the scrubbed tree's diff is refused nothing (scrub is the remedy)",
           content_refusals(added_lines(base, "HEAD", Path(td)), fid) == [],
           str(content_refusals(added_lines(base, "HEAD", Path(td)), fid)))
    planted = (scratch + "/a.log and " + fake_home + "/x and EXAMPLEUSER and "
               + under("private", "var", "folders", "ab", "cd0", "T", "t1") + " and "
               + under("tmp", "claude-4242", "d13", "w.json") + "\n")
    clean = scrub(planted, fid)
    ok("scrub leaves no leak class under the planted identity, and keeps the line count",
       leaks(clean, fid) == [] and clean.count("\n") == planted.count("\n"), clean)
    ok("scrub's placeholders, in order: scratchpad, home, account, temp, session temp",
       clean == "<scratchpad>/fix-1/a.log and ~/x and <owner-home> and <tmp>/t1 and <session-tmp>/d13/w.json\n", clean)
    ok("scrub leaves another account's home and a public one alone (the null control)",
       scrub(under("home", "runner", "w") + " " + under("Users", "someone"), fid)
       == under("home", "runner", "w") + " " + under("Users", "someone"))

    # R10-FLY-REFPRIV-HOME-SEGMENT: a home is judged as a whole path, never a
    # substring. A cloud seat's HOME is `/root`, so a line citing a
    # `roles/root-cause.md` file read as that home and was refused (#2872).
    rid = Identity.made({under("srv", "root")}, {"seatuser"}, 0)
    cite = "see dev/governance/roles/" + "root-cause.md"
    ok("a cloud seat's home inside a longer path segment passes",
       leaks(cite, rid) == [] and leaks("x/root/y and a.root/z", rid) == [], str(leaks(cite, rid)))
    ok("and its home as a whole path is still refused, alone, at a start or after a quote",
       all(leaks(t, rid) == ["home-directory"] for t in (under("srv", "root", ".cache", "x"), under("srv", "root"),
                                                       "cd " + under("srv", "root") + ".", "'" + under("srv", "root", "wt") + "'")),
       str([leaks(t, rid) for t in (under("srv", "root", ".cache", "x"), under("srv", "root"))]))
    ok("a macOS home is unchanged: case-folded, after `file://`, refused (the null control)",
       leaks("see " + under("users", fake_name.upper(), "x"), fid) == ["home-directory", "account-name"]
       and "home-directory" in leaks("file://" + fake_home + "/x", fid))
    ok("a sibling extending the home's last segment is not that home",
       "home-directory" not in leaks(fake_home + "s/x", fid), str(leaks(fake_home + "s/x", fid)))
    ok("scrub rewrites the cloud home only as a whole path",
       scrub(cite + " " + under("srv", "root", "x"), rid) == cite + " ~/x", scrub(cite + " " + under("srv", "root", "x"), rid))

    # R10-REF-PRIVACY-CLOUD: a cloud seat (uid 0, HOME=/root, or the
    # no-home placeholder under HOME=/nonexistent) has no host identity: its
    # own paths and the passwd name root are public by construction, so a
    # roster line citing them is no leak. Driven through Identity.of_host
    # with the seat's environment, the cloud-seat string as the fixture.
    from unittest import mock
    import pwd as _pwd
    cloud_line = "on a cloud seat, where `$HOME` is `" + under("root") + "`, a nonexistent group (0-based) of root"
    for home in (under("root"), under("nonexistent")):
        with mock.patch.dict(os.environ, {"HOME": home, "USER": "root", "LOGNAME": "root"}), \
             mock.patch.object(os, "getuid", return_value=0), \
             mock.patch.object(_pwd, "getpwuid", return_value=_pwd.struct_passwd(("root", "x", 0, 0, "", under("root"), "/bin/sh"))):
            cid = Identity.of_host()
        ok(f"a uid-0 cloud seat ({home.lstrip('/')}) judges its own paths and names no leak",
           leaks(cloud_line, cid) == [], f"{cid} {leaks(cloud_line, cid)}")
    with mock.patch.dict(os.environ, {"HOME": fake_home, "USER": fake_name, "LOGNAME": fake_name}), \
         mock.patch.object(os, "getuid", return_value=501), \
         mock.patch.object(_pwd, "getpwuid", return_value=_pwd.struct_passwd((fake_name, "x", 501, 20, "", fake_home, "/bin/sh"))):
        hid = Identity.of_host()
    ok("a real host's /Users/<name> path still refuses through of_host (the null control)",
       leaks("see " + fake_home + "/x and " + fake_name, hid) == ["home-directory", "account-name", "host-path"], str(leaks(fake_home, hid)))
    ok("a /Users/<name> path refuses on a cloud seat too: _HOST_PATH is not widened",
       leaks("see " + fake_home + "/x", cid) == ["host-path"], str(leaks(fake_home, cid)))

    # body_lines (P76): a verdict body is judged line by line, as its post would judge it.
    vbody = "Fix review: merge x\n\nbus-nonce: n\n" + "\n" * 12 + "- see " + fake_home + "/ev/log\n"
    ok("body_lines names the line of a host path below the first line (P76)",
       body_lines(vbody, fid) == ["line 16: home-directory, account-name in the body"], repr(body_lines(vbody, fid)))
    ok("body_lines passes the same body with the path written ~/... (null control)",
       body_lines(vbody.replace(fake_home, "~"), fid) == [])
    ok("body_lines still names a host path on the first line",
       body_lines("Fix review: blocked x h: " + fake_home + "/x\n", fid) == ["line 1: home-directory, account-name in the body"])
    # owner-only-id (row P7 of the owner-only channel): the join key of a finding of a
    # dimension scopes.json declares owner-only. The dimension and the nonce are drawn
    # per run, so no fixed id of one sits in the tree for a scan to find.
    import json as _json
    import secrets
    odim, pdim = f"D{200 + secrets.randbelow(700)}", "D15"
    oid_ = Identity.made({fake_home}, {fake_name}, 4242, {"example-mbp.local"}, (odim,))
    nonce = secrets.token_hex(8)
    own_id, seat_id, pub_id = f"{odim}-s3-07", f"{odim}-s3", f"{pdim}-s3-07"
    ok("an owner-only finding id is refused in a ref name, a message, a body and an added line",
       (refusal(f"handoff/fix-{own_id}", (), oid_) or "").startswith("owner-only-id in the ref name")
       and refusal("handoff/x", [("the message", f"closes {own_id} {nonce}")], oid_) == "owner-only-id in the message"
       and body_refusal(f"- {own_id}: {nonce}", oid_) == "owner-only-id in the body"
       and body_lines(f"ok\n\n- {own_id}: {nonce}\n", oid_) == ["line 3: owner-only-id in the body"]
       and len(content_refusals([("dev/x.md", 4, f"| {own_id} | {nonce} |")], oid_)) == 1,
       str([refusal(f"handoff/fix-{own_id}", (), oid_), body_refusal(f"- {own_id}", oid_)]))
    ok("...in any case, without a seat, and URL-encoded; and no refusal quotes the text it matched",
       all(leaks(t, oid_) == ["owner-only-id"] for t in (own_id.lower(), f"{odim}-07", f"x%20{own_id}", f"({own_id})", f"{own_id}."))
       and nonce not in (body_refusal(f"- {own_id}: {nonce}", oid_) or "")
       and own_id not in content_refusals([("dev/x.md", 4, f"| {own_id} | {nonce} |")], oid_)[0],
       str([leaks(t, oid_) for t in (own_id.lower(), f"{odim}-07", f"x%20{own_id}")]))
    ok("its seat id and its name stay public, and so does a longer number or a longer word (null control)",
       all(leaks(t, oid_) == [] for t in (seat_id, odim, f"{odim}.M2", f"round11/{odim}/s3", f"{odim}-s3-071", f"X{own_id}", f"{odim}0-07")),
       str([leaks(t, oid_) for t in (seat_id, odim, f"{odim}-s3-071", f"X{own_id}")]))
    ok("the same id under a public dimension passes everywhere (null control: the class is keyed on the declaration)",
       leaks(pub_id, oid_) == [] and refusal(f"handoff/fix-{pub_id}", [("the message", pub_id)], oid_) is None
       and body_refusal(pub_id, oid_) is None and leaks(own_id, fid) == [], str(leaks(pub_id, oid_)))
    with tempfile.TemporaryDirectory() as td:
        sc = Path(td) / SCOPES
        sc.parent.mkdir(parents=True)
        sc.write_text(_json.dumps({"_note": ["x"], pdim: {"seats": {}}, odim: {"owner_only": True, "seats": {}},
                                   "D7": {"owner_only": "true"}, "D8": {"owner_only": False}, "D9": None}))
        ok("the set is read off scopes.json: true declares, a string, false, a null entry or an underscore key does not",
           owner_only_dims(Path(td)) == (odim,), str(owner_only_dims(Path(td))))
        sc.write_text("{ not json")
        ok("an unreadable or absent scopes.json declares none, rather than raising",
           owner_only_dims(Path(td)) == () and owner_only_dims(Path(td) / "absent") == ())
    with mock.patch.object(sys.modules[__name__], "owner_only_dims", return_value=(odim,)):
        wired = Identity.of_host()
    ok("of_host carries the declaration to every guard that builds its own identity, and both class lists name the class",
       wired.owner_only == (odim,) and refusal("handoff/x", [("the message", own_id)], wired) == "owner-only-id in the message"
       and Identity.of_host().owner_only == owner_only_dims() and "owner-only-id" in CLASSES and "owner-only-id" in BODY_CLASSES,
       str(wired.owner_only))

    agy_home = under("home", "antigravity")
    with mock.patch.dict(os.environ, {"HOME": agy_home, "USER": "antigravity", "LOGNAME": "antigravity"}), \
            mock.patch.object(_pwd, "getpwuid", return_value=mock.Mock(pw_name="antigravity", pw_dir=agy_home)):
        agy_id = Identity.of_host()
    ok("antigravity VM user is excluded from generic account-name matching while keeping its home directory",
       "antigravity" not in agy_id.names and agy_home in agy_id.homes
       and refusal("handoff/r11-antigravity-instruments", [("the message", "Add antigravity support")], agy_id) is None
       and body_refusal("Supports antigravity instruments and docs.\n", agy_id) is None,
       str(agy_id))
    ok("antigravity VM home path is still refused as home-directory and host-path and scrubbed to ~",
       leaks("see " + agy_home + "/work", agy_id) == ["home-directory", "host-path"]
       and body_refusal("Path: " + agy_home + "/work", agy_id) == "home-directory in the body"
       and scrub("At " + agy_home + "/work for antigravity", agy_id) == "At ~/work for antigravity",
       str(leaks("see " + agy_home + "/work", agy_id)))

    g_cfg = "." + "gemini/" + "config/settings.json"
    g_brain = "." + "gemini/" + "antigravity/" + "brain/conv-1/plan.md"
    j_conv = "." + "gemini/" + "jetski/" + "conversations/conv-2/state.pb"
    g_home = "~/" + "." + "gemini/antigravity/cache"
    c_proj = "~/" + "." + "claude/projects/repo/s1.jsonl"
    c_loc = "." + "claude/" + "projects/repo/s1.jsonl"
    for label, sample in (("dot-gemini config", g_cfg), ("dot-gemini brain", g_brain),
                          ("dot-gemini jetski-conv", j_conv),
                          ("home-dot-gemini", g_home), ("home-dot-claude", c_proj), ("dot-claude-projects", c_loc)):
        ok(f"local-tool-path refuses {label} across leaks, refusal, body_lines, content_refusals, and scrub",
           "local-tool-path" in leaks(sample, fid)
           and refusal("handoff/x", [("the message", "see " + sample)], fid) == "local-tool-path in the message"
           and "local-tool-path" in (body_refusal("see " + sample, fid) or "")
           and body_lines("ok\nsee " + sample + "\n", fid) == ["line 2: local-tool-path in the body"]
           and len(content_refusals([("dev/x.md", 1, sample)], fid)) == 1
           and leaks(scrub("see " + sample, fid), fid) == [],
           str((sample, leaks(sample, fid), scrub("see " + sample, fid))))
    ok("URL-encoded local-tool-path filters through CLASSES cleanly",
       leaks("see%20" + j_conv, fid) == ["local-tool-path"], str(leaks("see%20" + j_conv, fid)))
    bob_id = Identity.made({under("home", "bob")}, {"bob", "al"}, 4243)
    ok("3-char account names match MIN_NAME while 2-char names stay excluded (null control)",
       bob_id.names == ("bob",) and leaks("user bob", bob_id) == ["account-name"]
       and leaks("user al", bob_id) == [], str(bob_id.names))
    ok("legitimate in-repo .agents and .claude tracked paths and placeholders pass (null control)",
       all(leaks(t, fid) == [] for t in (
           ".agents/rules/gate-scoping.md", ".agents/skills/s/SKILL.md", ".agents/workflows/w.md",
           ".claude/rules/gate-scoping.md", ".claude/hooks/pre-bash.sh", ".claude/skills/s/SKILL.md",
           ".claude/workflows/w.md", ".claude/settings.json", ".gemini/<subdir>")),
       str([leaks(t, fid) for t in (".agents/rules/gate-scoping.md", ".claude/rules/gate-scoping.md")]))
    # --check itself over a committed tree (#4615): every refusing exit must
    # reach the exit code. One commit per case on top of a clean origin/main.
    import contextlib
    import io
    site = " ".join(("git", "push", "origin", "x")) + "\n"
    reg = {"tools/p.sh": ("fixture", "the planted site")}
    leak = "ran at " + under("home", "someone", "w") + "\n"
    with tempfile.TemporaryDirectory() as td:
        env = throwaway_git_init(td, "-q", "-b", "main")

        def git(*a: str) -> None:
            subprocess.run(["git", *a], cwd=td, env=env, check=True, capture_output=True)

        def commit(files: dict) -> None:
            for name, body in files.items():
                Path(td, name).parent.mkdir(parents=True, exist_ok=True)
                Path(td, name).write_text(body)
            git("add", "-A")
            git("commit", "-q", "--allow-empty", "-m", "c")

        def cli(*commits: dict, registry=reg) -> tuple[int, str]:
            git("checkout", "-q", "--detach", "origin/main")
            for files in commits:
                commit(files)
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                # self_test has a local named `main` (a repository path)
                rc = globals()["main"](["--check", "--ref", "HEAD"], Path(td), registry, {})
            return rc, out.getvalue()

        commit({"tools/p.sh": site})
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        rc, out = cli({"tools/ok.txt": "ok\n"})
        ok("--check passes a clean commit, rc 0 (null control)", rc == 0 and "0 refused" in out, out)
        rc, out = cli({"tools/p.sh": "true\n"}, registry={})
        ok("--check refuses a tree with no push site at all, rc 1", rc == 1 and "no push site" in out, out)
        rc, out = cli({"tools/new.sh": site})
        ok("--check refuses a push site the registry does not name, rc 1",
           rc == 1 and "REFUSE tools/new.sh:1: a push site" in out, out)
        guarded = {**reg, "tools/new.sh": (GUARDED, "planted")}
        rc, out = cli({"tools/new.sh": site}, registry=guarded)
        ok("--check reads the committed file and refuses one registered guarded that calls no guard, rc 1",
           rc == 1 and "calls no ref_privacy guard" in out and ", 1 guarded," in out, out)
        rc, out = cli({"rec.log": leak})
        ok("--check refuses a line the commit adds that names a home, rc 1", rc == 1 and "rec.log:1: host-path" in out, out)
        rc, out = cli({f"-Users-{fake_name}-proj/x.log": "ok\n"})
        ok("--check refuses an added file name that names a home, rc 1", rc == 1 and "added path #1" in out, out)
        rc, out = cli({"rec.log": leak}, {"rec.log": "ok\n"})
        ok("--check refuses a line a later commit takes out again, rc 1",
           rc == 1 and "a commit of this branch: CONTENT" in out, out)
    print(f"ref_privacy self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str], root: Path = ROOT, registry=PUSHERS, unread=UNREAD) -> int:
    """`root`, `registry` and `unread` are --check's, for the self-test's throwaway repository."""
    if argv[:1] == ["--self-test"]:
        return self_test()
    if argv[:1] == ["--check"]:
        ref = argv[argv.index("--ref") + 1] if "--ref" in argv else "HEAD"
        return check(ref, root, registry, unread)
    if argv[:1] == ["scrub"] and len(argv) >= 2:
        write, paths = "--write" in argv[1:], [a for a in argv[1:] if a != "--write"]
        ident, changed = Identity.of_host(), 0
        for f in paths:
            text = Path(f).read_text(encoding="utf-8", errors="surrogateescape")
            new = scrub(text, ident)
            if new != text:
                changed += 1
                if write:
                    Path(f).write_text(new, encoding="utf-8", errors="surrogateescape")
        print(f"ref_privacy scrub: {changed} of {len(paths)} file(s) {'rewritten' if write else 'would change'}")
        return 0
    if argv[:1] == ["body-lines"] and len(argv) == 2:
        bad = body_lines(Path(argv[1]).read_text(encoding="utf-8", errors="surrogateescape"))
        print("; ".join(bad)) if bad else None
        return 1 if bad else 0
    if argv[:1] == ["path"] and len(argv) == 2:
        print(home_relative(argv[1]))
        return 0
    if argv[:1] == ["slug"] and len(argv) >= 2:
        roots, rest = [], argv[2:]
        while rest[:1] == ["--root"] and len(rest) >= 2 and "=" in rest[1]:
            roots.append(tuple(rest[1].split("=", 1)))
            rest = rest[2:]
        if rest:
            print(f"ref_privacy: unknown argument {rest[0]!r}", file=sys.stderr)
            return 2
        print(slug(argv[1], roots))
        return 0
    if argv[:1] == ["guard"]:
        ref, messages, emails, rev, over, cwd, rest = None, [], [], None, None, None, argv[1:]
        adopted: list[str] = []
        strict = "--strict" in rest
        rest = [x for x in rest if x != "--strict"]
        while rest:
            flag = rest[0]
            if flag not in ("--ref", "--message", "--commits", "--over", "--adopt-email", "-C") or len(rest) < 2:
                print(f"ref_privacy: unknown or incomplete argument {flag!r}", file=sys.stderr)
                return 2
            if flag == "--ref":
                ref = rest[1]
            elif flag == "--message":
                messages.append(("the message", rest[1]))
            elif flag == "--commits":
                rev = rest[1]
            elif flag == "--over":
                over = rest[1]
            elif flag == "--adopt-email":
                adopted.append(rest[1])
            else:
                cwd = rest[1]
            rest = rest[2:]
        if ref is None or (over is not None and rev is None):
            print("ref_privacy: guard needs --ref, and --over needs --commits", file=sys.stderr)
            return 2
        try:
            if rev is not None:
                ms, emails = published(rev, cwd, over)
                messages += ms
        except RuntimeError as e:
            print(f"ref_privacy: REFUSE: could not read the commits the push publishes ({e}); nothing pushed",
                  file=sys.stderr)
            return 2
        why = refusal(ref, messages, None, emails, adopted)
        if why:
            print(f"ref_privacy: REFUSE: {why} would publish this host or a tool's attribution; nothing pushed",
                  file=sys.stderr)
            if "unnumbered-email" in why:
                print(PIN_HINT, file=sys.stderr)
            return 3
        if rev is not None:  # names, messages and identities passed: now what the commits hold
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import content_guard
            held = content_guard.refusal(cwd or ".", rev, over=over, strict=strict)
            if held:
                print("\n".join(held), file=sys.stderr)
                print("ref_privacy: REFUSE: the content above would publish this host or a credential; nothing "
                      "pushed. Rewrite the lines (`ref_privacy.py scrub --write <file>` for this host's spans) and take them "
                      "out of every unmerged commit, not only the last", file=sys.stderr)
                return 2 if held[0].startswith("CONTENT unreadable") else 3
        return 0
    print(__doc__.split("\n\n")[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
