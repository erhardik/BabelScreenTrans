import numpy as np
import cv2
from paddleocr import PaddleOCR
import time

print("Starting test...")
start_time = time.time()

# Create a simple black image
img = np.zeros((100, 100, 3), dtype=np.uint8)
# Put some white text
cv2.putText(img, 'Test', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

print("Image created, initializing PaddleOCR...")
try:
    ocr = PaddleOCR(lang='en')
    print(f"PaddleOCR initialized in {time.time() - start_time:.2f} seconds")
except Exception as e:
    print(f"Failed to initialize PaddleOCR: {e}")
    exit(1)

# Test method 1: ocr.ocr
print("\nTesting ocr.ocr()...")
try:
    result1 = ocr.ocr(img)
    print(f"Success! Result: {result1}")
except Exception as e:
    print(f"Failed: {e}")

# Test method 2: ocr.predict
print("\nTesting ocr.predict()...")
try:
    result2 = ocr.predict(img)
    print(f"Success! Result: {result2}")
except Exception as e:
    print(f"Failed: {e}")

print("\nTest completed.")