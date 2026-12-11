# r11-red-4174-bisect working notes (heartbeat, not a return)
CI main nightly owner clean draws ordered by first-parent: steps at 689f33e265 (#3736) and inside 2747609a02..3f27f27d60.
Box (4-core, Haswell, 4 concurrent --one runs, cycle CPU = cpu_ratio x ref_ms):
batch1: 18a60ea5f6 394.85@36.64 (14467) | 689f33e265 336.40@50.94 (17136) | d0f1058f4f 616.71@34.76 (21437) | 37086c73d8 626.86@34.54 (21652)
batch2: 2747609a02 429.61@46.98 (20183) | d0f1058f4f 525.91@43.03 (22630) | a181b4980a 714.80@32.49 (23224) | 3f27f27d60 713.21@31.74 (22637)
batch3 running: 994c37c4c5 ea62d58ade 53ff7caacb 8a3ed5e2e8
