# main.py - AI Air Writing - Fully Optimized
import cv2
import time
import numpy as np
from hand_tracker import HandTracker
from canvas import Canvas
from gesture import GestureDetector
from utils import save_note
from PIL import ImageFont, ImageDraw, Image

# ── Emoji text ────────────────────────────────────────────
def put_emoji_text(frame, text, pos, size=22, color=(255,255,255)):
    img_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw    = ImageDraw.Draw(img_pil)
    try:    font = ImageFont.truetype("seguiemj.ttf", size)
    except:
        try: font = ImageFont.truetype("arial.ttf", size)
        except: font = ImageFont.load_default()
    draw.text(pos, text, font=font, fill=(color[2], color[1], color[0]))
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

def draw_ui(frame, fingers_up, recognized_text="", fps=0):
    h, w = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (0,0), (w,52), (8,8,8), -1)
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
    cv2.line(frame, (0,52), (w,52), (0,180,255), 1)

    mode_map  = {0:"🖐 NO HAND", 1:"☝ WRITING", 2:"✌ PEN UP", 5:"🗑 CLEARING"}
    color_map = {0:(70,70,70), 1:(0,220,255), 2:(0,180,255), 5:(0,80,255)}
    frame = put_emoji_text(frame, mode_map.get(fingers_up,"..."),
                           (16,10), size=26, color=color_map.get(fingers_up,(130,130,130)))
    cv2.putText(frame, "AI  AIR  WRITING", (w//2-130,36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0,200,255), 2, cv2.LINE_AA)
    cv2.putText(frame, f"FPS {int(fps)}", (w-100,36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (80,80,80), 1, cv2.LINE_AA)

    overlay2 = frame.copy()
    cv2.rectangle(overlay2, (0,h-30), (w,h), (8,8,8), -1)
    cv2.addWeighted(overlay2, 0.7, frame, 0.3, 0, frame)
    cv2.line(frame, (0,h-30), (w,h-30), (0,100,180), 1)
    frame = put_emoji_text(frame, "☝Write  ✌Pause  🖐Clear  R=Read  S=Save  Q=Quit",
                           (12,h-26), size=17, color=(100,100,100))
    if recognized_text:
        cv2.rectangle(frame, (0,h-62), (w,h-32), (8,8,8), -1)
        cv2.putText(frame, f"Recognized: {recognized_text}",
                    (16,h-42), cv2.FONT_HERSHEY_SIMPLEX,
                    0.65, (0,255,200), 2, cv2.LINE_AA)
    return frame

def main():
    print("Starting camera...")
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS,          30)
    cap.set(cv2.CAP_PROP_BUFFERSIZE,   1)   # reduce buffer lag

    if not cap.isOpened():
        print("ERROR: Cannot open webcam!")
        return

    print("Loading modules...")
    tracker  = HandTracker()
    canvas   = Canvas(width=1280, height=720)
    gesture  = GestureDetector()
    ocr      = None

    recognized_text = ""
    fingers_up      = 0
    prev_fingers    = 0
    finger_buffer   = []
    index_tip       = None
    prev_time       = time.time()

    # Process hand every other frame for speed
    frame_count     = 0
    last_landmarks  = None

    print("\n=== AI AIR WRITING READY ===")
    print("1 finger=Write | 2=Pause | Open hand=Clear")
    print("R=Read | S=Save | C=Clear | Q=Quit\n")

    cv2.namedWindow("AI Air Writing", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("AI Air Writing", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w  = frame.shape[:2]

        curr_time = time.time()
        fps       = 1 / (curr_time - prev_time + 1e-9)
        prev_time = curr_time

        # ── Run hand detection every frame for responsiveness ──
        landmarks = tracker.find_hand(frame)

        if landmarks:
            # Fix: use actual frame dimensions for correct mapping
            raw_x = int(landmarks[8].x * w)
            raw_y = int(landmarks[8].y * h)
            raw_x = max(0, min(w-1, raw_x))
            raw_y = max(0, min(h-1, raw_y))
            index_tip = (raw_x, raw_y)

            new_fingers = gesture.count_fingers(landmarks)

            # Stability buffer
            finger_buffer.append(new_fingers)
            if len(finger_buffer) > 3:
                finger_buffer.pop(0)
            if finger_buffer.count(new_fingers) >= 2:
                fingers_up = new_fingers

            if fingers_up != prev_fingers:
                canvas.stop_drawing()

            if fingers_up == 1:
                canvas.draw(index_tip)
            elif fingers_up == 2:
                canvas.stop_drawing()
            elif fingers_up >= 5:
                canvas.clear()
                recognized_text = ""

            prev_fingers = fingers_up
        else:
            fingers_up   = 0
            index_tip    = None
            prev_fingers = 0
            finger_buffer.clear()
            canvas.stop_drawing()

        # Compose output
        output = canvas.overlay(frame)

        # Fingertip cursor
        if index_tip:
            c = (0,255,255) if fingers_up==1 else (60,60,60)
            cv2.circle(output, index_tip, 14, c, 1, cv2.LINE_AA)
            cv2.circle(output, index_tip,  5, c, -1, cv2.LINE_AA)

        output = draw_ui(output, fingers_up, recognized_text, fps=fps)
        cv2.imshow("AI Air Writing", output)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:
            break
        elif key == ord('s'):
            save_note(canvas.get_canvas(), recognized_text)
        elif key == ord('r'):
            if ocr is None:
                print("Loading OCR...")
                from ocr_reader import OCRReader
                ocr = OCRReader()
            recognized_text = ocr.read_text(canvas.get_canvas())
            print(f"-> '{recognized_text}'")
        elif key == ord('c'):
            canvas.clear()
            recognized_text = ""

    cap.release()
    cv2.destroyAllWindows()
    print("Closed.")

if __name__ == "__main__":
    print("Starting...")
    try:
        main()
    except Exception as e:
        import traceback
        print("ERROR:", e)
        traceback.print_exc()
        input("Press Enter to close...")
