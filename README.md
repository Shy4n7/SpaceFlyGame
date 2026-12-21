# Space Fly Game

**A webcam space shooter you play with hand gestures, built with MediaPipe and OpenCV.**

![Flying the ship with one hand and shooting with the other](docs/demo.gif)

*Recorded by running the game on frames built from MediaPipe's public sample hand photos, not a live webcam.*

## Controls

The screen is split in half. Each half reads one hand.

| Side of the screen | Gesture | Action |
|---|---|---|
| Left | Open hand | Move the ship up |
| Left | Fist | Move the ship down |
| Right | Index finger up | Shoot |

Press `q` to quit.

## Features

- Two-hand control with a different job for each hand
- Asteroids that respawn when shot or when they leave the screen
- Transparent sprites blended over the live camera view

## Tech stack

Python, MediaPipe Hands, OpenCV, NumPy

## How to run

You need Python 3.9 to 3.12 and a webcam. The pinned MediaPipe version has no build for Python 3.13 or newer.

```bash
git clone https://github.com/Shy4n7/SpaceFlyGame.git
cd SpaceFlyGame
pip install -r requirements.txt
python fly_game.py
```

Run it from the project folder, because the images are loaded by relative path.

## Limitations

- There is no score, and asteroids do not damage the ship.
- A fist on the right side is detected as "boost", but boost does nothing yet.

## What I learned

- An open hand, a fist and a pointing finger can be told apart by comparing each fingertip with the joint below it.
- Splitting the screen by wrist position is a simple way to give each hand its own controls.
- Drawing a PNG with transparency in OpenCV means blending the alpha channel by hand.

## License

[MIT](LICENSE)
