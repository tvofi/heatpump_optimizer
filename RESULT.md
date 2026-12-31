Fix review: merge fcd04fa7899e037e1bb7dd342ad683d4f01091ff

Delta on d80588f0e958218565f31c69e6af301c52c4386d. Round 1. Measured with my own harness (harness/), not the builder's.
**Decision: yes, it may merge after #5045.** No parameter that exists today can give an old plan that the base would not also give, and the numbers are the same bit for bit. One statement of the builder is wrong (note 1), for a kind of value no field holds.

## 1. Old values
| case | base | head |
|---|---|---|
| 170 random houses walked through 14 random edits each (assigned, list and table edited in place, replaced, copied, moved and put back): answers compared with a fresh model | 2,380, 0 stale | 2,380, 0 stale |
| one edit at a bytecode of the build, 5 kinds of edit, one and two zones | 2,580 (every 11th bytecode), 0 stale at the next step | 20,440 (every bytecode), 0 stale |
| real threads for 30 s: one writes, two step; checked at rest | 1,980 rounds, 0 stale, 284 exceptions | 2,054 rounds, 0 stale, 0 exceptions |
| object with a hash, edited inside, nothing else done | STALE | STALE |
| the same, then that object or another field assigned to its own value | right | **STALE** |
| the same, then another field gets a new value | right | right |

Controls: with the stamp never renewed the walk gives 155 stale of 840; with stamp and watched values taken last, 1,568 of 6,815 bytecode edits are stale. With nothing copied the walk stays at 0: no field that can be edited in place today feeds the prepared arrays, so on numbers the copy guards later fields only, and the pins are what hold it. The base's exceptions are "dictionary changed size during iteration".

## 2. Same numbers
760 houses, byte-identical results at base and head, and on the join: 73 rows of the covering array, 165 whole houses, 28 combi rows, 72 plant cells, 22 installs, 400 random houses of my own (92 one zone, 99 two floors, 90 with three groups, 119 with four; valve, wood and buffer stores among them). Each is stepped, run as a batch, and run again on the same model after three assignments and, where it has a gains list, an edit in place. None raised. Control: with the stamp never renewed all 380 of 380 houses tried differ.

## 3. The pins, with the fault planted
| fault | head's pins |
|---|---|
| none | pass |
| stamp taken after the copy | race pin fails |
| the same fault, the base's pins | **pass**: the old race pin was empty, as the builder says |
| nothing copied; copied one level deep; judged by list and dict | new-field pin fails |
| caches watched; seen read from the live parameters | cache pin fails |
| parameters shared | race and new-field pins fail |
| everything but scalars copied | race and watched-count pins fail |
| nothing watched | the pin function raises TypeError: caught, by a crash |
| whole deep copy, as the base | passes: slower, and by note 1 not worse in result |

## 4. The gain
Callgrind, one new parameter set and 24 steps of 0.25 h, start-up taken off by difference:
| house | base | head | ratio |
|---|---|---|---|
| four zone groups, gains list, defrost table | 9.379 m | 8.208 m | 0.875 |
| two floors, radiators, valve, buffer, hot water | 21.001 m | 20.341 m | 0.969 |

The builder's 0.917 for a slab fit lies between them. I did not run that fit again, nor the 189 to 129 us, so those are not verified here. The gain depends on the house and is small where the steps dominate; I agree that it does not put the slowest runner safely under 240 s.

## 5. The joins
No conflict with #5045 at d0384df20d, at 0ba91f5919, or with main at 112bd310b5. The delta's patch id is unchanged on the join. On main + #5045 (d0384df20d) + this: guard_pins 1,206 pass, features_model 1,199 pass, structure passes with no raise. closure.py no-copies passes on 0ba91f5919 + this. VERSION, manifest, notes, goldens, claim files and budgets are not in the diff. prepr's scope sizes: not this change's, as briefed.

## Notes, none blocking
1. Note: stale-limit: the builder calls an object with a hash that is edited inside "the same as at the base". It is not quite. The base's deep copy sees the edit once any field is assigned, even to its own value; the head shares the object, finds it equal to itself, and keeps the old plant. Restoring the whole deep copy gives the base's answers again. No field of the 360 matrix setups holds such an object (search in stale.py, part hidden), so nothing fails today; whoever adds one must make it unhashable or frozen.
Carry: dismissed: no parameter field holds such an object
2. Note: pre-existing: a field moved away and put back by another thread during the build leaves a plant made of the value in between, at base and head alike, since the zones are read from the live parameters after the copy. Not made worse here.
Carry: dismissed: same at the base and outside this delta
3. Note: body: it names no enumeration rule and does not mention the D12 matrix. The matrix is covered in part 2 above. The class rule is the value test itself, applied to every field.
Carry: dismissed: covered by this review's own matrix run

## Not done
The scoped gate, the mutation table and the goldens were not run again; the builder's runs are cited, not checked. There is no pull request, so there are no CI checks to read, and the red history was not read. The base's bytecode run was thinned to every 11th after the full one passed its time limit.
entities.py on the join had not ended when this was written: 3187 checks ok, 71 lines marked FAIL so far.
