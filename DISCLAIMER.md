# Disclaimer

The full disclaimer for the Heat Pump Optimizer integration. The
[README](README.md) carries a condensed summary of it; this is the full text.

**Read this before installing.** This software controls real heating equipment
and makes claims about money. Both deserve care.

**An experimental hobby project.** This is experimental software and a
personal hobby project. It is not a commercial offering, it is provided as
is, and it comes with no support obligation.

**No warranty.** This project is provided "as is" and "as available" under the
MIT licence, with no warranty or condition of any kind, express or implied,
including but not limited to warranties of merchantability, fitness for a
particular purpose, title, accuracy, and non-infringement. There is no
guarantee that it works at all, that it works as described, that it will
continue to work, or that any defect will ever be corrected. See
[LICENSE](LICENSE) for the full text.

**Any use of this software is entirely at your own risk.** You accept that risk
in full, and in its entirety, the moment you install or run it.

**No responsibility, no liability.** The authors and contributors accept **no
responsibility whatsoever** for anything arising out of, or in any way
connected with, this software — its use, its misuse, its inability to be used,
its effects, its behaviour, its functions or its failure to function.

This exclusion is intended to be as broad as the law allows. It covers every
kind of loss or damage, whether direct, indirect, incidental, special,
exemplary, punitive or consequential, and regardless of the legal theory
advanced — contract, tort, negligence, strict liability, statute or otherwise —
and applies even if the possibility of such damage was known or foreseeable. It
includes, without limitation: damage to your heat pump, boiler, tanks, pipes,
controller, sensors, wiring or any other equipment; damage to your building or
its contents, including from freezing, overheating, condensation, water or
fire; loss of heating or hot water, and any discomfort, disruption or
displacement resulting from it; injury or illness, including any arising from
water temperature or hygiene; excessive electricity consumption, unexpected
bills, missed savings, tariff penalties or peak charges; wear, shortened
service life, or voided warranties on your equipment; corrupted or lost
configuration, history or data; time and cost spent installing, diagnosing,
repairing or removing it; and any decision you make in reliance on anything
this software calculates, predicts, reports or displays.

**It is your decision and your risk.** Any use of this software, and anything
you do with it or because of it, is entirely and exclusively at your own risk.
You alone are responsible for deciding whether to install it, for how you
configure it, for what you allow it to control, for supervising what it does,
and for making sure independent protections remain in place. Nobody is obliged
to provide support, fixes, updates or maintenance of any kind. If any part of
this exclusion is held unenforceable, the remainder continues to apply and
liability is limited to the smallest amount permitted by law.

**It is not a safety device.** Do not rely on it for frost protection, for
keeping pipes from freezing, for legionella control, or for anything else where
failure has consequences. It can stop working for many ordinary reasons — a
lost network connection, an expired API token, a Home Assistant upgrade, a
crashed process, a dead sensor — and when it does, your heat pump is left
wherever it was last told to be. Keep your heat pump's own thermostats,
limits and safety controls active and correctly configured. They, not this
integration, are what protect your home.

**Its guards are planning aids, not protection.** The frost hold, the comfort
floor, the mold guard, the peak guard and the main-fuse advisor act on sensor
readings, forecasts and a model, and only while Home Assistant and this
integration are running. The fuse and peak guards are
not overcurrent protection and do not replace fuses, breakers or a load
guard. The mold guard estimates surface humidity; it does not measure it and
cannot promise that mold will not grow.

**What "guaranteed", "safe" and "supported" mean in the documentation.** The
documentation and the setup screens say that hot water is "guaranteed" inside
a time frame, call a temperature "mold-safe" or a default "safe", and list
"supported" heat pumps and controls. Each describes what the plan is solved
to achieve, or what the integration is able to interoperate with. None of
them is a warranty, a promise of an outcome, or a commitment to provide
support.

**Anti-legionella is a convenience, not a compliance feature.** The cycle
scheduled here is a best effort based on a modelled tank temperature at one
sensor. It is not a substitute for following your local regulations and your
tank manufacturer's guidance on hot water hygiene, and it cannot detect
stratification, dead legs or a mis-sited sensor. If in doubt, keep an
independent legionella cycle configured on the tank itself.

**Hot water temperatures are your choice.** To save money the hot-water plan
lets the tank cool between the periods you ask for hot water, and the
temperatures it holds are the ones you configure. Whether those temperatures
are hygienic for your tank and household, and whether water heated for an
anti-legionella cycle or a cheap-hour charge is too hot at the tap, is for you
to judge. Scald protection, such as a thermostatic mixing valve, is part of
your installation and not of this integration.

**Savings figures are estimates.** Every saving, and every planned cost, is
the output of a model computed against forecast prices and weather; cost totals
use the measured draw where a power meter is set. Real savings depend on your building, your tariff, your
heat pump, your habits and the weather actually occurring. Nothing here is a
guarantee or a financial projection, and the baseline it compares against is a
simulated conventional thermostat following the same comfort schedule —
only the hot-water half of the baseline is always-on — rather than a
measurement of what you would otherwise have spent. Treat the numbers as a
guide to relative decisions, not as an accounting record.

**The model learns, and can be wrong.** Several parameters are estimated from
your own house over time. A faulty or mis-configured sensor can push those
estimates somewhere unhelpful, and the optimizer will then plan confidently
against a wrong model. The input watchdog and the guard thresholds exist to
limit that, but they cannot eliminate it. Check the diagnostic sensors
occasionally, especially in the first weeks.

**Your equipment, your responsibility.** Driving a heat pump or an external
controller over MQTT may affect its warranty, may interact badly with its own
internal logic, and may be subject to local regulation. Confirm that what you
are doing is permitted and sensible for your specific hardware before enabling
control features. Cycling a compressor more than its manufacturer intends can
shorten its life. Leave the limits and protective settings your installer or
the manufacturer commissioned as they are, and ask them if you are unsure
whether external control is allowed. Nothing in this project is professional
heating, electrical, plumbing, water-hygiene or financial advice.

**Donations buy nothing.** The "Buy me a coffee" links are a way to say
thanks. A donation is a voluntary gift: it does not purchase support, a
feature, a fix, priority or any other service, and it creates no contract and
changes nothing in this disclaimer.

**No affiliation.** This project is not affiliated with, endorsed by, or
supported by Home Assistant, the Open Home Foundation, Nabu Casa, HACS,
Tibber, Nord Pool, ENTSO-E, Danfoss, Luxtronik, NIBE, Tuya, Open-Meteo, Met.no,
GitHub, Buy Me a Coffee, or any heat pump or controller manufacturer. Product
and company names are trademarks of their owners and are used only to
describe what the integration interoperates with. Use of third-party APIs is
subject to those providers' own terms, and their availability, accuracy and
pricing are outside this project's control.

