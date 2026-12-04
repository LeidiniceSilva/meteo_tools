# -*- coding: utf-8 -*-

__author__ = "Leidinice Silva"
__email__ = "leidinicesilva@gmail.com"
__date__ = "March 02, 2026"
__description__ = "This script plot trend heatmap"

import glob
import os
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr
from matplotlib.colors import BoundaryNorm
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
from scipy.stats import linregress

# ==============================================================================
# 1. INDICES AND BASE DIRECTORIES
# ==============================================================================
idx = "pr"  # pr tas
idx_cru = "pre"  # pre tmp
idx_cpc = "precip"
idx_era5 = "tp"  # tp t2m
idx_era5_land = "tp"  # tp t2m
include_cpc = idx == "pr"

obs_dirs = {
    "cru": f"/home/mda_silv/scratch/CORDEX-CORE2/OBS/CRU/{idx_cru}_ts",
    "cpc": f"/home/mda_silv/scratch/CORDEX-CORE2/OBS/CPC/{idx_cpc}_ts",
    "era5": f"/home/mda_silv/scratch/CORDEX-CORE2/OBS/ERA5/{idx_era5}_ts",
    "era5_land": f"/home/mda_silv/scratch/CORDEX-CORE2/OBS/ERA5-Land/{idx_era5_land}_ts",
}

cmip5_dir = f"/home/mda_silv/scratch/CORDEX-CORE2/CMIP5/{idx}_ts"
cmip5_models = {
    "cmip5_m1": "ICHEC-EC-EARTH_r1",
    "cmip5_m2": "MPI-M-MPI-ESM-LR_r1",
    "cmip5_m3": "NCC-NorESM1-M_r1",
}

cmip6_dirs = {
    "cmip6_m1": f"/home/mda_silv/scratch/CORDEX-CORE2/CMIP6/EC-Earth3-Veg/{idx}_ts",
    "cmip6_m2": f"/home/mda_silv/scratch/CORDEX-CORE2/CMIP6/MPI-ESM1-2-HR/{idx}_ts",
    "cmip6_m3": f"/home/mda_silv/scratch/CORDEX-CORE2/CMIP6/NorESM2-MM/{idx}_ts",
}

cordex_core1_base = "/home/mda_silv/scratch/CORDEX-CORE2/CORDEX-CORE"
cordex_core2_base = "/home/mda_silv/scratch/CORDEX-CORE2/CORDEX-CORE2"

rcm4_tags = {
    "rcm4_m1": "MOHC-HadGEM2-ES_r1i1p1_ICTP-RegCM4",
    "rcm4_m2": "MPI-M-MPI-ESM-MR_r1i1p1_ICTP-RegCM4",
    "rcm4_m3": "NCC-NorESM1-M_r1i1p1_ICTP-RegCM4",
    "remo_m1": "NCC-NorESM1-M_r1i1p1_GERICS-REMO2015",
    "remo_m2": "MPI-M-MPI-ESM-LR_r1i1p1_GERICS-REMO2015",
}

# ==============================================================================
# 2. DOMAIN AND CORDEX-CORE 2 STRUCTURE DICTIONARIES
# ==============================================================================
domain_dict = {
    "NAM-22": ["ALA", "ANA", "NWN", "NEN", "CWN", "WSN", "CNA", "CEN", "SEN", "ESN"],
    "CAM-22": ["CAM", "CAR"],
    "SAM-22": ["NWS", "NSA", "SAM", "NES", "SES", "SWS", "SSA"],
    "AFR-22": [
        "NWSH",
        "NCSH",
        "NESH",
        "SWSH",
        "SCSH",
        "SESH",
        "WAF",
        "NCAF",
        "NEAF",
        "SEAF",
        "ARP",
        "SCAF",
        "WSAF",
        "ESAF",
        "MDG",
    ],
    "WAS-22": ["WCA", "SAS"],
    "EAS-22": ["ESB", "RFE", "ECA", "TIB", "EAS"],
    "SEA-22": ["NWSEA", "NESEA", "SSEA"],
    "AUS-22": ["NAU", "CAU", "EAU", "WSAU", "ESAU", "NZE"],
    "EUR-11": ["SMED", "NMED", "NEU", "WCE"],
}

