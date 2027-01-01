# Locate the deciding code for each text unit
Tree: /root/audit-r13-baseline (read-only: never edit it). Package P = custom_components/heatpump_optimizer.
Input: one chunk file /root/work/dNN.txt. `@path` names where the following units sit: en.json path (O/ = options.step., C/ = config.step., .D. = .data., .DD. = .data_description., .S. = .sections.) or `file.py:line`. Then one unit per line: `<index> <sentence>`. `<index> =<m>` is an exact repeat of unit m: skip it.
For EVERY other unit write one TSV row to /root/work/rows/dNN.tsv (append as you go, batches of ~25, so a stop loses little; no header; exactly 6 tab-separated fields, no tabs inside a field):
index, kind, status, site, code, note
- kind: `claim` if code, schema, a default, or a registry could falsify it (behaviour, condition, default, unit, range, count, name of a control/sensor/step, what happens when blank). `label` for a plain field/step/option name; `no-claim` for instructions, questions, pure advice.
- status for a claim: `match` (the quoted code says what the whole sentence says), `partial` (only part found; say which), `mismatch` (code says otherwise), `external` (physics, market, a third-party product: nothing in the tree decides it), `notfound`. For label/no-claim: `-`.
- site: file:line of the deciding production code (never a comment or docstring, never a test, never strings.json or a translation). For a label, the key's constant or schema site.
- code: the deciding code, <=160 chars, copied verbatim.
- note: for mismatch/partial say exactly what differs; otherwise short or `-`.
Be literal and sceptical: check each default, bound, unit, 'only when', 'always', 'never', 'until', 'at least', each quoted UI name (must exist as a label in en.json), and who wins when two settings meet. Follow the constant to const.py and the key to the code that consumes it. Comments and docstrings are not evidence. Do not guess: `notfound` is a fine answer. Do not open dev/audit/rounds, any earlier audit report, or GitHub. Do not run test suites.
At the end check that every non-repeat index of the chunk has exactly one 6-field row, fill gaps, and reply with only: row counts per status, and the list of mismatch indices with a one-line reason each.
