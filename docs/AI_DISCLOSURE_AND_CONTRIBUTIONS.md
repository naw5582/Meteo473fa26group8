# MS3: individual contributions and AI-use disclosure

**Group / index:** Group 8, Winter Weather Impact Index (WWII)

**Member 1: Cheyanne Williams (GitHub: cfw5666)**

- **Files, sections and tasks I directly contributed:**
  - Generated all 41 forecast-hour index maps (`website/images/threat_000.png` to `threat_240.png`) by running `scripts/threat_index.py` on the saved MS1 case (`data/primary_event.nc`, GFS 0.25°, init 00 UTC 25 Jan 2026).
  - Customized and published the website: `website/index.html` (title, audience, archived-case notice, map key, "What this storm shows", Methods, limitations, About) and `website/script.js` (all 41 forecast hours, valid-time labels, captions, alt text, missing-image message).
  - Ran all website tests and wrote `docs/ACCESSIBILITY_TESTING.md`.
  - Organized the repository through the GitHub web interface: added `scripts/`, `website/`, `docs/`, `notebooks/`, and `.gitignore`; moved the MS1/MS2 notebooks into `notebooks/`; replaced the older root `threat_index.py` with `scripts/threat_index.py`.
  - MS2 sections 1–3 (index design, `calculate_index` function and checks, six multi-panel figures), which the website's index is based on.
  - Excellence additions: wrote and ran `scripts/extra_maps.py` (three-case comparison maps and Ohio/Pennsylvania statistics, plus the f012–f036 peak-index map), and added five website features: an index-vs-observed comparison with the NOHRSC snowfall map, a Play/Pause button, a "What's driving the index" dropdown of index-plus-inputs panels, an on-page image viewer with a Close button, and a three-case evaluation section with a results table.
  - Final review: corrected the README team table so each member's row lists only their own work, and fixed the table formatting of Nolan's Firefox test rows and the placeholders and typos in his disclosure entries without changing their content.
- **How I tested the parts I worked on:**
  - Confirmed 41 `threat_*.png` files exist (`ls website/images | grep threat | wc -l` → 41).
  - Checked first, middle, and last frames (f000, f120, f240): the page heading matched the init/valid time printed on each map.
  - Keyboard-only navigation, phone-size layout (Chrome DevTools, iPhone 12 Pro), alt text via Inspect, nav links, and page title.
  - Missing-image test: temporarily renamed `threat_120.png`; confirmed a 404 at the direct URL and the red error message on the page (first attempt failed because Chrome showed a cached copy; repeated successfully in an Incognito window), then restored the file.
  - Compared the index maps at f018 and f024 with observed NOHRSC 24-hour snowfall ending 12 UTC 26 Jan 2026.
  - Tested the finished site in Safari and with the VoiceOver screen reader (headings, control labels, slider announcements, map descriptions), and confirmed enlarged images close with the Close button, Esc, or clicking outside.
- **One specific choice I made and why:** The repository previously held a different version of `threat_index.py` that reduced the wind contribution where no precipitation was falling. I chose to publish the version that matches the MS2 `calculate_index` function, because that is the version that produced the website maps and that the website's Methods section describes. Keeping the published script, maps, and description consistent is what makes the results reproducible. The earlier version remains in the repository's commit history.
- **AI tools used:** Claude (Anthropic).
- **Example prompts, generated output and where incorporated:**
  - Asked for a step-by-step plan for MS3 and for a script that loads the saved NetCDF, runs our index function at every forecast hour, and saves one map per hour.
  - Gave Claude my nine test results; it wrote them up as `docs/ACCESSIBILITY_TESTING.md`.
  - Claude explained how to run a basic VoiceOver check
- **Corrections / tests of AI output and what I learned:**
  - Claude's first "What this storm shows" paragraph said the index peaked over northern Ohio and western Pennsylvania. When I checked the actual f018 map, the extreme band was farther south (southern Ohio, Kentucky, West Virginia, central/southern Pennsylvania). Comparing f018 and f024 with the NOHRSC observed snowfall map, we rewrote the paragraph to describe where the index agreed with observations (Pennsylvania, New Jersey, New York City, southern New England) and where it did not (an under-forecast in northeastern Ohio; possible icing or false alarm farther south). I learned that AI-written descriptions of results have to be checked against the real maps and observations.
  - The missing-image test first appeared to fail. Investigating showed it was browser caching, not a code error, which taught me to test in a fresh (Incognito/no-cache) browser.
  - I can explain how the slider position is mapped to the real forecast hour and filename (position 3 → f018 → `threat_018.png`), and how the valid time is calculated from the initialization time.
  - The December 2022 "high-impact" blizzard scored lower than our primary storm over Ohio/Pennsylvania (average 33.7 vs 67.6). Instead of adjusting the formula to force the expected result, I documented it as a missed threat: the index is driven by falling precipitation, so a flash freeze with strong winds and modest snow stays "moderate." I also checked the comparison maps visually before any website text described them, and when the JupyterHub editor showed an outdated copy of `index.html`, I confirmed the real file with `wc -l` in the terminal instead of saving over it.
  - When I tested the enlarged images, clicking one left the website with no way back. The first fix (opening images in a new tab) still had no visible close button, so I asked for an on-page viewer with a Close button, and tested that it closes three ways before keeping it.

**Member 2: Nolan Wallace (GitHub: naw5582)**
- Files, sections and tasks I directly contributed: I decided to set up the GitHub for our group along with contributing the fixed threat_index.py files along with MS1–MS3 file contributions.
- How I tested the parts I worked on: I decided to log out of this browser and go into an incognito browser instead like you said in class. I then verified WWII outputs across distinct synoptic regimes (blizzard vs. dry/mild cases) to confirm expected scaling between 0 and 100, checked that per-lead PNG outputs rendered cleanly with consistent color bars and file naming for the frontend, and tested threat_index.py offline on my phone and private browser without interactive plotting (plt.show()) or live Herbie downloads. Also ran cross-browser and mobile-viewport UI checks on the live PSU web viewer.
- One specific choice I made and why: (not provided)
- AI tools used (or "none"): Google Gemini help along with Claude (Anthropic).
- Nolan's note: I used Gemini and Claude as a debugging and coding assistant to troubleshoot Python errors, optimize the per-lead PNG export loop, and adapt our notebook analysis into an offline script. All meteorological index thresholds, case-study validations, and final code commits were reviewed and verified by me.
- Example prompts, generated output and where incorporated: image help for the pages on the website.
- I used Gemini and Claude as a debugging and coding assistant to troubleshoot Python errors, optimize the per-lead PNG export loop, and adapt our notebook analysis into an offline script. All meteorological index thresholds, case-study validations, and final code commits were reviewed and verified by me.

**Group statement:** The group repository was created by Nolan Wallace, and both members committed through their own GitHub accounts using the web interface. For MS3, Cheyanne Williams generated the 41 forecast-hour maps, added `scripts/threat_index.py` and `scripts/extra_maps.py`, customized the website and added its comparison, playback, and case-evaluation features, tested it in Chrome, Safari, and VoiceOver, wrote the testing record, organized the repository, and made the final corrections to the shared documents before submission. Nolan Wallace tested the website in Firefox. Each member's description of their own work and AI use is in their section above, and the repository's commit history records who authored each file and change.
