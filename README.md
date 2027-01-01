# WaveLink

WaveLink is a Python modem that sends text through sound to explore low-cost underwater communication.

**Latest results (1 Jan 2027)** · [A hand-soldered piezo receiver decoded all six underwater packets at about 20 cm and 30 cm in a tap-water tub, with zero message bit errors.](docs/experiments/2027-01-01_hardware_receiver_and_water_test.md)

<table align="center">
  <tr>
    <td align="center" valign="top" width="300">
      <img src="docs/images/2027-01-01_tub_setup_readme.jpg" height="280" alt="Bagged phone and piezo receiver in a tub of tap water, with the laptop behind them"><br>
      <sub><em>My first underwater test: phone and hand-soldered piezo receiver in a tap-water tub.</em></sub>
    </td>
    <td align="center" valign="top">
      <img src="docs/images/2027-01-01_soldering.jpg" height="280" alt="Hands holding a soldering iron and feeding solder onto a cable joint"><br>
      <sub><em>Soldering the cable joints.</em></sub>
    </td>
  </tr>
</table>

## Why I'm building this

I'm a Computer Science (AI) student who wants to use technology to help protect and understand the ocean. I've always been curious about how underwater robots communicate, so I started this personal research project to learn underwater acoustics through hands on experiments.

## Key findings so far

- WaveLink decoded messages without errors at 1 m and 3 m in air.
- In the washroom, echoes took 120–160 ms to fade. They carried over into the next 100 ms bit, causing inter-symbol interference.
- Increasing bit duration from 100 ms to 300 ms cut the washroom bit error rate from 36.67% to 1.67%.
- Sliding the phone 5 cm shifted the balance between 2500 Hz and 1500 Hz by about 11 dB. Errors flipped from ones read as zeros to zeros read as ones. At +10 cm, two of three messages decoded correctly. This pattern is consistent with multipath fading.
- The CRC caught all 17 recorded packets with message bit errors.
- My hand-soldered piezo receiver picked up the 2500 Hz tone about 35 dB above the background. In air, it decoded `hello reef` with 0/80 bit errors.
- In a tub of tap water, all 6 packets decoded with zero bit errors, three at about 20 cm and three at about 30 cm. Median decision margins ranged from 51 to 61 dB. Distance had no clear effect at this scale. With the phone silent, the receiver detected no packet. [1 Jan experiment log](docs/experiments/2027-01-01_hardware_receiver_and_water_test.md)

## Status and next steps

I've finished the in-air experiments and my first underwater tub test. Next I'll build a piezo transmitter driven by a PAM8403 amplifier. If the decision margin drops, I'll try an LM358 preamp on the receiver.

Then I'll test WaveLink in the sea near Ajman. How far can WaveLink send a message through seawater? How do waves and echoes affect decoding?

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

For the hardware tests, I plugged the piezo receiver into a USB sound adapter. I selected it with `--device "USB Audio"` in my local version of `scripts/step7_listen.py`. The version on GitHub doesn't support this flag yet.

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

The [38-trial snapshot](results/step7_trials.csv) includes the original 13 trials below, the December 26 sweep, a separate 1 m check and 12 position trials. Labels are cleaned and nonprinting characters escaped. Blank cells indicate unavailable or unmeasured values. The two original washroom trials were replayed to calculate margins and per-bit statistics.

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

Both original washroom trials exceeded 60 dB narrowband SNR. Every message error was a zero read as a one. Shifting the start by 20 ms reduced errors to 20/80 and 9/80. The measured tone decay times of 120–160 ms exceeded the 100 ms bit period, consistent with interference between successive bits.

![Timing sweeps and measured decay of both data tones in the washroom and a successful 3 m reference](results/step7_washroom_analysis.png)

### Bit-duration sweep

On December 26, three washroom runs per duration sent the same 80-bit message (`hello reef`). The 19:53 check at 1 m is excluded. The final 300 ms measurement at 20:17:41 was recovered from its WAV because it was missing from the live log.

| Bit duration | Errors per run (out of 80) | Median errors | Median of run margins | 1→0 / 0→1 totals | CRC passes |
| ---: | --- | ---: | ---: | ---: | ---: |
| 100 ms | 40, 26, 22 | 26 | 6.09 dB | 28 / 60 | 0/3 |
| 150 ms | 21, 11, 4 | 11 | 11.13 dB | 4 / 32 | 0/3 |
| 200 ms | 0, 10, 1 | 1 | 22.89 dB | 11 / 0 | 1/3 |
| 300 ms | 3, 1, 0 | 1 | 18.58 dB | 4 / 0 | 1/3 |

Longer bits left more time for echoes to decay. The drop in errors is consistent with reduced inter-symbol interference. At 300 ms the median error count matched 200 ms while the median margin fell. All 15 remaining errors at 200–300 ms were ones read as zeros. Mean received energy in the 2500 Hz bin was lower than in the 1500 Hz bin in all six runs. Frequency-selective fading at 2500 Hz is one possible explanation. These trials cannot separate room effects from speaker or microphone response.

![Individual trials and group medians for message errors and tone decision margin](results/step7_bit_duration_sweep.png)

Run `python scripts/step7_sweep_analysis.py` to print per-run details and regenerate the figure. It replays available local WAVs and uses the snapshot otherwise. Error positions start at 1 in the message, excluding the length and CRC. Each energy value is the mean FFT-bin power over all message bits multiplied by bit duration (full-scale squared seconds), so compare the two frequencies within a run.

### Position test

On December 26, each position had three runs of `hello reef` at 300 ms per bit. With the laptop fixed near the washroom doorway, the phone slid along the sink toward the door without rotating. The table gives medians of run-level measurements. The ratio is `10 log10(E2500 / E1500)` across the 80 message bits.

| Position | Ratio (dB) | Broadband SNR (dB) | Margin (dB) | Errors per run | CRC passes |
| --- | ---: | ---: | ---: | --- | ---: |
| 1 m check | +1.27 | 31.05 | 31.43 | 0, 0, 0 | 3/3 |
| Original | −3.92 | 18.94 | 14.72 | 0, 3, 0 | 2/3 |
| +5 cm | +7.19 | 14.82 | 16.77 | 22, 9, 4 | 0/3 |
| +10 cm | −2.83 | 12.93 | 20.70 | 1, 0, 0 | 2/3 |

At +5 cm, the speaker faced more tile along its fixed axis. A weaker direct path could have given reflections more influence. The 1500 Hz energy fell while 2500 Hz rose relative to the original position, and all 35 errors were zeros read as ones. The reversal at +10 cm is consistent with spatial multipath fading. These measurements cannot establish that line of sight was lost or isolate interference at 2500 Hz from changes at 1500 Hz. Despite the lowest median broadband SNR, +10 cm recovered two packets, suggesting that tone separation also mattered.

![Individual tone energy ratios and per-frequency energies with group medians](results/step7_position_test.png)

## Author

**Mahrosh Atif**

BSc Computer Science (AI), Heriot-Watt University Dubai

[LinkedIn](https://www.linkedin.com/in/mahrosh-atif/)

Feedback and ideas welcome.
