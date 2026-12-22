# Play the frame through the laptop speakers and capture the room with the microphone.

import sounddevice as sd  # Ask macOS for audio devices and use them together.
from .config import SAMPLE_RATE  # Record at the same rate used to make the tones.


def find_device(name_part, kind):  # Find an input or output without relying on a fixed device number.
    for index, device in enumerate(sd.query_devices()):  # Check each available device and its number.
        matches = name_part.lower() in device["name"].lower()  # Match the name regardless of capital letters.
        if matches and device[f"max_{kind}_channels"] > 0:  # Check that it supports the requested direction.
            return index  # Give sounddevice the current device number.
    raise RuntimeError(f"Could not find {kind} device: {name_part}")  # Explain which device is missing.


def play_and_record(audio):  # Listen through the microphone while playing the frame.
    mic = find_device("MacBook Pro Microphone", "input")  # Select the built-in microphone.
    speakers = find_device("MacBook Pro Speakers", "output")  # Select the built-in speakers.
    recording = sd.playrec(audio, SAMPLE_RATE, channels=1, device=(mic, speakers), dtype="float32")  # Record one channel during playback.
    sd.wait()  # Wait for the last samples before reading the recording.
    return recording[:, 0]  # Return the single microphone channel as a one-dimensional array.
