from paddleocr import PaddleOCR
import numpy as np
import cv2

# Create test image
test_img = np.zeros((100, 300, 3), dtype=np.uint8)
cv2.putText(test_img, 'Hello', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)

# Initialize OCR
print("Creating PaddleOCR instance...")
ocr = PaddleOCR(lang='en')
print("PaddleOCR created")

# List all methods
print("\nAll methods:")
methods = [method for method in dir(ocr) if not method.startswith('_')]
for method in methods:
    print(f"  {method}")

# Check specifically for ocr and predict
print(f"\nHas 'ocr' attribute: {hasattr(ocr, 'ocr')}")
print(f"Has 'predict' attribute: {hasattr(ocr, 'predict')}")

# If ocr attribute exists, check what it is
if hasattr(ocr, 'ocr'):
    ocr_attr = getattr(ocr, 'ocr')
    print(f"\nocr attribute type: {type(ocr_attr)}")
    print(f"ocr attribute value: {ocr_attr}")
    
    # Check if it's callable
    print(f"ocr attribute is callable: {callable(ocr_attr)}")
    
    # If it's callable, try to call it
    if callable(ocr_attr):
        print("\nTrying to call ocr.ocr()...")
        try:
            result = ocr.ocr(test_img)
            print(f"Success! Result: {result}")
        except Exception as e:
            print(f"Failed: {e}")

# Try predict method
if hasattr(ocr, 'predict'):
    print("\nTrying to call ocr.predict()...")
    try:
        result = ocr.predict(test_img)
        print(f"Success! Result: {result}")
    except Exception as e:
        print(f"Failed: {e}")