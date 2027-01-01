# Reader brief: are these "equivalent" mutants really equivalent?

Tree: `$HOME/base` (read-only baseline of a Home Assistant heat pump integration; never edit it, never commit, never push, no GitHub).
Your sites: `$HOME/work/batches/b<K>.tsv` (columns id,file,line,symbol,operator,verdict,original,mutant,killed_by_in_this_pass,reason). Examine EVERY row; no sampling.

For verdict `equivalent`: the ledger claims the mutant line never behaves differently. Read the function AND its callers and the
producers of each operand. Ask: can any input the program can really receive (config option ranges incl. the limits, sensor values incl.
NaN/inf/0/negative/unavailable, stored data, clock moves and DST, weather and price feeds, empty or one-slot horizons, exactly-equal
boundary values from rounded decimals, defaults) make a returned, stored, published or commanded value, a log, an exception or a
side effect differ? LOOK FOR THE INPUT, NOT FOR A REASON TO AGREE. The ledger's `reason` is a claim to attack: check each fact it
states against the code (line numbers in it may have drifted). Typical wrong reasons: "a tie picks the same value" where the index
differs; "the float never lands exactly on it" where config steps make it land; "callers always pass x" where one caller does not;
"only slower" where the skipped work has a side effect; a reason covering one operand of a line with several comparisons
(the `mutant` column shows ONE operand; judge every operand the line has for which the reason claims equivalence).
A pure wall-time difference with the same result is `equivalent` (say "speed only"). A last-bit float difference that
reaches no decision is `equivalent` (say so, with its size). Difference only on input that no real caller can produce: `equivalent`, name
what bounds it. Unproven suspicion after a real attempt: `undecided` with the reason.

PROVE every "wrong": a script `$HOME/work/out/h_<id>.py` that imports `custom_components.heatpump_optimizer.<module>`, drives the
production function (prefer the public caller, with inputs a real install has; builders in tests/ are importable) and prints the delivered
values. Run `HPO_TREE=$HOME/base python3 $HOME/work/ab.py <id> <script>`; `RESULT differs=1` proves it. Add
`--new '<mutated line text>'` for another operand than the column shows. Then show the input is reachable: name the caller chain and the
config/sensor state that gives it. If the direct call differs but no caller reaches it, it is not wrong. Cheap random differential scripts are
welcome when reading is unclear. Each script under about a minute; one process at a time (the box is shared).

For verdict `gap`: the ledger admits no test kills it. Say (a) whether the line is still there and live, (b) whether a test now guards it: find
the tests that call the symbol (grep tests/) and, where one fast script looks likely to, say which; (c) what a home would notice if the line broke, in one plain phrase.

Output, written as you go (so that nothing is lost): `$HOME/work/out/b<K>.tsv`, tab separated, one line per site, no header, no tabs or newlines inside fields:
`id<TAB>result<TAB>note`; result is one of `equivalent`, `wrong`, `undecided`, `gap-live`, `gap-guarded`. The note is your OWN reason in one
or two sentences (for a gap: what a home would notice; guard status). For each `wrong` also append to `$HOME/work/out/b<K>.wrong.md`: id, file:line, symbol, claim in one sentence, the
input, the caller chain that reaches it, base vs mutant output, what a user would notice, severity (critical/high/medium/low by
consequence), harness file. Write file paths relative to the tree, never your home folder. Do not inflate: the sites that merely lack a test but behave equal are `equivalent`.
You may use several search and read calls; you ARE the delegated reader, do not delegate further.
Final reply: counts per result, ids of wrong and undecided, nothing else.
