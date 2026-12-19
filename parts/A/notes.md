universe=1099 examined=1099

Seat D6-s1, PART=A, baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (read-only tree /home/user/wt; perturbations in /home/user/wt-A, reset after each).
Units: README.md 663, docs/index.html 201, docs/architecture.md 88, DISCLAIMER.md 53, docs/automations.md 50, tools/site/build_docs.mjs 23, ROADMAP.md 16, docs/ecl110.md 4, docs/site/docs.css 1.
"Examined" means every unit was read and classified as a claim or a non-claim. Each claim was checked against the deciding code, either by an executed command or by reading the code line that decides it, as listed below. Where a claim is already pinned by tests/doc_claims.py, that pin is the check. I did not write a per-unit ledger row file: `text_ledger.py check --plant` was not run (gap, below).
Findings: 3 (findings.jsonl). Harnesses: /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partA/harness/.

## Non-findings: claims checked that held

### Links, anchors, live site
- Intra-repo links and anchors in README and docs: `node tools/site/build_docs.mjs --root . --tree <git ls-files> --out partA/site` printed `pages 9, pageLinks 74, anchors 108, githubLinks 13, images 39 ... RESULT: PASS` (0 untracked link targets, 0 missing heading anchors, 0 unresolved images).
- In-page anchors: `python3 dev/audit/harnesses/d6_page_anchors.py docs/index.html partA/site/*.html` printed unresolved=0 on all 11 pages (index ids=37 hrefs=15; readme ids=47 hrefs=77; configuration 113 hrefs; how-it-works 60, etc.). ecl110.html is the redirect stub (0 hrefs, as MOVED intends).
- Live Pages site: `curl https://tvofi.github.io/heatpump_optimizer/` came back byte-identical to docs/index.html (72331 bytes each, empty diff). d6_page_anchors on the live index and live readme.html: unresolved=0.
- External links: 25 distinct URLs. HEAD (or GET) returned 200 for 19. That covers buymeacoffee, hacs.xyz, shields badges, the my.home-assistant redirect (both encodings), all 5 raw blueprint URLs, the LICENSE blob, home-assistant.io, python.org and the Pages site. The 2 `.../blob/main/` and `.../tree/main/` "400"s are build_docs.mjs URL prefixes, not links.

### Versions and requirements
- HA floor 2025.6.0: hacs.json `"homeassistant": "2025.6.0"`. PyPI requires_python: 2024.6.0 >=3.12.0, 2024.12.0 >=3.12.0, 2025.1.0 >=3.12.0, 2025.2.0 >=3.13.0, 2025.6.0 >=3.13.2. That is exactly what architecture.md:412-431 and README:186-187 state.
- manifest requirements numpy/scipy/threadpoolctl ✓. Six translation catalogues (da de en fi nb sv) = "6 languages", and the names match ✓. CI runs 3.13 and 3.14 (.github/workflows python-version) ✓.
- The "seven of those eight" admin actions return a response: the README services table shows 7 Optional/— for the 8 config-changing admin services ✓. services.py registers 10 admin services via async_register_admin_service ✓.

### Counts (also pinned by tests/doc_claims.py, which printed `ALL 475 checks PASSED` at baseline)
- 18 services (services.yaml top-level keys = 18) ✓; 10 admin ✓; 22 `.storage` files per entry: 22 distinct `{DOMAIN}_{entry_id}_*` QuarantiningStore keys, plus the integration-wide scenario_offer key ✓ (grep of all 28 QuarantiningStore constructions). Each key named in README:408-443 matches a constructor.
- architecture.md: the HA module-level importer set equals the AST walk of the package (43 modules by a plain top-level scan, plus currency through its `if TYPE_CHECKING` import, which tests/entities.py counts as module-level). "fewer than half" holds: 44 of 128 modules. The three learners importing HA (accuracy, defrost, dhw_learning) ✓. snapshots.py imports from .store ✓.
- Entity census 84 = 62+6+7+7+1+1, and the disabled-by-default list = 20 (19 sensors + wood binary). The list was counted by hand. tests/entities.py was still running at hand-off (gap below).

