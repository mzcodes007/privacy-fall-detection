# Privacy-First Fall Detection System

An enterprise-grade, edge-computing solution for elderly care that detects falls using skeletal pose estimation and optical flow, ensuring complete user anonymity by actively discarding RGB video data.

## 🚀 Overview

Traditional camera-based fall detection systems compromise user privacy. This project solves that by processing video frames locally to extract only skeletal keypoints and movement vectors (optical flow). The raw video is instantly discarded, and the system analyzes the abstracted data to detect sudden falls.

If a fall is detected, the system logs the incident and triggers an automated SOS protocol, utilizing a rolling DVR buffer to capture pre- and post-incident telemetry without storing visual imagery.

## ✨ Key Features

*   **Zero-Privacy-Compromise Pipeline:** RGB frames are processed in-memory for keypoint extraction and immediately dropped. No video files are ever saved or transmitted.
*   **Dual-Heuristic Detection:** Combines spatial skeletal pose estimation with temporal optical flow to significantly reduce false positives.
*   **Rolling DVR Buffer:** Maintains a lightweight, continuous buffer of skeletal data. Upon a fall trigger, it saves the preceding and succeeding seconds of data for anomaly review.
*   **Incident Logging & SOS:** Automatically logs events to a local database and triggers an SOS alert sequence.
*   **Modular Architecture:** Designed with isolated components for easy swapping of pose-estimation models or database backends.

## 🛠️ Tech Stack

*   **Language:** Python 3.x
*   **Computer Vision:** OpenCV, Mediapipe (Skeletal tracking)
*   **Data Processing:** NumPy
*   **Storage:** SQLite / [Insert your DB here]
*   **Other:** Threading for concurrent buffer management

## ⚙️ System Architecture

1.  **Frame Capture:** Reads from local camera/RTSP stream.
2.  **Abstraction Layer:** Mediapipe extracts 33 3D landmarks. Optical flow calculates velocity vectors.
3.  **Analysis Engine:** Heuristic algorithms evaluate rapid changes in bounding box aspect ratios, shoulder/hip velocity, and floor-plane proximity.
4.  **Trigger Module:** If threshold is met -> trigger SOS, dump rolling buffer to disk, and log to database.

## 🚀 Installation & Setup

1. Clone the repository:
```bash
   git clone [https://github.com/yourusername/privacy-fall-detection.git](https://github.com/yourusername/privacy-fall-detection.git)
   cd privacy-fall-detection