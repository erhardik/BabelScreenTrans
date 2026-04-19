import cv2
import numpy as np

print("OpenCV version:", cv2.__version__)
print("Testing webcam access...")

# Try to open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open webcam")
    print("Trying alternative indices...")
    for i in range(1, 5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            print(f"Webcam opened successfully on index {i}")
            break
    else:
        print("Error: Could not open any webcam")
        exit()

print("Webcam opened successfully")
print("Press 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Could not read frame")
        break
    
    # Resize for display
    frame = cv2.resize(frame, (640, 480))
    
    # Add some text to the frame
    cv2.putText(frame, "Webcam Test - Press 'q' to quit", 
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Show the frame
    cv2.imshow('Webcam Test', frame)
    
    # Break on 'q' key
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
print("Test completed")