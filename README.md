# Winter Weather Impact Index (WWII) — Meteo 473, Group 8

**Live website:** https://www.meteo.psu.edu/meteo473/fa26/group8/

**Repository:** https://github.com/naw5582/Meteo473fa26group8

## Team

| Group member | Role and specific contributions |
|---|---|
| Cheyanne Williams (cfw5666) | MS2 index design, `calculate_index` function, checks, and multi-panel figures (sections 1–3); MS3 map generation for all 41 forecast hours, website customization (`index.html`, `script.js`), excellence additions (index-vs-observed comparison, Play/Pause, index-plus-inputs panels, on-page image viewer, and the three-case comparison with `scripts/extra_maps.py`), website testing in Chrome, Safari, and VoiceOver (`docs/ACCESSIBILITY_TESTING.md`), and repository organization |
| Nolan Wallace (naw5582) | MS1 Herbie data acquisition and NetCDF export, MS1 maps and observation products; created this repository; earlier version of `threat_index.py` with a reduced wind contribution in dry conditions (in commit history); MS3 Firefox and phone-width testing of the website (`docs/ACCESSIBILITY_TESTING.md`) and review of index outputs across the three cases. |

Full details, including AI use, are in `docs/AI_DISCLOSURE_AND_CONTRIBUTIONS.md`.

## Purpose and audience

Standard snowfall forecasts say how much snow will fall, but not how much it will disrupt daily life. **School district administrators, emergency managers, and public-works crews** have to make time-sensitive decisions, like closing schools early or deciding when to send out salt trucks, often before dawn and without meteorology training.

The WWII answers one question for them: **how disruptive will winter weather be at each place and time?** It combines four GFS model fields into a single score from **0 (no winter impact)** to **100 (every hazard at or beyond its worst threshold at once)**.

## Method

- **Model / dataset:** GFS 0.25° (`pgrb2.0p25`), run initialized **00 UTC 25 January 2026**, forecast hours **F000–F240 every 6 h** (41 times). Archived historical case for the 24–26 January 2026 winter storm. Domain saved: 20–55°N, 230–295°E; maps show the Ohio Valley and Northeast (35–48°N, 90–70°W).
- **Variables and units:**

| Input | GFS field | Units used | Contribution = 0 | Contribution = 1 |
|---|---|---|---|---|
| New snow in 6 h | change in `sdwe` (WEASD:surface) | inches of snow (10:1 ratio) | < 0.6 in | ≥ 6 in (≈1 in/hr) |
| Freezing rain | `cfrzr` (CFRZR:surface, instantaneous) | yes/no | not occurring | occurring |
| 2-m temperature | `t2m` (TMP:2 m) | °F | > 32 °F | ≤ 15 °F |
| 10-m wind speed | √(u² + v²) from `u10`, `v10` | knots | < 10 kt (or any wind when T > 32 °F) | ≥ 35 kt |

  Each input rises linearly between its two thresholds, so fields with different units are never added directly.

- **Index function:** `calculate_index()` in `scripts/threat_index.py`:
  - P = larger of (snow, freezing rain) — precipitation hazard
  - C = 0.5 × temperature + 0.5 × wind — cold/wind amplifier
  - **WWII = 100 × min(1, 0.65 P + 0.35 C + 0.3 P·C)**

  Precipitation carries the most weight because falling snow and ice are what close schools and roads. Snow and freezing rain share that weight through the larger of the two, so a pure ice storm scores as seriously as a heavy snowstorm. The P·C term adds up to 30 points only when heavy precipitation and strong cold/wind occur together (blizzards, flash freezes).

