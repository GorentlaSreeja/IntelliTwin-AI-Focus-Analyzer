import cv2
import mediapipe as mp
import numpy as np
import time
import pygame


pygame.mixer.init()
pygame.mixer.music.load("alert.wav") 


mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)


LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

def eye_aspect_ratio(landmarks, eye):
    p1 = np.array(landmarks[eye[1]])
    p2 = np.array(landmarks[eye[5]])
    p3 = np.array(landmarks[eye[2]])
    p4 = np.array(landmarks[eye[4]])
    p5 = np.array(landmarks[eye[0]])
    p6 = np.array(landmarks[eye[3]])

    vertical1 = np.linalg.norm(p1 - p2)
    vertical2 = np.linalg.norm(p3 - p4)
    horizontal = np.linalg.norm(p5 - p6)

    return (vertical1 + vertical2) / (2.0 * horizontal)

cap = cv2.VideoCapture(0)
sleep_start = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        landmarks = []
        for lm in results.multi_face_landmarks[0].landmark:
            landmarks.append((int(lm.x * frame.shape[1]),
                              int(lm.y * frame.shape[0])))

        leftEAR = eye_aspect_ratio(landmarks, LEFT_EYE)
        rightEAR = eye_aspect_ratio(landmarks, RIGHT_EYE)
        ear = (leftEAR + rightEAR) / 2.0

        cv2.putText(frame, f"EAR: {ear:.2f}", (30, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

       
        if ear < 0.20:
            if sleep_start is None:
                sleep_start = time.time()

            elif time.time() - sleep_start > 2:
                cv2.putText(frame, "DROWSY!", (200, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 2, (0,0,255), 4)
                pygame.mixer.music.play()

        else:
            sleep_start = None

    cv2.imshow("Sleep Detection", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
