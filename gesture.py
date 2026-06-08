# gesture.py - Reliable gesture detection
class GestureDetector:
    def count_fingers(self, landmarks):
        lm = landmarks
        fingers = []
        fingers.append(1 if lm[8].y  < lm[6].y  else 0)  # index
        fingers.append(1 if lm[12].y < lm[10].y else 0)  # middle
        fingers.append(1 if lm[16].y < lm[14].y else 0)  # ring
        fingers.append(1 if lm[20].y < lm[18].y else 0)  # pinky

        if fingers == [1, 0, 0, 0]:   return 1  # only index = draw
        elif fingers == [1, 1, 0, 0]: return 2  # index+middle = pause
        elif sum(fingers) >= 3:        return 5  # 3+ fingers = clear
        else:                          return 0
