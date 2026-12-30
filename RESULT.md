repair-later

Review of #5019, head 498072e3fcfc9e8d19e9df1251edbb148dc276b0, merge 55c2b7f00858, judged on main at 5f85c2f1743fcf3e5db7ce83e10010721040c5d1.
No wrong result, crash, lost setting or harmed kind of installation was found. Item 1 reaches users and is about ten lines, so it is cheap to take before the tag. It does not have to hold it.

"Before" below is main without the merge, 83ec0fc0a50f (55c2b7f0^1).

## Findings, worst first

1. **The setup summary's wood line is no longer translated.**
   - Where: `custom_components/heatpump_optimizer/topology.py:1287`. The tables that lack the new text: `_SV` :145, `_DE` :304, `_FI` :408, `_NB` :505, `_DA` :603.
   - What happens: #5019 reworded the English text, which is also the key into the translation tables. It did not change the tables, so the lookup falls back to English. The five old entries are now unused.
   - Houses: a wood furnace tank modelled together with the buffer, with Home Assistant in Swedish, German, Finnish, Norwegian or Danish. The options flow shows this text (`config_flow.py:2716`). The card's own caption is translated.
   - Number: 5 of 5 translated languages before, 0 of 5 on main. Shipped since v11.3.4.
   - How to see it: `harness/wood.py`, first part, and `harness/untranslated.py`, in both trees. Of 21 texts it is the only one without a translation.
   - Repair: five table keys and texts, plus a check that every text passed to `t()` has an entry in each table.
   - Carry: R12-TEXT-verify-strings

2. **A test can no longer fail for the fault it names.**
   - Where: `tests/features.py:14428`, "a modelled wood tank is claimed as its own store".
   - What happens: it asserts that the old wording is absent. That wording is no longer produced anywhere, so this part always passes.
   - Number: with the "folded" line printed beside a wood tank that is its own store, the check says FAIL before the merge and ok on main.
   - Houses: none today; the product is right. A later fault here would go unseen.
   - How to see it: `harness/vacuous.py` in both trees.
   - Repair: one line, naming the new wording.
   - Carry: R12-TEXT-verify-strings

3. **The rewrite of two documentation pages was lost in a merge, and its issue is closed.**
   - Where: `docs/configuration.md` and `docs/how-it-works.md`. Commits 9ac0e30a6b and 7a943d3bc0 rewrote them; merge dd577aa6cb took the whole version of Batch P (e79d5a62d716) for both.
   - Number, by the finder's harness of #4379 (`long_sentences.sh`, D5-k2-44): 242 before, 3 on the branch at 4a4feaf326, 210 at the merge, 212 on main. All of the remainder but one sentence is in these two pages (129 and 82).
   - #4379 was closed on 29 December and the roster marks R12-TEXT-docs-mechanics done.
   - Nothing false was found in the pages because of it. One fact was lost: rain sensitivity scales from 0.1 mm/h to full strength at 2 mm/h (`docs/configuration.md:356`). Several removals in 7a943d3bc0 were out of date, so do not re-apply it whole.
   - Houses: none; readers of the documentation.
   - How to see it: `harness/lost.py` lists the lines; `git show --remerge-diff dd577aa6cb` shows the resolution.
   - Repair: medium, text only. Reopen #4379 or carry it.
   - Carry: #4379

4. **The new wood caption is inaccurate for houses without a valve that have more than a slab.**
   - Where: `topology.py:1287`, and the card's `setup.wood_caption` in all six languages (`www/heatpump-optimizer-card.js:918` for English).
   - What happens: it says the wood heat goes to the slab when there is no valve. The model shares it over every heating circuit (`valve_store.py:1364` for one zone).
   - Number: 3 kW of wood heat for 15 minutes, no valve. One zone: slab +0.15 K, room 0. Two zones: upper floor air +0.10 K and slab +0.09 K.
   - The text before the merge was wrong for these houses too. The physics is the same in both trees.
   - How to see it: `harness/wood.py`, second part.
   - Repair: small, for example "or straight into the heating circuits (without one)", in six languages in both places.
   - Carry: R12-TEXT-verify-card

