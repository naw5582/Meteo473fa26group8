"""
extra_maps.py  --  METEO 473 Group 8: comparison maps for the website

Uses calculate_index() and the map style from threat_index.py (same folder) to make:
  1. Peak WWII over f012-f036 for the primary case (same window as the NOHRSC
     24-h snowfall ending 12 UTC 26 Jan 2026), for the index-vs-observed comparison.
  2. Peak WWII over the first 72 h (f000-f072) for the primary, high-impact, and
     low-impact cases, plus summary numbers over Ohio + Pennsylvania.

Saved data only (no downloading).   Run:  python extra_maps.py
"""
from pathlib import Path
import numpy as np
import xarray as xr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

from threat_index import (calculate_index, get_inputs, LEAD_DIM, EXTENT, OUTPUT_DIR,
                          WWII_LEVELS, WWII_CMAP, WWII_NORM, CATEGORY_TICKS, CATEGORY_NAMES)

CASES = {
    "primary": ("data/primary_event.nc",          "Primary case: 24-26 Jan 2026 storm"),
    "high":    ("data/high_event_2022122300.nc",  "High-impact case: Dec 2022 Christmas blizzard"),
    "low":     ("data/low_event_2024020700.nc",   "Low-impact case: early Feb 2024 quiet period"),
}
# Ohio + Pennsylvania box for summary numbers (0-360 longitudes)
BOX_LAT = (39.0, 42.5)
BOX_LON = (275.0, 285.0)


def time_text(value):
    return str(value)[:13].replace("T", " ") + "Z"


def peak_wwii(ds, first, last):
    """Highest WWII at each grid point over leads first..last (inclusive)."""
    peak = None
    for lead in range(first, last + 1):
        wwii = calculate_index(*get_inputs(ds, lead))
        peak = wwii if peak is None else np.maximum(peak, wwii)
    return peak


def plot_map(field, lons, lats, left_title, right_title, out_file):
    fig, ax = plt.subplots(figsize=(10, 7), subplot_kw={"projection": ccrs.PlateCarree()})
    ax.set_extent(EXTENT, crs=ccrs.PlateCarree())
    cs = ax.contourf(lons, lats, field, levels=WWII_LEVELS, cmap=WWII_CMAP,
                     norm=WWII_NORM, transform=ccrs.PlateCarree())
    ax.add_feature(cfeature.COASTLINE, linewidth=0.7)
    ax.add_feature(cfeature.STATES, linewidth=0.5, edgecolor="gray")
    ax.add_feature(cfeature.BORDERS, linewidth=0.7)
    cbar = plt.colorbar(cs, ax=ax, orientation="horizontal", pad=0.05, shrink=0.85,
                        ticks=CATEGORY_TICKS)
    cbar.ax.set_xticklabels(CATEGORY_NAMES)
    cbar.set_label("Highest Winter Weather Impact Index in the period (0-100)")
    ax.set_title(left_title, loc="left", fontsize=12, fontweight="bold")
    ax.set_title(right_title, loc="right", fontsize=9)
    fig.savefig(out_file, dpi=110, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {out_file}")


def box_stats(field, ds):
    lat2d, lon2d = np.meshgrid(ds.latitude.values, ds.longitude.values, indexing="ij")
    inside = ((lat2d >= BOX_LAT[0]) & (lat2d <= BOX_LAT[1]) &
              (lon2d >= BOX_LON[0]) & (lon2d <= BOX_LON[1]))
    vals = field[inside]
    return vals.max(), vals.mean(), (vals >= 50).mean() * 100, (vals >= 75).mean() * 100


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = {}
    for key, (path, label) in CASES.items():
        ds = xr.open_dataset(path)
        lons = np.where(ds.longitude.values > 180, ds.longitude.values - 360, ds.longitude.values)
        lats = ds.latitude.values
        init = time_text(ds.time.values)
        last72 = int(np.argmin(np.abs(ds[LEAD_DIM].values / np.timedelta64(1, "h") - 72)))

        # Peak over the first 72 h (f000-f072) for every case
        peak72 = peak_wwii(ds, 0, last72)
        plot_map(peak72, lons, lats, label,
                 f"GFS 0.25° | Init {init}\nPeak WWII over f000-f072 "
                 f"(to {time_text(ds.valid_time.values[last72])})",
                 OUTPUT_DIR / f"case_{key}_peak_f000-f072.png")
        results[key] = (label, init) + box_stats(peak72, ds)

        # Primary case only: same window as the NOHRSC 24-h snowfall map (f012-f036)
        if key == "primary":
            peak_window = peak_wwii(ds, 2, 6)
            plot_map(peak_window, lons, lats, "Peak WWII, f012-f036",
                     f"GFS 0.25° | Init {init}\n"
                     f"{time_text(ds.valid_time.values[2])} to {time_text(ds.valid_time.values[6])}",
                     OUTPUT_DIR / "primary_peak_f012-f036.png")
        ds.close()

    print("\nOhio + Pennsylvania box (39-42.5N, 85-75W), peak WWII over first 72 h:")
    print(f"{'Case':48s}{'Init':>16s}{'Max':>7s}{'Mean':>7s}{'%>=50':>8s}{'%>=75':>8s}")
    for key, (label, init, mx, mean, p50, p75) in results.items():
        print(f"{label:48s}{init:>16s}{mx:7.1f}{mean:7.1f}{p50:8.1f}{p75:8.1f}")


if __name__ == "__main__":
    main()
