"""Shared figure style for the paper. Import before any plotting.

Colour key, fixed across every figure:
    H_PK   passive cortical response, no monitor delay      blue
    H_PK'  passive cortical response, with monitor delay    orange
    H_NI   bistable cortical response, with monitor delay   red
    Ce     effect-site concentration                        purple
    PK     shared pharmacokinetic components                neutral grey-blue
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------------------------------------------------ colours
BLUE   = "#0072B2"   # H_PK  passive
ORANGE = "#E69F00"   # H_PK' passive + monitor delay
RED    = "#C0392B"   # H_NI  bistable
PURPLE = "#7B3FA0"   # effect-site concentration
GREYBL = "#5B7C99"   # shared PK components
INK    = "#1F1F1F"
MID    = "#6E6E6E"
FAINT  = "#D8D8D8"

HYP = {"H_PK": BLUE, "H_PKp": ORANGE, "H_NI": RED}
HYP_LABEL = {
    "H_PK":  r"Passive response ($\mathrm{H_{PK}}$), no monitor delay",
    "H_PKp": r"Passive response ($\mathrm{H_{PK}}$), with monitor delay",
    "H_NI":  r"Bistable response ($\mathrm{H_{NI}}$), with monitor delay",
}

# Final LaTeX text width: 8.5 in paper - 2 x 0.95 in margin = 6.60 in (168 mm).
TEXTWIDTH_IN = 6.60


def use():
    """Apply the house style. Every size is >= 8 pt at final printed width."""
    plt.rcParams.update({
        "figure.dpi": 150,
        "savefig.dpi": 600,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
        "pdf.fonttype": 42,          # embed TrueType, keep text selectable
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 9,
        "axes.titlesize": 9,
        "axes.labelsize": 9,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "axes.titleweight": "normal",
        "axes.linewidth": 0.8,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK, "ytick.color": INK,
        "xtick.major.width": 0.8, "ytick.major.width": 0.8,
        "xtick.major.size": 3.0, "ytick.major.size": 3.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "lines.linewidth": 1.6,
        "lines.markersize": 5,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def panel(ax, letter, dx=-0.02, dy=1.02, size=11):
    """Bold uppercase panel label.

    size is in points on this figure's own canvas. Because savefig uses a
    tight bbox, each figure is saved at a slightly different width and is
    then rescaled by \includegraphics, so matching the rendered size across
    figures drawn by different toolchains means passing size explicitly.
    """
    ax.text(dx, dy, letter, transform=ax.transAxes, fontsize=size,
            fontweight="bold", va="bottom", ha="right", color=INK)


def save(fig, stem, outdir="figures"):
    """Vector PDF with embedded fonts, plus an editable SVG and a PNG."""
    import os
    os.makedirs(outdir, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(f"{outdir}/{stem}.{ext}")
    plt.close(fig)
    print(f"  wrote {outdir}/{stem}.pdf (+ .svg, .png)")