# Central CORDEX-CORE 2 dictionary separated by resolution (12 km and 18 km)
cordex_core2_dict = {
    "12km": {
        "dom_map": {
            "NAM-22": "NAM-12",
            "CAM-22": "CAM-12",
            "SAM-22": "SAM-12",
            "AFR-22": "AFR-12",
            "WAS-22": "WAS-12",
            "EAS-22": "EAS-12",
            "SEA-22": "SEA-12",
            "AUS-22": "AUS-12",
            "EUR-11": "EUR-12",
        },
        "models": [
            # RegCM (EC-Earth3-Veg -> MPI-ESM1-2-HR -> NorESM2-MM)
            {
                "family": "RegCM",
                "gcm": "EC-Earth3-Veg",
                "rcm_tag": "ICTP_RegCM5-0",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_regcm_ecearth",
                "col_label": "RegCM5-EC-Earth3",
            },
            {
                "family": "RegCM",
                "gcm": "MPI-ESM1-2-HR",
                "rcm_tag": "ICTP_RegCM5-0",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_regcm_mpi",
                "col_label": "RegCM5-MPI",
            },
            {
                "family": "RegCM",
                "gcm": "NorESM2-MM",
                "rcm_tag": "ICTP_RegCM5-0",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_regcm_nor",
                "col_label": "RegCM5-Nor",
            },
            # WRF (EC-Earth3-Veg -> MPI-ESM1-2-HR -> NorESM2-MM)
            {
                "family": "WRF",
                "gcm": "EC-Earth3-Veg",
                "rcm_tag": "NCAR_WRF461S-SN",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_wrf_ecearth",
                "col_label": "WRF4-EC-Earth3",
            },
            {
                "family": "WRF",
                "gcm": "EC-Earth3-Veg",
                "rcm_tag": "CYI_WRF461U",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_wrf_ecearth",
                "col_label": "WRF4-EC-Earth3",
                "parent_doms": {"EUR-11"},
            },
            {
                "family": "WRF",
                "gcm": "MPI-ESM1-2-HR",
                "rcm_tag": "NCAR_WRF461S-SN",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_wrf_mpi",
                "col_label": "WRF4-MPI",
            },
            {
                "family": "WRF",
                "gcm": "NorESM2-MM",
                "rcm_tag": "NCAR_WRF461S-SN",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_wrf_nor",
                "col_label": "WRF4-Nor",
            },
            {
                "family": "WRF",
                "gcm": "NorESM2-MM",
                "rcm_tag": "BCCR-UCAN_WRF451Q",
                "subdirs": ["{idx}_ts_AR7", "{idx}_ts"],
                "col_key": "core2_wrf_nor",
                "col_label": "WRF4-Nor",
            },
            # HadREM3 (EC-Earth3-Veg -> MPI-ESM1-2-HR -> NorESM2-MM)
            {
                "family": "HadREM3",
                "gcm": "EC-Earth3-Veg",
                "rcm_tag": "MOHC_HadREM3-GA7-05",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_hadrem3_ecearth",
                "col_label": "HadREM3-EC-Earth3",
            },
            {
                "family": "HadREM3",
                "gcm": "MPI-ESM1-2-HR",
                "rcm_tag": "MOHC_HadREM3-GA7-05",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_hadrem3_mpi",
                "col_label": "HadREM3-MPI",
            },
            {
                "family": "HadREM3",
                "gcm": "NorESM2-MM",
                "rcm_tag": "MOHC_HadREM3-GA7-05",
                "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                "col_key": "core2_hadrem3_nor",
                "col_label": "HadREM3-Nor",
            },
        ],
    },
    "18km": {
        "domains": {
            "AFR-18": {
                "parent_dom": "AFR-22",
                "models": [
                    {
                        "family": "WRF",
                        "gcm": "EC-Earth3-Veg",
                        "rcm_tag": "IFCA_WRF461U",
                        "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                        "col_key": "core2_wrf_ecearth",
                        "col_label": "WRF4-EC-Earth3",
                    },
                ],
            },
            "AUS-18": {
                "parent_dom": "AUS-22",
                "models": [
                    {
                        "family": "WRF",
                        "gcm": "EC-Earth3-Veg",
                        "rcm_tag": "NARCliM2-0-WRF412R3",
                        "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                        "col_key": "core2_wrf_ecearth",
                        "col_label": "WRF4-EC-Earth3",
                    },
                    {
                        "family": "WRF",
                        "gcm": "MPI-ESM1-2-HR",
                        "rcm_tag": "NARCliM2-0-WRF412R3",
                        "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                        "col_key": "core2_wrf_mpi",
                        "col_label": "WRF4-MPI",
                    },
                    {
                        "family": "WRF",
                        "gcm": "NorESM2-MM",
                        "rcm_tag": "NARCliM2-0-WRF412R3",
                        "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                        "col_key": "core2_wrf_nor",
                        "col_label": "WRF4-Nor",
                    },
                ],
            },
            "WAS-18": {
                "parent_dom": "WAS-22",
                "models": [
                    {
                        "family": "WRF",
                        "gcm": "NorESM2-MM",
                        "rcm_tag": "BCCR_WRF461U",
                        "subdirs": ["{idx}_ts", "{idx}_ts_AR7"],
                        "col_key": "core2_wrf_nor",
                        "col_label": "WRF4-Nor",
                    },
                ],
            },
        },
    },
}

