import cv2
import time

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

count = 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    cv2.imshow("cam", frame)
    k = cv2.waitKey(1)
    if k == ord("s"):
        cv2.imwrite(f"frame_{count}.jpg", frame)
        print(f"saved frame_{count}.jpg")
        count += 1
    elif k == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