- **Scale interpretation:** 0 = none; 1–25 = minor; 26–50 = moderate (delays possible); 51–75 = high (closures likely); 76–100 = extreme (near-blizzard or ice plus snow).
- **Limitations:** fixed 10:1 snow-to-liquid ratio; freezing rain is a yes/no snapshot every 6 h (no ice amount, possible false alarms along the rain/snow line); snow that falls and melts within 6 h is missed; lake-effect bands smaller than the 0.25° grid may be missed; local road treatment, plow capacity, and time of day are not included; forecast skill drops at longer lead times. The index is a decision aid, not a closure order.

## Results

All maps are **historical** (archived 25 Jan 2026 GFS run), not live forecasts.

- **High end:** By f024 (valid 00 UTC 26 Jan 2026), extreme values (76–100) cover New York City, Long Island, northern New Jersey, and southern New England, with high values across Pennsylvania and southern New York. Observed NOHRSC 24-hour snowfall ending 12 UTC 26 Jan 2026 shows 12–24 inches around New York City and southern New England and 6–12 inches across most of Pennsylvania and New York, so the index's highest impacts line up with the heaviest observed snow.
- **Disagreements:** Northeastern Ohio received 6–12 inches but stays mostly moderate in the index (likely under-forecast). Kentucky, southern Ohio, West Virginia, and Virginia show extreme index values where observed snowfall was mostly under 2–6 inches; because the index also counts freezing rain, these areas may reflect icing rather than a false alarm.
- **Low end:** After the storm (for example f090, valid 18 UTC 28 Jan 2026), the index is minor (1–25) almost everywhere, from lingering cold only, with no new snow or freezing rain.
- **Index vs. observed:** the website shows the peak index over f012–f036 side by side with the NOHRSC 24-hour snowfall for the same window (`website/images/primary_peak_f012-f036.png`, `website/images/nohrsc_24h_ending_2026012612Z.png`).

### Three contrasting cases

The same function was applied to two other archived GFS runs. Highest WWII during the first 72 hours, over Ohio + Pennsylvania (39–42.5°N, 85–75°W), from `scripts/extra_maps.py`:

| Case | GFS init | Max | Average | % area ≥ 50 (High+) | % area ≥ 75 (Extreme) |
|---|---|---|---|---|---|
| Low: early Feb 2024 quiet period | 00 UTC 7 Feb 2024 | 65.0 | 2.9 | 0.3% | 0.0% |
| Primary: 24–26 Jan 2026 storm | 00 UTC 25 Jan 2026 | 100.0 | 67.6 | 76.4% | 43.4% |
| High: Dec 2022 Christmas blizzard | 00 UTC 23 Dec 2022 | 88.9 | 33.7 | 10.2% | 0.3% |

- **Low case behaves as expected:** minor or none almost everywhere (one small high spot in central Pennsylvania, a likely brief model signal and possible small false alarm).
- **Primary case is high, as expected:** three-quarters of Ohio/Pennsylvania reach High or worse, consistent with the 6–12+ inches observed.
- **Blizzard is a missed threat in Ohio/Pennsylvania:** the index finds the lake-effect snowbelts (highest values at the eastern ends of Lakes Erie and Ontario, where Buffalo received over 4 feet), but most of Ohio/Pennsylvania is only moderate despite a flash freeze, 40–60 mph gusts, and whiteouts. Snow totals there were modest, and the index gives 65% of its weight to falling precipitation.
- **Planned improvements:** use wind gusts, add a flash-freeze term (wet roads followed by a rapid drop below freezing), and use a temperature-dependent snow-to-liquid ratio.

## How to reproduce

