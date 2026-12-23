"""Build a WaveLink packet for phone playback without using the laptop speakers."""

import argparse
import re
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wavelink import config
from wavelink.framing import build_packet, make_frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", nargs="?", default="hello reef", help="Text to send in quotes")
    parser.add_argument("--bit-ms", type=int, choices=[100, 150, 200, 300], default=100,
                        help="Milliseconds per bit (default 100). Match the sender and listener.")
    args = parser.parse_args()
    config.BIT_DURATION = args.bit_ms / 1000  # Change timing for this run only.

    try:
        bits = build_packet(args.message)  # Add the length and CRC before making tones.
    except ValueError as error:
        parser.error(str(error))
    frame = make_frame(bits)  # Add the preamble, gap and silence.

    # Make a safe filename without changing any of the transmitted text.
    name = re.sub(r'[/\\:\s\x00-\x1f]+', "_", args.message) or "empty"
    name = name.encode("utf-8")[:200].decode("utf-8", errors="ignore")  # Leave room for the prefix and extension.
    path = ROOT / "recordings" / f"step7_{name}_{args.bit_ms}ms.wav"
    path.parent.mkdir(exist_ok=True)

    # Convert the wave from fractions of full scale to signed 16-bit samples.
    pcm = np.rint(np.clip(frame, -1, 1) * 32767).astype(np.int16)
    wavfile.write(path, config.SAMPLE_RATE, pcm)
    print(f"Message: {args.message}")
    print(f"Bit duration: {args.bit_ms} ms")
    print(f"Packet bits: {len(bits)}")
    print(f"Duration: {len(frame) / config.SAMPLE_RATE:.2f} seconds")
    print(f"File: {path}")


if __name__ == "__main__":
    main()
