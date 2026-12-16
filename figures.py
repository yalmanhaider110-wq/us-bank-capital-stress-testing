"""Publication figures for the DB USA stress-test comparison."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

INK, TEAL, RUST, GRID = "#172f47", "#146c65", "#a94b2b", "#dce2e4"


def frame(ax):
    ax.spines[["top", "left", "right"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, pad=7, colors=INK)
    ax.grid(axis="y", color=GRID, linewidth=.8)
    ax.set_axisbelow(True)


def canvas(title, subtitle, wide=False):
    fig, ax = plt.subplots(figsize=(10, 4.8) if wide else (9, 5.2))
    fig.subplots_adjust(left=.10, right=.96, top=.77, bottom=.20)
    fig.text(.10, .92, title, fontsize=19, weight="bold", color=INK)
    fig.text(.10, .85, subtitle, fontsize=10, color=INK)
    frame(ax)
    return fig, ax


def save(fig, path, source):
    fig.text(.10, .035, source, fontsize=8, color="#536475")
    fig.savefig(path, dpi=170, facecolor="white")
    plt.close(fig)


def waterfall(ax, labels, start, changes, floor):
    values = [start]
    for delta in changes:
        values.append(values[-1] + delta)
    for i, val in enumerate([start, *values[1:], values[-1]]):
        endpoint = i in (0, len(labels) - 1)
        prior = floor if endpoint else values[i - 1]
        color = INK if endpoint else (RUST if val < prior else TEAL)
        ax.bar(i, abs(val - prior), bottom=min(val, prior), width=.64, color=color)
        if i < len(labels) - 1:
            ax.plot([i+.32, i+.68], [val, val], color="#758692", linewidth=.9)
        label = f"{val:.1f}%" if endpoint else f"{(val - prior)*100:+.0f} bp"
        ax.annotate(label, (i, max(val, prior)), xytext=(0, 6), textcoords="offset points",
                    ha="center", fontsize=9, color=INK, weight="bold")
    ax.set_xticks(range(len(labels)), labels, fontsize=9)
    ax.set_ylabel("CET1 ratio (%)", color=INK)
    ax.set_ylim(floor, max(values) + 1.4)


def plot_bridges(out, start, company, fed, changes, numerator, denominator):
    fig, ax = canvas("A smaller RWA base offsets part of the capital gap",
                     "Q1 2028   /   Federal Reserve to company-run estimate   /   Basis-point contributions")
    waterfall(ax, ["Fed", "CET1 capital", "Risk-weighted\nassets", "Company"],
              fed.pct, [numerator / 100, denominator / 100], 10)
    save(fig, out / "endpoint_bridge.png",
         "Sources: Fed table A.11 and DB USA figures 4-3 and 4-4. Effects average both substitution orders.")
    fig, ax = canvas("Trading losses drive the largest company-run decline",
                     "DB USA   /   Severely adverse scenario   /   Q4 2025 to Q1 2028", wide=True)
    labels = {"Pre-provision net revenue": "Net\nrevenue", "Trading and counterparty": "Trading &\ncounterparty",
              "Preferred dividends": "Preferred\ndividends", "Credit provisions": "Credit\nprovisions",
              "Risk-weighted assets": "RWA", "Tax expense": "Tax"}
    waterfall(ax, ["Start", *[labels[k] for k, _ in changes], "End"], start,
              [bp / 100 for _, bp in changes], 15)
    save(fig, out / "company_bridge.png", "Source: DB USA 2026 stress-test disclosure, figure 5-1. Net revenue is before provisions.")


def plot_frontier(out, estimates, threshold):
    fig, ax = canvas(f"Where does CET1 cross a {threshold:g}% threshold?",
                     "Terminal balance sheets   /   Capital below the line falls short of the selected threshold")
    left, right = 35, 60
    critical = [left * threshold / 100, right * threshold / 100]
    top = max(10, max(critical)*1.16)
    ax.fill_between([left, right], 0, critical, color="#f8ebe4")
    ax.plot([left, right], critical, color=RUST, linewidth=2)
    for name, endpoint in estimates.items():
        color = TEAL if name == "Company" else INK
        ax.scatter(endpoint.rwa, endpoint.capital, s=70, color=color, zorder=4)
        ax.annotate(f"{name}  {endpoint.pct:.1f}%", (endpoint.rwa, endpoint.capital),
                    xytext=(7, 8), textcoords="offset points", weight="bold", color=color)
    ax.set(xlim=(left, right), ylim=(0, top), xlabel="Ending risk-weighted assets (USD bn)",
           ylabel="Ending CET1 capital (USD bn)")
    ax.yaxis.set_major_locator(MaxNLocator(6))
    save(fig, out / "reverse_stress.png",
         "Sources: Fed table A.11 and DB USA figures 4-3 and 4-4. The analyst-selected threshold is illustrative.")
