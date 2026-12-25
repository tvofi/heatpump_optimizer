head=79676ccdc0c1c6ec6f6a15619e385ca2af0e18e9
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c
merged-tree=467ddff24730bac038c41310aa10e1aaba66745c
old-recordings: none (refs ciproxy/batchc-2d960d09m-p-f and -p-f absent), so derive_closures ran whole

Planned commands and rc:
pip install --require-hashes -r tests/requirements-ci.txt   rc=0
derive_closures.sh --out-dir <records> --record-only         rc=0 (45 scripts, 4 lanes, ~3,000 s)
closure.py check --in-dir <records> (no --partial)           rc=0

Recording exit codes: tests/entities.py recorded with exit 1 (summary: "2 of 3340 ENTITY CHECKS FAILED").
Its full output is in ciproxy-batchc-final-79676ccd/entities.py.out.log.

Failing ENTITY checks, as the log names them (FAIL lines outside the control rows):
    | see entities.py.out.log, grep for "FAIL" (line 2189 a3:orjson, 2193 a3:finite, 2197 a3:device_class_state_class, 2201-2204 a3:no_constructor_defaults, 2223-2245 a4:*, 2253/2255 a10:*, 2265/2267/2275/2277/2281/2284 a5:*, 2287-2294 a8:*, 2307-2328 a9:*, 2343-2359 hb:*, 2656-2666 a6/a11/a12, 2670 a13)
    | the summary's 2 failing checks are not identified in this record; the FAIL lines above are more than 2, so the count and the lines do not agree on this box. Not resolved here.

closure.py check: rc=0; "committed closures cover every file this run touched".
closures.json: not moved (record-only).

VERDICT: FAIL
Reason: tests/entities.py recording exited 1 (entity checks red on this box); the closure check itself passed.
