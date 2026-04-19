import numpy as np
import cv2
from paddleocr import PaddleOCR

print("Testing PaddleOCR interface...")

# Initialize OCR
print("Creating PaddleOCR instance...")
ocr = PaddleOCR(lang='en')
print("PaddleOCR instance created successfully")

# Check what methods are available
print("\nAvailable methods:")
methods = [method for method in dir(ocr) if not method.startswith('_')]
for method in methods:
    print(f"  {method}")

# Create a simple test image
print("\nCreating test image...")
test_img = np.zeros((100, 300, 3), dtype=np.uint8)
cv2.putText(test_img, 'Hello World', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
print("Test image created")

# Try to call the ocr method
print("\nTrying to call ocr.ocr()...")
try:
    result = ocr.ocr(test_img)
    print(f"Success! Result: {result}")
except Exception as e:
    print(f"Failed: {e}")
    import traceback
    traceback.print_exc()

# Try to call the predict method
print("\nTrying to call ocr.predict()...")
try:
    result = ocr.predict(test_img)
    print(f"Success! Result: {result}")
except Exception as e:
    print(f"Failed: {e}")
    import traceback
    traceback.print_exc()