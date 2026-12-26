"""Paths, chart style and README helper."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, REPORTS = ROOT / "data", ROOT / "reports"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GREY, INK, MUTED = "#c2c2c2", "#191919", "#666666"
GOOD, WARN, BAD = "#0aac23", "#fbb315", "#dc3c3d"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.edgecolor": GREY, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e7e7e7", "grid.linewidth": 0.7,
    "axes.axisbelow": True, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlesize": 12, "axes.titlepad": 12, "legend.frameon": False,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(REPORTS / name, dpi=150)
    plt.close(fig)


def update_readme(text):
    """Replace the results block in the README so figures always match the code."""
    path = ROOT / "README.md"
    if not path.exists():
        return
    start, end = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
    body = path.read_text(encoding="utf-8")
    head, rest = body.split(start)
    path.write_text(f"{head}{start}\n{text.strip()}\n{end}{rest.split(end)[1]}", encoding="utf-8")
