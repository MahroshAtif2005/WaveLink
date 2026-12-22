# wavelink

wavelink is a low-cost underwater acoustic modem project. The goal is to use frequency-shift keying (FSK) to turn text into audio tones on a laptop. A piezo disc will transmit the tones through water, and a hydrophone will record them for the laptop to decode back into text.

## Setup

From the project root on macOS, create and activate a virtual environment, then install the dependencies.

```sh
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

Run the first experiment with the environment active.

```sh
python scripts/step1_beep.py
```

The script is a placeholder and exits silently until you implement it.

## Results
