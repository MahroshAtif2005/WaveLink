# A bit is a 0 or 1. A byte is a group of 8 bits.
# UTF-8 is a rule for storing each text character as one to four bytes.
# Basic English letters use one byte each, so each one becomes 8 bits.

import sys  # Let us tell Python where to look for our code.
from pathlib import Path  # Build the path from this script's location.

root = Path(__file__).resolve().parent.parent  # Go up from this file through scripts to the project root.
sys.path.insert(0, str(root / "src"))  # Look inside src for the wavelink package.
from wavelink.encoder import text_to_bits  # Use our function to turn text into bits.
from wavelink.decoder import bits_to_text  # Use our function to turn bits back into text.

message = "hello reef"  # Choose the text for this test.
bits = text_to_bits(message)  # Encode the whole message once.
start = 0  # The first character starts at bit zero.
for character in message:  # Show one character per line, including spaces.
    end = start + len(character.encode("utf-8")) * 8  # Count all the bits this character uses.
    groups = []  # Collect the bytes for this character.
    for position in range(start, end, 8):  # Move through the character one byte at a time.
        byte = bits[position:position + 8]  # Take 8 bits from the encoded message.
        groups.append("".join(str(bit) for bit in byte))  # Put the digits side by side for printing.
    print(character, "->", " ".join(groups))  # Separate multiple bytes with spaces.
    start = end  # Begin the next character where this one ends.

print("Total bits:", len(bits))  # Count the bits in the whole message.
decoded = bits_to_text(bits)  # Recover the original text from the bits.
print("Decoded text:", decoded)  # Show what we recovered.
if decoded == message:  # Check that every character matches.
    print("Round trip OK")  # Report a successful conversion in both directions.
else:  # Handle a difference between the two messages.
    print("Mismatch")  # Report that the text changed.

corrupted = bits.copy()  # Keep the original bits safe for comparison.
corrupted[7] = 1  # Change the last bit of h from 0 to 1, turning it into i.
print("Corrupted text:", bits_to_text(corrupted))  # Show the effect of one wrong bit.
