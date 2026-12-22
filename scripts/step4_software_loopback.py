# Test text -> bits -> audio -> bits -> text using the audio array directly, without a microphone.

import sys  # Let Python look for our package in src.
from pathlib import Path  # Find the project folder from this script's location.
import numpy as np  # Generate random noise for the test.
import sounddevice as sd  # Play the clean message through the speakers.
from scipy.io import wavfile  # Save the clean audio for later listening.

root = Path(__file__).resolve().parent.parent  # Go up from scripts to the project root.
sys.path.insert(0, str(root / "src"))  # Look inside src when importing wavelink.
from wavelink.config import SAMPLE_RATE, BIT_DURATION  # Use the modem's timing for playback and reporting.
from wavelink.encoder import text_to_bits  # Turn text into bits using Step 3.
from wavelink.modulator import bits_to_audio  # Turn the bits into tones.
from wavelink.demodulator import audio_to_bits  # Recover bits by comparing the two pitches.
from wavelink.decoder import bits_to_text  # Turn the bits back into text using Step 3.

NOISE_LEVELS = [0.0, 0.1, 0.3, 0.6, 1.0, 2.0]  # Increase the noise from none to strong.

message = "hello reef"  # Choose a message we can check.
bits = text_to_bits(message)  # Get the original bits for comparison.
audio = bits_to_audio(bits)  # Build the complete sound in memory.
print(f"Duration: {len(audio) / SAMPLE_RATE:.2f} seconds")  # Divide samples by samples per second.
print(f"Bit rate: {1 / BIT_DURATION:g} bits per second")  # Count how many bits fit in one second.
wavfile.write(root / "recordings/step4_message.wav", SAMPLE_RATE, audio.astype("float32"))  # Save a 32-bit WAV.
sd.play(audio, SAMPLE_RATE, device="MacBook Pro Speakers")  # Play only the clean signal.
sd.wait()  # Let the message finish playing.

received = audio_to_bits(audio)  # Read the original array directly, without recording the room.
decoded = bits_to_text(received)  # Convert the detected bits back to letters.
print("Decoded text:", decoded)  # Show what the receiver read.
print("Round trip OK" if decoded == message else "Mismatch")  # Check against the original message.

rng = np.random.default_rng(42)  # Fix the seed so repeated runs give the same test.
noise = rng.standard_normal(len(audio))  # Generate one random noise value per sample.
for level in NOISE_LEVELS:  # Try the same noise pattern at increasing strengths.
    noisy_audio = audio + level * noise  # Add noise without changing the clean audio.
    received = audio_to_bits(noisy_audio)  # Detect the bits again with noise present.
    errors = sum(a != b for a, b in zip(bits, received))  # Count positions where the bits differ.
    try:  # Check whether the noisy bits still form readable UTF-8.
        text = bits_to_text(received)  # Decode the noisy message.
    except UnicodeDecodeError:  # A wrong bit can make a byte sequence invalid.
        text = "<invalid UTF-8>"  # Report the problem and continue testing.
    print(f"Noise {level:.1f}: {text!r} | {errors}/{len(bits)} bit errors")  # Show the text and error count together.
