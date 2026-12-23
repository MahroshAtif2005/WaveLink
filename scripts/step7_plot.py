"""Compare message errors and estimated SNR in the order the tests were run."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt

RESULTS = Path(__file__).resolve().parents[1] / "results" / "step7_results.csv"


def main():
    if not RESULTS.exists():
        print("No trials yet. Run scripts/step7_listen.py and enter a label first.")
        return
    with RESULTS.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        print("No saved trials yet.")
        return

    # Give every trial a position so repeated labels stay separate.
    labels = [row["label"] for row in rows]
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(max(8, len(rows) * 1.1), 8))
    fig.suptitle("WaveLink phone trials     •     Blue = CRC OK     •     Red = CRC failed")
    columns = ["bit_errors", "snr_db", "narrowband_snr_db"]
    titles = ["Message bit errors", "Broadband SNR (dB)", "Narrowband SNR (dB)"]
    for axis, column, title in zip(axes, columns, titles):
        axis.set_ylabel(title)
        axis.grid(axis="y", alpha=0.25)
        axis.axhline(0, color="gray", linewidth=0.7)
        for i, row in enumerate(rows):
            color = "tab:blue" if row["crc_ok"] == "True" else "tab:red"
            if not row.get(column):  # A missing measurement is different from a measured zero.
                axis.text(i, 0.5, "N/A", transform=axis.get_xaxis_transform(), ha="center", color=color)
                continue
            value = float(row[column])
            label = row[column]
            if column == "bit_errors":
                label += "/" + row["total_bits"]  # Show the message length beside the error count.
            axis.scatter(i, value, color=color, zorder=3)
            axis.annotate(label, (i, value), xytext=(0, 7), textcoords="offset points", ha="center")
        axis.margins(y=0.22)  # Leave space above each point for its value.
    axes[-1].set_xticks(range(len(rows)), labels, rotation=25, ha="right")
    axes[-1].set_xlim(-0.5, len(rows) - 0.5)
    axes[-1].set_xlabel("Test label in recording order")
    fig.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