ordered_subregs = []
subreg_to_domain = {}
for dom, subregs in domain_dict.items():
  for reg in subregs:
    if reg not in ordered_subregs:
      ordered_subregs.append(reg)
      subreg_to_domain[reg] = dom


# ==============================================================================
# 3. FILE RESOLUTION AND STATISTICS FUNCTIONS
# ==============================================================================
def find_rcm_file(folder, search_pattern):
  pattern = os.path.join(folder, search_pattern)
  matches = sorted(glob.glob(pattern))
  return matches[0] if matches else None


def resolve_obs_path(folder, var_name, subreg):
  return os.path.join(folder, f"{var_name}_{subreg}_ts.nc")


def resolve_rcm4_path(base_dir, idx_str, dom_str, tag_prefix, subreg):
  return find_rcm_file(
      base_dir, f"{idx_str}_{dom_str}_{tag_prefix}*_{subreg}_ts.nc"
  )


def resolve_core2_path(base_dir, idx_str, dom_str, gcm_str, rcm_str, subdirs, subreg):
  rcm_variants = [rcm_str]
  for prefix in ("MOHC_", "GERICS_", "ICTP_", "NCAR_", "CYI_", "BCCR-UCAN_", "BCCR_"):
    if rcm_str.startswith(prefix):
      stripped = rcm_str[len(prefix) :]
      if stripped not in rcm_variants:
        rcm_variants.append(stripped)

  for sub_tmpl in subdirs:
    folder = os.path.join(base_dir, dom_str, sub_tmpl.format(idx=idx_str))
    for rcm_var in rcm_variants:
      patterns = (
          f"{idx_str}_{dom_str}_{gcm_str}*_{rcm_var}*_{subreg}_ts.nc",
          f"{idx_str}_{dom_str}_{gcm_str}*_{rcm_var}_{subreg}_ts.nc",
          f"{idx_str}_{dom_str}_{gcm_str}*_{rcm_var.replace('_', '-')}*_{subreg}_ts.nc",
      )
      for pat in patterns:
        p = find_rcm_file(folder, pat)
        if p is not None:
          return p
  return None


time_coder = xr.coders.CFDatetimeCoder(use_cftime=True)


def _pick_data_var(ds):
  numeric_vars = [
      name
      for name, var in ds.data_vars.items()
      if np.issubdtype(var.dtype, np.number)
      and "bnds" not in name.lower()
      and "bounds" not in name.lower()
      and name.lower() != "time"
  ]
  return numeric_vars[0] if numeric_vars else list(ds.data_vars)[0]


def _subset_years(da, start_year, end_year):
  if "time" not in da.coords or "time" not in da.dims:
    return da
  try:
    sub = da.sel(time=slice(f"{start_year}-01-01", f"{end_year}-12-31"))
    if sub.sizes.get("time", 0) > 0:
      return sub
  except Exception:
    pass

  t_coord = da.coords["time"]
  if hasattr(t_coord, "dt") and hasattr(t_coord.dt, "year"):
    years = np.asarray(t_coord.dt.year.values)
    return da.isel(time=(years >= start_year) & (years <= end_year))

  vals = np.asarray(t_coord.values)
  if np.issubdtype(vals.dtype, np.number):
    return da.isel(time=(vals >= start_year) & (vals <= end_year))
  return da


