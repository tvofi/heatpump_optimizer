# Diagnose stale documentation sentences
Repository <repo>, full history, READ ONLY: no checkout, no commit, no file written in it, no kill, no network, no test-suite runs. Use `git show <sha>:<path>`, `git log --first-parent -S'<text>' -- <path>`, `git log --first-parent -L`, `git blame --first-parent <sha> -- <path>`, `git diff <sha>^1 <sha> -- <path>`. Main is a line of merges: always `--first-parent`, and name the merge on that line.

Each record of your input is one sentence an auditor called false at commit `baseline`: `sentence` (the document), `text` (what is true instead, by the auditor), `evidence`, `births` (first merges that hold the sentence's words `needle` at this path), `births_any_path` (the same before a move), `cited` (the code the auditor cites, with the last merges that touched those lines).

For each record find:
1. `false`: is the sentence in truth false or misleading at baseline? "yes", "no", or "nit" (only a matter of reading). Say "no" where the auditor is wrong.
2. `claim_birth`: the merge that first put THIS CLAIM in the document, in any wording. A rewrite that only reworded an older sentence is not the birth: look at `git diff <birth>^1 <birth> -- <path>` for the removed older wording and follow it back.
3. `origin`: "born_false" (the code already contradicted the claim at claim_birth), "became_false" (true at claim_birth, a later merge changed the code), "reworded_false" (an older true wording was changed into a false one), "unclear".
   Decide it by READING THE CODE AT claim_birth (`git show <sha>:<file>`), never by dates alone. A claim about a count or a list ("six tests", "eight more") becomes false in the merge that adds the item.
4. `culprit`: the merge that made it false (for born_false and reworded_false, the merge that wrote it). 10-digit sha on the first-parent line of `origin/main`.
5. `fact`: the code that decides it, as `path:symbol` (function, constant, table entry), at the culprit.
6. `why`: one or two sentences with the evidence you read, with sha:path:line.
7. `confidence`: high, medium, low. Say "unclear" rather than guess.

Write your answers as a JSON list with exactly the keys n, false, claim_birth, origin, culprit, fact, why, confidence to the output file named in your task, and add records as you go. Check at the end that it parses and holds every n of your input. Then reply only with the counts per `origin` and the n you are unsure of.
