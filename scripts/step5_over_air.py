# Send text through the room and use the recorded marker to locate the first bit.

import sys  # Tell Python where to find the project code.
from pathlib import Path  # Locate the project and recordings folders.
import numpy as np  # Give each microphone sample a time.
import matplotlib.pyplot as plt  # Show the waveform and the changing pitches.
from scipy.io import wavfile  # Save the sent and received sounds.

root = Path(__file__).resolve().parent.parent  # Go up from scripts to the project root.
sys.path.insert(0, str(root / "src"))  # Let Python import the wavelink package.
from wavelink.config import SAMPLE_RATE, BIT_DURATION  # Use the sender's timing to read the bits.
from wavelink.encoder import text_to_bits  # Turn the message into bits.
from wavelink.framing import make_frame, find_start  # Add the marker and find it again.
from wavelink.audio_io import play_and_record  # Send the sound through the room.
from wavelink.demodulator import audio_to_bits  # Detect the recorded data tones.
from wavelink.decoder import bits_to_text  # Turn the recovered bits into text.

bits = text_to_bits("hello reef")  # Keep the original bits to check for errors.
frame = make_frame(bits).astype("float32")  # Build the complete sound as 32-bit samples.
wavfile.write(root / "recordings/step5_frame.wav", SAMPLE_RATE, frame)  # Save what we send.
recording = play_and_record(frame)  # Capture what actually reaches the microphone.
wavfile.write(root / "recordings/step5_received.wav", SAMPLE_RATE, recording)  # Save what we hear.

start = find_start(recording)  # Locate the first data sample using the preamble.
seconds = start / SAMPLE_RATE  # Convert the sample position to seconds for plotting.
print(f"Detected data start: {seconds * 1000:.1f} ms")  # Show the timing in milliseconds.
length = len(bits) * round(SAMPLE_RATE * BIT_DURATION)  # Count only the samples needed for the message.
data = recording[start:start + length]  # Leave out the preamble, gap and trailing silence.
if len(data) < length:  # Check that the whole message fits.
    raise ValueError("Recording ends before the last bit.")  # Avoid reporting an incomplete comparison.
received = audio_to_bits(data)  # Decide which pitch won for each bit.
errors = sum(a != b for a, b in zip(bits, received))  # Count the bits that changed in the room.
try:  # The microphone may have picked up a wrong bit.
    text = bits_to_text(received)  # Read the detected bits as UTF-8.
except UnicodeDecodeError:  # Some damaged bytes cannot represent text.
    text = "<invalid UTF-8>"  # Still show the error count and plots.
print("Decoded text:", text)  # Show what the receiver understood.
print(f"Bit errors: {errors}/{len(bits)}")  # Compare the mistakes with the full message length.
print("Round trip OK" if received == bits else "Mismatch")  # Require every bit to match.

time = np.arange(len(recording)) / SAMPLE_RATE  # Label each sample in seconds.
plt.figure(figsize=(11, 6))  # Make room for both views of the recording.
plt.subplot(2, 1, 1)  # Put the waveform on top.
plt.plot(time, recording, linewidth=0.5)  # Show the microphone signal over time.
plt.axvline(seconds, color="red", linestyle="--", label="Data starts")  # Mark the first bit.
plt.legend()  # Explain the red line.
plt.xlim(0, len(recording) / SAMPLE_RATE)  # Match the time range of the spectrogram.
plt.ylabel("Amplitude (full scale = 1)")  # Show how far the signal swings from zero.
plt.xlabel("Time (s)")  # Read the timing in seconds.
plt.subplot(2, 1, 2)  # Put the spectrogram below the waveform.
with np.errstate(divide="ignore"):  # Exact silence has zero power, which has no finite decibel value.
    plt.specgram(recording, Fs=SAMPLE_RATE, NFFT=1024, noverlap=768, cmap="inferno", vmin=-100, vmax=-40)  # Use brighter colors for stronger tones.
plt.ylim(0, 5000)  # Keep all three pitches in view.
plt.xlim(0, len(recording) / SAMPLE_RATE)  # Line up the two time axes.
plt.ylabel("Frequency (Hz)")  # Read pitch from bottom to top.
plt.xlabel("Time (s)")  # Follow the bits from left to right.
plt.tight_layout()  # Leave room for labels.
plt.show()  # Open the figure for inspection.
