import time
from paddleocr import PaddleOCR

print("Testing PaddleOCR initialization...")
start_time = time.time()
try:
    ocr = PaddleOCR(lang='en')
    end_time = time.time()
    print(f"PaddleOCR initialized successfully in {end_time - start_time:.2f} seconds")
except Exception as e:
    print(f"Error initializing PaddleOCR: {e}")
    import traceback
    traceback.print_exc()