Fixed
- A Tibber account whose first home has no subscription now uses the home that has one.
- A save made while the integration was still starting could replace stored data, such as learned hot-water habits or a running boost, with empty values; it now waits until the stored data has been read.

Changed behaviour
- Block Space Heating now lets the heating back on when the house reaches the economy floor (your lowest comfort temperature less 1.5 degrees, never below 15), instead of at about 15 degrees. A zone with its own target in the options is judged at its own floor, also by the circulation pump, the peak power guard and fixed plans.
- With radiators downstairs and floor heating upstairs, the loop return sensor is no longer read as the upstairs floor's temperature. For some hours after the update the plan may hold too little and then too much heat.
