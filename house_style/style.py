"""Chart styling: brand tokens, a validated ramp, and the site's typefaces.

Colours come from DESIGN.md in the site repo, which is the single source of
truth -- they are OKLCH there and sRGB here, but nothing is invented.

Two themes. CHART_THEME=dark (default) is the site's own near-black; the
charts publish on it. CHART_THEME=light is the same hue on paper, for the
rooms that render on white: Substack teasers, email, social embeds. The
light chrome mirrors the dark chrome's OKLCH lightness ladder around
paper, and the light accent is the dark ramp's #DB5032 rather than a new
colour, because #FF5732 falls under 3:1 on paper.

Both sequential ramps are validated, not eyeballed, and the validator is
in this repo so the claim can be rechecked rather than taken on faith:

    python scripts/validate_palette.py --ramp
    python scripts/validate_palette.py --ramp --theme light
    -> ALL CHECKS PASS (one hue, monotone L, visible gaps, the step nearest
       the surface still clears it)

The dark end deliberately sits *above* the page background rather than equal to
it. Zero-attention cells and the causal mask must not look the same: the mask is
"no data" and gets the surface, the lowest data step gets the ramp's first step.
"""

import os
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "fonts"

# --- brand tokens (DESIGN.md, OKLCH -> sRGB), one set per theme -----------
# Ramp steps sit far enough from each theme's page that the step nearest the
# surface stays a mark; that is the edge the validator protects.
THEMES = {
    "dark": dict(
        BG="#0E0A09",       # --neutral-950, page background; also the causal mask
        SURFACE="#171312",  # --neutral-900, raised surface
        HAIR="#3C3735",     # --neutral-600, hairline borders
        MUTED="#8C8482",    # --neutral-400, muted text (>=4.5:1 on bg)
        TEXT="#F4EDEB",     # --neutral-100, primary text
        ACCENT="#FF5732",   # --accent, coral
        RAMP=["#6E372A", "#A3442F", "#DB5032", "#FF6E4C", "#FFA287", "#FFD2BF"],
    ),
    "light": dict(
        BG="#F9F2F0",       # paper, tinted to the coral hue like every neutral
        SURFACE="#EEE6E3",
        HAIR="#D3CCCA",
        MUTED="#605957",
        TEXT="#0E0A09",
        ACCENT="#DB5032",   # the dark ramp's mid step; #FF5732 is <3:1 on paper
        RAMP=["#890B00", "#B61F00", "#E2390D", "#FE6847", "#FF9175", "#FFB9A6"],
    ),
}

THEME = os.environ.get("CHART_THEME", "dark")
_T = THEMES[THEME]
BG = _T["BG"]
SURFACE = _T["SURFACE"]
HAIR = _T["HAIR"]
MUTED = _T["MUTED"]
TEXT = _T["TEXT"]
ACCENT = _T["ACCENT"]
RAMP = _T["RAMP"]

# For the continuous heatmaps, the ramp is anchored at the background instead.
# This deliberately fails the validator's light-end contrast check, and the
# reason is that the check is aimed at discrete steps used as marks. In a causal
# attention map the upper triangle is structurally zero -- a token cannot attend
# to its own future -- so "no data" and "no attention" are the same statement and
# should look the same. Anchoring above the background instead made every
# near-zero cell glow, which read as attention that is not there. A chart that
# fails a check for a stated reason beats one that passes and misleads.
# On paper the direction flips: more attention reads as more ink, not more glow.
_attn_steps = [BG] + (RAMP if THEME == "dark" else list(reversed(RAMP)))
ATTN_CMAP = LinearSegmentedColormap.from_list("attn", _attn_steps)
ATTN_CMAP.set_bad(BG)

# Attention is extremely peaked, so the colour scale is gamma-compressed. That
# is a real distortion and the colourbar must be tick-labelled with true values
# so nobody reads the picture as linear. 0.4 pushed 1% attention to 16% of the
# ramp, which was too much; 0.55 keeps the tail readable without inflating it.
GAMMA = 0.55


def use_brand() -> None:
    """Register the site's typefaces and set global rcParams."""
    for ttf in ASSETS.glob("*.ttf"):
        font_manager.fontManager.addfont(str(ttf))

    have = {f.name for f in font_manager.fontManager.ttflist}
    sans = "Archivo" if "Archivo" in have else "DejaVu Sans"
    mono = "JetBrains Mono" if "JetBrains Mono" in have else "DejaVu Sans Mono"

    mpl.rcParams.update({
        "figure.facecolor": BG,
        "savefig.facecolor": BG,
        "axes.facecolor": BG,
        "font.family": "sans-serif",
        "font.sans-serif": [sans, "DejaVu Sans"],
        # DESIGN.md assigns mono to labels, numbers and axis furniture.
        "font.monospace": [mono, "DejaVu Sans Mono"],
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "text.color": TEXT,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": HAIR,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.linewidth": 0.6,
        "grid.color": HAIR,
        "grid.linewidth": 0.4,
        "grid.linestyle": "-",     # solid hairlines; dashed grids read as thresholds
        "axes.grid": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "figure.dpi": 150,
    })
    return {"sans": sans, "mono": mono}


MONO = {"family": "monospace"}
