Question: both carried items are already closed at the dispatch base 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab, so this group has no diff to make. Close R11-D12-WOOD-MIX-PROBE-TEXT-P2 with no pull request, or name the surface still owed?

Seat: fixer-r11-d12-wood-mix-probe-text-p2. Measured at base 84b68dc994 (= origin/main when fetched, 2026-12-09).

Carry 0 (items 889297f5, 08f6bf71: buffer probe named as the wood mix cold side off the two-tank layout)
- Closed by 914e5b702d "R11-D12-WOOD-MIX-PROBE-TEXT: name the buffer probe as the wood mix's heat-pump side off the two-tank model", an ancestor of the base (`git merge-base --is-ancestor 914e5b702d 84b68dc994`).
- Rule: count of lines matching the wood-mix wording (`wood mix|heat-pump side of that mix|Holzmischung|Wärmepumpenseite dieser Mischung|vedblandningen|blandningens värmepumpssida`) per file.
  base: strings.json 4, en.json 4, de.json 4, sv.json 4. Null control at 914e5b702d^: 0, 0, 0, 0.
- buffer_tank_temp_entity (config user_sensors, options sections) and valve_outlet_temp_entity (options building/wood) state it in all four files; strings.json and en.json parse to equal objects.

Carry 1 (strings-1324-charge-kept: dhw_hysteresis_entity "may already be running")
- Closed by 414c45e11e "R11-SEAM-product-text: WIP text corrections", an ancestor of the base. The key now reads "a charge already under way at the current step is kept" (de: "eine Ladung, die im aktuellen Schritt bereits läuft, bleibt"; sv: "en laddning som redan pågår i det aktuella steget behålls"), which matches `drop_unstartable` keeping only a charge under way.
- Rule: `grep -c 'may already be running|redan kan|...'` per file. base: 0 in all four. Null control at 39c91a61a1 (the relay's measurement point): strings.json 1, en.json 1, sv.json 1 (the de pattern did not match its old wording; de was checked by reading the key at the base).

No code, no Carry: lines. Inbox NOTEs CMD 1 and CMD 2 were read; both concern a diff, and there is none.
