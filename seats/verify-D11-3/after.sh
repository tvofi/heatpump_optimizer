#!/bin/bash
# Starts the prepr section sweep once the three s6 entities runs are done, so the box is not overloaded.
W=$HOME/work; for n in ent_entry ent_rule ent_null; do until grep -q 'RESULT load1' $W/$n.log; do sleep 10; done; done
bash $HOME/verify-D11-3/streams.sh c