def get_stats(file_path, start_year=1980, end_year=2014, scale_factor=1.0):
  if file_path is None or not os.path.exists(file_path):
    return np.nan, np.nan, np.nan
  try:
    with xr.open_dataset(file_path, decode_times=time_coder) as ds:
      var_name = _pick_data_var(ds)
      da = ds[var_name].squeeze()

      if not np.issubdtype(da.dtype, np.number):
        return np.nan, np.nan, np.nan

      da = _subset_years(da, start_year, end_year)

      values = np.asarray(da.values, dtype=float) * scale_factor
      if values.size == 0 or not np.any(np.isfinite(values)):
        return np.nan, np.nan, np.nan

      mean_val = float(np.nanmean(values))

      y = values.ravel()
      x = np.arange(len(y), dtype=float)
      valid = np.isfinite(y)

      if np.sum(valid) < 2:
        return mean_val, np.nan, np.nan

      slope, _, _, p_val, _ = linregress(x[valid], y[valid])
      return mean_val, float(slope), float(p_val)

  except Exception as e:
    print(f"Error reading {file_path}: {e}")
    return np.nan, np.nan, np.nan


# ==============================================================================
# 4. COLUMN ORDERING (OBS -> CMIP5 -> CORDEX-CORE1 -> CMIP6 -> CORDEX-CORE2)
# ==============================================================================
family_order = ("RegCM", "WRF", "HadREM3")
gcm_order = ("EC-Earth3-Veg", "MPI-ESM1-2-HR", "NorESM2-MM")

all_core2_entries = []
for m in cordex_core2_dict["12km"]["models"]:
  all_core2_entries.append({
      **m,
      "res_type": "12km",
      "dom_code": None,
      "parent_doms": m.get(
          "parent_doms", set(cordex_core2_dict["12km"]["dom_map"].keys())
      ),
  })

for dom18, cfg18 in cordex_core2_dict["18km"]["domains"].items():
  for m in cfg18["models"]:
    all_core2_entries.append({
        **m,
        "res_type": "18km",
        "dom_code": dom18,
        "parent_doms": {cfg18["parent_dom"]},
    })

core2_columns = []
seen_col_keys = set()
entries_by_col_key = {}

for fam in family_order:
  for gcm in gcm_order:
    for entry in all_core2_entries:
      if entry["family"] == fam and entry["gcm"] == gcm:
        ck = entry["col_key"]
        entries_by_col_key.setdefault(ck, []).append(entry)
        if ck not in seen_col_keys:
          seen_col_keys.add(ck)
          core2_columns.append((ck, entry["col_label"]))

obs_columns = [
    ("cru", "CRU"),
    *( [("cpc", "CPC")] if include_cpc else [] ),
    ("era5", "ERA5"),
    ("era5_land", "ERA5-Land"),
]

cmip5_columns = [
    ("cmip5_m1", "EC-Earth"),
    ("cmip5_m2", "MPI-ESM-MR"),
    ("cmip5_m3", "NorESM1-M"),
]

core1_columns = [
    ("rcm4_m1", "RegCM4-HadGEM2-ES"),
    ("rcm4_m2", "RegCM4-MPI"),
    ("rcm4_m3", "RegCM4-Nor"),
    ("remo_m1", "REMO2015-Nor"),
    ("remo_m2", "REMO2015-MPI"),
]

cmip6_columns = [
    ("cmip6_m1", "EC-Earth3-Veg"),
    ("cmip6_m2", "MPI-ESM1-2-HR"),
    ("cmip6_m3", "NorESM2-MM"),
]

group_specs = [
    ("OBS", obs_columns),
    ("CMIP5", cmip5_columns),
    ("CORDEX-\nCORE-\nCMIP5", core1_columns),
    ("CMIP6", cmip6_columns),
    ("CORDEX-\nCORE-\nCMIP6", core2_columns),
]

columns = [item for _, grp in group_specs for item in grp]

group_spans = []
family_divs = []
cursor = 0
for grp_name, grp in group_specs:
  n_grp = len(grp)
  if n_grp > 0:
    group_spans.append((grp_name, cursor, cursor + n_grp))
    cursor += n_grp
    if cursor < len(columns):
      family_divs.append(cursor)

