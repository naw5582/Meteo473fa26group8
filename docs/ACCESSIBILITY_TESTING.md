# Accessibility and website QA record

**Website URL:** https://www.meteo.psu.edu/meteo473/fa26/group8/

**Tested:** 11 December 2026, Google Chrome (desktop) and Chrome DevTools device mode (iPhone 12 Pro viewport)

| Test | Result and evidence | Changes made |
|---|---|---|
| Tab through page, buttons and slider; use keyboard arrow keys | **Pass.** Tab moves in order through the skip link, nav links (Results, Methods, About), Previous, the slider, and Next. Left/right arrow keys on the focused slider change the forecast hour; Enter activates Previous/Next. | None needed. |
| Resize to phone screen; verify no horizontal scrolling or text clipping | **Pass.** In DevTools device mode (iPhone 12 Pro), the page fits the screen width with no sideways scrolling; the map scales down, and the Previous/Next buttons move below the slider. | None needed (responsive layout from the course stylesheet). |
| Confirm readable contrast and visible keyboard focus | **Pass.** Dark text on a light background throughout; a thick orange outline clearly marks whichever control has keyboard focus. | None needed. |
| Every image has meaningful text alternative and accurate caption | **Pass.** Checked with Inspect: each map's `alt` text names the index, region, forecast hour, valid time, and what each color category means, and it updates as the slider moves. The caption gives model, initialization, valid time, and that the case is archived. When an image was hidden (missing-PNG test), the browser displayed the alt text in its place. | Replaced the template's placeholder alt text and caption with descriptions generated for every forecast hour in `script.js`. |
| Every control has visible label, and forecast hour updates | **Pass.** The slider has a visible label "Forecast hour (f000–f240)"; the heading above the map updates on every slider/button change (e.g. "Forecast hour f018 · valid 18 UTC 25 Jan 2026"). | Added the valid time to the hour label. |
| Verify beginning, middle and final forecast hours map to correct PNGs | **Pass.** f000 → `threat_000.png` (valid 00 UTC 25 Jan 2026); f120 → `threat_120.png` (valid 00 UTC 30 Jan 2026); f240 → `threat_240.png` (valid 00 UTC 4 Feb 2026). In each case, the page heading matched the init/valid time printed on the map itself. | Expanded the `hours` array from the template's 6 placeholder hours to all 41 (0–240 every 6 h). |
| Simulate missing PNG: visible error; no silently broken map | **Pass (on second attempt).** Temporarily renamed `threat_120.png`. Direct URL returned 404 Not Found, and the page showed a red message: "The map for this hour could not be loaded (images/threat_120.png)…". **Note:** the first attempt showed no error because Chrome displayed a cached copy of the map; repeating the test in an Incognito window (no cache) produced the error. File restored afterward. | Error message now names the missing file. |
| Confirm historical vs operational/live labeling is accurate | **Pass.** The page states it is an archived GFS forecast (init 00 UTC 25 Jan 2026) and not a live or operational product, in the highlighted note, every caption, and the footer. | Replaced the template's "Demo only" warning with an archived-case notice. |
| Check semantic headings, page title, links, descriptive methods | **Pass.** Browser tab title: "Winter Weather Impact Index (WWII) · METEO 473 Group 8". One `h1`, `h2` section headings, `h3` subheadings. Results, Methods, and About nav links each jump to the correct section. Methods section explains inputs, thresholds, formula, and limitations. | Added a Methods nav link and section. |
| Play/Pause button and Drivers dropdown work by keyboard | **Pass.** Tab to Play; Enter starts playback (button changes to "⏸ Pause", `aria-pressed="true"`) and Enter again pauses. Playback stops at f240, and any other control pauses it. The "Choose a forecast hour" dropdown has a visible label and changes the figure with the arrow keys. | Added a Play/Pause button and a labeled dropdown for the index-plus-inputs panels. |
| New comparison images have text alternatives; small figures can be enlarged | **Pass.** Each comparison map, the NOHRSC map, and each panel figure has alt text describing what it shows; selecting any of them opens it full size. Nav links wrap on a phone screen (no sideways scrolling). | Added detailed alt text, full-size links, and a wrapping nav bar. |

Nolan: | Firefox: slider, Previous/Next, and Play/Pause through all 41 hours (f000–f240) | *Pass (Firefox, tested by Nolan Wallace, [12/10/26]).* All 41 frames load and play in order; colors look slightly different from Chrome. | None needed. |
| Firefox: “Choose a forecast hour” dropdown (f006–f048) | *Pass (Firefox).* Each of the six 5-panel figures loads when selected. | None needed. |
| Firefox: enlarge a map and close the pop-up viewer | *Pass (Firefox).* Maps open in the on-page viewer and close with “✕ Close.” Safari was not tested. | None needed. |
| Firefox: phone-width window (under 480 px) | *Pass (Firefox).* Layout, slider, buttons, and maps scale down and stay usable with no sideways scrolling. | None needed. |

Nolan: I Only had Firefox for the most part. Couldn't access much safari unless I was on a friend's computer.

**Known limitations:** Testing used Chrome only (not Safari, Firefox, or a screen reader). Map colors are also explained in text (legend list and alt text) so color is not the only cue, but the PNG maps themselves are not readable by screen readers beyond their alt text.

Use W3C WCAG 2.2 to check accessibility; this short test log alone does not certify full compliance.

Reference: https://www.w3.org/TR/WCAG22/
