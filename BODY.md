RV-D1 round 11 schema re-intake, main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692
D1-s1-02 status_at_main=reproduced vote=verify severity=low got: shutdown_runs_per_unload=1 (faithful 2, await-repair 2); NotReady failed_attempt_leaks=12/alive=3 (faithful 0/0); V2 unawaited=1 shutdown=1 notready_unrun=3 (HA order 0/2/0)
note: finder harness m1_lifecycle.py fails unmodified at main (line 472 reads removed _optimization_running); ran a copy with that diagnostic line via getattr; baseline rerun unmodified reproduces exactly
RETURNED c63c780462be7615317626232ff3c181b79491c3 refs/heads/handoff/audit-r11-reverify-D1