col_keys = [k for k, _ in columns]
cols = [l for _, l in columns]
n_cols = len(columns)

# ==============================================================================
# 5. DATA EXTRACTION
# ==============================================================================
scale_factor = 365.0 if idx == "pr" else 1.0
stats = {k: {"mean": [], "trend": [], "pval": []} for k in col_keys}
nan3 = (np.nan, np.nan, np.nan)


def store(key, result):
  m, t, p = result
  stats[key]["mean"].append(m)
  stats[key]["trend"].append(t)
  stats[key]["pval"].append(p)


def resolve_core2_for_subreg(ck, parent_dom, reg):
  for entry in entries_by_col_key.get(ck, []):
    if parent_dom not in entry["parent_doms"]:
      continue
    if entry["res_type"] == "12km":
      dom_code = cordex_core2_dict["12km"]["dom_map"].get(parent_dom)
    else:
      dom_code = entry["dom_code"]
    if not dom_code:
      continue
    p = resolve_core2_path(
        cordex_core2_base,
        idx,
        dom_code,
        entry["gcm"],
        entry["rcm_tag"],
        entry["subdirs"],
        reg,
    )
    if p is not None and os.path.exists(p):
      return p
  return None


matched_core2_files = {ck: 0 for ck, _ in core2_columns}

for reg in ordered_subregs:
  dom = subreg_to_domain[reg]

  # OBS
  store("cru", get_stats(resolve_obs_path(obs_dirs["cru"], idx_cru, reg), scale_factor=scale_factor))
  if include_cpc:
    store("cpc", get_stats(resolve_obs_path(obs_dirs["cpc"], idx_cpc, reg), scale_factor=scale_factor))
  store("era5", get_stats(resolve_obs_path(obs_dirs["era5"], idx_era5, reg), scale_factor=scale_factor))
  store("era5_land", get_stats(resolve_obs_path(obs_dirs["era5_land"], idx_era5_land, reg), scale_factor=scale_factor))

  # CMIP5
  for key, m_tag in cmip5_models.items():
    store(key, get_stats(os.path.join(cmip5_dir, f"{idx}_{m_tag}_{reg}_ts.nc"), scale_factor=scale_factor))

  # CORDEX-CORE 1
  core1_dir = os.path.join(cordex_core1_base, dom, f"{idx}_ts")
  for key, tag in rcm4_tags.items():
    store(key, get_stats(resolve_rcm4_path(core1_dir, idx, dom, tag, reg), scale_factor=scale_factor))

  # CMIP6
  for key, m_dir in cmip6_dirs.items():
    store(key, get_stats(os.path.join(m_dir, f"{idx}_{reg}_ts.nc"), scale_factor=scale_factor))

  # CORDEX-CORE 2
  for ck, _ in core2_columns:
    p = resolve_core2_for_subreg(ck, dom, reg)
    if p:
      matched_core2_files[ck] += 1
      res = get_stats(p, scale_factor=scale_factor)
      if np.isnan(res[0]):
        print(f"[WARN] File matched but returned NaN for idx={idx}, col={ck}, reg={reg}: {p}")
      store(ck, res)
    else:
      store(ck, nan3)

print(f"=== CORDEX-CORE 2 matched file counts (idx={idx}) ===")
for ck, lbl in core2_columns:
  print(f"  {lbl:20s} ({ck}): {matched_core2_files[ck]} subregions")

# ==============================================================================
# 6. HEATMAP PLOT
# ==============================================================================
means_matrix = np.column_stack([stats[k]["mean"] for k in col_keys])
trends_matrix = np.column_stack([stats[k]["trend"] for k in col_keys])
pvals_matrix = np.column_stack([stats[k]["pval"] for k in col_keys])

n_domains = len(ordered_subregs)
alpha = 0.05

if idx == "pr":
  levels_mean = np.linspace(0, 8 * 365, 21)
  levels_trend = np.linspace(-0.05 * 365, 0.05 * 365, 21)
  cmap_mean = plt.colormaps["Blues"].resampled(len(levels_mean) - 1)
  cmap_trend = plt.colormaps["BrBG"].resampled(len(levels_trend) - 1)
  mean_label = "Mean (mm/yr)"
  trend_label = "Trend"
