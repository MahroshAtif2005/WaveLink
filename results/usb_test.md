# USB microphone tone test

30 December 2026 • 20 seconds • 48 kHz mono

The strongest spectral peak was at 2500 Hz, 36.17 dB above its local background and 7.89 dB above the 50 Hz hum. The hum was consistent with mains interference, though the recording alone cannot identify its source.

| Frequency | Mean bin level (dB re 1 FS²) | Local background (dB re 1 FS²) | Above background |
| ---: | ---: | ---: | ---: |
| 2500 Hz | −59.69 | −95.86 | +36.17 dB |
| 50 Hz | −67.59 | −93.10 | +25.51 dB |

![Spectrogram from 0 to 6 kHz with detailed views of the 2500 Hz tone and 50 Hz hum](usb_test_spectrogram.png)

The spectrogram uses 100 ms Hann windows spaced 20 ms apart. The measurements use 1 second Hann windows spaced 250 ms apart, giving 1 Hz bins. Power was averaged across the recording before conversion to decibels. Each local background is the mean power per bin from 5 to 25 Hz on both sides of the target. These values measure how far each peak rises above nearby frequencies. They do not measure packet decoding performance.
