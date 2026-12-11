"""
threat_index.py  --  METEO 473 Group 8: Winter Weather Impact Index (WWII)

Loads the SAVED GFS case (no downloading), calculates the WWII (0-100) at every
forecast hour, and saves one index map per hour as website/images/threat_XXX.png.

Run from the group project directory:   python threat_index.py
"""
from pathlib import Path
import numpy as np
import xarray as xr
import matplotlib
matplotlib.use("Agg")                     # draw to files only (no pop-up windows)
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# ---------------- Configuration ----------------
DATA_FILE = Path("data/primary_event.nc")    # MS1 case: GFS 0.25 deg, init 2026-01-25 00 UTC
OUTPUT_DIR = Path("website/images")          # the website reads its maps from here
LEAD_DIM = "step"
EXTENT = [-90, -70, 35, 48]                  # Ohio Valley / Northeast (same as MS2 maps)


# ---------------- Index function (same as MS2) ----------------
def calculate_index(snow_in, frz, temp_f, wind_kt):
    """Winter Weather Impact Index (0-100) from four same-shape NumPy arrays."""
    snow_c = np.zeros_like(snow_in, dtype=float)
    mask = (snow_in >= 0.6) & (snow_in < 6.0)
    snow_c[mask] = (snow_in[mask] - 0.6) / (6.0 - 0.6)
    snow_c[snow_in >= 6.0] = 1.0

    ice_c = np.zeros_like(frz, dtype=float)
    ice_c[frz >= 0.5] = 1.0

    temp_c = np.zeros_like(temp_f, dtype=float)
    mask = (temp_f > 15) & (temp_f <= 32)
    temp_c[mask] = (32 - temp_f[mask]) / (32 - 15)
    temp_c[temp_f <= 15] = 1.0

    wind_c = np.zeros_like(wind_kt, dtype=float)
    mask = (wind_kt >= 10) & (wind_kt < 35)
    wind_c[mask] = (wind_kt[mask] - 10) / (35 - 10)
    wind_c[wind_kt >= 35] = 1.0
    wind_c[temp_f > 32] = 0.0

    P = snow_c.copy()
    mask = ice_c > snow_c
    P[mask] = ice_c[mask]
    C = 0.5 * temp_c + 0.5 * wind_c

    combined = 0.65 * P + 0.35 * C + 0.3 * P * C
    combined[combined > 1] = 1.0
    return combined * 100


def get_inputs(ds, lead):
    """Convert the saved GFS fields at one lead into the units calculate_index expects."""
    now = ds.isel({LEAD_DIM: lead})
    prev = ds.isel({LEAD_DIM: max(lead - 1, 0)})      # previous lead, for new snow over 6 h
    temp_f = (now["t2m"].values - 273.15) * 9 / 5 + 32
    wind_kt = np.sqrt(now["u10"].values ** 2 + now["v10"].values ** 2) * 1.94384
    new_swe = now["sdwe"].values - prev["sdwe"].values
    new_swe[new_swe < 0] = 0
    snow_in = new_swe / 25.4 * 10
    frz = np.nan_to_num(now["cfrzr"].values)
    return snow_in, frz, temp_f, wind_kt


# ---------------- Map style (fixed for every hour) ----------------
WWII_LEVELS = [0, 1, 25, 50, 75, 100]
WWII_CMAP = mcolors.ListedColormap(["#ffffff", "#c6dbef", "#fdd49e", "#fc8d59", "#b30000"])
WWII_NORM = mcolors.BoundaryNorm(WWII_LEVELS, WWII_CMAP.N)
CATEGORY_TICKS = [0.5, 13, 37.5, 62.5, 87.5]
CATEGORY_NAMES = ["None", "Minor\n1-25", "Moderate\n26-50", "High\n51-75", "Extreme\n76-100"]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ds = xr.open_dataset(DATA_FILE)

    lons = np.where(ds.longitude.values > 180, ds.longitude.values - 360, ds.longitude.values)
    lats = ds.latitude.values
    init_str = str(ds.time.values)[:13].replace("T", " ") + "Z"

    n_leads = ds.sizes[LEAD_DIM]
    for lead in range(n_leads):
        # Real forecast hour from the file (not the loop counter)
        fxx = int(ds[LEAD_DIM].values[lead] / np.timedelta64(1, "h"))
        valid_str = str(ds.valid_time.values[lead])[:13].replace("T", " ") + "Z"

        snow_in, frz, temp_f, wind_kt = get_inputs(ds, lead)
        wwii = calculate_index(snow_in, frz, temp_f, wind_kt)

        fig, ax = plt.subplots(figsize=(10, 7), subplot_kw={"projection": ccrs.PlateCarree()})
        ax.set_extent(EXTENT, crs=ccrs.PlateCarree())
        cs = ax.contourf(lons, lats, wwii, levels=WWII_LEVELS, cmap=WWII_CMAP,
                         norm=WWII_NORM, transform=ccrs.PlateCarree())
        ax.add_feature(cfeature.COASTLINE, linewidth=0.7)
        ax.add_feature(cfeature.STATES, linewidth=0.5, edgecolor="gray")
        ax.add_feature(cfeature.BORDERS, linewidth=0.7)

        cbar = plt.colorbar(cs, ax=ax, orientation="horizontal", pad=0.05, shrink=0.85,
                            ticks=CATEGORY_TICKS)
        cbar.ax.set_xticklabels(CATEGORY_NAMES)
        cbar.set_label("Winter Weather Impact Index (0-100)")

        ax.set_title("Winter Weather Impact Index", loc="left", fontsize=13, fontweight="bold")
        ax.set_title(f"GFS 0.25° | Init {init_str}\nValid {valid_str} (F{fxx:03d})",
                     loc="right", fontsize=9)

        out_file = OUTPUT_DIR / f"threat_{fxx:03d}.png"
        fig.savefig(out_file, dpi=110, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved {out_file}   max WWII = {wwii.max():5.1f}")

    ds.close()
    print(f"Done: {n_leads} images in {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