### Defaults and ranges (const.py / config_flow.py)
- Optimization interval 30 min (DEFAULT_OPTIMIZATION_INTERVAL); manual plan 20 h (MANUAL_PLAN_WINDOW_HOURS); snapshot ring 8, weekly (snapshots.RING_SIZE=8, SNAPSHOT_INTERVAL_DAYS=7); drift trip 5 days ("several days").
- Target 21, day 21, night 19.5, day 07-22; DHW windows "06:00-08:30, 17:00-22:00"; legionella on, 60 °C, every 7 days; wind 0.03/m/s, rain x1.15; comfort_weight 5; hot-water tank unticked by default (dhw_enabled False); measurement experiment off (DEFAULT_SYSID_ENABLED False); pre-fill offer off (DEFAULT_PREFILL_OFFER False); frequency mode observe; pump duty off.
- Heat-curve band ±3 K for offset and persistent; 12 writes/day; frequency writes at most every 300 s (FREQ_WRITE_MIN_INTERVAL_S) with a 3-tick watchdog (FREQ_WATCHDOG_TICKS).
- Boost: 2 h switch, 15 min to 8 h through set_boost (boost.BOOST_MIN/BOOST_MAX). The block via set_boost is 15-480 min (the same _boost_minutes bound). Settle tail 12 h after a 2 h boost and 12*(1+ln4/2)=20.3 h after an 8 h one ("about 20") ✓. Blocks last 2 h.
- Peak guard: 2 samples to engage and 2 to clear (power_guard.HYSTERESIS_SAMPLES=2). Fault hold after 10 min. Cooling rewrite every 5 min (RETRY_MINUTES). Floor return refused above room + 12 K (SLAB_SEED_MAX_ABOVE_ROOM_K). Mold breach margin 0.5. Wood efficiency 10-95 % (config_flow _number(10,95)). Up to 12 hpo-suggest items (_MAX_SUGGESTIONS). AI Task timeout 60 s. Staging slot 300 s ("5-minute"). Heavy-day q=0.9.
- Economy: 1.5 K below the floor, never below 15 °C. Plan stale = max(3 intervals, 90 min). Sysid window: settle 1 h + step 2 h + relax 2 h = 5 h. The power-response sweep uses a 1 h settle, up to five levels, 30 min each.
- Room history 14 days of half-hour rows, written only with a room list, and in diagnostics only then ✓ (ROADMAP and README). Slab estimate saved hourly and at unload ✓.
- Rolling test (README:990-996): tests/rolling.py uses TRUE_ERROR=1.35, days=3, asserts no overshoot, no oscillation and less breach, and a correct model stays within 0.12 ✓.

### Behaviour
- Removal: async_remove_entry expires and forgets off_restore (the one file deleted) ✓. Card resource /heatpump_optimizer_static/heatpump-optimizer-card.js ✓.
- Entity ids `heat_pump_optimizer_<translation_key>` whatever the entry name (entity.py:375-380). The automations example ids cost_power_headroom, cost_current_electricity_price and plan_space_heating match their translation keys ✓. Headroom `limit_source` text 'capacity tariff with no peak reference yet' ✓.
- Five notifier events and their data keys (notifier._DETECTORS) ✓. Climate HVAC modes off/heat/auto and presets auto/comfort/economy/boost ✓. Boost switch attributes started_at/finishes_at/duration ✓.
- An offset entity whose range excludes 0 is refused (heat_curve.py:352) ✓. MQTT topic defaults deleted, so topics ship empty ✓. Outbound hosts: api.tibber.com, api.open-meteo.com, satellite-api.open-meteo.com ✓. Diagnostics TO_REDACT covers the token, name, location and away entities ✓.
- product page: 21 of its body strings over 25 characters are not literal substrings of README/docs. All are headings, labels or diagram captions, not facts, and their factual content was checked above. The page's "Every sentence of fact on this page is quoted" holds for the fact sentences.
- DISCLAIMER and ROADMAP: legal prose with nothing falsifiable, except MIT (LICENSE header ✓), the guards it lists (frost hold, comfort floor, mold guard, peak guard, fuse advisor: all exist) ✓, and the "nothing learns a group's behaviour from them yet" room history (diagnostic report only) ✓.
- build_docs.mjs units are its FAIL/HTML strings. Its header claims hold: markdown-it vendored at tools/policy/vendor/ is the path that resolved; each FAIL class listed in the header is emitted by the code; the run printed RESULT: PASS.

## Leads (outside my cells, no harness)
- docs/setup.md:23 and :163 'The choice: three ways to finish', and the screenshot docs/img/setup/03-menu.png, show three choices where the menu has four (five with an AI Task entity). This is the source of finding 2.
- docs/architecture.md module map, slot_drivers row: "five signed driver weights". slot_drivers.DRIVER_CODES has six, and its docstring says "five inputs, six when a room lift is on the record". The row is incomplete rather than false for a room-less install, so I left it out of the findings. If raised: low/hygiene.
- tools/site/build_docs.mjs:233 page footer "this page changes only when that file does": the side nav and prev/next are built from every document's h1, so a page also changes when another document's title changes. Wording only; not raised.
- sysid.slab_mode_identifiability's 'slab_unconfigured' refusal looks unreachable through ThermalParameters. A slab mass of 0.0 still armed, which suggests the constructor floors the pair above 1e-9. Owner seat D1/D2, sysid.py:663.

## Coverage gaps
- External HEADs refused by the session proxy (403, so not verifiable from here): https://developer.tibber.com, https://github.com/strutsfarm/heatpump_optimizer, https://github.com/strutsfarm/ecl110, https://github.com/tvofi/esphome-heating-monitor.
- `text_ledger.py check --plant` was not run: the brief's output is findings.jsonl and notes.md, not a row file.
- tests/entities.py (the entity census, module map and importer pins) was still running at hand-off, so its verdict is not quoted. The counts it pins were re-derived by hand above.
- Prose-level marketing claims (e.g. "where most of the saving comes from", "a reasonable starting point for a detached house", the "typically 30-90 SEK/kW" tariff range) were not measured. No harness in the tree prices them.
- Privacy-section claims were read against the code (hosts, TO_REDACT) but not exercised end to end. That is DX0 territory, and nothing false was found, so no DX0 file was written.
