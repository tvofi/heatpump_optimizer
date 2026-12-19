function serviceFailureText(hass, err) { return hass.localize("k", err.translation_placeholders || {}); }
async function save(hass) {
  try { await hass.callService("d", "s", {}); }
  catch (err) { out.textContent = L("errors.could_not_save", { err: serviceFailureText(hass, err) }); }
  out.textContent = L("plan.hours", { n: 3, name: entity.name_key });
}
