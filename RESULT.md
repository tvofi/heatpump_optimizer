INCOMPLETE

Review of eae08981da66b897a69132b48eed30cd6302ea13 under way; settled so far:

1. BLOCK, frost: `WeatherFeed.outdoor_now` ends in `_repeated_row`, and `arbiter_inputs` (frost hold) and `_space_facts` (the tank stop) read it as a measurement. House without an outdoor sensor, 48 h forecast at 6 degC, then provider and weather entity silent: from +49 h the base reads None and holds the pump on; the head reads 6.0 for ever and lets an idle step switch the pump off, whatever the weather is. Carry: #5090
