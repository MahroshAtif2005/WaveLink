# First test damaged packets in memory, then send one clean packet through the room.

import random  # Pick different message bits to damage.
import sys  # Let Python look inside the project for our package.
from pathlib import Path  # Locate the project from this script.

root = Path(__file__).resolve().parent.parent  # Go up from scripts to the project folder.
sys.path.insert(0, str(root / "src"))  # Make wavelink available when running from the project root.
from wavelink.framing import build_packet, parse_packet, bits_to_byte  # Build and check packets.
from wavelink.framing import make_frame, find_start  # Reuse the preamble from Step 5.
from wavelink.audio_io import play_and_record  # Send the sound through the room.
from wavelink.demodulator import audio_to_bits  # Recover bits from microphone samples.
from wavelink.config import SAMPLE_RATE, BIT_DURATION  # Match the sender's timing.

print("Part A: Software")  # Start without using the speakers or microphone.
packet = build_packet("hello reef")  # Add a length byte and a checksum to the text.
binary = "".join(str(bit) for bit in packet)  # Make the bits easy to print.
print("Length:", binary[:8])  # Show the first byte.
print("Message:", " ".join(binary[i:i + 8] for i in range(8, len(binary) - 8, 8)))  # Group message bits by byte.
print("CRC:", binary[-8:])  # Show the last byte.
text, ok = parse_packet(packet)  # Check the original packet before changing anything.
print("Decoded:", text, "|", "CRC OK" if ok else "CRC FAILED")  # Show the clean result.

positions = random.sample(range(8, len(packet) - 8), 21)  # Choose one example and 20 more distinct message bits.
caught = 0  # Count the failures in the 20 repeat trials.
for trial, position in enumerate(positions):  # Try each position separately.
    damaged = packet.copy()  # Start with a fresh copy so errors never pile up.
    damaged[position] ^= 1  # Flip exactly one bit, from 0 to 1 or from 1 to 0.
    text, ok = parse_packet(damaged)  # Check the changed message against its original CRC.
    if trial == 0:  # Show the first example separately.
        print(f"Damaged text: {text!r}")  # Make even invisible characters visible.
        print("CRC OK" if ok else "CRC FAILED - message rejected")  # Report the decision.
    elif not ok:  # Count only the 20 additional trials.
        caught += 1  # The checksum caught this change.
print(f"Corruptions caught: {caught}/20")  # Summarize the repeat trials.

print("Part B: Over the air")  # Switch to real speakers and microphone.
recording = play_and_record(make_frame(packet))  # Send the original packet with its preamble.
start = find_start(recording)  # Locate the length byte after the preamble and gap.
size = round(SAMPLE_RATE * BIT_DURATION)  # Count samples per bit.
header_end = start + 8 * size  # The length byte takes eight bit periods.
header = audio_to_bits(recording[start:header_end])  # Read only the header first.
received = header.copy()  # Keep the header because the CRC covers it too.
if len(header) == 8:  # Only use the length if the entire header arrived.
    length = bits_to_byte(header)  # Learn the message size from the microphone.
    print(f"Received length: {length} bytes")  # Show how much text the receiver expects.
    end = header_end + (length + 1) * 8 * size  # Allow one extra byte for the CRC.
    received.extend(audio_to_bits(recording[header_end:end]))  # Read the message and checksum only.
text, ok = parse_packet(received)  # Check the packet without comparing it to the original.
print("Decoded:", text)  # Show what arrived.
print("CRC OK" if ok else "CRC FAILED - message rejected")  # Accept only a matching checksum.
