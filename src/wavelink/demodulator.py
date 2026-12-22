# In text -> bits -> audio -> bits -> text, this module recovers bits from audio.

import numpy as np  # Use NumPy to measure the frequencies in each bit.
from . import config  # Match the sender's timing and pitches.


def tone_strength(chunk, frequency):  # Measure one pitch in a short piece of audio.
    spectrum = np.fft.rfft(chunk)  # Split the sound into frequency bins.
    frequencies = np.fft.rfftfreq(len(chunk), d=1 / config.SAMPLE_RATE)  # Find each bin's pitch in Hz.
    closest = np.argmin(np.abs(frequencies - frequency))  # Pick the bin nearest the pitch we want.
    return np.abs(spectrum[closest])  # Return the size of the signal in that bin.


def audio_to_bits(audio):  # Read one bit at a time from the audio.
    size = round(config.SAMPLE_RATE * config.BIT_DURATION)  # Match the number of samples per transmitted bit.
    bits = []  # Collect the recovered bits in order.
    for start in range(0, len(audio) - size + 1, size):  # Visit only complete chunks, one bit apart.
        chunk = audio[start:start + size]  # Take exactly one bit's worth of audio.
        zero = tone_strength(chunk, config.FREQ_ZERO)  # Measure the zero tone.
        one = tone_strength(chunk, config.FREQ_ONE)  # Measure the one tone.
        bits.append(1 if one > zero else 0)  # Choose the stronger tone, using zero for a tie.
    return bits  # Pass the recovered bits back for text decoding.
