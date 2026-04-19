import cv2
import numpy as np

print("OpenCV version:", cv2.__version__)

# Create a simple black image
img = np.zeros((300, 400, 3), dtype=np.uint8)
# Draw a white diagonal line
cv2.line(img, (0, 0), (400, 300), (255, 255, 255), 3)
# Put some text
cv2.putText(img, 'OpenCV Test', (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

print("Created test image, attempting to show window...")

# Show the image
cv2.imshow('OpenCV Test Window', img)
print("Window should be visible now. Press any key in the window to continue...")

# Wait for key press
key = cv2.waitKey(0)
print(f"Key pressed: {key}")

# Cleanup
cv2.destroyAllWindows()
print("Test completed successfully")