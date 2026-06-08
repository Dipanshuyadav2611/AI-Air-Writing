# canvas.py - Optimized neon glow drawing
import cv2
import numpy as np
from utils import smooth_point, save_note

class Canvas:
    def __init__(self, width=1280, height=720):
        self.width  = width
        self.height = height
        self.layer_glow = np.zeros((height, width, 3), dtype=np.uint8)
        self.layer_core = np.zeros((height, width, 3), dtype=np.uint8)
        self.prev_point = None
        self.cached_blur = None

        # Thick premium neon colors
        self.color_core = (200, 255, 255)  # bright white-yellow core
        self.color_glow = (0,   180, 255)  # deep golden glow
        self.thick_core = 4
        self.thick_glow = 18              # thick glow = premium look

    def draw(self, point):
        smooth = smooth_point(point, self.prev_point, alpha=0.4)
        if self.prev_point is not None:
            dx   = smooth[0] - self.prev_point[0]
            dy   = smooth[1] - self.prev_point[1]
            dist = (dx*dx + dy*dy) ** 0.5
            if dist < 60:
                cv2.line(self.layer_glow, self.prev_point, smooth,
                         self.color_glow, self.thick_glow, cv2.LINE_AA)
                cv2.line(self.layer_core, self.prev_point, smooth,
                         self.color_core, self.thick_core, cv2.LINE_AA)
                self.cached_blur = None  # reset cache on new stroke
        self.prev_point = smooth

    def get_neon_overlay(self):
        # Only blur when something new is drawn
        if self.cached_blur is None:
            self.cached_blur = cv2.GaussianBlur(self.layer_glow, (21, 21), 0)
        neon = cv2.addWeighted(self.cached_blur, 0.85, self.layer_core, 1.0, 0)
        return neon

    def overlay(self, frame):
        neon = self.get_neon_overlay()
        gray = cv2.cvtColor(neon, cv2.COLOR_BGR2GRAY)
        _, mask  = cv2.threshold(gray, 8, 255, cv2.THRESH_BINARY)
        mask_inv = cv2.bitwise_not(mask)
        bg = cv2.bitwise_and(frame, frame, mask=mask_inv)
        fg = cv2.bitwise_and(neon,  neon,  mask=mask)
        return cv2.add(bg, fg)

    def stop_drawing(self):
        self.prev_point = None

    def clear(self):
        self.layer_glow[:] = 0
        self.layer_core[:] = 0
        self.cached_blur   = None
        self.prev_point    = None

    def get_canvas(self):
        return self.get_neon_overlay()

    def save(self, text=""):
        save_note(self.get_canvas(), text)
