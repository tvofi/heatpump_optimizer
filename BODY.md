RV-D14 round-11 schema re-intake verifier: main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692
D14-s2-04 | reproduced | verify | low | syntax_errors=1 at main (finder 1); V2: 1 of 5 extracted self-test blocks fails bash -n, 1 stray /tmp file; the real --self-test prints the eval syntax error between the two passing 1a3 pins
D14-s3-02 | reproduced | verify | medium | reload3 17.00 s, reload 5.00 s at main (finder 17.0/5.00); reap-on-unload 0.02 s; V2 via real async_shutdown: 3 of 3 orphaned jobs completed, next job 11.40 s; distinct from D1-s3-04
D14-s3-03 | partially-fixed | weaken | low | owner-1h_loop=0 at main, 384 at baseline (finder 384); the one-line mutation at coordinator.py:10975 restores 384 while all 5 replay.py P10 verdicts and all 6460 features.py checks pass; production half duplicates D9-s1-04
RETURNED 2cec6f66dd60f13a382b385357c602150daa745f refs/heads/handoff/audit-r11-reverify-D14
