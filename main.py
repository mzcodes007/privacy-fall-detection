import cv2
import time
import json
import os
from collections import deque
from datetime import datetime
from core.detector import FallDetector
from core.visualizer import PrivacyVisualizer
from utils.reporter import generate_kinematic_report
from utils.logger import setup_logger
from database.db_manager import DatabaseManager

def load_config(config_path="config.json"):
    with open(config_path, 'r') as file:
        return json.load(file)

def main():
    logger = setup_logger()
    logger.info("Booting Privacy-Preserving Analytics System...")

    try:
        config = load_config()
    except Exception as e:
        logger.error(f"Failed to load config.json: {e}")
        return

    db = DatabaseManager()
    src = config['system']['video_source']
    cap = cv2.VideoCapture(src)

    if not cap.isOpened():
        logger.critical("Video Source failed to open. Check permissions or config.json.")
        return

    # Ensure footage directory exists
    if not os.path.exists("saved_footages"):
        os.makedirs("saved_footages")

    THRESHOLD = config['analytics']['fall_threshold']
    detector = FallDetector(fall_threshold=THRESHOLD)
    visualizer = PrivacyVisualizer()

    frame_count = 0
    p_time = 0

    emergency_state = "IDLE"
    countdown_start = 0
    post_incident_timer = 0
    SOS_DELAY_SECONDS = 10
    RESET_DELAY_SECONDS = 5
    time_left = 0

    # DVR Settings
    frame_buffer = deque(maxlen=60) # Holds approx 2 seconds of history at 30fps
    is_recording = False
    recording_end_time = 0
    video_writer = None

    logger.info("Video stream started. Press 'q' to quit, 'c' to cancel SOS.")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break  # noqa: E701

        frame = cv2.resize(frame, (640, 480))

        frame_count += 1
        c_time = time.time()
        fps = 1 / (c_time - p_time) if (c_time - p_time) > 0 else 0
        p_time = c_time

        results, velocity_y, status, center_pt = detector.analyze_frame(frame, frame_count)

        if status == "FALL DETECTED" and emergency_state == "IDLE":
            emergency_state = "COUNTDOWN"
            countdown_start = time.time()
            logger.warning("FALL DETECTED! Initiating SOS countdown.")
            db.log_fall_event(frame_count, velocity_y)

            # --- START DVR RECORDING ---
            is_recording = True
            recording_end_time = time.time() + 3 # Record for 3 more seconds
            timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
            filepath = f"saved_footages/incident_{timestamp_str}.mp4"

            # Initialize Video Writer
            h, w, _ = frame.shape
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(filepath, fourcc, 30.0, (w, h))

            # Dump the history buffer into the video file first
            for b_frame in frame_buffer:
                video_writer.write(b_frame)

            os.system(f"say 'Critical alert. Fall detected. Dispatching emergency services in {SOS_DELAY_SECONDS} seconds.' &")

        if emergency_state == "COUNTDOWN":
            elapsed = time.time() - countdown_start
            time_left = max(0, int(SOS_DELAY_SECONDS - elapsed))

            if time_left == 0:
                emergency_state = "CALLED"
                post_incident_timer = time.time()

                # --- EMERGENCY CONTACT LOOP ---
                contacts = config.get("emergency_contacts", [])
                names_to_call = ", ".join([c["name"] for c in contacts])
                os.system(f"say 'Timer expired. Initiating emergency protocols. Alerting {names_to_call}.' &")

                logger.critical("--- PLACING EMERGENCY CALLS ---")
                for contact in contacts:
                    logger.critical(f"Dialing {contact['name']} at {contact['phone']}...")
                    time.sleep(1) # Simulate API call delay

        elif emergency_state in ["CALLED", "CANCELLED"]:
            if time.time() - post_incident_timer > RESET_DELAY_SECONDS:
                emergency_state = "IDLE"
                logger.info("System reset. Resuming normal surveillance.")

        # Render UI
        output_frame = visualizer.render(
            frame.shape, results, velocity_y, status, center_pt, fps,
            emergency_state, time_left, is_recording
        )
        cv2.imshow("Enterprise Fall Analytics", output_frame)

        # --- DVR WRITER LOGIC ---
        frame_buffer.append(output_frame) # Always keep history
        if is_recording and video_writer is not None:
            video_writer.write(output_frame)
            if time.time() > recording_end_time:
                is_recording = False
                video_writer.release()
                logger.info(f"Incident footage securely saved to {filepath}")

        # Controls
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c') and emergency_state == "COUNTDOWN":
            emergency_state = "CANCELLED"
            post_incident_timer = time.time()
            logger.info("User intercepted SOS. Emergency call aborted.")
            os.system("say 'SOS Cancelled. Resuming normal monitoring.' &")

    # Safe Shutdown
    cap.release()
    if video_writer is not None: video_writer.release()
    cv2.destroyAllWindows()
    db.close()

    generate_kinematic_report(detector.velocity_history, detector.fall_frames, THRESHOLD)

if __name__ == "__main__":
    main()