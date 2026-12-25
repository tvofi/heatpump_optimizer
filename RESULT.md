head=4a44a6f34277cbe03b5208247b718418bf136c6e
harness=b9771142236d5d4bc8b8f738a10982a4ec45b066
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
rc=running seconds=132
command: bash d12_cycle/cost.sh 4a44a6f34277cbe03b5208247b718418bf136c6e 0/4 python3
stage: trial clean, full run in progress
--- output tail (last 40 lines of the command's output)
    | cores 4 x86_64 head 4a44a6f34277cbe03b5208247b718418bf136c6e main 88b4b39842505cf7c2b084d1c38ee3a5de9623ee part 0 of 4
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold | walk arguments: ['dhw_draw_rates', 'dhw_power_schedule', 'dt_hours', 'initial_state', 'space_power_schedule', 'step_hours', 'weather']
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold | walk arguments: ['dhw_draw_rates', 'dhw_power_schedule', 'dt_hours', 'initial_state', 'space_power_schedule', 'step_hours', 'weather']
    | TRIAL CLEAN: main on head 45.577 (0.0 K), head on head 48.559 (0.0 K), main on main 48.752 (0.0 K), head on main 51.283 (0.0 K)
    | trial done, 128 s
VERDICT: PART-PASS trial
