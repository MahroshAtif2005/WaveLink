# In text -> bits -> audio -> bits -> text, both audio stages share these settings.

SAMPLE_RATE = 48000  # Use 48,000 audio samples per second.
BIT_DURATION = 0.1  # Give each bit a tenth of a second.
FREQ_ZERO = 1500  # Use a 1500 Hz tone for a zero.
FREQ_ONE = 2500  # Use a 2500 Hz tone for a one.
VOLUME = 0.3  # Set the peak amplitude to 30% of full scale.
FADE_DURATION = 0.005  # Fade each end of a tone over 5 milliseconds to avoid clicks.

PREAMBLE_FREQ = 4000  # Mark the message with a pitch above both data tones, in Hz.
PREAMBLE_DURATION = 0.3  # Play the marker for 0.3 seconds so it stands out.
GAP_AFTER_PREAMBLE = 0.05  # Wait 50 ms after the marker before sending data.
LEAD_SILENCE = 0.5  # Give the microphone half a second to settle before the marker.
