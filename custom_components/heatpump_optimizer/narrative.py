"""The plan, told in sentences (T6 #29).

The reason codes (item 16) made each slot explicable one tooltip at a time;
this module tells the whole day at once. It groups the plan's steps by
reason, totals each group's energy and money, and renders one line per reason
ordered by spend. Examples are "6.2 kWh in the cheapest hours for 8.40 SEK"
and "holding the minimum temperature cost 2.10 SEK".

Two contracts hold everything honest:

* The groups are ARITHMETIC over the same schedule the plan sensors
  publish — sums of the very steps, never a re-derivation — so the
  narrative can never disagree with the plan it narrates.
* The text comes from the template tables below, ``str.format`` over named
  placeholders, one table per language with identical keys and identical
  placeholders (asserted by the test suite). Never f-strings: an English
  sentence hard-coded at a call site is a sentence Swedish can never say.

Templates live here as data rather than in the translation JSON because
hassfest validates ``strings.json`` against a fixed schema with no room for
free-form template sections; the parity contract is enforced by tests
instead. Kept free of Home Assistant imports so it can be unit-tested
directly.
"""
from __future__ import annotations

from typing import Any

from .payload import (
    IDLE_REASONS,
    NarrativeItem,
    REASON_SCHEDULED,
    REASON_SOLAR_SURPLUS,
    REASON_UNTAGGED,
)

