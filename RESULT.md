Fix review: merge 156367a436ca8655c59cc10465909b1976879319

First round. Base f7caa76e9c7d18a54eca94e51c6b543a459f64d6 (merge base with r13-hotfix-joined). Own diff: price_model.py, strings.json, six translations, two test files.

## What settles each point
- Finder's harness (seats/D12-s2/sources.py of finder-r13-D12-s2, unmodified, both ends): homes_subscribed_second_planned 0 -> 1. The other 14 planned rows are the same, and so is every other scenario line.
- Accounts that work today (own comparison through prices_from_tibber_payload and pull_prices, 0 to 3 homes of ten shapes, 1419 cases): the first home has a subscription in 705, 0 differ; the base gave rows from the parser in 222, 0 differ. 534 cases differ in all, each with a first home that is null, no dict or without a subscription, or a null data or viewer container.
- The rule: [none, live] uses home 2; [none, live, live] chooses none and names "2, 3"; [live, live] uses home 1; [none, none] stays an empty success. A first home with a subscription and no usable rows still fails as before and does not fall over to home 2.
- No name or address: the query asks for neither, and text and placeholders hold positions only.
- Update from v12.0.0: stores written by the v12.0.0 tag, loaded by base and head, setup and three refreshes over one hour: 6997 published values, 2 differ, both solve_time_ms. Prices are not stored, so no old price meets the new rule.
- Restart with only home 2 subscribed, same stores: plans; the same 6997 values but solve_time_ms.
- Restart with several others subscribed: ConfigEntryNotReady with the sentence naming homes 2, 3.
- Running, first home loses its subscription while two others have one: planning goes on with the last prices, repair price_feed_stale_several_homes {homes: "2, 3"}; it clears at the next good fetch. A restart after that plans.
- Mutation, old parser under the head's tests: features.py and features_plan.py both end rc 1, each by an exception at the #5188 cases.
- Mutation, 21 own mutants of the new lines: 18 killed by the #5188 checks of features.py, 2 more (HTTP status dropped, detail text) by features_plan.py. 1 survives and is equivalent: the default {} for None, both falsy to the only reader.
- Sibling sites: prices_from_tibber_payload is the only reader of homes in the integration, for both queries. The token check asks for the viewer's name only.
- D12-s2-74 (null containers): data, viewer or homes null now answers no_homes; a null home is passed over.
- Scripts at head, rc 0: features, features_plan, features_surface, features_model, features_cycle, config_flow_steps, setup_check, guard_pins, doc_claims, golden, class_ratchet, harness_headers, deployment_shape, structure (every structure line equal to the base's).
- typing_ruler: rc 1 at both ends with equal output (29 errors in config_flow, services, assistant_flow, repairs); this box's interpreter, not the diff.
- entities: rc 1 at both ends, 1 failed check each and the same one (the pull request template arm); the diff reaches no policy file.
- VERSION, manifest, notes, goldens, claim files and budgets: untouched. Merges cleanly into r13-hotfix-joined at d162a52a6ae45f8774d5795d4018bd75d8fc53a0.

## Notes (none blocks)
Note: scope: an account where no home has a subscription still reads "Price feed covers no step at now"; the issue's scope asks to name that case, and the order for this hotfix does not.
Carry: #5188

Note: behaviour: a running account whose first home loses its subscription, if only for one answer, goes over to the only other home's prices with no log line or notice. The ordered rule says so; before, it kept the last prices and raised the repair.
Carry: dismissed: the ordered rule decides it

Note: text: an answer with data or viewer null says "the Tibber account has no home"; the base raised AttributeError there and showed that as raw text.
Carry: dismissed: clearer than the base

Note: paperwork: the body says "Mutation table: running", and the builder's gate and table had no published result at this review's end.
Carry: dismissed: the builder completes its own record

## Not done here
- The repository's mutation table and the whole scoped gate were not run; the builder's are. Scripts not named above were not run.
- Real Home Assistant was not run; the tests' stub was. The wording in da, de, fi, nb and sv was read, not checked by a native speaker.
