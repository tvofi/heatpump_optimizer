INCOMPLETE (6 of 29 issues have a row)

Measured at origin/main `9fdad610b6` (six commits after tag v12.0.0, `d04c3bef18`; none of the six touches the product).

## DUPLICATE (6)

### #4742 (R12-CLASS-CLOSE-PRODUCT) of #3748

Only here, move to the kept issue: 5 round-12 instances: #4491 [D1] Lost pyranometer with no Open-Meteo holds the last irradiance indefinitely; #4488 [D1] Compressor frequency reading bypasses every freshness gate; #4489 [D1] Price reply covering no step at now accepted as a successful fetch; #4490 [D1] Heat-pump meter read outside InputReader's age gate in two seams; #4495 [D1] Live PV export price read with no freshness gate.

Both issues carry the same mechanism sentence. #3748 is kept because it holds the enumerator and the sweep of sites, and the class records on main point at it where they name an issue.

### #4732 (R12-CLASS-CLOSE-PRODUCT) of #3744

Only here, move to the kept issue: 30 round-12 instances: #4653 [D2] Capacity cap priced at a COP unlike its evidence; plan under-heats as comfort_floor; #4417 [D4] Inverted compressor Hz min/max saves without error; freq map learns nothing; #4433 [D17] Hot water windows saved in options do not turn on an explicit dhw_enabled off; #4436 [D17] 90-min hot-water-only cap misses DHW served from both steps under duty control; #4437 [D17] While away, the hot-water plan still charges the tank for the home draw profile; #4458 [D17] Block Space Heating under duty control leaves the pump in Heating with supply on; #4494 [D1] External-heat reader's slots are neither return-watched nor reported; #4571 [D14] Scenario savings meter floor is judged on the primary lines, not the scenario; #4657 [D2] predicted_cost booked on shipped vs received draw depending on solve path; #4661 [D2] Unvalved two-zone plan publishes no buffer trajectory; settlement books decay daily; #4664 [D2] Realised settlement books surplus-covered kWh at import, never the PV export price; #4702 [D7] scenario_offer._scale_stat_value keeps its own partial unit table; #4706 [D7] Three seams compute delivered heat without the part-load law; #4710 [D7] EntryConfig-parsed keys re-parsed by raw float()/or-default readers; #4424 [D4] tibber_token is vol.Optional but refused blank on the shortest setup path; #4452 [D17] apply_manual_plan pins have no effect in comfort or boost mode; #4465 [D10] Options and reauth saves keep a plant identity another entry holds; #4649 [D2] Combi store under hot-water draws has no inlet floor; falls below mains inlet; #4655 [D2] Both step collapsed to hot water still prices and books its space draw; #4656 [D2] Two-leg step heat booked at per-channel part-load, not the combined leg level; #4671 [D2] Thermal entity declared a pump estimate earns the measured_heat heat-loss basis; #4697 [D7] Hybrid source owning DHW does not freeze the PLANT-kind tank learners; #4698 [D7] Setpoint override reaches the comfort learner without the freeze gate; #4703 [D7] Naive-to-aware timestamp comparison implemented outside drift.comparable_ts; #4704 [D7] Three on/off vocabularies disagree with inputs.parse_bool; #4705 [D7] hybrid_source coerces CONF_HYBRID_SOURCE_COST by two rules; #4707 [D7] Plan spend computed four times; published total_cost sums rounded inputs; #4708 [D7] Hybrid payload decides 'source heat cheaper' by two comparisons; #4709 [D7] Savings percentage has two implementations with different edge rules; #4712 [D7] Persisted instants decoded outside drift.stored_instant at 18 calls.

Both issues carry the same mechanism sentence. #3744 is kept because it holds the enumerator and the sweep of sites, and the class records on main point at it where they name an issue.

### #4736 (R12-CLASS-CLOSE-PRODUCT) of #3757

Only here, move to the kept issue: 12 round-12 instances: #4480 [D1] Admitted ledger record missing an indexed key raises at load; setup fails or resets; #4418 [D4] Card: a wrong configured plan-sensor id drops that kind's series silently; #4463 [D10] Entity price source accepted untested in setup and options flows; #4497 [D1] Instant and number parsers let OverflowError escape on representable-but-huge input; #4426 [D4] Card setConfig accepts a non-string currency and renders it raw; #4461 [D17] Notifications blueprint raises on a future input timestamp; nothing is sent; #4466 [D10] Diagnostics with debug collection on carries +inf (bare Infinity); #4484 [D1] List or dict choice option survives entry migration; setup raises TypeError; #4498 [D1] Assistant JSON parsers raise on hostile shape instead of refusing; #4501 [D1] InputReader non-finite guard runs before unit conversion; inf passes; #4502 [D1] External price parsers bound rows only by finiteness; absurd values planned; #4503 [D1] What-if wood override parsers accept non-finite numbers.

Both issues carry the same mechanism sentence. #3757 is kept because it holds the enumerator and the sweep of sites, and the class records on main point at it where they name an issue.

### #4743 (R12-CLASS-CLOSE-PRODUCT) of #3784

Only here, move to the kept issue: 5 round-12 instances: #4483 [D1] Store load boundary scrubs or drops poisoned leaves with no log line; #4486 [D1] DefrostDerate.from_dict drops an unreadable factors grid silently; #4500 [D1] Fabric-learning replay failures are skipped with no visible log; #4504 [D1] validate_tibber_token maps every exception to cannot_connect with no log; #4557 [D14] No barrier refuses a broad except swallowing an operational failure below WARNING.

Both issues carry the same mechanism sentence. #3784 is kept because it holds the enumerator and the sweep of sites, and the class records on main point at it where they name an issue.

### #4745 (R12-CLASS-CLOSE-PRODUCT) of #3762

Only here, move to the kept issue: 4 round-12 instances: #4431 [D17] One-zone direct plant weather curve ignores the configured house heat loss; #4445 [D17] Saving upper/lower floor heat loss at Automatic does not turn the two-zone model on; #4448 [D17] Five documented device pre-fill fields never shown on the setup Pre-fill page; #4660 [D2] Single-zone settlement stored heat omits the valved buffer tank.

Both issues carry the same mechanism sentence. #3762 is kept because it holds the enumerator and the sweep of sites, and the class records on main point at it where they name an issue.

### #4763 (R12-CLASS-CLOSE-PRODUCT) of #3764

Only here, move to the kept issue: 2 round-12 instances: #4410 [D16] Late actuation after a step boundary re-publishes step k-1's displace; #4411 [D16] partial entered from idle lands its set-points one tick after switch-on.

Both issues carry the same mechanism sentence. #3764 is kept because it holds the enumerator and the sweep of sites, and the class records on main point at it where they name an issue.
