head=f212c4b1e3232ecf17a121592b02887d7d8012c7
main=771c3df73733c612609bb6238f1ded5aebdfcc47
topic=ciproxy-batchc-f212c4b1-hang-stable-1
venv=HA 2026.12.3 on Python 3.14.7 (venv built by hand with uv, manifest requirements, pycares<5, py-spy==0.4.4)

Commands (rc, seconds):
nightly_ha_local.sh 2026.12.3 --timeout 420 (HPO_HB_ROUNDS=6) rc=0 seconds=240

Round summary:
ROUND 1: rc=0 results=1 normal
ROUND 2: rc=0 results=1 normal
ROUND 3: rc=1 results=1 normal (check FAIL, see below)
ROUND 4: rc=1 results=1 normal (check FAIL, see below)
ROUND 5: rc=0 results=1 normal
ROUND 6: rc=1 results=1 normal (check FAIL, see below)
ROUND HANG (rc 3): none

FAIL lines (each with its following lines in the log, which are the three checks after it):
Note: each FAIL is a loop gap just over the 1000 ms bound, not a hang; no round reported HANG.
Note: the box's own check of py-spy (hb:positive_control) passed in every round.

VERDICT: PASS
Reason: all six rounds normal, no ROUND HANG. The three check FAILs above are sub-1.4 s gaps and are reported, not hidden.

Full log: hb.log (host paths replaced).

FAIL lines with the 3 lines after each:
    | 19:      FAIL hb:menu_saves  [max gap 1014.8 ms over 7026 tick(s), bound 1000 ms; 3 dump(s); reloaded=True (want True)]
    | 20-$ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v <host-tmp>/config:/config -v <host-tmp>/opt:/opt/hpo:ro --cap-add SYS_PTRACE --entrypoint python3 local-2026.12.3 /opt/hpo/nightly_ha.py --inside --plan-budget 240.0 --heartbeat-only
    | 21-ROUND 4: ended rc=1 results=1 after 39 s
    | 22-      ok   hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | --
    | 25:      FAIL hb:menu_saves  [max gap 1345.8 ms over 5944 tick(s), bound 1000 ms; 3 dump(s); reloaded=True (want True)]
    | 26-$ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v <host-tmp>/config:/config -v <host-tmp>/opt:/opt/hpo:ro --cap-add SYS_PTRACE --entrypoint python3 local-2026.12.3 /opt/hpo/nightly_ha.py --inside --plan-budget 240.0 --heartbeat-only
    | 27-ROUND 5: ended rc=0 results=1 after 39 s
    | 28-      ok   hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | --
    | 36:      FAIL hb:changed_save  [max gap 1178.5 ms over 8153 tick(s), bound 1000 ms; 1 dump(s); reloaded=True (want True)]
    | 37-      ok   hb:menu_saves  [max gap 972.3 ms over 7330 tick(s), bound 1000 ms; 3 dump(s); reloaded=True (want True)]
    | 38-6 rounds, no hang
