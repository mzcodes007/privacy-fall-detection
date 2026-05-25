import sys
import os
import subprocess
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QSpacerItem, QSizePolicy
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

class FallDetectionDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        # Window settings
        self.setWindowTitle('🛡️ Xiaomi-Style Fall Monitor')
        self.setFixedSize(450, 420)
        self.setStyleSheet("background-color: #1e1e1e; color: white;")

        # Main Layout
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop)

        layout.addSpacing(20)

        # Header Title
        title = QLabel('🛡️ Smart Fall Monitor')
        title.setFont(QFont('Helvetica', 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Subtitle
        subtitle = QLabel('System Control Dashboard')
        subtitle.setFont(QFont('Helvetica', 12))
        subtitle.setStyleSheet("color: #aaaaaa;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(30)

        # Button Styles
        default_btn_style = """
            QPushButton {
                background-color: #333333;
                border: none;
                padding: 15px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #555555; }
            QPushButton:pressed { background-color: #222222; }
        """

        primary_btn_style = """
            QPushButton {
                background-color: #007acc;
                border: none;
                padding: 15px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #005999; }
            QPushButton:pressed { background-color: #003366; }
        """

        # Start Camera Button
        btn_cam = QPushButton('▶️ Start Camera Surveillance')
        btn_cam.setStyleSheet(primary_btn_style)
        btn_cam.clicked.connect(self.start_surveillance)
        layout.addWidget(btn_cam)

        layout.addSpacing(10)

        # View Footages Button
        btn_foot = QPushButton('📂 View Saved Footages')
        btn_foot.setStyleSheet(default_btn_style)
        btn_foot.clicked.connect(self.view_footages)
        layout.addWidget(btn_foot)

        layout.addSpacing(10)

        # Edit Contacts Button
        btn_conf = QPushButton('⚙️ Edit Emergency Contacts')
        btn_conf.setStyleSheet(default_btn_style)
        btn_conf.clicked.connect(self.edit_contacts)
        layout.addWidget(btn_conf)

        # Push the status label to the bottom
        spacer = QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding)
        layout.addItem(spacer)

        # Status Footer
        self.status_label = QLabel('Status: System Idle 🟡')
        self.status_label.setFont(QFont('Helvetica', 11))
        self.status_label.setStyleSheet("color: #aaaaaa;")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        layout.addSpacing(10)

        self.setLayout(layout)

    # --- BUTTON LOGIC ---
    def start_surveillance(self):
        self.status_label.setText('Status: Engine Running 🟢')
        self.status_label.setStyleSheet("color: #00ff00;")
        # Runs the main computer vision script without freezing the GUI
        subprocess.Popen([sys.executable, "main.py"])

    def view_footages(self):
        folder = "saved_footages"
        if not os.path.exists(folder):
            os.makedirs(folder)
        # Native Mac command to open a folder
        subprocess.call(["open", folder])

    def edit_contacts(self):
        filepath = "config.json"
        if not os.path.exists(filepath):
            self.status_label.setText('Status: config.json missing! 🔴')
            self.status_label.setStyleSheet("color: #ff0000;")
            return
        # Native Mac command to open a text editor
        subprocess.call(["open", filepath])

if __name__ == '__main__':
    # Initialize the PyQt Application
    app = QApplication(sys.argv)
    dashboard = FallDetectionDashboard()
    dashboard.show()
    sys.exit(app.exec_())