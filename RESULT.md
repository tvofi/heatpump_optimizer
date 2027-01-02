Fix done: 86c74f6cb84497615ad2489d2aa90ad60db02a8c

Group R13-FIX-ZONE-THERMOMETERS, #5804, on 4c865d50d1830c1725e854851ba2a50c55e65eac. Branch handoff-wip/r13-zone-thermometers. The body is BODY.md, the title TITLE.txt.

- Cold zone two: fewer hours under its floor in every house but one, where they are equal.
- Sunny house: 0.09 to 0.15 K cooler, 0 to 3 more starts in 36 h; the base with `sensor_entity` gives the same. The reviewer and the lead should judge this one.
- Null control: six houses identical by hash. The valve house with bare rooms does not repeat itself on the base, so its plan inputs were compared: 0 of 12 differ.
- Not decided here: `doc_claims.py`, `harness_headers.py` and `entities.py` met time limits; `stress.py` and `features_model.py` were not finished. The pull request's own run decides them.
- First zone: the indoor thermometer stays; with its rooms first the house's heat-loss level took 0 samples in 12 h instead of 23.
- Carried to R13-SEAM-READINGS: the learner's `no_sensor`, `early_cutoff`, the other askers of `sensor_entity`, and the house heat-loss level that takes a cold zone two for a leaky house.
