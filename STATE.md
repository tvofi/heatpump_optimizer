# STATE: design of R13-SAFE-STOP (name: safe-stop)

Written 2027-01-02T01:20Z. The note is whole on `refs/heads/design/r13-safe-stop-wip`; the live reviewer's objections are answered in it as they come.

Base: hold ledger `01e5fb170141d663d9c2b0d023be54d8eb9190a4`, main `33fe6194ce6a`. First measured at `fc364c14c2fa`, then the spike was carried over and the runs repeated; no figure changed by it.

Measured with `spike/rig.py` (the parts are named on its command line):
- null control, twelve houses, field empty: every call of the day identical on base and spike
- a crash in every minute of the day; every kind of house with the field set
- steady days with relay times 30, 60, 120, 240 and cycles of 30, 60, 120 min
- late, lost and refused orders; a slow reading; a person's off; a hung solver; a long early cut-off; crash and restart
- what every held device stands on in a pause
- a switch-on by the minute tick with a late reading

What the measurements changed: the off is sent every quarter of N, not every third (two lost orders in a row gave a start); the tank's set-point is lent back too; the heating circulation pump is named as not covered; no off after our own on (the spike sent one in the same minute).

Running: all parts once more on the final spike; the architecture score; the repository's own actuation suite on both trees.
Not measured: any real relay or pump. The field's form, the lines of the settings check and their texts are designed, not built.

Next: the objections, the last figures, then the note on `refs/heads/design/r13-safe-stop`.
