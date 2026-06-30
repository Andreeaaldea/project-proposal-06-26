#!/usr/bin/env python3
"""
Figure 6 - Feasibility of the developmental project.

Eight panels across the three calculators (Results 2.5):

  Top row  - resolution / "what can we see"
    A  resolution vs expansion factor (operating point 16x)
    B  structure x expansion heatmap (resolved / marginal / unresolved)
    C  minimum magnification to resolve each structure (at 16x)
    D  feasibility frontier: resolution & imaging cost vs expansion

  Bottom row - throughput & time / "can we do it"
    E  per-sample imaging time + data, multiplex vs morphology
    F  per-sample protocol breakdown (148 h, immunolabelling bottleneck)
    G  staggered-pipeline project duration vs parallel capacity
    H  key outcomes summary

Panel E uses the imaging-throughput calculator outputs the user generated for
their own specs. Panels A-D, F, G are recomputed from the same formulae as the
notebooks, at the user's operating point (16x expansion; 148 h protocol).

Run:  python3 figure6_feasibility.py
Out:  figure6_feasibility.png  and  figure6_feasibility.pdf
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

HERE = Path(__file__).parent
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.ticker import MultipleLocator
from matplotlib.patches import Rectangle, Patch

# --------------------------------------------------------------------------
# Shared style + constants
# --------------------------------------------------------------------------
plt.rcParams.update({
    "font.size": 9,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 110,
})

C_MULTI = "#2c6fbb"     # multiplexed panel (20x obj)
C_MORPH = "#e08214"     # morphology       (40x obj)
C_RES   = "#1b7837"     # resolution
C_FLOOR = "#c0392b"     # LICONN distortion floor
C_COST  = "#6a3d9a"     # imaging cost / timeline
GREY    = "#555555"

NA, LAM = 1.0, 488.0    # objective NA, emission wavelength (nm)
FLOOR = 20.0            # LICONN effective-resolution floor (nm)
EXP = 16               # the user's expansion factor (single round)
PXCAM_NM = 6.5 * 1000   # camera pixel size (nm)
R_GEL = LAM / (2.0 * NA)

# Representative RA target structures (true pre-expansion size, nm)
TARGETS = [
    ("Synaptic cleft", 20),
    ("Cx36 punctum", 30),
    ("AMPAR / PSD", 80),
    ("Spine neck", 120),
    ("Spine head", 400),
    ("Thin shaft", 500),
    ("Axon bouton", 800),
]

def eff_res(N):
    """Optical effective biological resolution (nm)."""
    return R_GEL / N

def achievable(N):
    """Achievable resolution = optical, bounded by the distortion floor."""
    return np.maximum(eff_res(N), FLOOR)

def verdict_code(d, N):
    """2 resolved, 1 marginal, 0 unresolved (using achievable resolution)."""
    e = d / achievable(N)
    return 2 if e >= 3 else (1 if e >= 1 else 0)

def min_mag(d, N):
    """Minimum total magnification to resolve a structure of size d (nm)."""
    feat_gel = max(N * d / 3.0, R_GEL)
    return PXCAM_NM / (feat_gel / 2.3)


# ==========================================================================
# Per-sample imaging outputs (read from the throughput calculator screenshots)
# 16x expansion, 2400 px, 6.5 um, lpm 1.07, 20x/40x obj, z-step 0.61/0.31 um,
# overlap 0.1, exposure 20.1 ms, parallel 4, spectral 4, targets 4.
# Times in days, data in TB; sample = bilateral RA cube-root edge.
# ==========================================================================
ANIMALS = 6
PER_SAMPLE = {
    "25 dph": dict(mult_d=8.64/24, morph_d=2.83, comb_d=3.19,
                   mult_tb=39.07, morph_tb=306.13, comb_tb=345.19),
    "50 dph": dict(mult_d=20.34/24, morph_d=6.71, comb_d=7.55,
                   mult_tb=92.04, morph_tb=724.44, comb_tb=816.48),
    "70 dph": dict(mult_d=19.42/24, morph_d=6.40, comb_d=7.21,
                   mult_tb=87.86, morph_tb=691.53, comb_tb=779.39),
    "90 dph": dict(mult_d=16.86/24, morph_d=5.53, comb_d=6.24,
                   mult_tb=76.27, morph_tb=597.76, comb_tb=674.04),
}
TOT_DAYS = sum(v["comb_d"] for v in PER_SAMPLE.values()) * ANIMALS     # ~145
TOT_PB = sum(v["comb_tb"] for v in PER_SAMPLE.values()) * ANIMALS / 1e3  # ~15.7
MORPH_DAYS = sum(v["morph_d"] for v in PER_SAMPLE.values()) * ANIMALS

# Per-sample protocol stages (h) from the timeline calculator (user's edits)
STAGES = [
    ("Perfusion / fixation", 24.0),
    ("Slicing", 1.0),
    ("Epoxide treatment", 5.0),
    ("Clearing (iDISCO)", 28.0),
    ("First expandable gel", 7.5),
    ("Disruption / expansion", 13.0),
    ("Stabilising gel", 12.0),
    ("Immunolabelling", 29.0),
    ("Second expandable gel", 13.5),
    ("Pan-protein labelling", 15.0),
]
PER_SAMPLE_H = sum(h for _, h in STAGES)   # 148
BOTTLENECK_H = max(h for _, h in STAGES)   # 29 (immunolabelling)
N_SAMPLES = 24


# ==========================================================================
# Panels
# ==========================================================================
def panel_A(ax):
    N = np.linspace(4, 24, 400)

    # LICONN parameters: Rayleigh criterion, NA 1.15, λ 520 nm
    # 0.61 × 520 / 1.15 ≈ 276 nm pre-expansion Rayleigh limit
    NA_L, LAM_L = 1.15, 520.0
    R_L = 0.61 * LAM_L / NA_L          # ~276 nm

    res = R_L / N                       # resolution declines monotonically; no floor

    # Practical ceiling band: hydrogel instability + signal dilution limit ~16×
    ax.axvspan(EXP, 24, color=GREY, alpha=0.08, zorder=0,
               label="practical ceiling\n(hydrogel stability & signal dilution)")

    ax.plot(N, res, color=C_RES, lw=2.4,
            label="diffraction-limited resolution / expansion factor")

    # Operating point at 16×
    res_16 = R_L / EXP   # ~17.25 nm; LICONN rounds to ~20 nm
    ax.scatter([EXP], [res_16], s=65, color=C_RES, zorder=5,
               edgecolor="white", lw=1.3)
    ax.annotate(f"{EXP}× → ~20 nm (LICONN)",
                xy=(EXP, res_16), xytext=(EXP - 1.5, res_16 + 16),
                fontsize=8, fontweight="bold", ha="right", va="bottom",
                arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))

    ax.legend(loc="upper right", fontsize=7.5, frameon=False)
    ax.set_xlim(4, 24); ax.set_ylim(0, 70)
    ax.xaxis.set_major_locator(MultipleLocator(4))
    ax.set_xlabel("Expansion factor (×)")
    ax.set_ylabel("Effective lateral resolution (nm)")
    ax.set_title("A   Resolution vs expansion", loc="left")



def panel_B(ax):
    Ns = list(range(4, 25, 2))
    mat = np.array([[verdict_code(d, N) for N in Ns] for _, d in TARGETS])
    cmap = ListedColormap(["#d98880", "#f6d08a", "#a9dfbf"])  # un / marg / res
    norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5], cmap.N)
    ax.imshow(mat, aspect="auto", cmap=cmap, norm=norm)
    sym = {0: "·", 1: "M", 2: "R"}
    for i in range(len(TARGETS)):
        for j in range(len(Ns)):
            ax.text(j, i, sym[mat[i, j]], ha="center", va="center",
                    fontsize=7, color="#333333")
    ax.set_xticks(range(len(Ns))); ax.set_xticklabels(Ns, fontsize=7.5)
    ax.set_yticks(range(len(TARGETS)))
    ax.set_yticklabels([f"{n} ({d})" for n, d in TARGETS], fontsize=7.5)
    # highlight the 16x column
    j16 = Ns.index(EXP)
    ax.add_patch(Rectangle((j16 - 0.5, -0.5), 1, len(TARGETS),
                           fill=False, ec="black", lw=2))
    ax.set_xlabel("Expansion factor (x)")
    ax.set_title("B   What resolves, by expansion", loc="left")
    ax.legend(handles=[Patch(fc="#a9dfbf", label="resolved (shape)"),
                       Patch(fc="#f6d08a", label="marginal (detect)"),
                       Patch(fc="#d98880", label="unresolved")],
              loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3,
              fontsize=7, frameon=False, handlelength=1.1)


def panel_C(ax):
    items = sorted(((n, d) for n, d in TARGETS), key=lambda nd: min_mag(nd[1], EXP))
    names = [n for n, _ in items]
    mags = [min_mag(d, EXP) for _, d in items]
    codes = [verdict_code(d, EXP) for _, d in items]
    colors = ["#a9dfbf" if c == 2 else "#f6d08a" if c == 1 else "#d98880" for c in codes]
    y = np.arange(len(items))
    ax.barh(y, mags, color=colors, edgecolor=GREY, lw=0.5)
    for yi, m, c in zip(y, mags, codes):
        tag = "" if c == 2 else "  (capped)"
        ax.text(m + 1, yi, f"{m:.0f}×{tag}", va="center", fontsize=7.3, color="#333")
    for obj in (10, 20, 40, 60):
        ax.axvline(obj, color=GREY, ls=":", lw=0.8)
        ax.text(obj, len(items) - 0.4, f"{obj}×", ha="center", va="bottom",
                fontsize=6.8, color=GREY)
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=7.5)
    ax.set_xlim(0, max(mags) * 1.25)
    ax.set_xlabel("Min. magnification to resolve")
    ax.set_title(f"C   Objective needed (at {EXP}x)", loc="left")


def panel_D(ax):
    N = np.linspace(4, 24, 400)
    ax.axhline(FLOOR, color=C_FLOOR, ls="--", lw=1.2)
    l1, = ax.plot(N, achievable(N), color=C_RES, lw=2.4, label="resolution (nm)")
    ax.set_ylim(0, 70); ax.set_ylabel("Achievable resolution (nm)", color=C_RES)
    ax.tick_params(axis="y", labelcolor=C_RES)
    knee = R_GEL / FLOOR  # expansion where optical meets the floor (~13)
    ax.axvspan(knee, 24, color=GREY, alpha=0.06)
    ax.text((knee + 24) / 2, 33, "no resolution gain\n(floor-limited)", ha="center",
            va="center", fontsize=7.5, color=GREY)

    ax2 = ax.twinx()
    cost = TOT_DAYS * (N / EXP) ** 3
    l2, = ax2.plot(N, cost, color=C_COST, lw=2.2, label="imaging cost (days)")
    ax2.set_yscale("log"); ax2.set_ylabel("Project imaging time (days)", color=C_COST)
    ax2.tick_params(axis="y", labelcolor=C_COST)
    ax2.spines["top"].set_visible(False)

    ax.axvline(EXP, color="black", lw=1.0, ls="-", alpha=0.5)
    ax.scatter([EXP], [achievable(EXP)], s=45, color=C_RES, zorder=6, edgecolor="white")
    ax.annotate(f"16x: ~20 nm\n~{TOT_DAYS:.0f} d · {TOT_PB:.1f} PB",
                xy=(EXP, FLOOR), xytext=(17, 5),
                fontsize=8, fontweight="bold", ha="left", va="bottom",
                arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))
    ax.set_xlim(4, 24); ax.xaxis.set_major_locator(MultipleLocator(4))
    ax.set_xlabel("Expansion factor (x)")
    ax.set_title("D   Feasibility frontier", loc="left")
    ax.legend(handles=[l1, l2], loc="lower left", fontsize=7.3, frameon=False)


def panel_E(ax):
    tps = list(PER_SAMPLE)
    mult = np.array([PER_SAMPLE[t]["mult_d"] for t in tps])
    morph = np.array([PER_SAMPLE[t]["morph_d"] for t in tps])
    comb = np.array([PER_SAMPLE[t]["comb_d"] for t in tps])
    comb_tb = np.array([PER_SAMPLE[t]["comb_tb"] for t in tps])
    x = np.arange(len(tps))
    ax.bar(x, mult, 0.6, color=C_MULTI, label="panel (20x obj)")
    ax.bar(x, morph, 0.6, bottom=mult, color=C_MORPH, label="morphology (40x obj)")
    for xi, c, d in zip(x, comb, comb_tb):
        ax.text(xi, c + 0.1, f"{c:.1f} d\n{d:.0f} TB", ha="center", va="bottom",
                fontsize=6.8, color=GREY)
    ax.set_xticks(x); ax.set_xticklabels(tps, fontsize=8)
    ax.set_ylim(0, comb.max() * 1.3)
    ax.set_ylabel("Imaging time / sample (d)")
    ax.set_title("E   Throughput per timepoint", loc="left")
    ax.legend(loc="upper left", fontsize=7, frameon=False)
    ax.text(0.97, 0.96,
            f"project (24)\n{TOT_DAYS:.0f} d, {TOT_PB:.1f} PB\nmorph rate-limiting",
            transform=ax.transAxes, ha="right", va="top", fontsize=7,
            family="monospace",
            bbox=dict(boxstyle="round,pad=0.3", fc="#f2f2f2", ec=GREY, lw=0.5))


def panel_F(ax):
    names = [s for s, _ in STAGES]
    hours = [h for _, h in STAGES]
    y = np.arange(len(STAGES))[::-1]   # first stage on top
    colors = [C_MORPH if h == BOTTLENECK_H else C_MULTI for h in hours]
    ax.barh(y, hours, color=colors, edgecolor=GREY, lw=0.5)
    for yi, h in zip(y, hours):
        ax.text(h + 0.4, yi, f"{h:.0f}", va="center", fontsize=7, color="#333")
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=7.3)
    ax.set_xlabel("Stage duration (h)")
    ax.set_xlim(0, max(hours) * 1.2)
    ax.set_title(f"F   Protocol / sample ({PER_SAMPLE_H:.0f} h ≈ 6.2 d)", loc="left")
    ax.text(0.97, 0.05, "orange = bottleneck\n(immunolabelling, 29 h)",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=7,
            color=C_MORPH, fontweight="bold")


def panel_G(ax):
    def days(cap):
        return (PER_SAMPLE_H + (N_SAMPLES - 1) * BOTTLENECK_H / cap) / 24.0
    caps = np.arange(1, 7)
    ax.plot(caps, [days(c) for c in caps], "-o", color=C_COST, lw=2, ms=6,
            markeredgecolor="white", markeredgewidth=1.2)
    seq = N_SAMPLES * PER_SAMPLE_H / 24.0
    ax.axhline(seq, color=GREY, ls=":", lw=1.1)
    ax.text(6, seq, f"  sequential ~{seq:.0f} d", ha="right", va="top",
            fontsize=7, color=GREY)
    for c in (1, 2, 4):
        ax.annotate(f"cap {c}\n~{days(c):.0f} d", xy=(c, days(c)),
                    xytext=(c + 0.25, days(c) + 6), fontsize=7.5, fontweight="bold",
                    color=C_COST, arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))
    ax.set_xlim(0.7, 6.3); ax.set_ylim(0, seq * 1.08)
    ax.set_xticks(caps)
    ax.set_xlabel("Immunolabelling capacity")
    ax.set_ylabel("Project prep duration (d)")
    ax.set_title("G   Staggered pipeline", loc="left")


# ==========================================================================
# Assemble
# ==========================================================================
def main():
    fig = plt.figure(figsize=(19, 10))
    # top row: 4 resolution panels; bottom row: 3 wider throughput/time panels
    gs_top = fig.add_gridspec(1, 4, left=0.045, right=0.93, top=0.91,
                              bottom=0.57, wspace=0.34)
    gs_bot = fig.add_gridspec(1, 3, left=0.045, right=0.97, top=0.45,
                              bottom=0.07, wspace=0.24)
    panel_A(fig.add_subplot(gs_top[0, 0]))
    panel_B(fig.add_subplot(gs_top[0, 1]))
    panel_C(fig.add_subplot(gs_top[0, 2]))
    panel_D(fig.add_subplot(gs_top[0, 3]))
    panel_E(fig.add_subplot(gs_bot[0, 0]))
    panel_F(fig.add_subplot(gs_bot[0, 1]))
    panel_G(fig.add_subplot(gs_bot[0, 2]))

    fig.suptitle("Figure 6   Feasibility of the developmental project",
                 x=0.012, ha="left", fontsize=15, fontweight="bold", y=0.985)

    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"figure6_feasibility.{ext}", dpi=200)
    print("wrote figure6_feasibility.png / .pdf")
    print(f"  project: {TOT_DAYS:.0f} instrument-days, {TOT_PB:.1f} PB; "
          f"morphology {MORPH_DAYS:.0f} d; prep {PER_SAMPLE_H:.0f} h/sample")


if __name__ == "__main__":
    main()
