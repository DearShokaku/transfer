import time
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar,
    QFrame, QScrollArea, QGridLayout
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor


class ProgressWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.start_time = None
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-radius: 8px;
            }
            QLabel {
                color: #333333;
                background-color: transparent;
            }
            QProgressBar {
                border: none;
                border-radius: 4px;
                background-color: #e0e0e0;
                text-align: center;
                font-weight: bold;
                color: #ffffff;
            }
            QProgressBar::chunk {
                background-color: #4caf50;
                border-radius: 4px;
            }
            QFrame[frameShape="4"] {
                color: #e0e0e0;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        title_label = QLabel("转换进度")
        title_label.setFont(QFont("Microsoft YaHei", 11, QFont.Bold))
        title_label.setStyleSheet("color: #333333; background-color: transparent;")
        layout.addWidget(title_label)

        info_layout = QGridLayout()
        info_layout.setSpacing(10)

        current_file_label = QLabel("当前文件:")
        self.current_file_value = QLabel("--")
        self.current_file_value.setStyleSheet("color: #2196f3; font-weight: bold; background-color: transparent;")

        files_processed_label = QLabel("已处理:")
        self.files_processed_value = QLabel("0 / 0")
        self.files_processed_value.setStyleSheet("color: #ff9800; font-weight: bold; background-color: transparent;")

        elapsed_label = QLabel("已用时间:")
        self.elapsed_value = QLabel("00:00:00")
        self.elapsed_value.setStyleSheet("color: #666666; font-weight: bold; background-color: transparent;")

        remaining_label = QLabel("剩余时间:")
        self.remaining_value = QLabel("--:--:--")
        self.remaining_value.setStyleSheet("color: #666666; font-weight: bold; background-color: transparent;")

        info_layout.addWidget(current_file_label, 0, 0)
        info_layout.addWidget(self.current_file_value, 0, 1)
        info_layout.addWidget(files_processed_label, 0, 2)
        info_layout.addWidget(self.files_processed_value, 0, 3)
        info_layout.addWidget(elapsed_label, 1, 0)
        info_layout.addWidget(self.elapsed_value, 1, 1)
        info_layout.addWidget(remaining_label, 1, 2)
        info_layout.addWidget(self.remaining_value, 1, 3)

        layout.addLayout(info_layout)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)

        overall_label = QLabel("总体进度:")
        overall_label.setFont(QFont("Microsoft YaHei", 9, QFont.Bold))
        layout.addWidget(overall_label)

        self.overall_progress = QProgressBar()
        self.overall_progress.setMinimum(0)
        self.overall_progress.setMaximum(100)
        self.overall_progress.setValue(0)
        self.overall_progress.setTextVisible(True)
        self.overall_progress.setMinimumHeight(25)
        layout.addWidget(self.overall_progress)

        current_label = QLabel("当前文件进度:")
        current_label.setFont(QFont("Microsoft YaHei", 9, QFont.Bold))
        layout.addWidget(current_label)

        self.current_progress = QProgressBar()
        self.current_progress.setMinimum(0)
        self.current_progress.setMaximum(100)
        self.current_progress.setValue(0)
        self.current_progress.setTextVisible(True)
        self.current_progress.setMinimumHeight(25)
        layout.addWidget(self.current_progress)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_elapsed_time)

    def reset(self):
        self.overall_progress.setValue(0)
        self.current_progress.setValue(0)
        self.current_file_value.setText("--")
        self.files_processed_value.setText("0 / 0")
        self.elapsed_value.setText("00:00:00")
        self.remaining_value.setText("--:--:--")
        self.start_time = time.time()
        self.timer.start(1000)

    def update_progress(self, current_file, current_progress, overall_progress, processed, total):
        self.current_file_value.setText(current_file)
        self.current_progress.setValue(int(current_progress))
        self.overall_progress.setValue(int(overall_progress))
        self.files_processed_value.setText(f"{processed} / {total}")

        if self.start_time and processed > 0 and total > 0:
            elapsed = time.time() - self.start_time
            estimated_total = (elapsed / processed) * total
            remaining = estimated_total - elapsed
            self.remaining_value.setText(self._format_time(remaining))

    def update_elapsed_time(self):
        if self.start_time:
            elapsed = time.time() - self.start_time
            self.elapsed_value.setText(self._format_time(elapsed))

    def _format_time(self, seconds):
        if seconds < 0:
            seconds = 0
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def stop(self):
        self.timer.stop()
