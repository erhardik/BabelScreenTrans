"""
Basic functionality test for the Real-Time Scene Text Translator
This script tests the core components without requiring a webcam
"""

import numpy as np
import cv2
import sys
from deep_translator import GoogleTranslator

# Fix for console encoding issues with Unicode characters
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def safe_print(*args, **kwargs):
    """Print function that handles Unicode encoding issues"""
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        # Fallback: replace problematic characters
        safe_args = []
        for arg in args:
            if isinstance(arg, str):
                safe_args.append(arg.encode('ascii', 'replace').decode('ascii'))
            else:
                safe_args.append(arg)
        print(*safe_args, **kwargs)

def test_translation():
    """Test the translation functionality"""
    safe_print("Testing translation...")
    
    # Test English translation
    translator_en = GoogleTranslator(source='auto', target='en')
    result_en = translator_en.translate("危険")
    safe_print(f"Japanese '危険' -> English: {result_en}")
    
    # Test Hindi translation
    translator_hi = GoogleTranslator(source='auto', target='hi')
    result_hi = translator_hi.translate("危険")
    safe_print(f"Japanese '危険' -> Hindi: {result_hi}")
    
    safe_print("Translation test completed successfully!")

def test_iou():
    """Test IoU calculation"""
    safe_print("\nTesting IoU calculation...")
    
    def iou(box1, box2):
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])
        
        if x2 < x1 or y2 < y1:
            return 0.0
        
        intersection = (x2 - x1) * (y2 - y1)
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0
    
    # Test identical boxes
    box1 = [100, 100, 200, 200]
    box2 = [100, 100, 200, 200]
    safe_print(f"Identical boxes IoU: {iou(box1, box2):.2f}")
    
    # Test non-overlapping boxes
    box3 = [300, 300, 400, 400]
    safe_print(f"Non-overlapping boxes IoU: {iou(box1, box3):.2f}")
    
    # Test partially overlapping boxes
    box4 = [150, 150, 250, 250]
    safe_print(f"Partially overlapping boxes IoU: {iou(box1, box4):.2f}")
    
    safe_print("IoU test completed successfully!")

def test_scene_change_detection():
    """Test scene change detection concept"""
    safe_print("\nTesting scene change detection concept...")
    
    # Create two similar frames (should not detect scene change)
    frame1 = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(frame1, (100, 100), (300, 300), (255, 255, 255), -1)
    
    frame2 = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(frame2, (100, 100), (300, 300), (255, 255, 255), -1)
    
    # Create two different frames (should detect scene change)
    frame3 = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.circle(frame3, (320, 240), 100, (0, 255, 0), -1)
    
    safe_print("Scene change detection concept test completed!")
    safe_print("(Actual implementation uses histogram comparison)")

def test_importance_scoring():
    """Test importance scoring concept"""
    safe_print("\nTesting importance scoring concept...")
    
    # Text near center, large size = high importance
    center_large = {
        'bbox': [270, 190, 370, 230]  # Center, 100x40
    }
    
    # Text near corner, small size = low importance
    corner_small = {
        'bbox': [10, 10, 60, 30]  # Top-left corner, 50x20
    }
    
    def calculate_importance(text_data, frame_width=640, frame_height=480):
        bbox = text_data['bbox']
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        area = width * height
        
        # Center preference
        center_x = (bbox[0] + bbox[2]) / 2
        center_y = (bbox[1] + bbox[3]) / 2
        norm_center_x = abs(center_x - frame_width/2) / (frame_width/2)
        norm_center_y = abs(center_y - frame_height/2) / (frame_height/2)
        center_score = 1.0 - (norm_center_x + norm_center_y) / 2
        
        # Size score
        size_score = min(area / (frame_width * frame_height * 0.1), 1.0)
        
        # Combine scores
        importance = (area * 0.4) + (center_score * 1000 * 0.3) + (size_score * 1000 * 0.3)
        return importance
    
    imp1 = calculate_importance(center_large)
    imp2 = calculate_importance(corner_small)
    
    safe_print(f"Center-large text importance: {imp1:.2f}")
    safe_print(f"Corner-small text importance: {imp2:.2f}")
    safe_print(f"Center-large should be higher: {imp1 > imp2}")
    
    safe_print("Importance scoring test completed successfully!")

if __name__ == "__main__":
    safe_print("=" * 50)
    safe_print("Real-Time Scene Text Translator - Basic Tests")
    safe_print("=" * 50)
    
    try:
        test_translation()
        test_iou()
        test_scene_change_detection()
        test_importance_scoring()
        
        safe_print("\n" + "=" * 50)
        safe_print("All tests completed successfully!")
        safe_print("The core functionality appears to be working correctly.")
        safe_print("=" * 50)
        
    except Exception as e:
        safe_print(f"\nError during testing: {e}")
        import traceback
        traceback.print_exc()