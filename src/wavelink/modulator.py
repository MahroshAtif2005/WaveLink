# In text -> bits -> audio -> bits -> text, this module turns bits into audio.

import numpy as np  # Use NumPy to build and join sound waves.
from . import config  # Use the same timing and pitches as the receiver.


def bits_to_audio(bits):  # Make one continuous audio signal from a list of bits.
    size = round(config.SAMPLE_RATE * config.BIT_DURATION)  # Count the samples in one bit.
    time = np.arange(size) / config.SAMPLE_RATE  # Give each sample a time in seconds.
    fade_size = round(config.SAMPLE_RATE * config.FADE_DURATION)  # Convert the fade length to samples.
    fade = np.linspace(0, 1, fade_size)  # Make a gradual rise from silence to full tone level.
    tones = []  # Collect the tones in message order.
    for bit in bits:  # Give each bit its own tone.
        frequency = config.FREQ_ZERO if bit == 0 else config.FREQ_ONE  # Pick the pitch for this bit.
        tone = config.VOLUME * np.sin(2 * np.pi * frequency * time)  # Make a sine wave at that pitch.
        tone[:fade_size] *= fade  # Ease into the tone to avoid a click.
        tone[-fade_size:] *= fade[::-1]  # Reverse the fade to end in silence.
        tones.append(tone)  # Keep this tone after the previous one.
    return np.concatenate(tones) if tones else np.array([])  # Join the tones, or return empty audio for no bits.
