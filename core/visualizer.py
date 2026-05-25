import cv2
import numpy as np
import mediapipe as mp
import time
from datetime import datetime

class PrivacyVisualizer:
    def __init__(self):
        self.mp_holistic = mp.solutions.holistic
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        self.trajectory_pts = []

    def render(self, frame_shape, results, velocity_y, status, center_pt, fps, emergency_state, time_left, is_recording):
        h, w, _ = frame_shape
        canvas = np.zeros((h, w, 3), dtype=np.uint8)

        if status == "NORMAL": color = (0, 255, 0)
        elif status == "QUICK SIT": color = (255, 255, 0)
        else: color = (0, 0, 255)

        # --- DRAW SKELETON ---
        if results:
            if results.face_landmarks:
                self.mp_drawing.draw_landmarks(
                    canvas, results.face_landmarks, self.mp_holistic.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style()
                )
            if results.left_hand_landmarks:
                self.mp_drawing.draw_landmarks(canvas, results.left_hand_landmarks, self.mp_holistic.HAND_CONNECTIONS)
            if results.right_hand_landmarks:
                self.mp_drawing.draw_landmarks(canvas, results.right_hand_landmarks, self.mp_holistic.HAND_CONNECTIONS)
            if results.pose_landmarks:
                self.mp_drawing.draw_landmarks(
                    canvas, results.pose_landmarks, self.mp_holistic.POSE_CONNECTIONS,
                    landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
                )

            if center_pt:
                self.trajectory_pts.append(center_pt)
                if len(self.trajectory_pts) > 50: self.trajectory_pts.pop(0)
                for i in range(1, len(self.trajectory_pts)):
                    cv2.line(canvas, self.trajectory_pts[i-1], self.trajectory_pts[i], (0, 255, 255), 2)

        # --- XIAOMI SURVEILLANCE OVERLAYS ---
        # 1. Top HUD Bar
        cv2.rectangle(canvas, (0, 0), (w, 60), (20, 20, 20), -1)

        # 2. Date and Time (CCTV Style)
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(canvas, current_time, (w - 280, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # 3. Status and Velocity
        cv2.putText(canvas, f"STATUS: {status}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
        cv2.putText(canvas, f"VELOCITY: {velocity_y} px/f", (w - 550, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # 4. Recording DVR Indicator
        if is_recording:
            if int(time.time() * 2) % 2 == 0:  # Blinking effect
                cv2.circle(canvas, (30, 90), 10, (0, 0, 255), -1)
            cv2.putText(canvas, "REC", (50, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # --- EMERGENCY UI OVERLAYS ---
        if emergency_state == "COUNTDOWN":
            if int(time.time() * 4) % 2 == 0:
                cv2.rectangle(canvas, (0, 0), (w, h), (0, 0, 255), 15)
            else:
                cv2.rectangle(canvas, (0, 0), (w, h), (0, 100, 255), 15)
            cv2.rectangle(canvas, (w//2 - 350, h//2 - 100), (w//2 + 350, h//2 + 100), (0, 0, 50), -1)
            cv2.rectangle(canvas, (w//2 - 350, h//2 - 100), (w//2 + 350, h//2 + 100), (0, 0, 255), 4)
            cv2.putText(canvas, f"CALLING SOS IN: {time_left}s", (w//2 - 280, h//2 - 10), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 4)
            cv2.putText(canvas, "Press 'C' to Cancel", (w//2 - 150, h//2 + 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        elif emergency_state == "CALLED":
            cv2.rectangle(canvas, (0, 0), (w, h), (0, 0, 255), 20)
            cv2.rectangle(canvas, (w//2 - 350, h//2 - 60), (w//2 + 350, h//2 + 60), (0, 0, 255), -1)
            cv2.putText(canvas, "EMERGENCY SERVICES DISPATCHED", (w//2 - 330, h//2 + 15), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

        elif emergency_state == "CANCELLED":
            cv2.rectangle(canvas, (w//2 - 250, h//2 - 50), (w//2 + 250, h//2 + 50), (0, 150, 0), -1)
            cv2.putText(canvas, "SOS CANCELLED", (w//2 - 180, h//2 + 15), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)

        return canvas