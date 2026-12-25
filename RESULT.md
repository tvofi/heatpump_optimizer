VERDICT: PASS
head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=58034eacc8e68512ea78c38030f36e536b3b2253
Scripts (name rc seconds):
manual_plan rc=0 seconds=17
boost_duration rc=0 seconds=1
block_duty rc=0 seconds=15
guard_pins rc=0 seconds=10
assistant rc=0 seconds=5
config_flow_steps rc=0 seconds=35
debug_collect rc=0 seconds=2
deployment_shape rc=0 seconds=2
plan_view rc=0 seconds=2
solar_alignment rc=0 seconds=0
wood_advisor rc=0 seconds=1
boost_drift_replay rc=0 seconds=233
FAIL lines (3 lines after each). The debug_collect FAIL lines below are planted: the self-test prints them on purpose as negative cases, and the ok lines beside them assert the judge refuses them. debug_collect exits rc=0. Not a failure.
[debug_collect] 139:  FAIL a16:debug_inline  [the download 1556B against the 40000B cap; 0 row(s) inline]
[debug_collect] 140:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13619B]
[debug_collect] 141:  FAIL a16:debug_inline  [TypeError('not serializable')]
[debug_collect] 142:  FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download -1B]
[debug_collect] 143-  ok   the nightly A16 judge passes a whole bundle and a summary past the cap, and fails each swapped, and a bundle its serializer refuses
[debug_collect] 144:  FAIL a16:debug_inline  [the download 13619B against the 100B cap; 1 row(s) inline]
[debug_collect] 145:  FAIL a16:debug_capped  [bundle 269312B against the 100B cap; the download 1556B]
[debug_collect] 146-  ok   the nightly A16 judge fails a bundle carried whole whose download is over the cap
[debug_collect] 147-  ok   a16:debug_inline  [the download 13619B against the 40000B cap; 1 row(s) inline]
[debug_collect] 148:  FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download 1533B]
[debug_collect] 149-  ok   the nightly A16 judge fails a download over the cap that does not say it is a summary
[debug_collect] 150-  ok   the nightly lane demands both A16 checks by name
[debug_collect] 151-  ok   A16's download writer returns the bytes of HA's 2025.2.0 writer, whose body is a payload with no len()
