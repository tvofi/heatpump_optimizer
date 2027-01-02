INCOMPLETE

# par c-card-house: second reading of R13-CARD-HOUSE from the home's side

Head read: 76c4a1b83316f6823c54e91357a2fca7423f3d7b (step 2 of the group), base 4fca91e5d5025e455d6a15dc4378147d3332b0b3.
All lines are in www/heatpump-optimizer-card.js at that head.

## Findings, by weight

1. Away: the return-time field shows UTC and saves the wrong hour. Line 11436 (`iso.replace("Z", "").slice(0, 16)`).
   Who: every home outside UTC that uses the away strip with a return time. On main and in v12.0.0 too.
   What happens: Home Assistant gives a datetime entity's state in UTC. The card cuts the offset off and shows the rest as local time.
   Set 18:00 in Stockholm in January, the field shows 17:00; Helsinki in June shows 15:00; New York in January shows 23:00.
   Changing only the date sends `set_away return_time=2027-01-06T17:00`; `away.parse_return_time` reads a time without offset as the
   home's wall clock, so the house is planned for a return one hour early (New York: five hours late).
   Should: show the home's own time. `isoToDatetimeLocal` in the same file already converts. Proven by a browser probe in three zones.
2. Chart: the "now" label is cut, or gone, when the window is panned back so that "now" is near the right edge. Line 13063 (`nx + 3`, not clamped).
   Who: anyone who pans the chart back about 22 hours. Visual only. New against the base in extent: the plot now ends at VIEW_W - 1.
   Enlarged view at 375 px, clip edge 340.5: "now" spans 331.1-345.1 at -22 h and 340.5-354.5 at -22.7 h (wholly outside); German is cut from -21.5 h.
   At 1100 px, edge 1047: 1047.1-1079.1 (wholly outside). On the dashboard the label crosses the card's border by 2 to 12 px.
   The base cut 1 to 7 px at 375 px and up to 15 px at 1100 px, and never crossed the dashboard card.
   Should: stay inside the plot as the hour labels do; the step's own promise is "no label is cut". Proven by a browser probe at both ends.
3. Savings table: a sideways scroll and the keyboard's place are lost at every plan update. Line 16764 keeps only scrollTop; `.wide-box` is rebuilt at 0.
   Who: a phone reader in the savings table when a plan arrives. The base loses it too, in the page body, so it is not a regression.
   scrollLeft 98 (de 320 px), 125 (fi 320), 56 (en 320), 45 (de 375) all return to 0; focus moves from the box to the first tab.
   Should: keep it, as the process card does (24061). Proven by a browser probe at both ends.
