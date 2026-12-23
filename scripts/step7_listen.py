"""Record a phone transmission, check the packet and log one labelled trial."""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import sounddevice as sd
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wavelink import config
from wavelink.audio_io import find_device
from wavelink.demodulator import audio_to_bits
from wavelink.framing import bits_to_byte, build_packet, find_start, parse_packet

RATE = config.SAMPLE_RATE
RESULTS = ROOT / "results" / "step7_results.csv"


def tone_power(samples, frequencies, size):
    # Use the same bit-length FFT windows as the receiver, even for the quiet section.
    blocks = samples[:len(samples) // size * size].reshape(-1, size)
    spectrum = np.fft.rfft(blocks, axis=1) / size
    bins = [round(freq * size / RATE) for freq in frequencies]
    # Each real tone has two matching frequency halves. Count both for power.
    return 2 * np.sum(np.abs(spectrum[:, bins]) ** 2, axis=1)


def snr_db(total, noise):
    signal = total - noise  # The microphone hears the tones and background together.
    if noise <= 0 or signal <= 0:
        return None  # No meaningful logarithm for zero or negative power.
    return round(float(10 * np.log10(signal / noise)), 2)


def decision_margin(samples, expected, size):
    # Compare both pitches for each expected message bit, excluding the header and CRC.
    if not expected or len(samples) < len(expected) * size:
        return None
    zeros = tone_power(samples, [config.FREQ_ZERO], size)
    ones = tone_power(samples, [config.FREQ_ONE], size)
    # A positive margin means the expected tone won, even when the expected bit is zero.
    wanted = np.where(expected, ones, zeros)
    other = np.where(expected, zeros, ones)
    if np.any(wanted + other == 0):
        return None  # A silent bit has no measurable ratio.
    floor = np.finfo(float).tiny  # Avoid taking the logarithm of zero.
    margins = 10 * (np.log10(np.maximum(wanted, floor)) - np.log10(np.maximum(other, floor)))
    return round(float(np.median(margins)), 2)  # Summarise a typical bit without hiding the error count.


def estimate_snr(recording, start, size):
    # Only use the silent lead-in sent by make_frame. Skip 50 ms next to the preamble.
    marker = start - round(RATE * (config.PREAMBLE_DURATION + config.GAP_AFTER_PREAMBLE))
    quiet_end = marker - round(0.05 * RATE)
    quiet_start = quiet_end - round(0.3 * RATE)
    if size > quiet_end - quiet_start or quiet_start < max(0, marker - round(RATE * config.LEAD_SILENCE)):
        print("SNR unavailable: incomplete silent lead-in.")
        return None, None

    quiet = recording[quiet_start:quiet_end].astype(float)
    header = recording[start:start + 8 * size].astype(float)
    print(f"Noise window: {quiet_start/RATE:.3f}–{quiet_end/RATE:.3f} s (preamble at {marker/RATE:.3f} s)")
    if len(header) < 8 * size:
        return None, None

    # Reject missing audio or a sudden loud sound instead of choosing the quietest samples.
    power = np.mean(quiet.reshape(-1, RATE // 100) ** 2, axis=1)  # Check each 10 ms.
    if power.min() == 0 or power.max() > 10 * np.median(power):
        print("SNR unavailable: silent samples or a loud burst in the noise window.")
        return None, None

    # Check for a strong marker leaking into the supposed silence.
    preamble = recording[marker:marker + round(RATE * config.PREAMBLE_DURATION)]
    marker_power = tone_power(preamble, [config.PREAMBLE_FREQ], RATE // 100).mean()
    if tone_power(quiet, [config.PREAMBLE_FREQ], RATE // 100).max() >= 0.25 * marker_power:
        print("SNR unavailable: preamble frequency too strong in the noise window.")
        return None, None

    # Compare the same two time intervals twice, changing only the frequencies we count.
    broadband = snr_db(np.mean(header ** 2), np.mean(quiet ** 2))
    pitches = [config.FREQ_ZERO, config.FREQ_ONE]
    narrowband = snr_db(tone_power(header, pitches, size).mean(), tone_power(quiet, pitches, size).mean())
    return broadband, narrowband


def analyze(recording, expected):
    try:
        start = find_start(recording)  # Locate the first length bit from the preamble.
    except ValueError as error:
        print(error)
        return None, None, False, None, None, None, None

    # Read the header first. Only the received length determines what goes to the parser.
    size = round(RATE * config.BIT_DURATION)  # Use the selected duration for every bit window.
    samples = recording[start:]
    header = audio_to_bits(samples[:8 * size])
    packet_size = 8
    if len(header) == 8:
        packet_size = (bits_to_byte(header) + 2) * 8  # Count the header and CRC too.

    # Also read enough for an independent comparison with the expected message.
    count = max(packet_size, 8 + len(expected))
    bits = header + audio_to_bits(samples[8 * size:count * size])
    text, ok = parse_packet(bits[:packet_size])
    message = bits[8:8 + len(expected)]  # Skip the header and compare only the message.
    errors = None
    if len(message) == len(expected):
        errors = sum(a != b for a, b in zip(message, expected))
    payload = samples[8 * size:(8 + len(expected)) * size]
    margin = decision_margin(payload, expected, size)
    return start, text, ok, errors, *estimate_snr(recording, start, size), margin


def save_result(row):
    RESULTS.parent.mkdir(exist_ok=True)
    # Add new columns to older logs, leaving unknown measurements blank.
    if RESULTS.exists() and RESULTS.stat().st_size:
        with RESULTS.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != list(row):
                updated = RESULTS.with_suffix(".csv.tmp")
                with updated.open("w", encoding="utf-8", newline="") as output:
                    writer = csv.DictWriter(output, fieldnames=list(row))
                    writer.writeheader()
                    writer.writerows(reader)
                updated.replace(RESULTS)
    with RESULTS.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(row))
        if file.tell() == 0:  # Write the column names only once.
            writer.writeheader()
        writer.writerow(row)  # Missing measurements become empty cells.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, help="Recording seconds (default: at least 15, with time to press play)")
    parser.add_argument("--expected", default="hello reef", help="Text to compare with the received bits")
    parser.add_argument("--bit-ms", type=int, choices=[100, 150, 200, 300], default=100,
                        help="Milliseconds per bit (default 100). Match the sender and listener.")
    args = parser.parse_args()
    config.BIT_DURATION = args.bit_ms / 1000  # Change timing for this run only.
    try:
        expected = build_packet(args.expected)[8:-8]  # Remove the length and CRC for scoring.
    except ValueError as error:
        parser.error(str(error))

    # Include the header, CRC, preamble, gap and both silent ends when planning the recording.
    duration = (len(expected) + 16) * config.BIT_DURATION
    duration += config.PREAMBLE_DURATION + config.GAP_AFTER_PREAMBLE + 2 * config.LEAD_SILENCE
    if args.seconds is None:
        args.seconds = max(15, int(np.ceil(duration + 4)))
    if not np.isfinite(args.seconds) or args.seconds <= 0 or args.seconds < 1 / RATE:
        parser.error("Choose a positive recording time of at least one sample.")
    if args.seconds < duration:
        print(f"Warning: the expected WAV lasts {duration:.2f} seconds. The packet may be cut short.")
    print(f"Bit duration: {args.bit_ms} ms")
    mic = find_device("MacBook Pro Microphone", "input")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = ROOT / "recordings" / f"step7_received_{timestamp}_{args.bit_ms}ms.wav"
    path.parent.mkdir(exist_ok=True)
    audio = sd.rec(round(args.seconds * RATE), samplerate=RATE, channels=1, device=mic, dtype="float32")
    print(f"Recording for {args.seconds:g} seconds. Press play on your phone now.", flush=True)
    sd.wait()
    recording = audio[:, 0]  # Keep the one microphone channel without changing its volume.
    wavfile.write(path, RATE, recording)  # Save even if the receiver cannot find a packet.
    print(f"Recording: {path}")

    start, text, ok, errors, snr, narrow, margin = analyze(recording, expected)
    print(f"Data start: {1000 * start / RATE:.1f} ms" if start is not None else "Data start: unavailable")
    print(f"Decoded: {text!r}" if text is not None else "Decoded: unavailable")
    print("CRC OK" if ok else "CRC FAILED")
    print(f"Message bit errors: {errors}/{len(expected)}" if errors is not None else "Message bit errors: unavailable")
    print(f"Broadband SNR: {snr:.2f} dB" if snr is not None else "Broadband SNR: unavailable")
    print(f"Narrowband SNR: {narrow:.2f} dB" if narrow is not None else "Narrowband SNR: unavailable")

    print(f"Median tone decision margin: {margin:.2f} dB" if margin is not None else "Median tone decision margin: unavailable")
    label = input("Test label (1m, 3m, other room): ").strip()
    while not label:
        label = input("Please enter a test label: ").strip()
    save_result({
        "timestamp": timestamp, "label": label, "expected_message": args.expected,
        "decoded_message": text, "bit_errors": errors, "total_bits": len(expected),
        "crc_ok": ok, "snr_db": snr, "narrowband_snr_db": narrow,
        "bit_ms": args.bit_ms, "median_tone_margin_db": margin,
    })
    print(f"Results: {RESULTS}")


if __name__ == "__main__":
    main()
