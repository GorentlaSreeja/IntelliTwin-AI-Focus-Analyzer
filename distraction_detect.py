import cv2
import time

cap = cv2.VideoCapture(0)

last_seen = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    if len(faces) > 0:
        last_seen = time.time()
        cv2.putText(frame, "Attentive", (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
    else:
        if time.time() - last_seen > 3:
            cv2.putText(frame, "DISTRACTED!", (20,40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 3)
        else:
            cv2.putText(frame, "Looking Away", (20,40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,165,255), 2)

    cv2.imshow("Distraction Monitor", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
