/**
 * Universal application-form autofill (React-safe, event-dispatched).
 *
 * Reads the candidate profile from window.__AUTOFILL_PROFILE__ and fills only
 * the fields it can match to a value in that profile. It never guesses: an
 * empty or missing profile value means the field is left alone.
 *
 * Why the native setter: React and similar libraries track input values
 * themselves. Assigning el.value directly is ignored or wiped on the next
 * render. Calling the prototype's own `value` setter and then dispatching
 * `input` and `change` events makes the page see a real edit.
 *
 * Optional: window.__AUTOFILL_STAGGER_MS__ pauses between fields (used for demos).
 * Returns { filled, needsHuman } so the caller can report what is left.
 */
(async function () {
  const profile = window.__AUTOFILL_PROFILE__ || {};
  const stagger = window.__AUTOFILL_STAGGER_MS__ || 0;
  const answers = profile.answers || {};
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function setInputValue(el, value) {
    const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    const setter = Object.getOwnPropertyDescriptor(proto, "value").set;
    setter.call(el, value);
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    el.dispatchEvent(new Event("blur", { bubbles: true }));
  }

  function setSelectValue(el, wanted) {
    const w = String(wanted).toLowerCase();
    for (const opt of el.options) {
      if (opt.text.trim().toLowerCase() === w || opt.value.toLowerCase() === w) {
        const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set;
        setter.call(el, opt.value);
        el.dispatchEvent(new Event("change", { bubbles: true }));
        return true;
      }
    }
    return false;
  }

  function context(el) {
    // Prefer the field's own <label>; fall back to the nearest wrapper text.
    const own = el.labels && el.labels.length ? Array.from(el.labels).map((l) => l.innerText).join(" ") : "";
    const wrapper = own ? null : el.closest("label, div, tr, td, fieldset, p");
    return [el.name, el.id, el.placeholder, el.getAttribute("aria-label"), own, wrapper ? wrapper.innerText : ""]
      .join(" ")
      .toLowerCase();
  }

  // The first rule whose keywords all appear in the field's text wins.
  const rules = [
    [["first", "name"], "first_name"],
    [["last", "name"], "last_name"],
    [["full", "name"], "full_name"],
    [["email"], "email"],
    [["phone"], "phone_intl"],
    [["mobile"], "phone_intl"],
    [["linkedin"], "linkedin"],
    [["github"], "github"],
    [["portfolio"], "portfolio"],
    [["college"], "college"],
    [["university"], "college"],
    [["degree"], "degree"],
    [["cgpa"], "cgpa"],
    [["graduation"], "grad_year"],
    [["notice"], "notice_days"],
    [["expected", "ctc"], "expected_ctc"],
    [["expected", "salary"], "expected_ctc"],
    [["city"], "city"],
    [["state"], "state"],
    [["country"], "country"],
    [["postal"], "postal_code"],
    [["pin", "code"], "postal_code"],
  ];

  function lookup(ctx) {
    for (const [words, key] of rules) {
      if (words.every((w) => ctx.includes(w)) && profile[key]) return profile[key];
    }
    for (const [needle, value] of Object.entries(answers)) {
      if (value && ctx.includes(needle.toLowerCase())) return value;
    }
    return null;
  }

  let filled = 0;
  const fields = document.querySelectorAll("input, textarea, select");
  for (const el of fields) {
    if (["hidden", "submit", "button", "file", "checkbox", "radio"].includes(el.type)) continue;
    if (el.tagName !== "SELECT" && el.value && el.value.trim()) continue; // never overwrite what is already there
    const value = lookup(context(el));
    if (value === null) continue;
    const ok = el.tagName === "SELECT" ? setSelectValue(el, value) : (setInputValue(el, String(value)), true);
    if (ok) {
      filled += 1;
      el.style.outline = "2px solid #10b981";
      if (stagger) await sleep(stagger);
    }
  }

  // Mark required fields still empty so a human knows exactly what is left.
  const needsHuman = [];
  for (const el of document.querySelectorAll("[required]")) {
    const empty = el.tagName === "SELECT" ? !el.value : !(el.value && el.value.trim());
    if (empty && el.type !== "file") {
      el.style.outline = "2px solid #f59e0b";
      needsHuman.push(el.name || el.id || "field");
    }
  }

  const banner = document.createElement("div");
  banner.setAttribute("data-autofill-banner", "");
  banner.style.cssText =
    "position:fixed;top:12px;right:12px;z-index:2147483647;background:#064e3b;color:#fff;" +
    "padding:10px 16px;border-radius:8px;font:600 14px system-ui,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.3)";
  banner.textContent = `Autofilled ${filled} field(s). ${needsHuman.length} need you. Review, then submit yourself.`;
  document.body.appendChild(banner);

  return { filled, needsHuman };
})();