5. **Note: the release text credits #5019 with a card split it does not contain.**
   - Where: `RELEASE_NOTES.md:24` and `:32` ("Splits dashboard card modules").
   - The merge has no module file, build step or moved class. The card is still one file. The owner's card work, one owner for each rule, came with #4973: 378 of the 391 lines added at 390da1ca are on main today.
   - Carry: dismissed: already published notes, no product effect

6. **Note: some rewritten comments in the card do not read as sentences.**
   - Example: the now-label comment in `renderChart`, "`--primary-text-color` is Home Assistant's guarantees reads on the card".
   - Carry: #4387

7. **Note: Tidy up gives slightly longer pipes in houses with several zones, and answers far faster.**
   - Above 72 orders it now swaps neighbours instead of trying every order.
   - Number, 114 invented houses of 1 to 5 zone groups: 62 get a higher cost, by at most 0.034 (about 340 drawing units of pipe in total). None gets a further crossing. The slowest answer went from 6376 ms to a few ms. Layouts of up to 72 orders are identical.
   - The rewritten geometry helpers agree with the old ones in all 400,000 comparisons.
   - How to see it: `node harness/layout.mjs <card before> <card on main>`.
   - Carry: dismissed: a sound trade of length for time

8. **Note: no CI run finished on this change before it merged.**
   - The check runs of the head and of the merge commit were cancelled. The pull request text says "Red checks: None", which was true only because nothing had completed.
   - Carry: dismissed: later runs on main cover it

## The v11.3.4 card syntax fault

It is not in #5019: the card parses at the merge (55c2b7f0) and at the Batch E head (385c07a030). It appears in f83a840f65, the merge of the two, which kept both sides of the lower-floor box in `setupSvgHtml`. #5022 repaired it. Main parses, and the repair lost nothing of #5019.

## What merging lost, reverted or doubled

- Lost: item 3. Every other line the branch added and main lacks is a rewording, a claim line, or the German frost-hold sentence, where Batch P's wording differs by one word.
- Reverted from main: nothing found. The recent main lines that the merge removed were each rewritten on purpose (`harness/reverted.py`).
- Doubled: nothing found.

## Checked and found good

- Product code in the merge is `topology.py` and the card only.
- The unheated zone group: it gets no pipe in the setup drawing, and the card test pins this.
- Card texts: 938 keys in each of six languages, none missing or extra. Placeholders match, except one Swedish text that #5019 did not touch.
- Twelve changed card statements were read against the code. Item 4 is the only one found wrong. The pairing of meters in the COP text and the plant rule for "space first" were only partly traced.
- #3783: the three what-if sliders can show stored values such as 21.3 °C and 0.62.
- #4368 and #4376: the finders' harnesses read 0 at the merge's parent and nothing on main traces to #5019. `field_location.py` prints 2 README rows on main because its search phrases were reworded; the text itself names the right pages.
- Links in README and docs: the same list of unresolved links before and on main.
- Claims at the merge: `card_drift.mjs` gives 26 moved and claimed, 24 identical, as the pull request says.

## Test runs on main

| script | result | where |
|---|---|---|
| `card.mjs` | all passed | this box |
| `config_flow_steps.py`, `features_surface.py`, `guard_pins.py`, `setup_check.py`, `setup_qa_render.mjs` | passed | this box |
| `install_replay.py --self-test` | 31 of 31 passed | this box |
| `doc_claims.py` | 2 failed, both from #5026: the finalize button's default and the setup-flow figure | this box and CI |
| `entities.py` | stopped here by my own 25-minute limit; all 3497 passed in CI | CI on main 5f85c2f1 |
| `features.py` | stopped here by the same limit with no failure printed; its CI part (2/4) succeeded | CI on main 5f85c2f1 |

The other red scripts in that CI run are `features_plan.py`, `stress.py` and `features_model.py`, all on the brief's list. `governance / instrument-self-tests` is red too and is not on that list. I did not look for its cause.

## Not covered

- Solver drift at the merge: `env_drift.py --all` refuses a commit that main already contains. The merge touches no solver, plan input or plant model.
- The full suite, the mutation table and a real browser. No screenshots were compared; the setup drawings were rendered by `setup_qa_render.mjs` without a visual comparison.
- The other languages' wording was checked for keys and placeholders, not read by a native speaker.
- The comment changes in `tests/` were read, not each checked against code.
- `tools/replay/install_replay.py` ran its self-test only, not a replay of two trees.
- The findings behind groups marked carries-open were not re-run one by one.
