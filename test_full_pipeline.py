import numpy as np
import cv2
import time
from paddleocr import PaddleOCR
from deep_translator import GoogleTranslator

print("Testing full OCR -> Translation pipeline...")

# Initialize OCR
print("Creating PaddleOCR instance (this may take a moment on first run)...")
start_time = time.time()
ocr = PaddleOCR(lang='en')
end_time = time.time()
print(f"PaddleOCR initialized in {end_time - start_time:.2f} seconds")

# Create a test image with some English text
print("Creating test image...")
test_img = np.zeros((100, 400, 3), dtype=np.uint8)
cv2.putText(test_img, 'Hello World', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
cv2.putText(test_img, 'This is a test', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

print("Running OCR on test image...")
start_time = time.time()
try:
    result = ocr.predict(test_img)
    end_time = time.time()
    print(f"OCR completed in {end_time - start_time:.2f} seconds")
    print(f"OCR Result type: {type(result)}")
    print(f"OCR Result: {result}")
    
    # Extract text from result
    if result and len(result) > 0:
        # Handle different result formats
        if isinstance(result[0], dict) and 'rec_texts' in result[0]:
            texts = result[0]['rec_texts']
            scores = result[0]['rec_scores']
            boxes = result[0]['rec_polys'] if 'rec_polys' in result[0] else result[0].get('boxes', [])
        elif isinstance(result[0], list) and len(result[0]) == 2:
            # Format: [[box1, box2, ...], [text1, text2, ...]]
            boxes = result[0]
            texts = result[1] if len(result) > 1 else []
            scores = []  # Not always provided in this format
        else:
            # Try to extract text directly
            texts = []
            for item in result:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    texts.append(item[1])  # Assuming text is second element
                elif isinstance(item, dict) and 'text' in item:
                    texts.append(item['text'])
        
        print(f"Extracted texts: {texts}")
        
        # Test translation
        if texts:
            print("\nTesting translation...")
            translator_en = GoogleTranslator(source='auto', target='en')
            translator_hi = GoogleTranslator(source='auto', target='hi')
            
            for text in texts[:2]:  # Test first 2 texts
                if text and text.strip():
                    print(f"Original: '{text}'")
                    try:
                        en_trans = translator_en.translate(text)
                        print(f"English: '{en_trans}'")
                    except Exception as e:
                        print(f"English translation failed: {e}")
                    
                    try:
                        hi_trans = translator_hi.translate(text)
                        print(f"Hindi: '{hi_trans}'")
                    except Exception as e:
                        print(f"Hindi translation failed: {e}")
                    print()
    else:
        print("No text detected in test image")
        
except Exception as e:
    print(f"OCR failed: {e}")
    import traceback
    traceback.print_exc()

print("Test completed.")