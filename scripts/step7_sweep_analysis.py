"""Replay the December washroom trials, or use the public snapshot without audio."""

import csv
from pathlib import Path
from statistics import median

import matplotlib.pyplot as plt
import numpy as np

import step7_listen as receiver  # Reuse the same packet parser and timing as the live trial.

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
SNAPSHOT = RESULTS / "step7_trials.csv"
SWEEP = "20261226"


def replay(path, row):
    """Score the payload even if a damaged length byte made the CRC fail."""
    rate, audio = receiver.wavfile.read(path)
    if rate != receiver.RATE or audio.ndim != 1:
        raise ValueError(f"Expected a mono {receiver.RATE} Hz recording: {path}")
    duration = int(row["bit_ms"]) / 1000
    expected = receiver.build_packet(row["expected_message"])[8:-8]
    previous = receiver.config.BIT_DURATION
    try:
        receiver.config.BIT_DURATION = duration
        start, text, ok, errors, snr, narrow, margin = receiver.analyze(audio, expected)
        if errors is None:
            raise ValueError(f"No complete message in {path.name}")
        size = round(rate * duration)
        first = start + 8 * size  # Skip the length byte.
        samples = audio[first:first + len(expected) * size]
        actual = receiver.audio_to_bits(samples)
    finally:
        receiver.config.BIT_DURATION = previous

    # Number the message bits from 1, starting with the high bit of the first byte.
    positions = [i for i, (a, b) in enumerate(zip(expected, actual), 1) if a != b]
    lost = sum(expected[i - 1] for i in positions)
    assert len(positions) == errors
    # Both FFT bins are measured in every payload bit, including any lingering echo.
    def energy(hz):
        power = receiver.tone_power(samples.astype(float), [hz], size)
        return f"{power.mean() * duration:.7g}"  # Mean energy per bit in full-scale squared seconds.

    return dict(decoded_message=text, crc_ok=ok, bit_errors=errors, total_bits=len(expected),
                snr_db=snr, narrowband_snr_db=narrow, median_tone_margin_db=margin,
                one_to_zero=lost, zero_to_one=errors - lost,
                error_bits=" ".join(map(str, positions)), energy_1500=energy(1500),
                energy_2500=energy(2500))


def plot(rows):
    # Only the controlled sweep goes into the medians. The earlier trials used a different session.
    sweep = [r for r in rows if r["timestamp"].startswith(SWEEP)
             and r["label"] == f"washroom-{r['bit_ms']}ms"]
    durations = sorted({int(r["bit_ms"]) for r in sweep})
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    fig.suptitle("WaveLink  /  Washroom bit-duration sweep", fontsize=17, weight="bold", x=.11, ha="left")
    fig.text(.11, .91, "26 December 2026    •    Three runs per duration    •    80 message bits per run", color="#475569")
    for ax, field, title in zip(axes, ["bit_errors", "median_tone_margin_db"],
                                ["Message errors (out of 80)", "Median decision margin (dB)"]):
        centers = []
        for i, ms in enumerate(durations):
            values = [float(r[field]) for r in sweep if int(r["bit_ms"]) == ms]
            centers.append(median(values))
            # Shift dots sideways so the median marker never hides an individual run.
            ax.scatter(i + np.linspace(-.19, -.06, len(values)), values, s=50, color="#007d83",
                       label="Individual run" if i == 0 else None, zorder=3)
            ax.annotate(f"{centers[-1]:g}", (i, centers[-1]), xytext=(9, -14 if i == 1 and field == "median_tone_margin_db" else 6),
                        textcoords="offset points", weight="bold", color="#a53b0a")
        ax.plot(range(len(durations)), centers, marker="D", color="#cf5214", label="Group median")
        ax.set_ylabel(title)
        ax.grid(axis="y", alpha=.22)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlim(-.45, len(durations) - .52)
        ax.margins(y=.15)
    axes[0].legend(frameon=False)
    axes[1].set_xticks(range(len(durations)), durations)
    axes[1].set_xlabel("Bit duration (ms)")
    fig.tight_layout(rect=(0, 0, 1, .9))
    fig.savefig(RESULTS / "step7_bit_duration_sweep.png", dpi=180)
    plt.close(fig)


def main():
    with SNAPSHOT.open(encoding="utf-8", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["label"].startswith("washroom-")]
    for row in rows:
        stamp = row["timestamp"]
        path = next((ROOT / "recordings").glob(f"step7_received_{stamp}*.wav"), None)
        if path:
            row.update(replay(path, row))
        print(f"{stamp}  {row['bit_ms']} ms  ({'WAV' if path else 'snapshot'})  "
              f"{row['bit_errors']}/{row['total_bits']} errors  "
              f"1→0: {row['one_to_zero']}  0→1: {row['zero_to_one']}  "
              f"median margin: {row['median_tone_margin_db']} dB")
        print(f"  Message bit positions (1-based): {row['error_bits'] or 'none'}")
        print(f"  Mean energy per bit (FS²·s): 1500 Hz {row['energy_1500']} | 2500 Hz {row['energy_2500']}")
    plot(rows)


if __name__ == "__main__":
    main()
