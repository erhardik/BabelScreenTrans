import cv2
import numpy as np

print("OpenCV version:", cv2.__version__)
print("Attempting to open webcam...")

# Try to open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open webcam on index 0")
    # Try other indices
    for i in range(1, 5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            print(f"Webcam opened on index {i}")
            break
    else:
        print("Error: Could not open any webcam")
        exit(1)

print("Webcam opened successfully")
print("Press 'q' to quit")

frame_count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Could not read frame")
        break
    
    frame_count += 1
    if frame_count % 30 == 0:  # Print every 30 frames (about once per second at 30 FPS)
        print(f"Frame {frame_count} received, shape: {frame.shape}")
    
    # Resize for display if needed
    display_frame = cv2.resize(frame, (640, 480))
    
    # Add a counter to the frame
    cv2.putText(display_frame, f"Frames: {frame_count}", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # Show the frame
    cv2.imshow('Webcam Test', display_frame)
    
    # Break on 'q' key
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
print(f"Test completed. Total frames processed: {frame_count}")