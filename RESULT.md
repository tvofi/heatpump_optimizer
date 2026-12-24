VERDICT: PASS

# ciproxy-job-cycle-surface-p1-final-null

head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
base=5ed9b370868a46821a9514743b9999e13b70883c
checkout=7a08674684147fe5b1b753b8e69ead27c5d09adb

Planned commands:
- venv from tests/requirements-ci.txt (hash-pinned): venv rc=0
- bash cycle_surface_probe/run.sh null 5ed9b370868a46821a9514743b9999e13b70883c 5f298b3f2dbd50efe0baae95f06e044ea5a18a7f: run rc=0

FAIL lines: none.

Notes: the run ended rc 0 with no FAIL lines. The per-site comparison shows solve_time_ms differing on every site (timing, expected). The k3 lift site also differs in power_schedule, room_temp_trajectory, predicted_cost and others; this is reported as observed, not judged.

Last 40 lines of console:
    | k3 lift 7ea1293bc79b17e0 5.3048 33.064 dhw 4.2037
    | none dry f48824489c7df46d 9.5064 72.6026 dhw 0.0
    | floors dry 89ba3c3be31838b8 9.5986 61.9823 dhw 0.0
    | k1 dry a965bef76fac5a79 8.9421 70.3457 dhw 0.0
    | k2 dry 3621900b8fc1a9b0 10.1332 64.1905 dhw 0.0
    | k3 dry 7bb79b36831fc6b8 4.7987 32.9897 dhw 0.0
    | k6 dry 4e134ad04d495041 12.282 56.5304 dhw 0.0
    | k1 against none, dhw True cost 9.9244 9.3705 energy 69.893 67.678 objective 15.984060292821852 15.876792745058136 {'power_schedule': 2.2157, 'dhw_power_schedule': 0.0, 'room_temp_trajectory': 0.0764, 'slab_temp_trajectory': 0.2968} end slab 24.723 24.604
    | k1 against none, dhw False cost 9.5064 8.9421 energy 72.603 70.346 objective 15.170663942652602 15.057810783513524 {'power_schedule': 2.2569, 'room_temp_trajectory': 0.0776, 'slab_temp_trajectory': 0.2989} end slab 24.964 24.842
    | tree 5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
    | none da15e0271ac75583 9.9244 69.8933 dhw 4.2037
    | floors 475b5a7d44ea9110 10.6288 62.5863 dhw 4.2037
    | k1 b869077271547eb3 9.3705 67.6776 dhw 4.2037
    | k2 f651bc34f920c467 10.8329 63.9556 dhw 4.2037
    | k3 41ecd3194084b14f 5.3048 33.064 dhw 4.2037
    | k6 f3bd6fdd66437ed8 13.0206 56.3996 dhw 4.2037
    | k3 lift f0a5a5ff301cc24b 7.6408 34.8164 dhw 4.2037
    | none dry 69b57dd01b14dfcb 9.5064 72.6026 dhw 0.0
    | floors dry c1e4c379a0094e5b 9.5986 61.9823 dhw 0.0
    | k1 dry 142329c97e35c0d0 8.9421 70.3457 dhw 0.0
    | k2 dry 14e1ee87ed77c8c2 10.1332 64.1905 dhw 0.0
    | k3 dry ca736664cd172c79 4.7987 32.9897 dhw 0.0
    | k6 dry 8163110258b1ce29 12.282 56.5304 dhw 0.0
    | k1 against none, dhw True cost 9.9244 9.3705 energy 69.893 67.678 objective 15.984060292821852 15.876792745058136 {'power_schedule': 2.2157, 'dhw_power_schedule': 0.0, 'room_temp_trajectory': 0.0764, 'slab_temp_trajectory': 0.2968} end slab 24.723 24.604
    | k1 against none, dhw False cost 9.5064 8.9421 energy 72.603 70.346 objective 15.170663942652602 15.057810783513524 {'power_schedule': 2.2569, 'room_temp_trajectory': 0.0776, 'slab_temp_trajectory': 0.2989} end slab 24.964 24.842
    | none fields 56 differ ['solve_time_ms']
    | floors fields 56 differ ['solve_time_ms']
    | k1 fields 56 differ ['solve_time_ms']
    | k2 fields 56 differ ['solve_time_ms']
    | k3 fields 56 differ ['solve_time_ms']
    | k6 fields 56 differ ['solve_time_ms']
    | k3 lift fields 56 differ ['power_schedule', 'room_temp_trajectory', 'predicted_cost', 'predicted_savings', 'savings_percentage', 'optimal_setpoints', 'solve_time_ms', 'deferred_energy_cost', 'displace_schedule', 'heat_pump_on_schedule', 'objective_value', 'upper_temp_trajectory', 'lower_temp_trajectory', 'zone_temps', 'settlement_schedule', 'space_reasons', 'dhw_reasons', 'space_drivers', 'projected_peak_kw']
    | none dry fields 56 differ ['solve_time_ms']
    | floors dry fields 56 differ ['solve_time_ms']
    | k1 dry fields 56 differ ['solve_time_ms']
    | k2 dry fields 56 differ ['solve_time_ms']
    | k3 dry fields 56 differ ['solve_time_ms']
    | k6 dry fields 56 differ ['solve_time_ms']
    | run rc=0
    | == end 2026-12-24T23:33:43Z
