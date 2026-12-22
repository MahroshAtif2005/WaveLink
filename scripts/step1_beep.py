# A sample is one number that tells the speaker how far to move at one instant.
# The sample rate is how many of those numbers we play each second.
# In sin(2 * pi * frequency * time), frequency * time counts cycles.
# Each cycle spans 2 * pi radians, so sine repeats smoothly to make a tone.

import numpy as np  # Use NumPy to calculate all the samples at once.
import sounddevice as sd  # Use sounddevice to send samples to the speakers.

SAMPLE_RATE = 48000  # Play 48,000 samples per second.
DURATION = 1.0  # Give each tone one second.
FREQ_ZERO = 1500  # Use 1,500 cycles per second for the future bit 0.
FREQ_ONE = 2500  # Use 2,500 cycles per second for the future bit 1.
VOLUME = 0.3  # Limit the wave to 30% of full amplitude.
FADE_DURATION = 0.010  # Take 10 milliseconds to ease in and out.
GAP_DURATION = 0.3  # Separate the tones with 0.3 seconds of silence.


def make_tone(frequency, duration):  # Build one tone at the requested pitch and length.
    count = int(SAMPLE_RATE * duration)  # Convert seconds to a whole number of samples.
    time = np.arange(count) / SAMPLE_RATE  # Give each sample a time in seconds, starting at zero.
    tone = VOLUME * np.sin(2 * np.pi * frequency * time)  # Calculate the wave at each time.
    # A sudden jump between silence and sound can cause a click, so ease the volume up and down.
    fade_count = int(SAMPLE_RATE * FADE_DURATION)  # Find how many samples fit in 10 ms.
    fade = np.linspace(0, 1, fade_count)  # Make evenly spaced multipliers from zero to one.
    tone[:fade_count] *= fade  # Gradually raise the start from silence to full tone level.
    tone[-fade_count:] *= fade[::-1]  # Reverse the multipliers to end in silence.
    return tone  # Give the finished samples back to the caller.


zero = make_tone(FREQ_ZERO, DURATION)  # Make the lower tone first.
one = make_tone(FREQ_ONE, DURATION)  # Make the higher tone second.
print("Bit 0 samples:", len(zero))  # Check the lower tone's sample count.
print("Bit 1 samples:", len(one))  # Check the higher tone's sample count.
silence = np.zeros(int(SAMPLE_RATE * GAP_DURATION))  # Fill the gap with zero samples.
audio = np.concatenate((zero, silence, one))  # Join the sounds so the gap lasts exactly 0.3 seconds.
sd.play(audio, SAMPLE_RATE, device="MacBook Pro Speakers")  # Play through the built-in speakers.
sd.wait()  # Keep the script running until playback finishes.
