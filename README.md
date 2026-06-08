# ✍️ Air Writing — Write in the Air with Your Finger

A computer vision project that lets you write text in the air using your webcam and index finger.

## Features
- Real-time hand tracking using MediaPipe
- Air drawing with index finger
- Gesture controls (1 finger=draw, 2 fingers=pause, open hand=clear)
- Handwriting recognition using EasyOCR
- Save notes as image + text file

## Setup
```bash
pip install opencv-python mediapipe numpy easyocr
```

## Run
```bash
python main.py
```

## Controls
| Gesture / Key | Action |
|---|---|
| ☝️ 1 finger | Draw |
| ✌️ 2 fingers | Stop / Lift pen |
| 🖐️ Open hand | Clear screen |
| S | Save note |
| R | Recognize text (OCR) |
| Q | Quit |

## Tech Stack
Python · OpenCV · MediaPipe · EasyOCR · NumPy
