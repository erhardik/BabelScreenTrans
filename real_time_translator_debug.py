import cv2
import numpy as np
import time
import random
from deep_translator import GoogleTranslator

print("Starting translator debug version...")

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
    
    print(f"DEBUG: detect_scene_change called, frame shape: {frame.shape}")
    
    # Convert to HSV and calculate histogram
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
    cv2.normalize(hist, hist, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    
    if last_frame_hist is not None:
        # Compare histograms using correlation
        similarity = cv2.compareHist(last_frame_hist, hist, cv2.HISTCMP_CORREL)
        scene_change_detected = (1.0 - similarity) > SCENE_CHANGE_THRESHOLD
        print(f"DEBUG: Histogram similarity: {similarity}, scene change: {scene_change_detected}")
    else:
        scene_change_detected = False
        print("DEBUG: First frame, no scene change")
    
    last_frame_hist = hist
    return scene_change_detected

def mock_ocr(frame):
    """Mock OCR function that returns fake text detections for testing"""
    print("DEBUG: mock_ocr called")
    # In a real implementation, this would call PaddleOCR
    # For now, we'll return some fake detections
    
    # Simulate occasional text detections
    if random.random() < 0.3:  # 30% chance of detecting text
        print("DEBUG: Generating mock text detection")
        # Generate random text box
        x1 = random.randint(50, FRAME_WIDTH - 150)
        y1 = random.randint(50, FRAME_HEIGHT - 50)
        width = random.randint(100, 200)
        height = random.randint(30, 60)
        x2 = x1 + width
        y2 = y1 + height
        
        # Sample Japanese-like text (actually just random characters)
        japanese_samples = [
            "危険", "立入禁止", "注意", "停止", "進入禁止",
            "東京", "大阪", "京都", "横浜", "名古屋",
            "レストラン", "ホテル", "駅", "空港", "病院"
        ]
        text = random.choice(japanese_samples)
        
        result = [[
            [[x1, y1], [x2, y1], [x2, y2], [x1, y2]],  # points
            text,  # detected text
            random.uniform(0.7, 0.95)  # confidence
        ]]
        print(f"DEBUG: Mock OCR result: {text} at ({x1},{y1})-({x2},{y2})")
        return result
    else:
        print("DEBUG: No text detected in mock OCR")
        return []

def filter_text_boxes(boxes):
    """Filter out small and low confidence text boxes"""
    print(f"DEBUG: filter_text_boxes called with {len(boxes)} boxes")
    filtered = []
    for box in boxes:
        # box format: [[x1, y1], [x2, y2], [x3, y3], [x4, y4]], text, confidence
        points = np.array(box[0], dtype=np.int32)
        x_coords = points[:, 0]
        y_coords = points[:, 1]
        width = max(x_coords) - min(x_coords)
        height = max(y_coords) - min(y_coords)
        confidence = box[2]
        
        print(f"DEBUG: Box size {width}x{height}, confidence {confidence}")
        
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
            print(f"DEBUG: Box passed filter")
        else:
            print(f"DEBUG: Box filtered out")
    print(f"DEBUG: filter_text_boxes returning {len(filtered)} boxes")
    return filtered

def update_tracked_texts(detected_boxes):
    """Update tracked texts with new detections using IoU matching"""
    global tracked_texts, next_id
    
    print(f"DEBUG: update_tracked_texts called with {len(detected_boxes)} detected boxes")
    print(f"DEBUG: Current tracked texts: {len(tracked_texts)}")
    
    # If scene change detected, reset tracking
    if scene_change_detected:
        print("DEBUG: Scene change detected, resetting tracking")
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
            print(f"DEBUG: Matched tracked text {tid} with detection {best_idx} (IoU: {best_iou:.2f})")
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
                print(f"DEBUG: Text changed from '{tracked_texts[tid]['text']}' to '{det['text']}', resetting translations")
                tracked_texts[tid]['translation'] = None
                tracked_texts[tid]['translation_hi'] = None
            matched_tracked.add(tid)
            matched_detected.add(best_idx)
    
    # Second pass: add new detections as new tracked texts
    for idx, det in enumerate(detected_boxes):
        if idx not in matched_detected:
            print(f"DEBUG: Adding new tracked text {next_id}")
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
        print(f"DEBUG: Removing tracked text {tid} (timeout)")
        del tracked_texts[tid]
    
    print(f"DEBUG: Finished update_tracked_texts, now tracking {len(tracked_texts)} texts")

def translate_text(text, dest_lang='en'):
    """Translate text to destination language"""
    print(f"DEBUG: translate_text called for '{text}' to '{dest_lang}'")
    try:
        if dest_lang == 'en':
            translator_en = GoogleTranslator(source='auto', target='en')
            result = translator_en.translate(text)
            print(f"DEBUG: Translation to EN: '{result}'")
            return result
        elif dest_lang == 'hi':
            translator_hi = GoogleTranslator(source='auto', target='hi')
            result = translator_hi.translate(text)
            print(f"DEBUG: Translation to HI: '{result}'")
            return result
    except Exception as e:
        print(f"Translation error: {e}")
        return text  # return original if translation fails

def update_translations():
    """Update translations for tracked texts that don't have them"""
    print("DEBUG: update_translations called")
    for tid, tdata in tracked_texts.items():
        if tdata['translation'] is None:
            print(f"DEBUG: Updating EN translation for text {tid}")
            tdata['translation'] = translate_text(tdata['text'], 'en')
        if tdata['translation_hi'] is None:
            print(f"DEBUG: Updating HI translation for text {tid}")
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
    print(f"DEBUG: render_output called with {len(texts_to_show)} texts")
    # Create white background
    output_width = 800
    output_height = 600
    output = np.ones((output_height, output_width, 3), dtype=np.uint8) * 255  # white
    
    if not texts_to_show:
        print("DEBUG: No texts to show, displaying blank white image")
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
    
    print(f"DEBUG: Section counts - Top: {len(top_texts)}, Middle: {len(middle_texts)}, Bottom: {len(bottom_texts)}")
    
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
            
            print(f"DEBUG: Rendering text: '{orig_text}' -> EN: '{trans_text}', HI: '{trans_text_hi}'")
            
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
    cv2.putText(output, "Real-Time Scene Text Translator (Demo)", 
               (output_width//2 - 220, 30), 
               cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 100), 2)
    
    cv2.imshow('Translated Text', output)
    print("DEBUG: Output frame displayed")

def main():
    global last_ocr_time, last_frame_hist, scene_change_detected
    
    print("DEBUG: main() started")
    
    # Initialize webcam
    print("DEBUG: Attempting to open webcam...")
    cap = cv2.VideoCapture(0)  # 0 for default webcam (phone camera via DroidCam/Iriun)
    if not cap.isOpened():
        print("Error: Could not open webcam")
        print("DEBUG: Trying to create a test video stream instead...")
        # Create a test pattern if no webcam is available
        cap = None
    
    frame_count = 0
    
    print("Starting real-time translator (demo version)...")
    print("Note: This is a demo version with mock OCR.")
    print("For real OCR, replace mock_ocr() with actual PaddleOCR calls.")
    print("Press 'q' to quit")
    
    try:
        while True:
            frame_count += 1
            print(f"\n=== FRAME {frame_count} ===")
            
            if cap is not None:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame from webcam")
                    break
                # Resize frame for consistent processing
                frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
            else:
                # Create a test frame (gray with some shapes)
                frame = np.ones((FRAME_HEIGHT, FRAME_WIDTH, 3), dtype=np.uint8) * 128  # gray
                # Add some moving shapes for variety
                x = int((frame_count * 5) % FRAME_WIDTH)
                y = int((frame_count * 3) % FRAME_HEIGHT)
                cv2.circle(frame, (x, y), 30, (255, 0, 0), -1)
                cv2.rectangle(frame, (100, 100), (300, 200), (0, 255, 0), 2)
            
            print(f"DEBUG: Frame captured, shape: {frame.shape}")
            
            # Detect scene change
            scene_change_detected = detect_scene_change(frame)
            
            # Run OCR at intervals
            current_time = time.time()
            if current_time - last_ocr_time >= OCR_INTERVAL:
                print(f"DEBUG: Time to run OCR (last ran {current_time - last_ocr_time:.1f}s ago)")
                # Run OCR (using mock for demo)
                result = mock_ocr(frame)
                if result:
                    filtered_boxes = filter_text_boxes(result)
                    print(f"DEBUG: After filtering, {len(filtered_boxes)} boxes remain")
                    update_tracked_texts(filtered_boxes)
                    last_ocr_time = current_time
                    print(f"Frame {frame_count}: Detected {len(filtered_boxes)} text regions")
                else:
                    print("DEBUG: No detections from mock OCR")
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
            print(f"DEBUG: Preparing to display {len(display_texts)} texts")
            
            # Render output
            render_output(display_texts)
            
            # Also show the original video feed for debugging
            if cap is not None:
                cv2.imshow('Original Feed', frame)
            else:
                cv2.imshow('Original Feed', frame)
            
            # Break on 'q' key press
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("DEBUG: 'q' key pressed, exiting")
                break
            elif key != 255:  # 255 means no key pressed
                print(f"DEBUG: Key pressed: {key}")
    
    except KeyboardInterrupt:
        print("DEBUG: Keyboard interrupt received")
    except Exception as e:
        print(f"DEBUG: Exception occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()
        print("DEBUG: Cleanup completed")

if __name__ == "__main__":
    main()