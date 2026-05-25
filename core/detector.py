import cv2
import mediapipe as mp
import numpy as np

class FallDetector:
    def __init__(self, fall_threshold=15):
        # UPGRADE: Using Holistic for 500+ points
        self.mp_holistic = mp.solutions.holistic
        self.holistic = self.mp_holistic.Holistic(
            model_complexity=0,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.fall_threshold = fall_threshold
        self.hip_y_history = []
        self.velocity_history = []
        self.fall_frames = []

    def analyze_frame(self, frame, frame_count):
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.holistic.process(image_rgb)

        velocity_y = 0
        status = "NORMAL"
        center_pt = None

        if results.pose_landmarks:
            # 1. Track Hips for Velocity
            left_hip = results.pose_landmarks.landmark[self.mp_holistic.PoseLandmark.LEFT_HIP]
            right_hip = results.pose_landmarks.landmark[self.mp_holistic.PoseLandmark.RIGHT_HIP]

            h, w, _ = frame.shape
            cx = int(((left_hip.x + right_hip.x) / 2) * w)
            cy = int(((left_hip.y + right_hip.y) / 2) * h)
            center_pt = (cx, cy)

            self.hip_y_history.append(cy)

            # 2. ASPECT RATIO MATH (Sitting vs Falling)
            # Get the min and max X, Y coordinates of all body points to build a bounding box
            x_coords = [landmark.x for landmark in results.pose_landmarks.landmark]
            y_coords = [landmark.y for landmark in results.pose_landmarks.landmark]

            skel_width = (max(x_coords) - min(x_coords)) * w
            skel_height = (max(y_coords) - min(y_coords)) * h

            # Avoid division by zero
            aspect_ratio = skel_width / skel_height if skel_height > 0 else 1.0

            # 3. Kinematic Velocity Calculation
            if len(self.hip_y_history) > 1:
                velocity_y = self.hip_y_history[-1] - self.hip_y_history[-2]
                self.velocity_history.append(velocity_y)

                # THE SMART RULE: Must be moving down fast AND body is wider than it is tall
                if velocity_y > self.fall_threshold:
                    if aspect_ratio > 1.2:  # 1.2 means clearly horizontal (fallen)
                        status = "FALL DETECTED"
                        self.fall_frames.append(frame_count)
                    else:
                        # They dropped fast, but are upright. They sat down!
                        status = "QUICK SIT"
            else:
                self.velocity_history.append(0)
        else:
            self.velocity_history.append(0)

        return results, velocity_y, status, center_pt