#: One sentence per reason code, per language. Placeholders: {kwh} energy
#: in the group, {cost} its cost, {currency} the instance's currency code,
#: {hours} total duration in hours. Keys and placeholders MUST stay identical
#: across languages — tests enforce it.
#:
#: {currency} is a placeholder rather than a literal in EVERY table, Swedish
#: included (#558 D2). The English table once ended twelve of fourteen
#: sentences in "kr", telling an English reader on a Norwegian or euro
#: instance the price in kronor. Hard-coding "kr" in the Swedish table is the
#: same defect one instance later. The published item key stays "sek" —
#: that one is a shipped attribute an automation may read, and renaming it
#: would be a breaking change for the sake of a name.
TEMPLATES: dict[str, dict[str, str]] = {
    "en": {
        "cheap_price": "{kwh} kWh in the cheapest hours for {cost} {currency}",
        "comfort_floor": "holding the minimum temperature took {kwh} kWh ({cost} {currency})",
        "room_floor": "lifting the floor for a room below its target took {kwh} kWh ({cost} {currency})",
        "preheat_weather": "pre-heating {kwh} kWh before colder weather ({cost} {currency})",
        "later_floor": "heating ahead of a later minimum temperature took {kwh} kWh ({cost} {currency})",
        "scheduled": "keeping the house at target took {kwh} kWh ({cost} {currency})",
        "terminal_value": "leaving the house warm past the horizon: {kwh} kWh ({cost} {currency})",
        "solar_surplus": "{kwh} kWh covered by solar surplus ({cost} {currency})",
        "dhw_window": "hot water inside a hot water window: {kwh} kWh ({cost} {currency})",
        "dhw_ready": "getting the tank ready for a demand window: {kwh} kWh ({cost} {currency})",
        "dhw_preheat": "charging the tank ahead of the hot water windows: {kwh} kWh ({cost} {currency})",
        "legionella": "the anti-legionella cycle takes {kwh} kWh ({cost} {currency})",
        "manual_plan": "{kwh} kWh you scheduled yourself ({cost} {currency})",
        "idle": "idle for {hours} h",
        "idle_other_channel": "idle for {hours} h because the other channel has the capacity",
        "idle_fuse": "idle for {hours} h, capped by the fuse",
        "idle_silent_mode": "idle for {hours} h, capped by silent mode",
        "idle_capacity": "idle for {hours} h, capped by learned capacity",
        "idle_power_limit": "idle for {hours} h, capped by another automation's power limit",
        "idle_solar": "idle for {hours} h, waiting for solar",
        "idle_dearer": "idle for {hours} h, more expensive than the hours used",
        "idle_coasting": "idle for {hours} h, above the floor and coasting",
        "pump_mode": "blocked by the heat pump's operating mode for {hours} h",
        "untagged": "{kwh} kWh outside the plan ({cost} {currency})",
    },
    "sv": {
        "cheap_price": "{kwh} kWh under de billigaste timmarna för {cost} {currency}",
        "comfort_floor": "att hålla minimitemperaturen tog {kwh} kWh ({cost} {currency})",
        "room_floor": "att lyfta golvet för ett rum under sin måltemperatur tog {kwh} kWh ({cost} {currency})",
        "preheat_weather": "förvärmning med {kwh} kWh inför kallare väder ({cost} {currency})",
        "later_floor": "att värma i förväg för en senare lägstatemperatur tog {kwh} kWh ({cost} {currency})",
        "scheduled": "att hålla huset på önskad temperatur tog {kwh} kWh ({cost} {currency})",
        "terminal_value": "huset lämnas varmt bortom horisonten: {kwh} kWh ({cost} {currency})",
        "solar_surplus": "{kwh} kWh täckta av solöverskott ({cost} {currency})",
        "dhw_window": "varmvatten inom ett varmvattenfönster: {kwh} kWh ({cost} {currency})",
        "dhw_ready": "tanken görs redo inför ett behovsfönster: {kwh} kWh ({cost} {currency})",
        "dhw_preheat": "tanken laddas före varmvattenfönstren: {kwh} kWh ({cost} {currency})",
        "legionella": "legionellacykeln tar {kwh} kWh ({cost} {currency})",
        "manual_plan": "{kwh} kWh som du själv schemalagt ({cost} {currency})",
        "idle": "viloläge i {hours} h",
        "idle_other_channel": "viloläge i {hours} h för att den andra kanalen har kapaciteten",
        "idle_fuse": "viloläge i {hours} h, begränsat av säkringen",
        "idle_silent_mode": "viloläge i {hours} h, begränsat av tyst läge",
        "idle_capacity": "viloläge i {hours} h, begränsat av uppmätt kapacitet",
        "idle_power_limit": "viloläge i {hours} h, begränsat av en annan automations effektgräns",
        "idle_solar": "viloläge i {hours} h, väntar på sol",
        "idle_dearer": "viloläge i {hours} h, dyrare än de timmar som används",
        "idle_coasting": "viloläge i {hours} h, över golvet och i medgång",
        "pump_mode": "blockerat av värmepumpens driftläge i {hours} h",
        "untagged": "{kwh} kWh utanför planen ({cost} {currency})",
    },    "de": {
        "cheap_price": "{kwh} kWh in den günstigsten Stunden für {cost} {currency}",
        "comfort_floor": "das Halten der Mindesttemperatur kostete {kwh} kWh ({cost} {currency})",
        "room_floor": "das Anheben der Untergrenze für einen Raum unter seiner Zieltemperatur kostete {kwh} kWh ({cost} {currency})",
        "preheat_weather": "Vorheizen von {kwh} kWh vor kälterem Wetter ({cost} {currency})",
        "later_floor": "das Vorausheizen für eine spätere Mindesttemperatur kostete {kwh} kWh ({cost} {currency})",
        "scheduled": "das Halten des Hauses auf Zieltemperatur kostete {kwh} kWh ({cost} {currency})",
        "terminal_value": "Haus über den Horizont hinaus warm gehalten: {kwh} kWh ({cost} {currency})",
        "solar_surplus": "{kwh} kWh durch Solarüberschuss gedeckt ({cost} {currency})",
        "dhw_window": "Warmwasser in einem Warmwasserzeitraum: {kwh} kWh ({cost} {currency})",
        "dhw_ready": "Speicher für ein Bedarfsfenster bereit machen: {kwh} kWh ({cost} {currency})",
        "dhw_preheat": "Speicher vor den Warmwasserzeiträumen laden: {kwh} kWh ({cost} {currency})",
        "legionella": "die Legionellenschaltung benötigt {kwh} kWh ({cost} {currency})",
        "manual_plan": "{kwh} kWh, die du selbst eingeplant hast ({cost} {currency})",
        "idle": "{hours} h im Leerlauf",
        "idle_other_channel": "{hours} h im Leerlauf, da der andere Kanal die Kapazität hat",
        "idle_fuse": "{hours} h im Leerlauf, durch die Sicherung begrenzt",
        "idle_silent_mode": "{hours} h im Leerlauf, durch den Flüstermodus begrenzt",
        "idle_capacity": "{hours} h im Leerlauf, durch die gelernte Leistungsgrenze begrenzt",
        "idle_power_limit": "{hours} h im Leerlauf, durch die Leistungsgrenze einer anderen Automation begrenzt",
        "idle_solar": "{hours} h im Leerlauf, wartet auf Solarstrom",
        "idle_dearer": "{hours} h im Leerlauf, teurer als die genutzten Stunden",
        "idle_coasting": "{hours} h im Leerlauf, über der Untergrenze, das Haus zehrt von gespeicherter Wärme",
        "pump_mode": "{hours} h durch die Betriebsart der Wärmepumpe gesperrt",
        "untagged": "{kwh} kWh außerhalb des Plans ({cost} {currency})",
    },
    "fi": {
        "cheap_price": "{kwh} kWh edullisimpina tunteina hintaan {cost} {currency}",
        "comfort_floor": "vähimmäislämpötilan ylläpito kulutti {kwh} kWh ({cost} {currency})",
        "room_floor": "lattian nosto huoneelle, jonka lämpötila oli tavoitetta alempi, kulutti {kwh} kWh ({cost} {currency})",
        "preheat_weather": "esilämmitys {kwh} kWh ennen kylmenevää säätä ({cost} {currency})",
        "later_floor": "ennakkolämmitys myöhempää vähimmäislämpötilaa varten kulutti {kwh} kWh ({cost} {currency})",
        "scheduled": "talon pitäminen tavoitelämpötilassa kulutti {kwh} kWh ({cost} {currency})",
        "terminal_value": "talo jätetään lämpimäksi ennustejakson yli: {kwh} kWh ({cost} {currency})",
        "solar_surplus": "{kwh} kWh katettu aurinkoylijäämällä ({cost} {currency})",
        "dhw_window": "lämmin käyttövesi käyttövesijakson aikana: {kwh} kWh ({cost} {currency})",
        "dhw_ready": "varaajan valmistelu tarvejaksoa varten: {kwh} kWh ({cost} {currency})",
        "dhw_preheat": "varaajan lataus ennen käyttövesijaksoja: {kwh} kWh ({cost} {currency})",
        "legionella": "legionellakierto kuluttaa {kwh} kWh ({cost} {currency})",
        "manual_plan": "{kwh} kWh, jonka aikataulutit itse ({cost} {currency})",
        "idle": "lepotilassa {hours} h",
        "idle_other_channel": "lepotilassa {hours} h, koska toisella kanavalla on kapasiteettia",
        "idle_fuse": "lepotilassa {hours} h, sulake rajoittaa",
        "idle_silent_mode": "lepotilassa {hours} h, äänetön tila rajoittaa",
        "idle_capacity": "lepotilassa {hours} h, opittu kapasiteettiraja rajoittaa",
        "idle_power_limit": "lepotilassa {hours} h, toisen automaation tehoraja rajoittaa",
        "idle_solar": "lepotilassa {hours} h, odottaa aurinkoa",
        "idle_dearer": "lepotilassa {hours} h, kalliimpi kuin käytetyt tunnit",
        "idle_coasting": "lepotilassa {hours} h, alarajan yläpuolella ja lämpö riittää",
        "pump_mode": "lämpöpumpun toimintatila esti käytön {hours} h",
        "untagged": "{kwh} kWh suunnitelman ulkopuolella ({cost} {currency})",
    },
    "nb": {
        "cheap_price": "{kwh} kWh i de billigste timene for {cost} {currency}",
        "comfort_floor": "å holde minimumstemperaturen tok {kwh} kWh ({cost} {currency})",
        "room_floor": "å løfte gulvet for et rom under måltemperaturen tok {kwh} kWh ({cost} {currency})",
        "preheat_weather": "forvarming med {kwh} kWh før kaldere vær ({cost} {currency})",
        "later_floor": "å varme i forkant av en senere minstetemperatur tok {kwh} kWh ({cost} {currency})",
        "scheduled": "å holde huset på ønsket temperatur tok {kwh} kWh ({cost} {currency})",
        "terminal_value": "huset forlates varmt utover horisonten: {kwh} kWh ({cost} {currency})",
        "solar_surplus": "{kwh} kWh dekket av solcelleoverskudd ({cost} {currency})",
        "dhw_window": "varmtvann innenfor et varmtvannsvindu: {kwh} kWh ({cost} {currency})",
        "dhw_ready": "tanken gjøres klar for et behovsvindu: {kwh} kWh ({cost} {currency})",
        "dhw_preheat": "tanken lades før varmtvannsvinduene: {kwh} kWh ({cost} {currency})",
        "legionella": "legionellasyklusen tar {kwh} kWh ({cost} {currency})",
        "manual_plan": "{kwh} kWh du la inn selv ({cost} {currency})",
        "idle": "hviler i {hours} h",
        "idle_other_channel": "hviler i {hours} h fordi den andre kanalen har kapasiteten",
        "idle_fuse": "hviler i {hours} h, begrenset av sikringen",
        "idle_silent_mode": "hviler i {hours} h, begrenset av stille modus",
        "idle_capacity": "hviler i {hours} h, begrenset av lært kapasitetsgrense",
        "idle_power_limit": "hviler i {hours} h, begrenset av en annen automasjons effektgrense",
        "idle_solar": "hviler i {hours} h, venter på sol",
        "idle_dearer": "hviler i {hours} h, dyrere enn timene som brukes",
        "idle_coasting": "hviler i {hours} h, over gulvet og går på lagret varme",
        "pump_mode": "blokkert av varmepumpens driftsmodus i {hours} h",
        "untagged": "{kwh} kWh utenfor planen ({cost} {currency})",
    },
    "da": {
        "cheap_price": "{kwh} kWh i de billigste timer for {cost} {currency}",
        "comfort_floor": "at holde minimumstemperaturen kostede {kwh} kWh ({cost} {currency})",
        "room_floor": "at løfte gulvet for et rum under sin måltemperatur kostede {kwh} kWh ({cost} {currency})",
        "preheat_weather": "forvarmning med {kwh} kWh før koldere vejr ({cost} {currency})",
        "later_floor": "at varme på forhånd til en senere mindstetemperatur kostede {kwh} kWh ({cost} {currency})",
        "scheduled": "at holde huset på ønsket temperatur kostede {kwh} kWh ({cost} {currency})",
        "terminal_value": "huset efterlades varmt ud over horisonten: {kwh} kWh ({cost} {currency})",
        "solar_surplus": "{kwh} kWh dækket af solcelleoverskud ({cost} {currency})",
        "dhw_window": "varmt brugsvand inden for et brugsvandsvindue: {kwh} kWh ({cost} {currency})",
        "dhw_ready": "tanken gøres klar til et behovsvindue: {kwh} kWh ({cost} {currency})",
        "dhw_preheat": "tanken lades før brugsvandsvinduerne: {kwh} kWh ({cost} {currency})",
        "legionella": "legionellacyklussen bruger {kwh} kWh ({cost} {currency})",
        "manual_plan": "{kwh} kWh, du selv har planlagt ({cost} {currency})",
        "idle": "hviletilstand i {hours} h",
        "idle_other_channel": "hviletilstand i {hours} h, fordi den anden kanal har kapaciteten",
        "idle_fuse": "hviletilstand i {hours} h, begrænset af sikringen",
        "idle_silent_mode": "hviletilstand i {hours} h, begrænset af lydsvag tilstand",
        "idle_capacity": "hviletilstand i {hours} h, begrænset af lært effektgrænse",
        "idle_power_limit": "hviletilstand i {hours} h, begrænset af en anden automatiserings effektgrænse",
        "idle_solar": "hviletilstand i {hours} h, venter på sol",
        "idle_dearer": "hviletilstand i {hours} h, dyrere end de timer, der bruges",
        "idle_coasting": "hviletilstand i {hours} h, over gulvet og kører på oplagret varme",
        "pump_mode": "blokeret af varmepumpens driftstilstand i {hours} h",
        "untagged": "{kwh} kWh uden for planen ({cost} {currency})",
    },

}


