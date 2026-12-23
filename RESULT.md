batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
base=ed93672c04138000de371b57df5c5c09f228bab3
part=i
scope rc=0 seconds=1 (batch; base rc=0 seconds=0) -- selected 134 steps, PREPR_ env empty
launch rc=0 seconds=0 (batch; base rc=0 seconds=0)
app-push rc=0 seconds=43 (batch; base rc=0 seconds=44) -- "app_push self-test: 220 checks, 0 failed" on both trees
VERDICT: PASS

Part i2: rerun of app-push (self-test #26) with PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES unset (env check printed none). Steps run as governance.yml orders them: scope, launch, app-push, in the BATCH worktree at da7d20be and then a plain worktree of BASE ed93672c. Both returned 0. The batch worktree's setup steps (merge driver, numpy/homeassistant import) passed. Background self-tests started by launch were stopped by pid after app-push.

TOKENS input_tokens=44 output_tokens=12570 cache_creation_input_tokens=77371 cache_read_input_tokens=1603300 turns=22
METER started=2026-12-23T18:01:41Z finished=2026-12-23T18:07:19Z wall_s=338 logs_bytes=31910 model=claude-haiku-5-5
