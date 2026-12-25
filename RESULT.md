head=4a44a6f34277cbe03b5208247b718418bf136c6e
harness=b9771142236d5d4bc8b8f738a10982a4ec45b066
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
rc=0 seconds=1084
command: bash d12_cycle/cost.sh 4a44a6f34277cbe03b5208247b718418bf136c6e 0/4 python3
all four lives priced
--- output tail (last 40 lines of the command's output)
    | cores 4 x86_64 head 4a44a6f34277cbe03b5208247b718418bf136c6e main 88b4b39842505cf7c2b084d1c38ee3a5de9623ee part 0 of 4
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold | walk arguments: ['dhw_draw_rates', 'dhw_power_schedule', 'dt_hours', 'initial_state', 'space_power_schedule', 'step_hours', 'weather']
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold | walk arguments: ['dhw_draw_rates', 'dhw_power_schedule', 'dt_hours', 'initial_state', 'space_power_schedule', 'step_hours', 'weather']
    | TRIAL CLEAN: main on head 45.577 (0.0 K), head on head 48.559 (0.0 K), main on main 48.752 (0.0 K), head on main 51.283 (0.0 K)
    | trial done, 128 s
    | main lived: 4 lives, 382 s
    | head lived: 4 lives, 1052 s
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold | walk arguments: ['dhw_draw_rates', 'dhw_power_schedule', 'dt_hours', 'initial_state', 'space_power_schedule', 'step_hours', 'weather']
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold | walk arguments: ['dhw_draw_rates', 'dhw_power_schedule', 'dt_hours', 'initial_state', 'space_power_schedule', 'step_hours', 'weather']
    | priced: 16 lines, 1080 s
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold
    |    on head's plant: DEARER, BUT MAIN LEAVES HOT WATER SHORT: number main 10011.76..10276.44, head 31942.29..32275.75; main | head: bill 250.46..251.00 | 313.93..314.64, miss 1931941.58..1938687.07 | 1365333.08..1369213.93, kwh 156.60..157.00 | 195.90..196.40, water 161.00..161.56 | 113.78..114.10, cold 0.00..0.00 | 0.00..0.00, hot 32.44..33.06 | 65.02..65.45, starts 1.00..1.00 | 1.00..1.00, apart 0.00..0.00 | 0.00..0.00; cycle held 0 | 0 of 4; store at the end 36.38 | 41.9
    | 845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large/valve=True, limit 55, winter_cold
    |    on main's plant: DEARER, BUT MAIN LEAVES HOT WATER SHORT: number main 4414.83..4532.17, head 14575.78..14731.89; main | head: bill 250.46..251.00 | 313.93..314.64, miss 1931941.58..1938687.07 | 1365333.08..1369213.93, kwh 156.60..157.00 | 195.90..196.40, water 161.00..161.56 | 113.78..114.10, cold 0.00..0.00 | 0.00..0.00, hot 32.44..33.06 | 65.02..65.45, starts 1.00..1.00 | 1.00..1.00, apart 0.00..0.00 | 0.00..0.00; cycle held 0 | 0 of 4; store at the end 36.38 | 41.9
VERDICT: PASS
