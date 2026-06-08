# hand_tracker.py - MediaPipe hand tracking
import mediapipe as mp
import cv2
import os
import urllib.request

MODEL_PATH = "hand_landmarker.task"
if not os.path.exists(MODEL_PATH):
    print("Downloading hand model...")
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
        "hand_landmarker/float16/1/hand_landmarker.task",
        MODEL_PATH
    )
    print("Model ready!")

from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

class HandTracker:
    def __init__(self):
        base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=0.3,
            min_hand_presence_confidence=0.3,
            min_tracking_confidence=0.2
        )
        self.detector = vision.HandLandmarker.create_from_options(options)

    def find_hand(self, frame):
        rgb      = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result   = self.detector.detect(mp_image)
        if result.hand_landmarks:
            return result.hand_landmarks[0]
        return None

    def get_fingertip(self, landmarks, frame_shape=(720, 1280)):
        h, w  = frame_shape
        tip   = landmarks[8]
        x     = int(tip.x * w)
        y     = int(tip.y * h)
        # Clamp to frame
        x = max(0, min(w-1, x))
        y = max(0, min(h-1, y))
        return (x, y)
