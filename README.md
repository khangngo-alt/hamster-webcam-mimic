# Hamster Webcam Mimic

Your webcam watches your face and hands, and a hamster copies you.

| You do this | Hamster picture |
|---|---|
| Rest your face, or turn away | `calm` |
| Smile or open your mouth | `laughing` |
| Clench your teeth and show the bottom row | `gritted_teeth` |
| Lower your eyebrows and squint | `suspicious` |
| Tip your head down, as if writing | `writing` |
| Hold up both hands | `six_seven` |
| Make a heart: thumb and index finger crossed, or both hands together | `finger_heart` |

Hold a heart sign and hearts float up your camera window like balloons.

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

The first time, macOS asks whether your terminal may use the camera. Click Allow, and the program carries on. Two windows open: "You" and "Hamster". Click one of them and press `q` to quit.

### If the camera does not open

1. Close other apps that use the camera, such as Zoom or FaceTime.
2. On a Mac, open System Settings > Privacy & Security > Camera and turn on the app you typed the commands in, such as Terminal. Quit that app fully with Cmd+Q and open it again.
3. If your app is not in that list, run `tccutil reset Camera`. This makes macOS forget the camera answer for every app, so each one asks again the next time it needs the camera.

After reopening the terminal, run `cd hamster-webcam-mimic`, `source .venv/bin/activate` and `python hamster_mimic.py`.

## Make it more or less sensitive

The "You" window shows live numbers. If your smile only reaches 0.30, lower `SMILE_LEVEL` in `expressions.py` to 0.25.

For the heart, watch `fingertip gap`: smaller means your thumb and index fingertip are closer. If your heart shows 0.75, raise `TOUCH_GAP` to 0.80.

## Change or add a hamster

To change a picture, replace the file in `faces/` and keep its name. To add one, save a new PNG in `faces/` and add a rule to `choose_face` in `expressions.py` that returns its file name without `.png`.

## Files

- `hamster_mimic.py`: the program you run. Camera, tracking and windows.
- `expressions.py`: the rules that pick a hamster.
- `hearts.py`: the hearts that float up like balloons.
- `faces/`: the hamster pictures.
- `models/`: Google's ready-made MediaPipe face and hand models.