1. **Environment:** the course conda environment (`meteo473`, Python 3.13) on the Penn State Meteorology JupyterHub, with `xarray`, `numpy`, `matplotlib`, `cartopy`, `herbie-data`, `cfgrib`, and `netCDF4`.
2. **Get the data** (about 25 MB after cropping; **not** stored in this repository). Run once from the project folder:

   ```python
   from pathlib import Path
   import numpy as np, xarray as xr
   from herbie import Herbie, FastHerbie

   RUN, LEADS = "2026-01-25 00:00", list(range(0, 241, 6))
   FH = FastHerbie([RUN], model="gfs", product="pgrb2.0p25", fxx=LEADS, save_dir="data/grib_cache")
   parts = [FH.xarray(s, remove_grib=False) for s in
            [":TMP:2 m above ground:", ":UGRD:10 m above ground:",
             ":VGRD:10 m above ground:", ":WEASD:surface:"]]
   ds = xr.merge(parts, compat="override").sel(latitude=slice(55, 20), longitude=slice(230, 295)).load()

   frames = []                                   # freezing rain, instantaneous message only
   for fxx in LEADS:
       try:
           H = Herbie(RUN, model="gfs", product="pgrb2.0p25", fxx=fxx, save_dir="data/grib_cache")
           one = H.xarray(r":CFRZR:surface:\d+ hour fcst", remove_grib=False)["cfrzr"]
           frames.append(one.sel(latitude=ds.latitude, longitude=ds.longitude).values)
       except Exception:                         # F000 has no precipitation-type fields
           frames.append(np.zeros((ds.sizes["latitude"], ds.sizes["longitude"])))
   ds["cfrzr"] = (("step", "latitude", "longitude"), np.array(frames, dtype="float32"))
   ds.drop_vars("gribfile_projection", errors="ignore").to_netcdf("data/primary_event.nc")
   ```

3. **Make the maps** (no downloading; reads `data/primary_event.nc`):

   ```bash
   python scripts/threat_index.py
   ```
   Run from the project folder (or copy the script there). It saves `website/images/threat_000.png` … `threat_240.png` (41 files).
4. **Make the comparison maps** (optional; needs the two contrast cases saved as `data/high_event_2022122300.nc` and `data/low_event_2024020700.nc`, downloaded the same way with `RUN = "2022-12-23 00:00"` and `"2024-02-07 00:00"`):

   ```bash
   python scripts/extra_maps.py
   ```
   Saves the three case maps and `primary_peak_f012-f036.png` to `website/images/` and prints the Ohio/Pennsylvania summary table.
5. **View the site:** open `website/index.html` in a browser, or place the `website/` folder in a web directory. `script.js` maps slider position → forecast hour → filename (position 3 → f018 → `threat_018.png`).

## Repository organization

| Path | Purpose |
|---|---|
| `website/` | `index.html`, `styles.css`, `script.js`; `images/` holds the 41 forecast-hour maps, comparison maps, NOHRSC observed snowfall, and the six index-plus-inputs panels |
| `scripts/` | `threat_index.py`: index function and the 41 forecast-hour maps; `extra_maps.py`: three-case comparison and index-vs-observed maps |
| `notebooks/` | MS1 and MS2 notebooks (data acquisition, index development, testing) |
| `docs/` | `ACCESSIBILITY_TESTING.md` (website tests) and `AI_DISCLOSURE_AND_CONTRIBUTIONS.md` |
| `data/` | Local model files only; ignored by GitHub (see `.gitignore`) |

## Collaboration and AI use

- See `docs/AI_DISCLOSURE_AND_CONTRIBUTIONS.md` for individual responsibilities, tests performed, and use of AI tools.
- Each member contributed through their own GitHub account using the repository web interface; see the [commit history](https://github.com/naw5582/Meteo473fa26group8/commits/main).

## Data and attribution

GFS forecast data: NOAA/NCEP, via the NOAA Open Data Dissemination program on AWS, accessed with [Herbie](https://herbie.readthedocs.io/). Observed snowfall: NOAA/NWS National Operational Hydrologic Remote Sensing Center (NOHRSC), image via the Penn State Department of Meteorology and Atmospheric Science. December 2022 storm details: NWS Cleveland event summary. Website structure adapted from the Meteo 473 MS3 classroom starter.

## License

GNU General Public License v3.0 (see `LICENSE`). Applies to the original code in this repository; data and the classroom starter remain under their original terms.
