# P-R11-STRESS-SCOPE-AND-NOISE: stress rows red on main that no scoped PR gate ran

Source: hotfix handoff/hotfix-main-fast314 @ 37ddb0181d (summer/1z/space/valve rss_attrib_mb 0.2 -> 0.4).

State (c). tests/run.sh lane_stress has skipped tests/stress.py on every scoped PR gate since dafdd50e (#3885), including a diff that touches stress.py. #3890 (db56b365) made the memory pass probe every row on CI, and that all-row probing first ran on Linux on main, where the row read 0.4 MiB attributable against a 0.2 record (threshold 0.3). Its CI readings: 0.1 (job 139068952639), 0.0 (job 139717939394), 0.4 (job 139744456641, red).

Detector (a): keep stress.py in the scoped gate when the diff touches tests/stress.py or tests/stress_budgets.json. Standing cost: the stress lane on those PRs only. Catches the class when the code or the table moves, not when a record is simply low.

Detector (b), the reliable one: a static check over stress_budgets.json that flags every row whose fail limit (record x 1.5) sits inside the CI floor noise of up to 0.5 MiB, i.e. record x 1.5 < record + 0.5, so record < 1.0 MiB. Cost: milliseconds, no probe. It names the rows to fold a CI reading into before the first red.

Neither is built under the tooling freeze. Interim: the hotfix folds the one reading. Carry: round-end instrument triage.
