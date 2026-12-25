# ciproxy-d2-late-e0c7baf4-tables: result

head=e0c7baf4370512a44e056419027df402feb91a89
target=tables
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee (main as fetched; the box was not merged or rebased)
before=ded178cfbf4693fe8a5efe4aa1b6f86ba8e72397
head_fetched_ref=5b3849d4adf67e2b28244bf2f596b2a112cb62be
joined=4a44a6f34277cbe03b5208247b718418bf136c6e
python=3.14.7 numpy=2.5.5

## Commands

| command | rc | seconds |
|---|---|---|
| `bash d2_late/run.sh tables` | not captured by the detached wrapper; the run reached table.py's final print (see note) | not recorded by the wrapper; out files written 13:15 to 13:19 by file times |

Note on rc: the run was started detached as `bash d2_late/run.sh tables > log 2>&1; touch done`, so the exit status was not written down. The log ends with the summary line printed by table.py, and d2_late/out/tables.txt holds the same table. No traceback appears in the log.

## FAIL lines

None. `grep -rn FAIL d2_late/out` and the log returned nothing. The planted controls `FAIL a<N>:` and `FAIL hb:` did not appear, so no control fired and none was missing from the output.

## Summary line (from the log)

`{'main': ('longest', 14.23, 'sum', 128.7), 'before': ('longest', 11.7, 'sum', 131.6), 'head': ('longest', 7.69, 'sum', 126.4)}`
largest ratio head/main 2.1626506024096384 ratio on main's longest row (14.23, 0.34012649332396344)

Row h17 has head/main cpu 2.16; row h30 is the longest on main (14.23 s) and head is 7.69 s on the longest.

## Published files

- d2_late/out/tables-main.jsonl, tables-before.jsonl, tables-head.jsonl, tables.txt
- d2_late/out/run.log (the full run log)

Host paths: the published files were grepped for /tmp/, /home/, /root/ and /Users/ with no match.

VERDICT: PASS
