Fix review: blocked dba91e161cc472ff6facc03a0b9c72c77ed44413 tests-red: the merge with main's what-if census leaves tests/features_plan.py's #4479 check failing

This replaces the merge verdict published on this ref earlier today. This head contains #4909 at c93e03691396 and with it the red. nzone-schema's own change is not blocked: when #4909 has a new head, this one needs that merged in.

## The block

`tests / fast (3.14, 2/4)` is a failure on GitHub at c93e03691396e0f000bc952dcc8e27bdf169931a. The failing check is "every live input the kept what-if half is built from re-solves it when it moves, and nothing else does (#4479)". The line is in `ev/red.txt`.

The cause, read in the code: #4909 adds three fields to `ForecastArrays`, `raw_precipitation`, `raw_solar_radiation` and `grid_fee`. That check moves every field of `ForecastArrays`, one at a time, and expects a new solve unless the field is on its list of what no solve reads. These three are on neither side: moving them re-solves nothing, and the list does not name them. Either they belong on the list with the reason, once it is shown that the kept half reads none of them, or the kept half must read them.

- The heads the check and the fields come from are green one by one: 0437a8e4b41f and 1a9285d3d9af have the check and not the fields, and eabe16b47c7d has the fields and not the check. They first meet in the merge bdd0df732e, inside #4909.
- To clear: a new head of #4909 where this check passes, with the fields' reason given.
- Carry: dismissed: cleared inside #4909

## Why the review at c93e03691396 did not see it

The merge was checked for clashes that git cannot see by names and parameters only, and the feature suites were left to the cloud test. No test that walks a class's own fields was looked for, although this branch adds fields. When b0c9bc5c1207 was published the red was already on GitHub, and the check list was not read. From now on a merge that adds a field gets the test files that name its class run or read, and the check list is read before publishing.

pending-ci: gate
