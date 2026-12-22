# A bit is a 0 or 1. A byte is a group of 8 bits.
# UTF-8 is a rule for storing each text character as one to four bytes.
# Basic English letters use one byte each, so each one becomes 8 bits.


def bits_to_text(bits):  # Turn a list of bits back into a message.
    if len(bits) % 8 != 0:  # Check whether any bits are left over after grouping by 8.
        raise ValueError("The number of bits must be a multiple of 8 to form complete bytes.")  # Stop if a byte is incomplete.
    data = bytearray()  # Start an empty collection of bytes.
    for start in range(0, len(bits), 8):  # Move forward one byte at a time.
        group = bits[start:start + 8]  # Take the next 8 bits.
        binary = "".join(str(bit) for bit in group)  # Join the digits into a string like "01101000".
        data.append(int(binary, 2))  # Read the string as a base-2 number and save the byte.
    return data.decode("utf-8")  # Read all the bytes together so multi-byte characters work too.
