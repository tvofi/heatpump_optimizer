# Is this documentation part true?
Repository <repo>, full history, READ ONLY: no checkout, no commit, no file written in it, no kill, no network, no test-suite runs.
Each record is one part of a document (`doc`, `part` is its heading or key, `text`) as the merge `sha` left it. Check every statement the text makes about what the product or a tool does against the code AT `sha` only (`git show <sha>:<path>`, `git grep <pattern> <sha> -- <paths>`). Do not look at any later revision, log entry or audit record: the result measures what a reader can find on the day a text is written.
For each record give:
- `verdict`: "true" (every statement holds or is a matter of wording), "false" (at least one statement contradicts the code), "unchecked" (no code decides it).
- `statement`: for false, the words that are wrong; otherwise "".
- `why`: one sentence with path:line.
Do not assume any share of false. Work carefully but briefly, about three to five reads a part. Write a JSON list with exactly the keys n, verdict, statement, why to the output file named in your task; check that it parses and holds every n. Reply only with the counts.
