"use strict";
// Winter Weather Impact Index (WWII) viewer - METEO 473 Group 8
// Every forecast hour produced by threat_index.py: F000 to F240 every 6 h (41 images).
const hours = Array.from({ length: 41 }, (_, i) => i * 6);

// Model initialization time of the archived case: GFS 0.25 deg, 00 UTC 25 January 2026
const INIT_UTC = Date.UTC(2026, 0, 25, 0);   // months are 0-based in JavaScript (0 = January)
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

const slider = document.getElementById("lead-slider");
const image = document.getElementById("plot");
const hourLabel = document.getElementById("hour-label");
const caption = document.getElementById("plot-caption");
const error = document.getElementById("load-error");
const prev = document.getElementById("prev");
const next = document.getElementById("next");

// Valid time = initialization time + forecast hour, written like "12 UTC 26 Jan 2026"
function validTimeText(hour) {
  const d = new Date(INIT_UTC + hour * 3600 * 1000);
  const hh = String(d.getUTCHours()).padStart(2, "0");
  return `${hh} UTC ${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

function updateFrame(index) {
  const position = Math.max(0, Math.min(hours.length - 1, Number(index)));
  const hour = hours[position];                         // slider position -> real forecast hour
  const code = `f${String(hour).padStart(3, "0")}`;
  const valid = validTimeText(hour);
  const filename = `images/threat_${String(hour).padStart(3, "0")}.png`;

  slider.value = String(position);
  slider.setAttribute("aria-valuetext", `${code}, valid ${valid}`);
  hourLabel.textContent = `Forecast hour ${code} · valid ${valid}`;
  error.hidden = true;
  image.src = filename;
  image.alt = `Map of the Winter Weather Impact Index over the Ohio Valley and northeastern United States, ` +
    `GFS forecast hour ${code}, valid ${valid}. Shading shows the impact category at each location: ` +
    `white = none, light blue = minor (1-25), tan = moderate (26-50), orange = high (51-75), ` +
    `dark red = extreme (76-100).`;
  caption.textContent = `GFS 0.25°, initialized 00 UTC 25 Jan 2026 · ${code}, valid ${valid}. ` +
    `Archived historical forecast for the 24-26 January 2026 winter storm (not a live product). ` +
    `Orange and red areas mark where heavy snow, freezing rain, cold, and wind combine into the greatest disruption.`;
  prev.disabled = position === 0;
  next.disabled = position === hours.length - 1;
}

slider.max = String(hours.length - 1);
slider.addEventListener("input", () => updateFrame(slider.value));
prev.addEventListener("click", () => updateFrame(Number(slider.value) - 1));
next.addEventListener("click", () => updateFrame(Number(slider.value) + 1));
image.addEventListener("error", () => {
  error.textContent = `The map for this hour could not be loaded (${image.getAttribute("src")}). ` +
    `Check that the file exists in the website's images folder.`;
  error.hidden = false;
});
updateFrame(0);
