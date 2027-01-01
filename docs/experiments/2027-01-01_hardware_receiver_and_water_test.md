# 1 January 2027 | Hand-soldered receiver and first tub test

## Aim

Could I receive a WaveLink packet on a piezo disc I soldered myself, first in air and then underwater?

## Hardware build

<p align="center">
  <img src="../images/2027-01-01_soldering.jpg" width="640" alt="Hands holding a soldering iron and feeding solder onto a cable joint"><br>
  <em>Soldering the cable joints.</em>
</p>

| First piezo disc | Early cable joints |
| --- | --- |
| ![Discoloured piezo disc beside a red wire](../images/2027-01-01_first_disc_overheated.jpg) | ![Red and white cable with exposed solder joints at the jack](../images/2027-01-01_early_cable_joints.jpg) |
| My first soldering attempt: too much heat discoloured the disc and it stopped working properly. | Early hand-soldered cable joints. Finger tests showed weak and noisy contacts, and I traced a broken conductor in this cable, so I switched to a factory aux cable to rule out the wiring as a variable and focus on the receiver. |

## Hardware setup

- Receiver: piezo disc with the green aux wire soldered to the centre electrode (signal) and black to the brass back (ground). I covered the joints with hot glue.
- Recorder: aux plug into the mic input of a USB sound adapter connected to my MacBook. I recorded one channel at 48 kHz without an external preamp.
- Transmitter: phone speaker playing the 300 ms per bit WAV for `hello reef`. The two data tones were 1500 and 2500 Hz. The preamble was 4000 Hz.
- Water setup: a plastic tub about 31–34 cm across, tap water and two ziplock bags. I pressed out the air and sealed the disc and phone separately. Both rested on the bottom.

![Bagged phone and wired piezo disc on opposite sides of the plastic tub, with a spectrogram on the laptop screen](../images/2027-01-01_tub_setup.jpg)

## Method

1. **Tone off and on.** With the phone on the soldered disc, I recorded 20 seconds. I compared the RMS level just before the 2500 Hz tone (5.5–6.5 s) with the first second of the tone (6.5–7.5 s).
2. **In air.** I played the packet with the phone on the disc. Then I repeated the test with each device in its own bag.
3. **First tub attempt, 18:42.** The preamble played in air before the phone was underwater. The receiver missed it. I added 10 seconds of silence to the beginning of the transmit WAV to give myself time to lower the phone.
4. **About 30 cm.** I placed the phone and disc on opposite sides of the tub and sent three delayed packets.
5. **Silent control, 19:05.** I left the phone in the water without playing the file. I checked whether the receiver would detect a packet anyway.
6. **About 20 cm.** I recorded three more transmissions. For the last one, I pressed play before starting the listener. The preamble still fell inside the recording, 1.250 s from the start.

**Excluded attempts.** The 19:08:56 setup recording had no transmission. I replayed it and found no sustained preamble. I excluded it from the results. Between the second and third saved 20 cm runs, the USB adapter moved and the listener crashed with a segmentation fault. No WAV was saved, so I repeated the run.

## Results

**All six underwater transmissions decoded as `hello reef` and passed CRC.** There were zero errors in 480 message bits. The failed timing attempt and silent control had no detected packet, so neither has a bit error count or a CRC to check.

Times are Dubai local time. Both signal-to-noise ratios (SNR) and the median decision margin are in dB. A dash means unavailable. Margin compares the expected tone with the competing tone for each of the 80 message bits.

| Time | Stage | Decoded text | CRC | Bit errors | Broadband SNR | Narrowband SNR | Median margin |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| 18:01:42 | Air, soldered disc | hello reef | Pass | 0/80 | −21.23 | 41.84 | 28.73 |
| 18:20:42 | Air, both bagged | hello reef | Pass | 0/80 | 15.04 | 60.36 | 47.02 |
| 18:42:26 | Tub, preamble played in air | No detection | — | — | — | — | — |
| 18:49:01 | Tub, ~30 cm | hello reef | Pass | 0/80 | 22.16 | 63.17 | 54.24 |
| 18:53:30 | Tub, ~30 cm | hello reef | Pass | 0/80 | — | — | 55.99 |
| 18:55:12 | Tub, ~30 cm | hello reef | Pass | 0/80 | 19.46 | 58.18 | 57.24 |
| 19:05:58 | Control, silent phone in water | No detection | — | — | — | — | — |
| 19:10:22 | Tub, ~20 cm | hello reef | Pass | 0/80 | 18.13 | 62.12 | 50.94 |
| 19:13:12 | Tub, ~20 cm | hello reef | Pass | 0/80 | 25.68 | 68.15 | 59.74 |
| 19:19:42 | Tub, ~20 cm | hello reef | Pass | 0/80 | — | — | 60.81 |

![Median decision margin by stage for the eight decoded packets, with no detection in the silent control](../../results/2027-01-01_water_test_margin.png)

**Replay check.** I reran `step7_listen.analyze()` on all 11 saved Step 7 WAVs. The ten runs with saved listener output matched the private CSV at the printed precision, including missing values. The 19:19 run had no CSV row or terminal transcript to check against. Its results come from the WAV. I used the corrected ~20 cm distance for the later series. The original labels for 19:10 and 19:13 were wrong.

## Observations

