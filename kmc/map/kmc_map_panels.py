"""Compare the GST-225 periodic 32-cube CA and KMC end-of-hold seed maps.

plot_map_comparison(ca_trials, kmc_trials, out_dir) accepts dataframes or CSV
paths and returns the two PNG paths. The archived CA trials define the common
temperature, hold-time and seed grids. KMC checkpoints outside this grid are
ignored. Fractions are measured against the entire simulation volume.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Patch
from matplotlib.ticker import NullLocator
import numpy as np
import pandas as pd

PROTOCOLS = ("isothermal", "ramp_hold")
NAMES = {"isothermal": "Isothermal", "ramp_hold": "Ramp + hold"}
CELL = ["protocol", "target_K", "hold_s"]
SEED_KEY = [*CELL, "seed"]
MEAN = LinearSegmentedColormap.from_list("gst_cubic", [
    "#F2F7FA", "#A7D2E4", "#76ACDF", "#518DDD", "#203888"])
SPREAD = LinearSegmentedColormap.from_list("gst_seed_sd", [
    "#FFF9EF", "#F5D7A3", "#F3A361", "#E66D50", "#A53B32"])


def _table(source, method):
    data = source.copy() if isinstance(source, pd.DataFrame) else pd.read_csv(source)
    if "method" in data:
        data = data[data["method"] == method]
    for field, expected in (("n_xy", 32), ("n_z", 32), ("M", 600), ("alpha_A", 1)):
        if field in data and not np.allclose(data[field], expected):
            raise ValueError(f"{method}: inconsistent {field}")
    ramp = data.protocol == "ramp_hold"
    if "start_K" in data and not np.allclose(data.loc[ramp, "start_K"], 300):
        raise ValueError(f"{method}: expected 300 K ramp start")
    if "heating_K_s" in data and not np.allclose(data.loc[ramp, "heating_K_s"], .6):
        raise ValueError(f"{method}: expected 0.6 K/s ramp")
    if method == "CA" and "face_cfl" in data and not np.allclose(data.face_cfl, .01625):
        raise ValueError("Use the native CA reference at face CFL 0.01625")
    if not data.protocol.isin(PROTOCOLS).all():
        raise ValueError(f"{method}: unknown protocol")
    data = data[[*SEED_KEY, "X_B"]].copy()
    if data.isna().any().any() or not np.isfinite(data[["target_K","hold_s","seed","X_B"]]).all().all():
        raise ValueError(f"{method}: missing or nonfinite trial value")
    if not data.X_B.between(-1e-10, 1+1e-10).all():
        raise ValueError(f"{method}: X_B must be a volume fraction between zero and one")
    return data


def _snap(data, column, coordinates):
    # A CSV round-trip may place a checkpoint a few ULPs from its original.
    dist = np.abs(data[column].to_numpy()[:, None] - coordinates)
    closest = coordinates[np.argmin(dist, axis=1)]
    mask = np.isclose(data[column], closest, rtol=2e-12, atol=1e-10)
    out = data.loc[mask].copy()
    out[column] = closest[mask]
    return out


def map_statistics(ca_trials, kmc_trials):
    """Return exact native-point seed counts, means and sample SDs (percentage points)."""
    ca = _table(ca_trials, "CA")
    ca = ca[ca.hold_s.between(1, 86400)]
    kmc = _table(kmc_trials, "KMC")
    temperatures, times, seeds = [np.sort(ca[c].unique()) for c in ("target_K", "hold_s", "seed")]
    if min(len(temperatures), len(times), len(seeds)) < 2:
        raise ValueError("The CA reference needs multiple temperatures, hold times and seeds")
    index = pd.MultiIndex.from_product([PROTOCOLS, temperatures, times], names=CELL)
    kmc = _snap(_snap(kmc, "target_K", temperatures), "hold_s", times)
    if not kmc.seed.isin(seeds).all():
        raise ValueError("KMC and CA must use the same reference seeds")
    stats = pd.DataFrame(index=index)
    for method, data in (("CA", ca), ("KMC", kmc)):
        if data.duplicated(SEED_KEY).any():
            raise ValueError(f"{method}: duplicated seed in one native cell")
        group = data.groupby(CELL).X_B
        count = group.count().reindex(index, fill_value=0)
        complete = count == len(seeds)
        if method == "CA" and not complete.all():
            raise ValueError("CA reference is missing a seed or grid cell")
        stats[f"{method}_n"] = count
        stats[f"{method}_mean_pct"] = (100*group.mean()).where(complete)
        stats[f"{method}_sd_pp"] = (100*group.std(ddof=1)).where(complete)
    stats["KMC_minus_CA_pp"] = stats.KMC_mean_pct - stats.CA_mean_pct
    return stats


def _field(ax, panel, temperatures, holds, cmap, norm):
    # Sequential linear interpolation on the native grid preserves NaN
    # intervals. Isolated simulated coordinates remain visible during a sweep.
    y = np.log10(holds)
    xx = np.unique(np.r_[np.linspace(temperatures[0], temperatures[-1], 625), temperatures])
    yy = np.unique(np.r_[np.linspace(y[0], y[-1], 407), y])
    along_x = np.array([np.interp(xx, temperatures, row) for row in panel])
    dense = np.column_stack([np.interp(yy, y, row) for row in along_x.T])
    ax.pcolormesh(xx, 10**yy, dense, norm=norm, cmap=cmap, shading="nearest", rasterized=True)
    if np.isnan(panel).any():
        iy, ix = np.where(np.isfinite(panel))
        ax.scatter(temperatures[ix], holds[iy], c=panel[iy, ix], cmap=cmap,
                   norm=norm, marker="s", s=5, edgecolor="none")
    ax.set_facecolor("#d9dcdf")
    ax.set_yscale("log")
    ax.set(xlim=(temperatures[0], temperatures[-1]), ylim=(holds[0], holds[-1]))
    time_ticks = [1, 10, 60, 600, 3600, 86400]
    labels = ["1 s", "10 s", "1 min", "10 min", "1 h", "24 h"]
    pairs = [(t,label) for t,label in zip(time_ticks, labels) if holds[0] <= t <= holds[-1]]
    if pairs:
        ax.set_yticks(*zip(*pairs))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.tick_params(labelsize=9)
    for spine in ax.spines.values():
        spine.set_linewidth(.6)
        spine.set_color("#677785")


def plot_map_comparison(ca_trials, kmc_trials, out_dir):
    """Save same-axis end-of-hold mean/difference and sample SD figures. No simulation."""
    stats = map_statistics(ca_trials, kmc_trials)
    target = stats.index.unique("target_K").to_numpy(dtype=float)
    holds = stats.index.unique("hold_s").to_numpy(dtype=float)
    residual = stats.KMC_minus_CA_pp.dropna()
    difference_max = max(10., 10*np.ceil(residual.abs().max()/10)) if len(residual) else 100.
    sd_max = max(10., 10*np.ceil(stats[["CA_sd_pp", "KMC_sd_pp"]].max().max()/10))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = {}
    panels = [
        ("means", ["CA_mean_pct","KMC_mean_pct","KMC_minus_CA_pp"],
         ["CA","KMC","KMC − CA"], [MEAN, MEAN, plt.get_cmap("RdBu_r")],
         [Normalize(0,100), Normalize(0,100), Normalize(-difference_max,difference_max)]),
        ("seed_sd", ["CA_sd_pp","KMC_sd_pp"], ["CA","KMC"], [SPREAD,SPREAD],
         [Normalize(0,sd_max), Normalize(0,sd_max)])]
    for key, columns, titles, colors, norms in panels:
        ncol = len(columns)
        fig = plt.figure(figsize=(3.8*ncol+.7,6.5), layout="constrained")
        grid = fig.add_gridspec(3,ncol,height_ratios=(11,11,.6),hspace=.11,wspace=.05)
        for i, protocol in enumerate(PROTOCOLS):
            native = stats.xs(protocol, level="protocol")
            for j, field in enumerate(columns):
                ax = fig.add_subplot(grid[i,j])
                panel = native[field].unstack(level="target_K").reindex(index=holds, columns=target)
                _field(ax,panel.to_numpy(),target,holds,colors[j],norms[j])
                if not i:
                    ax.set_title(titles[j], fontweight="semibold")
                    ax.tick_params(labelbottom=False)
                else:
                    ax.set_xlabel("Target temperature (K)")
                if not j:
                    ax.set_ylabel(f"{NAMES[protocol]}\nHold time", labelpad=5)
                else:
                    ax.tick_params(labelleft=False)
        units = ([(slice(0,2),0,"Mean cubic fraction (%)"),(2,2,"KMC − CA (percentage points)")]
                 if key == "means" else [(slice(None),0,"Seed SD of cubic fraction (percentage points)")])
        for span, col, label in units:
            bar = fig.colorbar(ScalarMappable(norm=norms[col], cmap=colors[col]),
                               cax=fig.add_subplot(grid[2,span]), orientation="horizontal")
            bar.set_label(label)
            bar.outline.set_visible(False)
        if stats.KMC_mean_pct.isna().any():
            fig.legend(handles=[Patch(facecolor="#d9dcdf", label="Incomplete seed set")],
                       loc="outside upper right", frameon=False, fontsize=9)
        paths[key] = out / f"gst225_kmc_ca_map_{key}.png"
        fig.savefig(paths[key], dpi=195, facecolor="white", bbox_inches="tight")
        plt.close(fig)
    return paths
