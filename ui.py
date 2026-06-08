# ui.py - Premium cinematic HUD overlay
import cv2
import numpy as np

MODE_CONFIG = {
    0: ("  NO HAND",    (70,  70,  70)),
    1: ("✍  WRITING",   (0,  220, 255)),
    2: ("⏸  PEN UP",    (0,  180, 255)),
    5: ("🗑  CLEARING",  (0,   80, 255)),
}

def _semi_bar(frame, x1, y1, x2, y2, alpha=0.72):
    """Draw a semi-transparent dark bar."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (8, 8, 8), -1)
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

def draw_ui(frame, fingers_up, recognized_text="", fps=0):
    h, w = frame.shape[:2]

    # ── Top bar ───────────────────────────────────────────
    _semi_bar(frame, 0, 0, w, 58)
    cv2.line(frame, (0, 58), (w, 58), (0, 180, 255), 1)

    # Mode pill
    label, color = MODE_CONFIG.get(fingers_up, ("...", (130, 130, 130)))
    cv2.putText(frame, label, (18, 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.82, color, 2, cv2.LINE_AA)

    # Title
    cv2.putText(frame, "AI  AIR  WRITING", (w // 2 - 130, 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 200, 255), 2, cv2.LINE_AA)

    # FPS counter
    cv2.putText(frame, f"FPS {int(fps)}", (w - 100, 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (80, 80, 80), 1, cv2.LINE_AA)

    # ── Bottom hint bar ───────────────────────────────────
    _semi_bar(frame, 0, h - 34, w, h, alpha=0.65)
    cv2.line(frame, (0, h - 34), (w, h - 34), (0, 100, 180), 1)
    hints = "☝ Write   ✌ Pause   🖐 Clear   R=Read   S=Save   Q=Quit"
    cv2.putText(frame, hints, (16, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, (100, 100, 100), 1, cv2.LINE_AA)

    # ── Recognized text bar ───────────────────────────────
    if recognized_text:
        _semi_bar(frame, 0, h - 80, w, h - 36)
        cv2.line(frame, (0, h - 80), (w, h - 80), (0, 200, 255), 1)
        cv2.putText(frame, f"  {recognized_text}",
                    (16, h - 52), cv2.FONT_HERSHEY_SIMPLEX,
                    0.72, (0, 255, 200), 2, cv2.LINE_AA)

def draw_fingertip_cursor(frame, point, drawing=False):
    """Glowing cursor ring at fingertip."""
    if point is None:
        return
    color_outer = (0, 180, 255) if drawing else (50, 50, 50)
    color_inner = (200, 255, 255) if drawing else (80, 80, 80)
    cv2.circle(frame, point, 14, color_outer, 1, cv2.LINE_AA)
    cv2.circle(frame, point,  5, color_inner, -1, cv2.LINE_AA)
    if drawing:
        # Extra glow ring when actively drawing
        cv2.circle(frame, point, 20, (0, 100, 180), 1, cv2.LINE_AA)

def draw_hand_landmarks_glow(frame, landmarks):
    """Draw subtle glowing dots on all hand landmarks."""
    if not landmarks:
        return
    h, w = frame.shape[:2]
    for lm in landmarks:
        cx = int(lm.x * w)
        cy = int(lm.y * h)
        cv2.circle(frame, (cx, cy), 3, (0, 120, 180), -1, cv2.LINE_AA)
