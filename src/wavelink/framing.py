# Synchronisation means lining up the receiver's listening windows with the sender's bits.
# The microphone hears sound after a delay. A known tone called a preamble tells us
# where to start counting, even when we don't know how long that delay is.

import numpy as np  # Build the frame and measure the marker.
from . import config  # Use the same settings when sending and listening.
from .modulator import bits_to_audio  # Reuse Step 4 to make the data tones.
from .demodulator import tone_strength  # Reuse the FFT helper to measure the marker.


def make_frame(bits):  # Surround the data with a marker and quiet time.
    rate = config.SAMPLE_RATE  # Use samples per second to convert times to sample counts.
    silence = np.zeros(round(rate * config.LEAD_SILENCE))  # Leave room at both ends for audio delay.
    time = np.arange(round(rate * config.PREAMBLE_DURATION)) / rate  # Give each marker sample a time.
    marker = config.VOLUME * np.sin(2 * np.pi * config.PREAMBLE_FREQ * time)  # Make the 4000 Hz tone.
    fade = np.linspace(0, 1, round(rate * config.FADE_DURATION))  # Raise the volume gradually to avoid clicks.
    marker[:len(fade)] *= fade  # Fade in at the start.
    marker[-len(fade):] *= fade[::-1]  # Fade out at the end.
    gap = np.zeros(round(rate * config.GAP_AFTER_PREAMBLE))  # Separate the marker from the first bit.
    return np.concatenate((silence, marker, gap, bits_to_audio(bits), silence))  # Join the frame in playback order.


def find_start(recording):  # Estimate the first data sample from the start of the marker.
    rate = config.SAMPLE_RATE  # Use the recording's sample rate for all timing.
    window = round(rate * 0.010)  # Listen to 10 ms at a time.
    hop = window // 2  # Move ahead 5 ms so neighboring windows overlap.
    strengths = []  # Keep one marker measurement per window.
    for start in range(0, len(recording) - window + 1, hop):  # Slide across the whole recording.
        chunk = recording[start:start + window]  # Take one short piece of sound.
        strengths.append(tone_strength(chunk, config.PREAMBLE_FREQ))  # Measure only the marker pitch.

    count = round(rate * config.PREAMBLE_DURATION / hop)  # A 300 ms marker spans 60 steps of 5 ms.
    if len(strengths) < count:  # We need enough measurements to test one full marker.
        raise ValueError("Recording too short to check for a preamble.")

    groups = np.lib.stride_tricks.sliding_window_view(np.array(strengths), count)  # Try every group of 60 readings.
    sustained = np.median(groups, axis=1).max()  # Find the strongest typical level, ignoring short spikes.
    noise = np.median(strengths)  # Most of the recording has no marker, so estimate the background here.
    threshold = max(0.2 * sustained, 10 * noise)  # Require both 20% of the sustained level and 10 times the background.

    for index, group in enumerate(groups):  # Look for the earliest convincing marker.
        if group[0] <= threshold:  # Only start on a strong reading, never in the silence before it.
            continue
        if np.count_nonzero(group > threshold) >= 0.9 * count:  # Allow up to six weak readings out of 60.
            onset = index * hop + window // 2  # Use the center of the first strong window as the onset.
            return onset + round(rate * (config.PREAMBLE_DURATION + config.GAP_AFTER_PREAMBLE))  # Skip the marker and gap.
    raise ValueError("No sustained preamble detected.")  # No group passed the 90% test.


# A checksum is a small number we send so the receiver can check for damage.
# CRC means Cyclic Redundancy Check. CRC-8 uses eight bits for that number.
# The length byte tells us how many message bytes to read before the checksum.

def crc8(data_bytes):  # Calculate one check byte for the header and message together.
    crc = 0x00  # Start with eight zero bits.
    for byte in data_bytes:  # Read the bytes in the order they travel.
        crc ^= byte  # XOR flips each position where the incoming byte has a 1.
        for _ in range(8):  # Process all eight bits, starting on the left.
            high_bit = crc & 0x80  # Remember whether the leftmost bit is 1.
            crc = (crc << 1) & 0xFF  # Shift left once and keep only the bottom eight bits.
            if high_bit:  # A 1 shifted out means we need the polynomial step.
                crc ^= 0x07  # XOR with 00000111, the low bits of the CRC polynomial.
    return crc  # Send the final eight bits as the checksum.


def build_packet(text):  # Put the length before the message and the CRC after it.
    message = text.encode("utf-8")  # Count bytes because some characters take several bytes.
    if len(message) > 255:  # One byte can hold lengths from 0 to 255.
        raise ValueError("Message exceeds 255 UTF-8 bytes.")  # Stop before the length overflows.
    data = bytes([len(message)]) + message  # Include the length in the data we protect.
    packet = data + bytes([crc8(data)])  # Append the checksum as a single byte.
    bits = []  # Collect the bits for the modulator.
    for byte in packet:  # Send the header, message and checksum in order.
        for digit in format(byte, "08b"):  # Keep leading zeros and read the highest bit first.
            bits.append(int(digit))  # Store each digit as a number.
    return bits  # Give the complete packet to the sender.


def bits_to_byte(bits):  # Read eight bits as one number, including the length at the receiver.
    return int("".join(str(bit) for bit in bits), 2)  # Join the digits and read them in base two.


def parse_packet(bits):  # Return the recovered text and whether it passed the check.
    if len(bits) < 8:  # We need a whole byte to learn the message length.
        print("Packet too short: missing the complete 8-bit length header.")  # Explain the missing part.
        return None, False  # There is no complete packet to read.
    length = bits_to_byte(bits[:8])  # Read the number of message bytes.
    needed = (length + 2) * 8  # Include one length byte and one checksum byte.
    if len(bits) < needed:  # Check that the message and checksum both fit.
        print(f"Packet too short: need {needed} bits, received {len(bits)}.")  # Show how much is missing.
        return None, False  # Reject the incomplete packet.
    data = bytearray()  # Collect the bytes covered by the checksum.
    for start in range(0, needed - 8, 8):  # Stop just before the CRC byte.
        data.append(bits_to_byte(bits[start:start + 8]))  # Read a full byte at a time.
    received_crc = bits_to_byte(bits[needed - 8:needed])  # Read the checksum after the message.
    ok = crc8(data) == received_crc  # Compare our calculation with the sender's value.
    text = data[1:].decode("utf-8", errors="replace")  # Skip the length and show damaged bytes as �.
    return text, ok  # Show damaged text for learning, but trust it only if the check passes.
