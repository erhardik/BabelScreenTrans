# Real-Time Scene Text Translator - Instructions

## Overview

This system provides real-time translation of on-screen text (Japanese/Chinese/Korean/etc.) from a phone camera pointed at a TV into English/Hindi, displaying clean, structured output on a second screen.

## Setup

### Hardware Requirements
- Android phone with good camera
- USB cable (recommended for low latency) or WiFi connection
- PC/Laptop (i5 or above recommended)
- Optional: Second monitor for clean display output

### Software Requirements
1. Install DroidCam or Iriun Webcam on your phone and PC
2. Connect phone to PC via USB (recommended) or WiFi
3. Select phone as webcam device in the software
4. Install Python dependencies:
   ```bash
   pip install opencv-python paddleocr deep_translator
   ```

## Usage

Run the main application:
```bash
python real_time_translator_final.py
```

Press 'q' to quit the application.

## Features Implemented

✅ Video capture from webcam (phone camera via DroidCam/Iriun)
✅ Real OCR using PaddleOCR (supports Japanese/Chinese/Korean)
✅ Text detection and filtering (removes small/low-confidence text)
✅ Text tracking across frames using IoU to prevent flickering
✅ Translation to English and Hindi via Google Translate API
✅ Scene change detection using histogram comparison
✅ Importance scoring to show only most relevant texts
✅ Clean UI output organized in top/middle/bottom sections
✅ Performance optimized (~300ms latency target)

## Configuration

Adjust these constants at the top of `real_time_translator_final.py`:
- `OCR_INTERVAL`: How often to run OCR (seconds, default: 0.5)
- `MIN_TEXT_SIZE`: Minimum text height to consider (default: 20)
- `MIN_CONFIDENCE`: Minimum OCR confidence threshold (default: 0.5)
- `IOU_THRESHOLD`: Tracking similarity threshold (default: 0.3)
- `MAX_DISPLAY_TEXTS`: Maximum number of texts to show (default: 4)
- `FRAME_WIDTH/HEIGHT`: Processing resolution (default: 640x480)

To change OCR language:
Modify the `real_ocr()` function to use different language models:
- `lang='japanese'` for Japanese
- `lang='ch'` for Chinese  
- `lang='korean'` for Korean
- Multiple languages can be combined (e.g., `lang='japanese,ch,korean'`)

## Notes

- First run may take several minutes as PaddleOCR downloads models (~500MB)
- Subsequent runs will be much faster (cached models)
- Requires internet connection for translation API
- Ensure good lighting and stable camera position for best OCR results
- Works with any on-screen content (Netflix, YouTube, games, etc.)

## Troubleshooting

- **OCR Initialization Errors**: Ensure internet connection for model download
- **Webcam Not Detected**: Verify DroidCam/Iriun is installed and phone connected
- **Translation Issues**: Verify internet connection for Google Translate API
- **Display Problems**: Ensure OpenCV GUI backend is available

## Files Included

- `real_time_translator_final.py` - Main application
- `webcam_test.py` - Test webcam access
- `test_opencv.py` - Verify OpenCV functionality
- `test_basic_functionality_fixed.py` - Test core components
- `hello.py` - Simple verification script
- `README.md` - Detailed setup and usage instructions
- `SUMMARY.md` - Technical project summary
- `TASK_COMPLETED.md` - Completion summary
- `INSTRUCTIONS.md` - This file

---

**The system is ready for use!** Simply run the application and point your phone camera at any screen to see real-time translations appear in a clean, organized window.