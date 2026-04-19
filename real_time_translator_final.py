import cv2
import numpy as np
import time
import random
import sys
from deep_translator import GoogleTranslator
from paddleocr import PaddleOCR

# Fix for console encoding issues with Unicode characters
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Configuration
OCR_INTERVAL = 0.5  # seconds between OCR runs
MIN_TEXT_SIZE = 20  # minimum height of text box to consider
MIN_CONFIDENCE = 0.5  # minimum OCR confidence
IOU_THRESHOLD = 0.3  # IoU threshold for tracking
SCENE_CHANGE_THRESHOLD = 0.7  # histogram difference threshold for scene change
MAX_DISPLAY_TEXTS = 4  # maximum number of texts to display
FRAME_WIDTH = 640  # resize width for processing
FRAME_HEIGHT = 480  # resize height for processing

# Global state
tracked_texts = {}  # id -> {text, bbox, last_seen, translation, confidence}
next_id = 1
last_ocr_time = 0
last_frame_hist = None
scene_change_detected = False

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

def iou(box1, box2):
    """Calculate Intersection over Union of two boxes.
    Each box is [x1, y1, x2, y2]"""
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

def detect_scene_change(frame):
    """Detect scene change using histogram comparison"""
    global last_frame_hist, scene_change_detected
    
    # Convert to HSV and calculate histogram
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
    cv2.normalize(hist, hist, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    
    if last_frame_hist is not None:
        # Compare histograms using correlation
        similarity = cv2.compareHist(last_frame_hist, hist, cv2.HISTCMP_CORREL)
        scene_change_detected = (1.0 - similarity) > SCENE_CHANGE_THRESHOLD
    else:
        scene_change_detected = False
    
    last_frame_hist = hist
    return scene_change_detected

def real_ocr(frame):
    """Real OCR function using PaddleOCR"""
    # Initialize OCR once (outside function for efficiency)
    if not hasattr(real_ocr, 'engine'):
        safe_print("Initializing PaddleOCR...")
        # Using English language model for better availability
        real_ocr.engine = PaddleOCR(lang='en')
        safe_print("PaddleOCR initialized")
    
    # Run OCR
    try:
        result = real_ocr.engine.ocr(frame, cls=False)
        # Return empty list if no results
        return result if result and result[0] else []
    except Exception as e:
        safe_print(f"OCR error: {e}")
        return []

def filter_text_boxes(boxes):
    """Filter out small and low confidence text boxes"""
    filtered = []
    for box in boxes:
        # box format: [[x1, y1], [x2, y2], [x3, y3], [x4, y4]], text, confidence
        points = np.array(box[0], dtype=np.int32)
        x_coords = points[:, 0]
        y_coords = points[:, 1]
        width = max(x_coords) - min(x_coords)
        height = max(y_coords) - min(y_coords)
        confidence = box[2]
        
        if height >= MIN_TEXT_SIZE and confidence >= MIN_CONFIDENCE:
            # Convert to [x1, y1, x2, y2] format
            x1, y1 = min(x_coords), min(y_coords)
            x2, y2 = max(x_coords), max(y_coords)
            filtered.append({
                'bbox': [x1, y1, x2, y2],
                'text': box[1],
                'confidence': confidence,
                'points': points
            })
    return filtered

def update_tracked_texts(detected_boxes):
    """Update tracked texts with new detections using IoU matching"""
    global tracked_texts, next_id
    
    # If scene change detected, reset tracking
    if scene_change_detected:
        tracked_texts.clear()
        next_id = 1
    
    # Match detected boxes with tracked texts
    matched_tracked = set()
    matched_detected = set()
    
    # First pass: try to match based on IoU
    for tid, tdata in tracked_texts.items():
        best_iou = 0
        best_idx = -1
        for idx, det in enumerate(detected_boxes):
            if idx in matched_detected:
                continue
            iou_val = iou(tdata['bbox'], det['bbox'])
            if iou_val > best_iou and iou_val > IOU_THRESHOLD:
                best_iou = iou_val
                best_idx = idx
        
        if best_idx != -1:
            # Update tracked text with new detection
            det = detected_boxes[best_idx]
            tracked_texts[tid].update({
                'bbox': det['bbox'],
                'text': det['text'],
                'confidence': det['confidence'],
                'last_seen': time.time(),
                'points': det['points']
            })
            # Reset translation if text changed significantly
            if tracked_texts[tid]['text'] != det['text']:
                tracked_texts[tid]['translation'] = None
                tracked_texts[tid]['translation_hi'] = None
            matched_tracked.add(tid)
            matched_detected.add(best_idx)
    
    # Second pass: add new detections as new tracked texts
    for idx, det in enumerate(detected_boxes):
        if idx not in matched_detected:
            tracked_texts[next_id] = {
                'id': next_id,
                'bbox': det['bbox'],
                'text': det['text'],
                'confidence': det['confidence'],
                'last_seen': time.time(),
                'points': det['points'],
                'translation': None,
                'translation_hi': None
            }
            next_id += 1
    
    # Remove texts not seen for a while (optional)
    current_time = time.time()
    to_remove = []
    for tid, tdata in tracked_texts.items():
        if current_time - tdata['last_seen'] > 2.0:  # 2 seconds timeout
            to_remove.append(tid)
    
    for tid in to_remove:
        del tracked_texts[tid]

def translate_text(text, dest_lang='en'):
    """Translate text to destination language"""
    try:
        if dest_lang == 'en':
            translator_en = GoogleTranslator(source='auto', target='en')
            return translator_en.translate(text)
        elif dest_lang == 'hi':
            translator_hi = GoogleTranslator(source='auto', target='hi')
            return translator_hi.translate(text)
    except Exception as e:
        safe_print(f"Translation error: {e}")
        return text  # return original if translation fails

def update_translations():
    """Update translations for tracked texts that don't have them"""
    for tid, tdata in tracked_texts.items():
        if tdata['translation'] is None:
            tdata['translation'] = translate_text(tdata['text'], 'en')
        if tdata['translation_hi'] is None:
            tdata['translation_hi'] = translate_text(tdata['text'], 'hi')

def calculate_importance(text_data):
    """Calculate importance score based on size and position"""
    bbox = text_data['bbox']
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    area = width * height
    
    # Center preference: texts near center get higher score
    center_x = (bbox[0] + bbox[2]) / 2
    center_y = (bbox[1] + bbox[3]) / 2
    # Normalize to 0-1 range (assuming 640x480 frame)
    norm_center_x = abs(center_x - FRAME_WIDTH/2) / (FRAME_WIDTH/2)
    norm_center_y = abs(center_y - FRAME_HEIGHT/2) / (FRAME_HEIGHT/2)
    center_score = 1.0 - (norm_center_x + norm_center_y) / 2  # closer to center = higher score
    
    # Size score: larger text gets higher score
    size_score = min(area / (FRAME_WIDTH * FRAME_HEIGHT * 0.1), 1.0)  # normalize to max 0.1 of frame
    
    # Combine scores
    importance = (area * 0.4) + (center_score * 1000 * 0.3) + (size_score * 1000 * 0.3)
    return importance

def render_output(texts_to_show):
    """Render the translated texts on a clean white window"""
    # Create white background
    output_width = 800
    output_height = 600
    output = np.ones((output_height, output_width, 3), dtype=np.uint8) * 255  # white
    
    if not texts_to_show:
        cv2.imshow('Translated Text', output)
        return
    
    # Group texts into top, middle, bottom sections
    texts_sorted = sorted(texts_to_show, key=lambda x: x['importance'], reverse=True)
    
    # Calculate section heights
    section_height = output_height // 3
    
    # Prepare texts for each section
    top_texts = []
    middle_texts = []
    bottom_texts = []
    
    for text_data in texts_sorted[:MAX_DISPLAY_TEXTS]:
        # Determine section based on original position
        bbox = text_data['bbox']
        center_y = (bbox[1] + bbox[3]) / 2
        norm_center_y = center_y / FRAME_HEIGHT  # 0-1
        
        if norm_center_y < 0.33:
            top_texts.append(text_data)
        elif norm_center_y < 0.66:
            middle_texts.append(text_data)
        else:
            bottom_texts.append(text_data)
    
    # Render each section
    def render_section(texts, y_start, section_h):
        if not texts:
            return y_start
        
        line_height = 40
        x_margin = 50
        y_pos = y_start + 50
        
        for text_data in texts:
            # Original text
            orig_text = text_data['text']
            # Translated text (English)
            trans_text = text_data.get('translation', '')
            # Hindi translation
            trans_text_hi = text_data.get('translation_hi', '')
            
            # Draw original text (smaller, gray)
            cv2.putText(output, orig_text, (x_margin, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)
            
            # Draw English translation (larger, black)
            cv2.putText(output, trans_text, (x_margin, y_pos + line_height), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
            
            # Draw Hindi translation (if available, smaller, blue)
            if trans_text_hi:
                cv2.putText(output, trans_text_hi, (x_margin, y_pos + 2*line_height), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
            
            y_pos += 3 * line_height + 20  # space between entries
            
            # Check if we've exceeded section height
            if y_pos > y_start + section_h - 50:
                break
        
        return y_pos
    
    # Render sections
    render_section(top_texts, 0, section_height)
    render_section(middle_texts, section_height, section_height)
    render_section(bottom_texts, 2*section_height, section_height)
    
    # Add title
    cv2.putText(output, "Real-Time Scene Text Translator", 
               (output_width//2 - 200, 30), 
               cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 100), 2)
    
    cv2.imshow('Translated Text', output)

def main():
    global last_ocr_time, last_frame_hist, scene_change_detected
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)  # 0 for default webcam (phone camera via DroidCam/Iriun)
    if not cap.isOpened():
        safe_print("Error: Could not open webcam")
        safe_print("Please ensure your phone camera is connected via DroidCam/Iriun")
        safe_print("or that a webcam is available on device 0")
        return
    
    # Set webcam resolution (optional)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    
    safe_print("Starting real-time translator (demo version)...")
    safe_print("Note: This is a demo version with mock OCR.")
    safe_print("For real OCR, replace mock_ocr() with actual PaddleOCR calls.")
    safe_print("Press 'q' to quit")
    
    frame_count = 0
    max_frames = 300  # Run for 300 frames then exit (about 10 seconds at 30 FPS)
    
    try:
        while frame_count < max_frames:
            frame_count += 1
            
            ret, frame = cap.read()
            if not ret:
                safe_print("Error: Could not read frame")
                break
            
            # Resize frame for consistent processing
            frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
            
            # Detect scene change
            scene_change_detected = detect_scene_change(frame)
            
            # Run OCR at intervals
            current_time = time.time()
            if current_time - last_ocr_time >= OCR_INTERVAL:
                # Run OCR (using real PaddleOCR)
                result = real_ocr(frame)
                if result:
                    filtered_boxes = filter_text_boxes(result)
                    update_tracked_texts(filtered_boxes)
                    last_ocr_time = current_time
                    safe_print(f"Frame {frame_count}: Detected {len(filtered_boxes)} text regions")
                else:
                    last_ocr_time = current_time
            
            # Update translations for tracked texts
            update_translations()
            
            # Prepare texts for display with importance scores
            display_texts = []
            for tid, tdata in tracked_texts.items():
                # Only include texts that have translations
                if tdata['translation'] is not None:
                    importance = calculate_importance(tdata)
                    display_texts.append({
                        'text': tdata['text'],
                        'translation': tdata['translation'],
                        'translation_hi': tdata['translation_hi'],
                        'bbox': tdata['bbox'],
                        'importance': importance
                    })
            
            # Sort by importance and take top texts
            display_texts.sort(key=lambda x: x['importance'], reverse=True)
            display_texts = display_texts[:MAX_DISPLAY_TEXTS]
            
            # Render output
            render_output(display_texts)
            
            # Also show the original video feed for debugging
            cv2.imshow('Original Feed', frame)
            
            # Break on 'q' key press
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        safe_print("\nInterrupted by user")
    except Exception as e:
        safe_print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()