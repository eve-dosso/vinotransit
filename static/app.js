"use strict";

// Change to "api" only when the Python backend is ready.
// Preview mode is explicit; a failed API request never silently uses demo prices.
const MODE = "api";
const $ = (id) => document.getElementById(id);
const form = $("quote-form");
const routes = [
  { code: "FR", name: "France", base_rate: 5, standard_days: [3, 3], express_days: [1, 2], available: true, express: true },
  { code: "BE", name: "Belgium", base_rate: 9, standard_days: [2, 4], express_days: [1, 2], available: true, express: true },
  { code: "NL", name: "Netherlands", base_rate: 12, standard_days: [3, 5], express_days: [1, 3], available: true, express: true },
  { code: "DE", name: "Germany", base_rate: 12, standard_days: [3, 5], express_days: [1, 3], available: true, express: true },
  { code: "ES", name: "Spain", base_rate: 15, standard_days: [4, 6], express_days: [2, 3], available: true, express: true },
  { code: "LU", name: "Luxembourg", base_rate: 14, standard_days: [3, 4], express_days: [1, 2], available: true, express: true },
  { code: "GB", name: "United Kingdom", base_rate: 25, standard_days: [5, 8], express_days: null, available: true, express: false },
  { code: "CH", name: "Switzerland", base_rate: 28, standard_days: [5, 8], express_days: null, available: true, express: false },
  { code: "PT", name: "Portugal", available: false, express: false },
  { code: "IT", name: "Italy", available: false, express: false }
];
const caseWeights = { wine: { 3: 4.5, 6: 9, 12: 18 }, champagne: { 3: 5.5, 6: 11, 12: 22 } };
const packaging = { wine: { 3: 2, 6: 3, 12: 6 }, champagne: { 3: 3, 6: 4.5, 12: 9 } };
let selectedRequest = null;
let selectedQuote = null;
let stage = "form";
const money = (value) => new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR" }).format(value);
const round = (value) => Math.round((value + Number.EPSILON) * 100) / 100;
const title = (value) => value.charAt(0).toUpperCase() + value.slice(1);
const customer = () => form.querySelector('input[name="customer_type"]:checked').value;
const today = () => {
  const d = new Date();
  return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, "0"), String(d.getDate()).padStart(2, "0")].join("-");
};
const routeFor = (code) => routes.find((r) => r.code === code);
const localDate = (s) => new Date(s + "T12:00:00");
const formatDate = (s) => localDate(s).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
function datePlusBusinessDays(dateString, days) {
  const date = localDate(dateString);
  let remaining = days;
  while (remaining > 0) {
    date.setDate(date.getDate() + 1);
    if (date.getDay() !== 0 && date.getDay() !== 6) remaining--;
  }
  return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, "0"), String(date.getDate()).padStart(2, "0")].join("-");
}
function arrivalLabel(from, to) {
  if (from === to) return formatDate(from);
  const a = localDate(from), b = localDate(to);
  if (a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth()) return a.getDate() + "–" + formatDate(to);
  return formatDate(from) + " – " + formatDate(to);
}
function getWeight() {
  const count = Number($("case_quantity").value), size = Number($("case_size").value);
  return Number.isInteger(count) && count > 0 ? round(caseWeights[$("product_type").value][size] * count) : 0;
}
function message(id, text = "") {
  $(id).textContent = text;
  $(id).hidden = !text;
}
function refresh() {
  const kind = customer(), weight = getWeight(), route = routeFor($("destination").value);
  const limit = kind === "professional" ? 150 : 60;
  $("company-field").hidden = kind !== "professional";
  $("weight-value").textContent = weight ? weight + " kg" : "—";
  message("weight-error", weight > limit ? "This customer type allows shipments up to " + limit + " kg. Reduce the number of cases." : "");
  const why = !route?.available ? "Destination unavailable." : !route.express ? "Express delivery is unavailable for this destination." : weight > 25 ? "Express is available for shipments up to 25 kg." : "";
  const expressOption = $("delivery_service").querySelector('option[value="express"]');
  expressOption.disabled = Boolean(why);
  if (why && $("delivery_service").value === "express") $("delivery_service").value = "standard";
  $("express-hint").textContent = why;
  $("insurance-field").hidden = !$("insurance").checked;
  $("declared_value").required = $("insurance").checked;
  $("calculate-button").disabled = weight > limit || !route?.available;
  message("form-error");
}
function renderRoutes() {
  $("destination").replaceChildren();
  $("destination-grid").replaceChildren();
  $("coming-soon").replaceChildren();
  routes.forEach((route) => {
    const option = document.createElement("option");
    option.value = route.code;
    option.textContent = route.name + (route.available ? "" : " — Coming soon");
    option.disabled = !route.available;
    $("destination").append(option);
    if (route.available) {
      const card = document.createElement("article");
      card.className = "destination-card";
      const code = document.createElement("span"); code.className = "country-code"; code.textContent = route.code;
      const name = document.createElement("span"); name.className = "country-name"; name.textContent = route.name;
      const service = document.createElement("span"); service.className = "country-service"; service.textContent = route.express ? "Standard & express" : "Standard only";
      card.append(code, name, service); $("destination-grid").append(card);
    } else {
      const item = document.createElement("span"); item.textContent = route.name; $("coming-soon").append(item);
    }
  });
  $("destination").value = "FR";
}
function collectRequest() {
  return {
    customer_type: customer(),
    product_type: $("product_type").value,
    case_size: Number($("case_size").value),
    case_quantity: Number($("case_quantity").value),
    destination: $("destination").value,
    dispatch_date: $("dispatch_date").value,
    delivery_service: $("delivery_service").value,
    insurance: $("insurance").checked,
    declared_value: $("insurance").checked ? Number($("declared_value").value) : null,
    company_name: customer() === "professional" ? $("company_name").value.trim() || null : null
  };
}
function validatePreview(request) {
  const route = routeFor(request.destination);
  if (!route?.available) throw Error("This destination is not currently available.");
  if (!Number.isInteger(request.case_quantity) || request.case_quantity < 1) throw Error("Enter at least one case.");
  const weight = getWeight(), limit = request.customer_type === "professional" ? 150 : 60;
  if (weight > limit) throw Error("Shipment exceeds the weight limit of " + limit + " kg.");
  if (request.delivery_service === "express" && (!route.express || weight > 25)) throw Error("This shipment is not eligible for express delivery.");
  if (!request.dispatch_date || request.dispatch_date < today()) throw Error("Choose a dispatch date today or in the future.");
  if ([0, 6].includes(localDate(request.dispatch_date).getDay())) throw Error("Please choose a weekday for dispatch.");
  if (request.insurance && (!Number.isFinite(request.declared_value) || request.declared_value <= 0 || request.declared_value > 2000)) throw Error("Enter a declared value between €0.01 and €2,000.");
}
function demoQuote(request) {
  validatePreview(request);
  const route = routeFor(request.destination), weight = getWeight();
  const transportation = round(weight * 1.5);
  const packagingCharge = round(packaging[request.product_type][request.case_size] * request.case_quantity);
  const express = request.delivery_service === "express" ? 12 : 0;
  const protection = request.insurance ? round(Math.max(5, request.declared_value * .02)) : 0;
  const discount = request.customer_type === "professional" && weight >= 50 ? round(transportation * .10) : 0;
  const breakdown = { destination_fee: route.base_rate, transportation, packaging: packagingCharge, express, insurance: protection, discount };
  const duration = request.delivery_service === "express" ? route.express_days : route.standard_days;
  return { weight_kg: weight, price_breakdown: breakdown, total_price: round(route.base_rate + transportation + packagingCharge + express + protection - discount), currency: "EUR", estimated_arrival_from: datePlusBusinessDays(request.dispatch_date, duration[0]), estimated_arrival_to: datePlusBusinessDays(request.dispatch_date, duration[1]) };
}
async function requestApi(path, body) {
  const response = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    let detail = data.detail;
    if (Array.isArray(detail)) detail = detail.map((entry) => entry.msg || "Invalid value").join("; ");
    throw Error(typeof detail === "string" ? detail : "Request failed. Please review the shipment and try again.");
  }
  return data;
}
function showStage(next) {
  stage = next;
  ["form", "review", "confirmation"].forEach((name) => {
    $(name + "-screen").hidden = name !== next;
  });
  const sequence = ["form", "review", "confirmation"], index = sequence.indexOf(next);
  document.querySelectorAll("[data-step]").forEach((el) => {
    const stepIndex = sequence.indexOf(el.dataset.step);
    el.classList.toggle("active", stepIndex === index);
    el.classList.toggle("complete", stepIndex < index);
    if (stepIndex === index) el.setAttribute("aria-current", "step");
    else el.removeAttribute("aria-current");
  });
  $("quotation").scrollIntoView({ block: "start" });
  if (next !== "form") $(next + "-heading").focus({ preventScroll: true });
}
function showReview(request, quote) {
  const route = routeFor(request.destination);
  $("review-destination").textContent = route.name;
  $("review-customer").textContent = title(request.customer_type) + " shipment";
  $("review-product").textContent = title(request.product_type);
  $("review-cases").textContent = request.case_quantity + " × " + request.case_size + " bottles";
  $("review-weight").textContent = quote.weight_kg + " kg";
  $("review-service").textContent = title(request.delivery_service);
  $("review-date").textContent = formatDate(request.dispatch_date);
  $("review-arrival").textContent = arrivalLabel(quote.estimated_arrival_from, quote.estimated_arrival_to);
  $("price-lines").replaceChildren();
  const lines = [["Destination fee", "destination_fee"], ["Transportation", "transportation"], ["Packaging", "packaging"], ["Express surcharge", "express"], ["Shipment protection", "insurance"], ["Volume discount", "discount"]];
  lines.forEach(([label, key]) => {
    const value = Number(quote.price_breakdown[key] || 0);
    if (!value && ["express", "insurance", "discount"].includes(key)) return;
    const row = document.createElement("div");
    const dt = document.createElement("dt"); dt.textContent = label;
    const dd = document.createElement("dd"); dd.textContent = money(key === "discount" ? -value : value);
    row.append(dt, dd); $("price-lines").append(row);
  });
  $("review-total").textContent = money(quote.total_price);
  $("customs-note").hidden = !["GB", "CH"].includes(request.destination);
  selectedRequest = request; selectedQuote = quote;
  message("review-error");
  showStage("review");
}
form.addEventListener("input", refresh);
form.addEventListener("change", refresh);
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!form.reportValidity()) return;
  message("form-error");
  const button = $("calculate-button"); button.disabled = true;
  const original = button.textContent; button.textContent = "Calculating…";
  try {
    const request = collectRequest();
    const quote = MODE === "demo" ? demoQuote(request) : await requestApi("/shipping/quote", request);
    showReview(request, quote);
  } catch (error) { message("form-error", error.message || "Unable to calculate quotation."); }
  finally { button.textContent = original; button.disabled = false; }
});
$("edit-quote").addEventListener("click", () => showStage("form"));
$("nav-quote").addEventListener("click", () => { if (stage !== "form") showStage("form"); });
$("submit-quote").addEventListener("click", async () => {
  if (!selectedRequest || !selectedQuote) return;
  const button = $("submit-quote"); button.disabled = true;
  message("review-error");
  try {
    if (MODE === "api") await requestApi("/shipping/request", selectedRequest);
    $("confirmation-total").textContent = money(selectedQuote.total_price);
    showStage("confirmation");
  } catch (error) { message("review-error", error.message || "Unable to submit quotation."); }
  finally { button.disabled = false; }
});
$("new-quote").addEventListener("click", () => {
  form.reset(); $("dispatch_date").value = today(); $("destination").value = "FR";
  selectedRequest = null; selectedQuote = null; refresh(); showStage("form");
});
renderRoutes();
$("dispatch_date").min = today();
$("dispatch_date").value = today();
$("preview-note").hidden = MODE !== "demo";
refresh();
