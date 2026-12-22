# A bit is a 0 or 1. A byte is a group of 8 bits.
# UTF-8 is a rule for storing each text character as one to four bytes.
# Basic English letters use one byte each, so each one becomes 8 bits.


def text_to_bits(text):  # Turn a message into a list of bits.
    data = text.encode("utf-8")  # Get the bytes that represent the text.
    bits = []  # Start with an empty list for the whole message.
    for byte in data:  # Process the bytes in order.
        binary = format(byte, "08b")  # Write all 8 digits, highest value first, keeping leading zeros.
        for digit in binary:  # Read the digits from left to right.
            bits.append(int(digit))  # Store each digit as a number instead of a string.
    return bits  # Give back the complete list of zeros and ones.
