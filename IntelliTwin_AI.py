import cv2
import mediapipe as mp
import time
import numpy as np
import streamlit as st
import pandas as pd
from scipy.spatial import distance as dist


EYE_AR_THRESH = 0.23 
DISTRACTION_THRESH = 1.5 
alert_triggered = False


mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)

def get_ear(landmarks, left_indices, right_indices):
   
    def eye_ratio(indices):
        v1 = dist.euclidean(landmarks[indices[1]], landmarks[indices[5]])
        v2 = dist.euclidean(landmarks[indices[2]], landmarks[indices[4]])
        h = dist.euclidean(landmarks[indices[0]], landmarks[indices[3]])
        return (v1 + v2) / (2.0 * h)
    
    return (eye_ratio(left_indices) + eye_ratio(right_indices)) / 2.0

# --- DASHBOARD UI ---
st.set_page_config(page_title="IntelliTwin AI Dashboard", layout="wide")
st.title("🧠 IntelliTwin AI: Student Digital Twin")

col1, col2 = st.columns([2, 1])

with col2:
    st.subheader("📊 Session Statistics")
    focus_placeholder = st.empty()
    status_placeholder = st.empty()
    chart_placeholder = st.line_chart(pd.DataFrame([100], columns=["Focus Score"]))


def start_monitoring():
    cap = cv2.VideoCapture(0)
    focus_history = []
    distracted_start = None
    blink_frames = 0
    
   
    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [362, 385, 387, 263, 373, 380]

    while cap.isOpened():
        success, frame = cap.read()
        if not success: break
        
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)
        
        current_status = "Focused"
        score_penalty = 0

        if results.multi_face_landmarks:
            mesh_points = np.array([np.multiply([p.x, p.y], [frame.shape[1], frame.shape[0]]).astype(int) 
                                    for p in results.multi_face_landmarks[0].landmark])
            
            ear = get_ear(mesh_points, LEFT_EYE, RIGHT_EYE)
            
          
            if ear < EYE_AR_THRESH:
                blink_frames += 1
                if blink_frames > 15: 
                    current_status = "Fatigue Detected"
                    score_penalty = 30
            else:
                blink_frames = 0
            

            nose_tip = results.multi_face_landmarks[0].landmark[1]
            if nose_tip.x < 0.4 or nose_tip.x > 0.6: 
                if distracted_start is None: distracted_start = time.time()
                current_status = "Distracted"
                score_penalty = 50
                if time.time() - distracted_start > DISTRACTION_THRESH:
                    cv2.putText(frame, "!!! FOCUS !!!", (150, 200), cv2.FONT_HERSHEY_DUPLEX, 2, (0,0,255), 3)
                   
            else:
                distracted_start = None

        else:
            current_status = "User Missing"
            score_penalty = 100

      
        current_focus = 100 - score_penalty
        focus_history.append(current_focus)

       
        if len(focus_history) % 10 == 0:
            focus_placeholder.metric("Current Focus Score", f"{current_focus}%")
            status_placeholder.write(f"Status: **{current_status}**")
            chart_placeholder.add_rows(pd.DataFrame([current_focus], columns=["Focus Score"]))

        
        cv2.putText(frame, f"Twin State: {current_status}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("IntelliTwin - Student AI Monitor", frame)

        if cv2.waitKey(1) & 0xFF == 27: break # ESC to quit

    cap.release()
    cv2.destroyAllWindows()

if st.button("Start AI Study Session"):
    start_monitoring()