#: Reasons whose whole meaning is that no energy was spent. Kept in the
#: narrative even at zero kWh, where every other reason at zero kWh is noise.
#: The payload owns the grouping (#2256): the settlement asks the same set
#: whether a step's reason can explain a metered draw, so one list answers
#: both questions.
ZERO_ENERGY_REASONS = IDLE_REASONS


def group_by_reason(
    powers: list[float],
    prices: list[float],
    reasons: list[str],
    dt_hours: float,
    covered: list[float] | None = None,
    export_price: float = 0.0,
) -> dict[str, dict[str, float]]:
    """Sum a schedule into per-reason totals: kwh, sek, hours.

    Steps beyond the reasons list (or with a falsy code) group as
    "untagged" — the totals must cover every step, or the narrative's sum
    quietly disagrees with the plan sensor's. ``prices`` are paid prices; a
    solar step books only its ``covered`` share as solar, at ``export_price``,
    and the imported rest as scheduled.
    """
    groups: dict[str, dict[str, float]] = {}
    for i, power in enumerate(powers):
        reason = (
            reasons[i]
            if reasons and i < len(reasons) and reasons[i]
            else REASON_UNTAGGED
        )
        p = float(power or 0.0)
        price = float(prices[i]) if i < len(prices) else 0.0
        kwh = p * dt_hours
        parts = [(reason, kwh, p * price * dt_hours)]
        if reason == REASON_SOLAR_SURPLUS and covered is not None:
            solar = kwh * (covered[i] if i < len(covered) else 0.0)
            parts = [(reason, solar, solar * export_price)]
            if kwh - solar > 1e-9:
                parts.append((REASON_SCHEDULED, kwh - solar, p * price * dt_hours - solar * export_price))
        for code, energy, money in parts:
            entry = groups.setdefault(code, {"kwh": 0.0, "sek": 0.0, "hours": 0.0})
            entry["kwh"] += energy
            entry["sek"] += money
            entry["hours"] += dt_hours
    return groups


