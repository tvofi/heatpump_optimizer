"""This delta's mutants, run by the predecessor's fmut.py from the first line of the two new checks. Each pulls one part of the repair out."""
M=[("none","","",""),
("owed while under way","arbiter_record.py"," and not self.supply_told.under_way",""),
("shown is still owed","off_restore.py","if sent is not Sent.OWED or switch_reads(hass, entity_id) is on:","if sent is not Sent.OWED:"),
("count never falls","off_restore.py","        told.under_way -= 1\n","        pass\n"),
("count never rises","off_restore.py","    told.under_way += 1\n","    pass\n"),
("shown compares wrong way","off_restore.py","or switch_reads(hass, entity_id) is on:","or switch_reads(hass, entity_id) is not on:")]
