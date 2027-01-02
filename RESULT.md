INCOMPLETE
R12-OWNER-SETUP-TESTS, head 1ade50c94c. Blocking points standing so far:
- B1: the "feature off" day only ever turns off 4 switches (COP learning, hot-water schedule, price prior, staleness) in all 25 followed houses. None of the features shipped off, and no away, quiet-hours, tariff or solar feature, is ever compared with off. The night does not say so.
- B2: the NOT COVERED list is not true. 140 of 315 settings are stored in no house and it names none of them; the MQTT heat curve and the GCHV night registers are missing among the devices.
