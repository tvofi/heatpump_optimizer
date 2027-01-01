# Did this merge make this documentation part need a change?
Repository <repo>, full history, READ ONLY: no checkout, no commit, no file written in it, no kill, no network, no test runs. Main is a line of merges: the change of a record is `git diff <sha>^1 <sha>`.

Each record is one part of a document (`doc`, `line`, `part`, `text`, as it stood BEFORE the merge, at `<sha>^1`) which a machine map tied to code the merge `sha` changed (`hit` names the changed symbols; it may be empty when only the file matched).
Decide, by reading the diff of the code named and the text: after this merge, does any statement IN THE TEXT become false, incomplete in a way that misleads, or need a new word?
- `needed`: "yes" (a statement the text makes is no longer right, whether or not the merge repaired it), "no" (still right, or the merge did not touch what it says), "already" (it was wrong before this merge for another reason, and the merge did not change that).
- `related`: "yes" if the changed code has to do with what the part says at all, "no" if the tie is accidental (a common word, a shared table).
- `repaired`: "yes"/"no": did the same merge edit this part (compare the document at `<sha>`)?
- `why`: one sentence with the evidence.
Judge each record alone. Do not assume any share of yes. Limit the diff to the files that matter (`git diff --stat` first, then the file).
Write a JSON list with exactly the keys n, needed, related, repaired, why to the output file named in your task; check that it parses and holds every n. Reply only with the counts.
