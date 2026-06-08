# utils.py - Strong smoothing helper
import cv2
import os
from datetime import datetime
from collections import deque

history = deque(maxlen=5)

def smooth_point(current, previous, alpha=0.4):
    history.append(current)
    ax = int(sum(p[0] for p in history) / len(history))
    ay = int(sum(p[1] for p in history) / len(history))
    averaged = (ax, ay)
    if previous is None:
        return averaged
    x = int(alpha * averaged[0] + (1 - alpha) * previous[0])
    y = int(alpha * averaged[1] + (1 - alpha) * previous[1])
    return (x, y)

def save_note(canvas_image, text="", folder="saved_notes"):
    os.makedirs(folder, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    img_path = f"{folder}/note_{ts}.png"
    cv2.imwrite(img_path, canvas_image)
    if text:
        with open(f"{folder}/note_{ts}.txt", "w") as f:
            f.write(text)
    print(f"Saved -> {img_path}")
    return img_path
