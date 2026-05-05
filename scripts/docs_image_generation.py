"""Generate all images referenced in the PlotStyle docs.

Run from the project root:
    python scripts/docs_image_generation.py

Output files are written to docs/images/.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import plotstyle

OUT = Path(__file__).parent.parent / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# quickstart_nature.png
# Source - "Complete example" section of docs/quickstart.md
# ==============================================================================

with plotstyle.use("nature") as style:
    fig, ax = style.figure(columns=1)

    x = np.linspace(0, 2 * np.pi, 200)
    ax.plot(x, np.sin(x), label="sin(x)")
    ax.plot(x, np.cos(x), label="cos(x)")
    ax.set_xlabel("Phase (rad)")
    ax.set_ylabel("Amplitude (a.u.)")
    ax.legend()

    fig.savefig(OUT / "quickstart_nature.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

print("quickstart_nature.png")


# ==============================================================================
# multi_panel_science.png
# Source - "Multi-panel figures" section of docs/quickstart.md
# ==============================================================================

rng = np.random.default_rng(42)

with plotstyle.use("science") as style:
    fig, axes = style.subplots(nrows=2, ncols=2, columns=2)

    x = np.linspace(0, 10, 100)
    axes[0, 0].plot(x, np.sin(x))
    axes[0, 0].set_xlabel("x")
    axes[0, 0].set_ylabel("f(x)")

    axes[0, 1].scatter(rng.normal(size=60), rng.normal(size=60), s=12)
    axes[0, 1].set_xlabel("X")
    axes[0, 1].set_ylabel("Y")

    axes[1, 0].bar(["A", "B", "C"], [3.2, 5.8, 4.1])
    axes[1, 0].set_xlabel("Group")
    axes[1, 0].set_ylabel("Value")

    axes[1, 1].hist(rng.normal(size=300), bins=20)
    axes[1, 1].set_xlabel("Value")
    axes[1, 1].set_ylabel("Count")

    fig.savefig(OUT / "multi_panel_science.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

print("multi_panel_science.png")


# ==============================================================================
# palette_comparison.png
# Source - "Color palettes" section of docs/quickstart.md
# ==============================================================================

journals = ["nature", "science", "ieee", "acs"]
fig, axes_list = plt.subplots(len(journals), 1, figsize=(6, 0.6 * len(journals)))

for ax, journal in zip(axes_list, journals, strict=False):
    pal = plotstyle.palette(journal, n=8)
    for i, c in enumerate(pal):
        ax.barh(0, 1, left=i, color=c, edgecolor="none", height=0.8)
    ax.set_xlim(0, 8)
    ax.set_yticks([])
    ax.set_ylabel(journal, rotation=0, ha="right", va="center")
    ax.set_xticks([])

fig.suptitle("Journal Color Palettes")
fig.tight_layout()
fig.savefig(OUT / "palette_comparison.png", dpi=150, bbox_inches="tight")
plt.close(fig)

print("palette_comparison.png")


# ==============================================================================
# palette_ieee_markers.png
# Source - "Color palettes / with_markers" section of docs/quickstart.md
# ==============================================================================

x = np.linspace(0, 6, 100)

with plotstyle.use("ieee") as style:
    fig, ax = style.figure(columns=1)
    styled = style.palette(n=3, with_markers=True)
    for i, (color, linestyle, marker) in enumerate(styled):
        ax.plot(
            x,
            np.sin(x + i * 0.8),
            color=color,
            linestyle=linestyle,
            marker=marker,
            markevery=15,
            label=f"Channel {i + 1}",
        )
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Voltage (mV)")
    ax.legend()

    fig.savefig(OUT / "palette_ieee_markers.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

print("palette_ieee_markers.png")

print(f"\nAll images written to {OUT}")


# ==============================================================================
# accessibility_colorblind.png
# Source - docs/guides/accessibility.md
# ==============================================================================

with plotstyle.use("nature") as style:
    fig, ax = style.figure(columns=1)
    colors = style.palette(n=3)
    ax.bar([1, 2, 3], [4, 7, 2], color=colors)
    ax.set_ylabel("Value")

    from plotstyle.color.accessibility import preview_colorblind

    comp = preview_colorblind(fig)
    comp.savefig(OUT / "accessibility_colorblind.png", dpi=150, bbox_inches="tight")
    plt.close(comp)
    plt.close(fig)

print("accessibility_colorblind.png")


# ==============================================================================
# accessibility_grayscale.png
# Source - docs/guides/accessibility.md
# ==============================================================================

with plotstyle.use("nature") as style:
    fig, ax = style.figure(columns=1)
    colors = style.palette(n=3)
    ax.bar([1, 2, 3], [4, 7, 2], color=colors)
    ax.set_ylabel("Value")

    from plotstyle.color.grayscale import preview_grayscale

    comp = preview_grayscale(fig)
    comp.savefig(OUT / "accessibility_grayscale.png", dpi=150, bbox_inches="tight")
    plt.close(comp)
    plt.close(fig)

print("accessibility_grayscale.png")


# ==============================================================================
# seaborn_scatter_nature.png
# Source - docs/guides/seaborn.md
# ==============================================================================

try:
    import pandas as pd
    import seaborn as sns

    df = pd.DataFrame(
        {
            "x": [1, 2, 3, 4],
            "y": [2, 4, 3, 5],
            "group": ["A", "A", "B", "B"],
        }
    )

    with plotstyle.use("nature", seaborn_compatible=True) as style:
        sns.set_theme(style="ticks")
        fig, ax = style.figure(columns=1)
        sns.scatterplot(data=df, x="x", y="y", hue="group", ax=ax)
        fig.savefig(OUT / "seaborn_scatter_nature.png", dpi=150, bbox_inches="tight")
        plt.close(fig)

    print("seaborn_scatter_nature.png")
except ImportError:
    print("seaborn_scatter_nature.png  [skipped: seaborn not installed]")

print(f"\nDone. Images in {OUT}")
