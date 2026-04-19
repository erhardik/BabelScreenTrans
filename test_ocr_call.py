import numpy as np
import cv2
from paddleocr import PaddleOCR

# Create a simple black image with white text
img = np.zeros((100, 300, 3), dtype=np.uint8)
cv2.putText(img, 'Test', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

print("Creating PaddleOCR instance...")
ocr = PaddleOCR(lang='en')
print("Instance created")

print("Trying ocr.ocr()...")
try:
    result = ocr.ocr(img)
    print(f"Success! Result: {result}")
except Exception as e:
    print(f"Failed: {e}")

print("Trying ocr.predict()...")
try:
    result = ocr.predict(img)
    print(f"Success! Result: {result}")
except Exception as e:
    print(f"Failed: {e}")