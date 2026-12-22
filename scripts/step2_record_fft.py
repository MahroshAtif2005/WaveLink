# playrec plays a sound through the speakers while recording the microphone.
# An FFT (Fast Fourier Transform) finds which frequencies are in a sound.
# On the spectrum, x is frequency in hertz and y is the strength of each frequency.

import numpy as np  # Use NumPy to build the tone and analyze the recording.
import sounddevice as sd  # Use sounddevice to play and record together.
from scipy.io import wavfile  # Save the microphone samples as a WAV file.
import matplotlib.pyplot as plt  # Draw the waveform and spectrum.

SAMPLE_RATE = 48000  # Play and record 48,000 samples per second.
DURATION = 1.0  # Play the tone for one second.
TEST_FREQ = 2500  # Set the pitch to test in hertz (cycles per second).
VOLUME = 0.3  # Use 30% of full amplitude.
FADE_DURATION = 0.010  # Ease in and out over 10 milliseconds.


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


tone = make_tone(TEST_FREQ, DURATION)  # Build the sound we want to detect.
devices = ("MacBook Pro Microphone", "MacBook Pro Speakers")  # Name the input first, then the output.
recording = sd.playrec(tone, SAMPLE_RATE, channels=1, device=devices, dtype="float32")  # Record one microphone channel as we play.
sd.wait()  # Wait until all the microphone samples are ready.
samples = recording[:, 0]  # Take every row from the only channel so we have one list of samples.
wavfile.write("recordings/step2_tone.wav", SAMPLE_RATE, samples)  # Save what the microphone heard.

count = len(samples)  # Count the recorded samples to set up the FFT and time axis.
spectrum = np.fft.rfft(samples)  # Split the real microphone signal into frequency components.
strength = np.abs(spectrum)  # Measure the size of each component, ignoring its phase.
frequencies = np.fft.rfftfreq(count, d=1 / SAMPLE_RATE)  # Label each component in Hz using the seconds between samples.
peak = frequencies[np.argmax(strength)]  # Find the frequency at the tallest peak.
print(f"Strongest frequency: {peak:.1f} Hz (expected {TEST_FREQ} Hz)")  # Compare the measurement with the test tone.

fig, (wave, fft) = plt.subplots(2, 1, figsize=(9, 6))  # Stack two plots in one window.
time_ms = np.arange(count) * 1000 / SAMPLE_RATE  # Convert sample positions to milliseconds.
wave.plot(time_ms, samples)  # Plot the recording against time.
wave.set(xlim=(500, 510), xlabel="Time (ms)", ylabel="Amplitude (fraction of full scale)")  # Zoom in past the silent start.
fft.plot(frequencies, strength)  # Draw a peak wherever a frequency is strong.
fft.axvline(TEST_FREQ, color="orange", linestyle="--", linewidth=0.8, alpha=0.65, label=f"Expected {TEST_FREQ} Hz")  # Keep the blue peak visible.
fft.set(xlim=(0, 5000), xlabel="Frequency (Hz)", ylabel="FFT magnitude (arbitrary units)")  # Zoom in on the test range.
fft.legend()  # Explain the dashed line.
fig.tight_layout()  # Leave room for both sets of labels.
plt.show()  # Open the figure for inspection.
