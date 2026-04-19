import numpy as np
import cv2
from paddleocr import PaddleOCR

# Create a test image with some text
test_img = np.zeros((100, 200, 3), dtype=np.uint8)
cv2.putText(test_img, 'Hello World', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

print("Creating PaddleOCR instance...")
ocr = PaddleOCR(lang='en')
print("PaddleOCR instance created")

print("Available methods:")
methods = [m for m in dir(ocr) if not m.startswith('_')]
for method in methods:
    print(f"  {method}")

print("\nTesting OCR methods:")

# Test the ocr method
if hasattr(ocr, 'ocr'):
    try:
        print("Testing ocr.ocr() method...")
        result = ocr.ocr(test_img)
        print(f"Success! Result type: {type(result)}")
        print(f"Result: {result}")
    except Exception as e:
        print(f"ocr.ocr() failed: {e}")
        import traceback
        traceback.print_exc()

# Test the predict method
if hasattr(ocr, 'predict'):
    try:
        print("Testing ocr.predict() method...")
        result = ocr.predict(test_img)
        print(f"Success! Result type: {type(result)}")
        print(f"Result: {result}")
    except Exception as e:
        print(f"ocr.predict() failed: {e}")
        import traceback
        traceback.print_exc()