# WaveLink

WaveLink is a Python acoustic modem built to explore low-cost underwater communication. It converts UTF-8 text into audio tones and recovers the message from a microphone recording. **Testing so far has taken place in air**, using a phone speaker and a MacBook Pro microphone. The planned underwater setup uses a piezoelectric transmitter and a hydrophone.

The main experimental question is how reliably a receiver can distinguish successive tones when sound reflects off nearby surfaces. In three new 3 m trials the receiver recovered every message bit. In two open-door washroom trials, the previous tone often persisted into the next bit, even with high measured signal-to-noise ratio (SNR).

## How it works

WaveLink uses binary frequency-shift keying (FSK). A zero is a 1500 Hz tone and a one is a 2500 Hz tone. The receiver compares the two fast Fourier transform (FFT) magnitudes during each bit.

```text
Silence → 4000 Hz preamble → gap → length → UTF-8 message → CRC-8 → silence
500 ms       300 ms         50 ms   1 byte    0–255 bytes    1 byte   500 ms
```

The length counts bytes. CRC-8 checks the length and message using polynomial `0x07` and initial value `0x00`. The receiver uses the detected preamble onset and the known 350 ms marker-plus-gap duration to locate the first length bit. At the default 100 ms per bit, the 96-bit packet for `hello reef` takes 9.6 seconds, or 10.95 seconds including the frame.

## Setup

Run these commands from the project root on macOS with Python 3 installed.

```sh
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python scripts/step3_text_bits.py
```

The last command is a silent check. Expect 80 message bits, the recovered text `hello reef` and `Round trip OK`, followed by a deliberately corrupted example.

The audio experiments select devices named **MacBook Pro Speakers** and **MacBook Pro Microphone**. Allow microphone access for the app running Python when prompted. To see available devices, run `python -m sounddevice`. Start with a comfortable speaker volume.

## Experiments

Run each script from the project root with the virtual environment active.

| Step | Command | What it demonstrates |
| --- | --- | --- |
| 1 | `python scripts/step1_beep.py` | Play the two pitches with short fades to prevent clicks. |
| 2 | `python scripts/step2_record_fft.py` | Record a known tone, inspect the waveform and locate its FFT peak. |
| 3 | `python scripts/step3_text_bits.py` | Convert UTF-8 text to bits and back, then flip one bit. |
| 4 | `python scripts/step4_software_loopback.py` | Play a message and decode the in-memory waveform at several simulated noise levels. |
| 5 | `python scripts/step5_over_air.py` | Synchronise to a preamble, decode microphone audio and display a spectrogram. |
| 6 | `python scripts/step6_checksum.py` | Detect deliberate bit flips and receive a variable-length packet over air. |
| 7 | `python scripts/step7_send.py` | Generate a WAV for a separate phone transmitter. Follow the receiver instructions below. |

## Step 7 — Phone-to-laptop trials

1. Generate a mono, 48 kHz, 16-bit WAV. The sender writes the file without playing it.

   ```sh
   python scripts/step7_send.py "hello reef" --bit-ms 100
   ```

2. AirDrop `recordings/step7_hello_reef_100ms.wav` to the phone and cue it at the beginning. Start the listener on the laptop.

   ```sh
   python scripts/step7_listen.py --expected "hello reef" --bit-ms 100 --seconds 30
   ```

3. When recording starts, play the file once through the phone speaker. Leave enough time for playback to finish. Enter a label such as `1m`, `3m` or `washroom-open` after recording. The received header determines the packet length. The expected text lets the listener score message bits independently of the CRC.
4. Repeat at the next position, keeping volume and orientation constant. Run `python scripts/step7_plot.py` to compare bit errors and both SNR estimates across trials.

For a controlled timing experiment, change `--bit-ms` on **both** commands and transfer the matching WAV. Keep the phone and microphone in the same positions.

| ms per bit | Raw bits/s | WAV length for `hello reef` | Suggested recording time |
| ---: | ---: | ---: | ---: |
| 100 | 10 | 10.95 s | 30 s |
| 150 | 6.67 | 15.75 s | 35 s |
| 200 | 5 | 20.55 s | 40 s |
| 300 | 3.33 | 30.15 s | 50 s |

The listener saves a timestamped recording under `recordings/` and appends a row to `results/step7_results.csv`. Both stay local. The plot script reads this live log after the first labelled trial.

## Results and limitations

The [13-trial snapshot](results/step7_trials.csv) contains the original outcomes at 100 ms per bit. Three command strings entered as labels were replaced with the documented distances, and nonprinting characters in corrupted text are escaped. Blank readings mean unavailable. The snapshot predates automatic decision-margin logging.

| Condition | Packets passing CRC | Message errors |
| --- | ---: | --- |
| 1 m | 4/4 | 0/80 in each trial |
| 3 m, original detector | 1/4 | 0/80 on the detected packet, three missed preambles |
| 3 m, revised detector, new trials | 3/3 | 0/80 in each trial |
| Washroom, door open | 0/2 | 26/80 and 19/80 |

### Why the preamble detector changed

The original detector required 150 consecutive milliseconds above half the peak FFT magnitude. One 3 m trial reached only 145 ms. The revised detector uses a rolling median and a background threshold, then requires 54 of 60 measurements to pass. Replaying the same four 3 m recordings located all four preambles and recovered three valid packets. These replays are separate from the three new trials above.

![Four 3 m recordings showing the original 4000 Hz threshold and longest uninterrupted detections](results/step7_preamble_3m.png)

### Why high SNR can coexist with errors

Broadband SNR counts all frequencies. Narrowband SNR counts the two FSK bins. Both compare the eight header tones with a 300 ms background interval ending 50 ms before the preamble. The receiver subtracts estimated background power from total power, divides by background power and converts the ratio to decibels. FFT bin width changes with bit duration.

The **median tone decision margin** compares the expected tone with its competitor for each message bit, using 10 times the base-10 logarithm of their power ratio. A negative value for a bit means the competing tone was stronger. A positive median can still hide individual errors.

Both washroom trials exceeded 60 dB narrowband SNR. Every message error was a zero read as a one. Shifting the start by 20 ms reduced errors to 20/80 and 9/80. The measured tone decay times of 120–160 ms exceeded the 100 ms bit period, consistent with interference between successive bits. The sample is small, and the longer bit durations remain to be tested in the room.

![Timing sweeps and measured decay of both data tones in the washroom and a successful 3 m reference](results/step7_washroom_analysis.png)