def build(
    space: dict[str, list[Any]],
    dhw: dict[str, list[Any]],
    dt_hours: float,
    *,
    covered: list[float] | None = None,
    export_price: float = 0.0,
) -> list[NarrativeItem]:
    """The structured narrative: one item per reason, biggest spend first.

    ``space``/``dhw`` each carry ``powers``, ``prices`` and ``reasons`` for
    one channel; the channels merge because the reader's question is "where
    does the money go", not "which circuit spent it" — the reason codes are
    already channel-specific where that distinction matters.
    """
    merged: dict[str, dict[str, float]] = {}
    for channel in (space, dhw):
        groups = group_by_reason(
            channel.get("powers") or [],
            channel.get("prices") or [],
            channel.get("reasons") or [],
            dt_hours,
            covered,
            export_price,
        )
        for reason, entry in groups.items():
            into = merged.setdefault(
                reason, {"kwh": 0.0, "sek": 0.0, "hours": 0.0}
            )
            into["kwh"] += entry["kwh"]
            into["sek"] += entry["sek"]
            # Hours are WALL CLOCK, so they do not add across channels the
            # way energy does: the two schedules run over the same horizon,
            # and a reason carried on both sides of one step happened once.
            # Summing them reported "idle for 48 h" on a 24 h horizon —
            # visible on every zero-energy line, which is the only kind of
            # line whose hours are the whole message.
            into["hours"] = max(into["hours"], entry["hours"])
    items: list[NarrativeItem] = []
    for reason, entry in merged.items():
        # ``ZERO_ENERGY_REASONS`` (``payload.IDLE_REASONS``, ten codes: the
        # eight idle reasons, ``pump_mode`` and ``block``) carry no energy by
        # definition. Every other zero-energy group is noise (a reason that
        # never drew), and "0.0 kWh for 0.00 SEK" teaches the reader nothing.
        #
        # ``pump_mode`` stays for the same reason ``idle`` does: a
        # mode-blocked channel is empty by construction, so filtering on energy
        # would drop the line explaining why those hours are empty. Relabelled
        # away from ``idle``, the old "idle for 24 h" line is gone too, leaving
        # silence where an explanation belongs.
        if reason not in ZERO_ENERGY_REASONS and entry["kwh"] < 0.05:
            continue
        items.append(
            {
                "reason": reason,
                "kwh": round(entry["kwh"], 2),
                "sek": round(entry["sek"], 2),
                "hours": round(entry["hours"], 2),
            }
        )
    items.sort(key=lambda item: (-item["sek"], -item["kwh"], item["reason"]))
    return items


def render(
    items: list[NarrativeItem], language: str, currency: str
) -> list[str]:
    """The narrative lines in one language, unknown reasons skipped.

    Skipped rather than crashed or anglicised: a reason code added by a
    later version must degrade to a missing sentence, not break the sensor
    or leak English into a Swedish narrative.

    ``currency`` is required rather than defaulted: a default is what let
    "kr" stand in the English table unnoticed, and a caller that cannot say
    which currency it means is a caller that should not be rendering money.

    The coordinator passes its ``currency``: the price feed's declared code
    where it has one, the instance's otherwise (#1657). The feed denominates
    the figures, so a line naming the instance's label instead would price a
    EUR plan in SEK beside sensors publishing EUR (D14-s3-01).
    """
    table = TEMPLATES.get(language) or TEMPLATES["en"]
    lines = []
    for item in items:
        template = table.get(item["reason"])
        if not template:
            continue
        lines.append(
            template.format(
                kwh=f"{item['kwh']:.1f}",
                cost=f"{item['sek']:.2f}",
                currency=currency,
                hours=f"{item['hours']:.1f}",
            )
        )
    return lines
