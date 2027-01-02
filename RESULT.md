INCOMPLETE

Review of R13-SEAM-LEARN-EVIDENCE, delta 8efefaa3be32..03f78fe6c094. Finding 1, the kept condition, the null and the join hold.
Blocking: docs/configuration.md says "Adding or removing a meter resets nothing by itself"; the house circuit flow sensor, one of its "four flow-meter fields", added or removed alone restarts the radiator learner (flow_meter_reset.py: 40 samples to 0; base 40 to 40). features.py and entities.py still run.
