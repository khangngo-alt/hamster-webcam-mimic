# Hamster Webcam Mimic

Your webcam watches your face and hands, and a hamster copies you.

| You do this | Hamster picture |
|---|---|
| Rest your face, or turn away | `calm` |
| Smile or open your mouth | `laughing` |
| Clench your teeth and show the bottom row | `gritted_teeth` |
| Lower your eyebrows and squint | `suspicious` |
| Look down, as if writing | `writing` |
| Hold up both hands | `six_seven` |
| Make a finger heart (thumb and index finger crossed) | `finger_heart` |

Everything runs on your own computer. The program does not save or upload your video.

## Run it

You need a webcam and Python 3.10 or newer (`python3 --version` tells you). On a Mac you also need Apple silicon (M1 or later).

```
git clone https://github.com/khangngo-alt/hamster-webcam-mimic.git
cd hamster-webcam-mimic
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python hamster_mimic.py
```

On Windows, use `.venv\Scripts\activate` in place of the `source` line.

The first time, macOS asks whether your terminal may use the camera. Allow it, then run the last line again if the camera did not start. Two windows open: "You" and "Hamster". Click one of them and press `q` to quit.

## Make it more or less sensitive

The "You" window shows live numbers between 0 and 1. If your smile only reaches 0.30, lower `SMILE_LEVEL` in `expressions.py` to 0.25.

## Change or add a hamster

To change a picture, replace the file in `faces/` and keep its name. To add one, save a new PNG in `faces/` and add a rule to `choose_face` in `expressions.py` that returns its file name without `.png`.

## Files

- `hamster_mimic.py`: the program you run. Camera, tracking and windows.
- `expressions.py`: the rules that pick a hamster.
- `faces/`: the hamster pictures.
- `models/`: Google's ready-made MediaPipe face and hand models.
