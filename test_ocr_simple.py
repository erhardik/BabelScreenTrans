import numpy as np
import cv2
from paddleocr import PaddleOCR
import time

print("Starting OCR test...")
start = time.time()
try:
    print("Creating PaddleOCR instance...")
    ocr = PaddleOCR(lang='en')
    print(f"PaddleOCR created in {time.time() - start:.2f} seconds")
except Exception as e:
    print(f"Failed to create PaddleOCR: {e}")
    exit(1)

# Create a dummy image
print("Creating dummy image...")
img = np.zeros((480, 640, 3), dtype=np.uint8)
cv2.putText(img, "Test", (100, 240), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)

print("Running OCR on dummy image...")
start_ocr = time.time()
try:
    result = ocr.ocr(img)
    print(f"OCR completed in {time.time() - start_ocr:.2f} seconds")
    print(f"Result: {result}")
except Exception as e:
    print(f"OCR failed: {e}")
    import traceback
    traceback.print_exc()

print("Test done.")