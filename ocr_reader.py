# ocr_reader.py - EasyOCR handwriting recognition
import easyocr

class OCRReader:
    def __init__(self):
        print("Loading OCR model... (first load ~10s, normal)")
        self.reader = easyocr.Reader(['en'], gpu=False)
        print("OCR ready!")

    def read_text(self, canvas_image):
        results = self.reader.readtext(canvas_image)
        if not results:
            return ""
        texts = [t for (_, t, conf) in results if conf > 0.25]
        return " ".join(texts)
