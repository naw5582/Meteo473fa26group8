from pathlib import Path
import numpy as np
import xarray as xr
import matplotlib
matplotlib.use("Agg")  # Headless backend for terminal / cron execution
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# 1. Configuration & Paths
DATA_FILE = Path("data/primary_event.nc")
OUTPUT_DIR = Path("website/images")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
assert DATA_FILE.is_file(), f"Saved case not found: {DATA_FILE}"

LEAD_DIM = "step"
EXTENT = [-90, -70, 35, 48]

# Fixed color scale matching WWII impact tiers (None, Minor, Moderate, High, Extreme)
WWII_LEVELS = [0, 1, 25, 50, 75, 100]
WWII_CMAP = mcolors.ListedColormap(["#ffffff", "#c6dbef", "#fdd49e", "#fc8d59", "#b30000"])
WWII_NORM = mcolors.BoundaryNorm(WWII_LEVELS, WWII_CMAP.N)


# 2. Scientific Index Function (Validated & Revised v2)
def calculate_index(snow_in, frz, temp_f, wind_kt):
    """Calculate Winter Weather Impact Index (0-100) from four same-shape NumPy arrays."""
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

    P = np.maximum(snow_c, ice_c)
    # Reduce wind contribution on dry grid points (P == 0) to prevent dry-cold false alarms
    wind_c[P == 0] *= 0.30

    C = 0.5 * temp_c + 0.5 * wind_c
    combined = np.clip(0.65 * P + 0.35 * C + 0.30 * P * C, 0.0, 1.0)
    return combined * 100.0


# 3. Map Plotting Function
def create_index_map(ds, lead_idx, lons, lats, init_str, output_file):
    """Extract inputs for one forecast step, compute WWII, and save a Cartopy PNG."""
    now = ds.isel({LEAD_DIM: lead_idx})
    prev = ds.isel({LEAD_DIM: max(lead_idx - 1, 0)})

    temp_f = (now["t2m"].values - 273.15) * 9.0 / 5.0 + 32.0
    wind_kt = np.sqrt(now["u10"].values**2 + now["v10"].values**2) * 1.94384
    new_swe = now["sdwe"].values - prev["sdwe"].values
    new_swe[new_swe < 0] = 0.0
    snow_in = new_swe / 25.4 * 10.0
    frz = now["cfrzr"].values if "cfrzr" in now else np.zeros_like(temp_f)

    wwii = calculate_index(snow_in, frz, temp_f, wind_kt)

    fxx = int(ds[LEAD_DIM].values[lead_idx] / np.timedelta64(1, "h"))
    valid_str = str(ds.valid_time.values[lead_idx])[:13].replace("T", " ") + "Z"

    fig, ax = plt.subplots(figsize=(8.5, 6.0), subplot_kw={"projection": ccrs.PlateCarree()})
    ax.set_extent(EXTENT, crs=ccrs.PlateCarree())

    cs = ax.contourf(
        lons, lats, wwii,
        levels=WWII_LEVELS, cmap=WWII_CMAP, norm=WWII_NORM,
        transform=ccrs.PlateCarree()
    )
    ax.add_feature(cfeature.COASTLINE, linewidth=0.7)
    ax.add_feature(cfeature.STATES, linewidth=0.5, edgecolor="gray")
    ax.add_feature(cfeature.BORDERS, linewidth=0.7)

    cbar = plt.colorbar(cs, ax=ax, orientation="horizontal", pad=0.05, shrink=0.85)
    cbar.set_ticks([0, 1, 25, 50, 75, 100])
    cbar.set_label("Winter Weather Impact Index (0–100: None | Minor | Moderate | High | Extreme)", fontweight="bold")

    ax.set_title(
        f"Winter Weather Impact Index (WWII)\nGFS 0.25° | Init: {init_str} | Valid: {valid_str} (F{fxx:03d})",
        fontsize=11, fontweight="bold"
    )

    fig.savefig(output_file, dpi=150, bbox_inches="tight")
    plt.close(fig)


# 4. Main Execution Loop Across All Forecast Steps
def main():
    with xr.open_dataset(DATA_FILE) as ds:
        lons = np.where(ds.longitude.values > 180, ds.longitude.values - 360, ds.longitude.values)
        lats = ds.latitude.values
        init_str = str(ds.time.values)[:13].replace("T", " ") + "Z"

        for i in range(ds.sizes[LEAD_DIM]):
            hour = int(ds[LEAD_DIM].values[i] / np.timedelta64(1, "h"))
            out_file = OUTPUT_DIR / f"threat_{hour:03d}.png"
            create_index_map(ds, i, lons, lats, init_str, out_file)
            print(f"Saved {out_file}")


if __name__ == "__main__":
    main()







#Reflection:In our initial version of the Winter Weather Impact Index, wind speed contributed equally whenever temperatures were at or below 32 °F, which caused dry cold days to falsely trigger Moderate (≥ 25) alerts despite bare action. After testing across our primary January 2026 storm, the December 2022 blizzard, and the dry February 2024 case, we revised the formula to scale down the wind contribution by 70% when no active snow or freezing rain is occurring (P == 0), eliminating dry-cold false alarms while preserving peak 75–100 scores during active storms. On our 0–100 scale, 0 indicates no winter threat, 1–24 (Minor) reflects routine sub-freezing cold or light flurries, 25–49 (Moderate) signals plowable snow or slick roads warranting 2-hour school delays that you see on the television screens at news stations, then there's 50–74 (High) indicates heavy snow, freezing rain, or hazardous wind chills likely requiring cancellations, and 75–100 (Extreme) represents severe storm or blizzard conditions with widespread road closures. With development time, we would incorporate cumulative snowpack depth on the ground to better capture post-storm drifting, replace the fixed 10:1 snow-to-liquid ratio with a temperature-dependent ratio, and automate a cron pipeline to pull live GFS runs for real-time website updates.