else:
  levels_mean = np.linspace(-5, 30, 21)
  levels_trend = np.linspace(-0.08, 0.08, 21)
  cmap_mean = plt.colormaps["Reds"].resampled(len(levels_mean) - 1)
  cmap_trend = plt.colormaps["bwr"].resampled(len(levels_trend) - 1)
  mean_label = "Mean (degC)"
  trend_label = "Trend"

norm_mean = BoundaryNorm(levels_mean, ncolors=cmap_mean.N, clip=True)
norm_trend = BoundaryNorm(levels_trend, ncolors=cmap_trend.N, clip=True)

fig, ax = plt.subplots(figsize=(23, 14))
ax.set_facecolor("white")
pad = 0.08

for row in range(n_domains):
  for col in range(n_cols):
    m_val = means_matrix[row, col]
    t_val = trends_matrix[row, col]
    p_val = pvals_matrix[row, col]

    x_min, x_max = col + pad, col + 1 - pad
    y_min, y_max = row + pad, row + 1 - pad

    if not np.isnan(m_val):
      p1 = Path([(x_min, y_min), (x_max, y_min), (x_min, y_max), (x_min, y_min)])
      patch1 = PathPatch(p1, facecolor=cmap_mean(norm_mean(m_val)), edgecolor="none")
      ax.add_patch(patch1)

    if not np.isnan(t_val):
      p2 = Path([(x_max, y_min), (x_max, y_max), (x_min, y_max), (x_max, y_min)])
      patch2 = PathPatch(p2, facecolor=cmap_trend(norm_trend(t_val)), edgecolor="none")
      ax.add_patch(patch2)

      if not np.isnan(p_val) and p_val < alpha:
        x_dot = (2 * x_max + x_min) / 3
        y_dot = (y_min + 2 * y_max) / 3
        ax.plot(
            x_dot,
            y_dot,
            marker="o",
            color="black",
            markersize=3,
            linestyle="none",
            zorder=3,
        )

for x_div in family_divs:
  ax.axvline(x_div, color="black", linewidth=1.5, zorder=4)

# Upper category titles (in axis coordinates because y-axis is inverted)
xaxis_trans = ax.get_xaxis_transform()
for grp_name, x_start, x_end in group_spans:
  x_mid = 0.5 * (x_start + x_end)
  ax.text(
      x_mid,
      1.02,
      grp_name,
      transform=xaxis_trans,
      ha="center",
      va="bottom",
      fontsize=12,
      fontweight="bold",
      color="black",
  )

ax.set_aspect("equal")
ax.set_xlim(0, n_cols)
ax.set_ylim(0, n_domains)
ax.set_xticks(np.arange(n_cols) + 0.5)
ax.set_xticklabels(cols, fontsize=10, rotation=30, ha="right")
ax.set_yticks(np.arange(n_domains) + 0.5)
ax.set_yticklabels(ordered_subregs, fontsize=10)
ax.invert_yaxis()

for spine in ax.spines.values():
  spine.set_visible(False)

sm_mean = plt.cm.ScalarMappable(cmap=cmap_mean, norm=norm_mean)
sm_trend = plt.cm.ScalarMappable(cmap=cmap_trend, norm=norm_trend)

cax_mean = inset_axes(
    ax,
    width="4%",
    height="42%",
    loc="upper right",
    bbox_to_anchor=(0.22, 0.0, 1.0, 1.0),
    bbox_transform=ax.transAxes,
)
cbar_mean = plt.colorbar(
    sm_mean, cax=cax_mean, orientation="vertical", ticks=levels_mean
)
cbar_mean.set_label(mean_label, fontsize=10)

cax_trend = inset_axes(
    ax,
    width="4%",
    height="42%",
    loc="lower right",
    bbox_to_anchor=(0.22, 0.0, 1.0, 1.0),
    bbox_transform=ax.transAxes,
)
cbar_trend = plt.colorbar(
    sm_trend, cax=cax_trend, orientation="vertical", ticks=levels_trend
)
cbar_trend.set_label(trend_label, fontsize=10)

out_dir = "/home/mda_silv/scratch/CORDEX-CORE2/figs"
os.makedirs(out_dir, exist_ok=True)
plt.savefig(
    f"{out_dir}/{idx}_CORDEX-CORE2_heatmap_AR7.png",
    dpi=300,
    bbox_inches="tight",
)
plt.show()
