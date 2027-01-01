## Miss rate: 30 rows marked true, drawn at random (seed 13) from each ledger

`rows.py sample` draws them. Helpers located the deciding code and I judged each sentence against it; five doubtful rows were settled by a run or by reading the code again (`h/v2_sample.py`, `h/v2_price_weight.py`).

| seat | false or unsupported | rows |
|---|---|---|
| D6-s8 | 0 of 30 | none |
| D6-s9 | 0 of 30 | none |
| D6-s10 | 1 of 30 (3 %) | translations/fi.json#feb814a129 |

Lead, not a finding: fi.json#feb814a129 says every text other than OK, normal or an idle word is stored as a fault code. `fault_log` also takes none, no fault, heating, running and active as no fault. D6-s8 marks the Swedish twin (2a4e479187) false, so the two seats disagree on one statement.

Rows that looked doubtful and held:

- s8 `6dd7871c3b.2`: a higher price weight moves heat to cheaper hours and widens the room's swing. Swing 1.34, 2.02 and 2.46 K at weights 0.2, 1 and 3; in the shoulder profile it hardly moves.
- s9 `05d9ac4fdd`: the reset keeps the topology, and the same description lists what is kept.
- s9 `35908ea61c.1`: the page shows the prompt it sends; the user's own notes are added, and the sentence names them.
- s9 `2ffa72db6e`: the displace is whole entity steps from the baseline; the entity's range can still clip it.

Not checked against code, because none decides them: s8 `5e8f2eab38` (names of Home Assistant's own dashboard buttons), s8 `aa083d8318.1` (what the GCHV registers report), s9 `4d6e2e2381.1` and s9 `00c5d067cd` (outside manuals and project history). For these I took the seats' recorded sources.
