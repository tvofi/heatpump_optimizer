# Verifier brief: attack each site a reader called "wrong" or "undecided"

Context: $HOME/work/READER.md is what the readers were told. Tree $HOME/base, read-only. Sites: $HOME/work/SITES_IN.tsv. For each batch you are given,
take every row of $HOME/work/out/b<K>.tsv whose result is `wrong` or `undecided`, with its entry in b<K>.wrong.md and its harness out/h_<id>.py. You are not the reader: try to
refute each. For each:
1. Re-run `HPO_TREE=$HOME/base python3 $HOME/work/ab.py <id> $HOME/work/out/h_<id>.py` (add --new where the entry does). Does it drive production code, with an input
   a real home can have? Follow the named caller chain yourself; an input that no caller, option range, sensor or stored record can give refutes the claim.
2. Say which ledger error it is:
   - `reason-false`: the ledger's reason says this very mutant behaves equally, and it does not;
   - `reason-other-mutant`: the reason argues a different mutant of the line than the one in the `mutant` column, and never mentions this one;
   - `mixed-anchor`: the reason itself says tests kill this operand and claims equivalence only for another operand. Then the ledger's claim is not wrong: check the named test exists
     (grep), check the OTHER operand's equivalence, and if that holds the result becomes `equivalent` with the note "mixed anchor: this operand is killed by <test>, the rest equivalent".
3. Is the difference only a log line, a numpy warning or a last-bit float? Say `log-only` / `warning-only`. A numpy RuntimeWarning that goes nowhere a home sees is still a difference,
   but severity low and class hygiene.
4. Does a present test already notice it? Where a test that names the symbol looks likely to, run that test script against the mutant in a copy of the tree: make the copy with
   `git -C $HOME/base archive HEAD | tar -x -C <your mktemp dir>`, edit the one line, run `PYTHONPATH=tests/hastub timeout 100 python3 tests/<script>.py`, and the same unmutated as the null. One process at a
   time, each under 100 s; skip a script that is slower and say "not run". Say `killed by <script>` or `survives <script>`.
5. Group sites that share one cause.

Write `$HOME/work/out/v<K>.tsv`, one line per site, tab separated: id, result (`wrong` | `equivalent` | `undecided`), error kind, effect (`value`|`log-only`|`warning-only`|`last-bit`|`none`), severity
(critical/high/medium/low), test status, one or two sentences of evidence. And in your final reply give, per site, the same in full text including: file:line, symbol, original and mutant line, the input, caller chain,
base value vs mutant value as printed, and what a user would notice, since the one who reads it will not open your files. Correct the harness where it is poor (own copy h_<id>.py may be
edited). Do not inflate, do not delegate further, no git commits or pushes, no GitHub.
