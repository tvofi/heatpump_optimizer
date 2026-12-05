"""Overlay (mut-pindown, 2026-12-05): a null control that no comment-text check can read.

`mutation_table.null_control` appends " (null control)" to the FIRST whole-line comment of a file.
When that line sits mid-sentence, the two words lengthen a prose sentence, and tests/doc_claims.py's
comment ratchet (no sentence over 40 words) kills the control: box b01, optimizer.py:140, long units
73 -> 74, the whole module's drain refused. The edit stays comment-only; this picks the first
whole-line comment that ENDS a sentence ('.', '!', '?') and ends its comment block, so the appended
words form their own two-word unit, and falls back to the tree's own choice when a file has none.
Proposal: P-R11-NULL-CONTROL-PROSE in R11-PROPOSALS.md.
"""
import io
import tokenize

ENDS = (".", "!", "?")  # ':' is no sentence end for doc_claims (b01's optimizer.py:140 ends in ':')


def install(m):
    orig = m.null_control

    def neutral(path):
        try:
            src = path.read_text()
            lines = src.splitlines()
            toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
        except (OSError, tokenize.TokenError, SyntaxError):
            return orig(path)
        for tok in toks:
            ln = tok.start[0]
            text = tok.string.rstrip()
            if (tok.type == tokenize.COMMENT and lines[ln - 1].strip() == tok.string
                    and not text.startswith("#!") and text.lstrip("#: ").strip()
                    and text.endswith(ENDS)
                    # the LAST line of its comment block, so the two words cannot join the next sentence
                    and not (ln < len(lines) and lines[ln].strip().startswith("#"))):
                try:
                    rel = str(path.relative_to(m.ROOT))
                except ValueError:
                    rel = str(path)
                return dict(kind="NULL_COMMENT", file=rel, line=ln,
                            old=lines[ln - 1], new=lines[ln - 1] + " (null control)")
        return orig(path)

    m.null_control = neutral
