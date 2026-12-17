"""Summary text, Matplotlib trend charts and CSV export."""
import matplotlib

matplotlib.use("Agg")  # no display needed
import matplotlib.pyplot as plt

from . import db


def summary(conn):
    """Return a plain-text summary (min / max / latest / average per product)."""
    df = db.load_history(conn)
    if df.empty:
        return "No price data yet."
    lines = []
    for name, grp in df.groupby("name"):
        lines.append(
            f"{name}: latest {grp['price'].iloc[-1]:.2f} | "
            f"min {grp['price'].min():.2f} | max {grp['price'].max():.2f} | "
            f"avg {grp['price'].mean():.2f} | {len(grp)} checks"
        )
    return "\n".join(lines)


def plot_trends(conn, out_path="price_trends.png"):
    """Save one line per product showing price over time."""
    df = db.load_history(conn)
    if df.empty:
        return None
    fig, ax = plt.subplots(figsize=(9, 5))
    for name, grp in df.groupby("name"):
        ax.plot(grp["scraped_at"], grp["price"], marker="o", label=name)
    ax.set_xlabel("Checked at")
    ax.set_ylabel("Price")
    ax.set_title("Price trends")
    ax.legend()
    plt.xticks(rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def export_csv(conn, out_path="price_history.csv"):
    db.load_history(conn).to_csv(out_path, index=False)
    return out_path