- RMS rose from 0.000352 to 0.020005 of full scale. That gives **35.09 dB** using 20 × log₁₀(on RMS / off RMS).
- Both SNR readings improved after bagging. I had just one run in each air setup, so I couldn't separate the effect of the bags from placement or contact pressure.
- At 18:53 and 19:19, the loudest 10 ms in the background window had 15.05 and 22.48 times the median power, respectively. Both exceeded the listener's 10× limit. It skipped both SNR estimates but could still measure the tone margin and decode the packet.
- The mean of the three run medians was **55.82 dB at 30 cm** and **57.16 dB at 20 cm**. The difference was **1.34 dB**. At 20 cm alone, the spread was **9.87 dB** (50.94–60.81). I couldn't see a clear distance effect at this scale. Placement and reflections could have mattered more, but I didn't vary them independently.
- The water runs had my highest margins so far. My 30 December taped-contact air run measured 27.01 dB. The silent control supports the link to playback, but it can't tell me how much sound travelled through the tub bottom.

## Limitations

The small tub had reflecting walls. Both devices touched the plastic. I refilled the tub between some runs, so changes in water level may have changed the surface reflections. I used a phone speaker, tap water and only 300 ms bits. I haven't measured performance in salt water or at shorter bit durations underwater. The test hit a ceiling with no message errors and high margins at both distances. I didn't establish receiver saturation or find the maximum range.

## What I learned

Honestly, the biggest thing I learned today is that most of my problems before weren't the code at all, they were the connections. When I was just holding the wires or taping them, I kept getting hum and weird results. Once I actually soldered the wires onto a fresh disc, it worked first try: a 2500 Hz tone came through about 35 dB above the background, and "hello reef" decoded with 0/80 errors.

Air vs water was the most interesting part for me. In air, with the phone on the disc, my margin was about 28.7 dB. With both in ziplock bags it went up to 47 dB, probably because the phone sat flatter and pressed more evenly. But in water it jumped to around 51 to 61 dB, the strongest I've ever had. I think it's because water carries sound way better than air, since the phone, bag, water and disc are all basically touching. Sound is also about 4x faster in water (around 1480 m/s vs 343 m/s), so the wavelengths are longer. And in my washroom tests in air, echoes messed up my bits when they were short, but in the tub at 300 ms bits I didn't get a single error. I haven't tried shorter bits in water yet, so I can't say how bad echoes are there.

The distance result surprised me. I thought 20 cm would be better than 30 cm, but it wasn't really. The average was 57.1 dB at 20 cm and 55.8 dB at 30 cm, only about 1.3 dB apart, while runs at the same spot changed by up to 10 dB (50.9 to 60.8). So in a tub this small, distance isn't what matters, it's more about how everything is placed: the phone, the bags, the walls, and even the water level. I refilled the water between some runs, so the level went a little up and down, and that changes how the sound bounces off the surface. I think that's part of why the numbers jumped around.

Some practical things I'll remember:
- Piezo discs are easy to damage with heat. My first disc changed colour and stopped working properly, but keeping the iron on for about 2 seconds without pressing down worked fine.
- The bags need all the air pushed out, or they float and block sound.
- The preamble has to play after the phone is already underwater. My first tub test failed because it played in the air, so I made a version with 10 seconds of silence at the start.
- Doing a control run (phone in the water but not playing) matters. It found nothing, which proves my decodes really came from my signal.
- Always do at least 3 runs, because one run can be really misleading.

The signal was so strong the whole time that the tub never pushed it to its limit, so I still don't know how far it can actually go. That's what the sea test is for, and it's where I'll probably need the LM358 preamp. I also want to see what salt water changes.

### References for my notes

- [UCLA Physics, Sound Waves](https://dbauer.physics.ucla.edu/5b/20-sound-waves/) gives the reference speeds and explains the wavelength calculation.
- [Princeton University Press, acoustic impedance and reflection](https://assets.press.princeton.edu/chapters/s9912.pdf#page=13) explains reflection at an air-water boundary. Better coupling in my setup is a possible explanation, not a separate measurement.
- [PI Ceramic, soldering piezo components](https://www.piceramic.com/en/?downloadFileUid=1854&downloadUid=2026&type=5600) describes heat damage. My soldering time was an observation for this disc.
- [Earlier WaveLink washroom trials](../../README.md#bit-duration-sweep) document the short-bit errors in air.

## How to reproduce

Use the hardware listed under [Hardware setup](#hardware-setup) and the USB-capable local scripts. The USB test script and the listener's device option are local changes outside this documentation commit. The WAVs and live log stay private.

```sh
cd ~/Desktop/WaveLink
source venv/bin/activate
python scripts/test_usb_mic.py --seconds 20
python scripts/step7_listen.py --bit-ms 300 --seconds 60 --expected "hello reef" --device "USB Audio"
```

- **Tone check.** Switch the 2500 Hz tone on during the first command. It writes `recordings/usb_test.wav` and replaces any previous test.
- **Air and first attempt.** Play `recordings/step7_hello_reef_300ms.wav` (30.15 s). The first three Step 7 WAVs were 50 s long, so use `--seconds 50` instead of 60 to match those recordings.
- **Water.** Run the 60 s listener once per trial. Play `recordings/step7_hello_reef_300ms_delay10s.wav` (40.15 s). The preamble starts 10.5 s into playback, including the original half-second lead-in. Keep the phone silent for the control. Enter the stage and distance after each run.
- **Replay.** Read the mono 48 kHz files matching `recordings/step7_received_20270101_*_300ms.wav`. Set `config.BIT_DURATION` to 0.300 in memory and pass the samples and `build_packet("hello reef")[8:-8]` to `step7_listen.analyze()`. Compare with the saved fields in `results/step7_results.csv`.

## Next steps

Try a second piezo disc as the transmitter from the MacBook headphone jack. Test longer distances and compare fresh and salt water. If the margin drops, try an LM358 preamp and repeat the same test with and without it.
