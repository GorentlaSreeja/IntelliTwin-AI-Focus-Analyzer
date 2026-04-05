import cv2
import mediapipe as mp
import time
import pygame
import csv

pygame.mixer.init()
pygame.mixer.music.load("alert.wav")

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)

cap = cv2.VideoCapture(0)

SESSION_TIME = 30
start_time = time.time()

sleep_counter = 0
distract_counter = 0

focus_time = 0
distract_time = 0
no_face_time = 0

focus_score = 100

LEFT_EYE = [33,160,158,133,153,144]
RIGHT_EYE = [362,385,387,263,373,380]

def eye_closed(landmarks, eye):
    top = landmarks[eye[1]].y
    bottom = landmarks[eye[5]].y
    return abs(top-bottom) < 0.01

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame,1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = face_mesh.process(rgb)

    status="Focused"

    if result.multi_face_landmarks:
        mesh = result.multi_face_landmarks[0]
        landmarks = mesh.landmark

        if eye_closed(landmarks,LEFT_EYE) and eye_closed(landmarks,RIGHT_EYE):
            sleep_counter +=1
        else:
            sleep_counter=0

        nose_x = landmarks[1].x
        if nose_x <0.35 or nose_x>0.65:
            distract_counter+=1
        else:
            distract_counter=0

        if sleep_counter>15:
            status="DROWSY!"
            pygame.mixer.music.play()
            focus_score-=1
            distract_time+=1

        elif distract_counter>20:
            status="LOOKING AWAY"
            focus_score-=1
            distract_time+=1

        else:
            status="Focused"
            focus_score+=0.05
            focus_time+=1

    else:
        status="FACE NOT DETECTED"
        no_face_time+=1
        focus_score-=1

    focus_score=max(0,min(100,focus_score))

    cv2.putText(frame,status,(30,50),
                cv2.FONT_HERSHEY_SIMPLEX,1,(0,0,255),2)
    cv2.putText(frame,f"Score: {int(focus_score)}",(30,90),
                cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,0),2)

    cv2.imshow("IntelliTwin Monitor",frame)

    if time.time()-start_time>SESSION_TIME:
        break

    if cv2.waitKey(1)&0xFF==ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

total_time = focus_time + distract_time + no_face_time

focus_percent = int((focus_time/total_time)*100) if total_time else 0
distract_percent = int((distract_time/total_time)*100) if total_time else 0

with open("session_report.csv","a",newline="") as f:
    writer = csv.writer(f)
    writer.writerow([time.ctime(),focus_percent,distract_percent,int(focus_score)])

print("Session Saved ✔")
