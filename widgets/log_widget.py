from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton,
    QHBoxLayout, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QFont, QTextCursor, QColor


class LogWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.logs = []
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
            QTextEdit {
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                background-color: #fafafa;
                font-family: Consolas, Monaco, 'Courier New', monospace;
                font-size: 12px;
                line-height: 1.5;
            }
            QPushButton {
                padding: 6px 12px;
                border-radius: 4px;
                background-color: #78909c;
                color: white;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #607d8b;
            }
            QPushButton:pressed {
                background-color: #546e7a;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        header_layout = QHBoxLayout()

        title_label = QLabel("转换日志")
        title_label.setFont(QFont("Microsoft YaHei", 11, QFont.Bold))
        title_label.setStyleSheet("color: #333333; background-color: transparent;")

        header_layout.addWidget(title_label)
        header_layout.addStretch()

        self.clear_btn = QPushButton("清空")
        self.clear_btn.clicked.connect(self.clear_log)

        self.export_btn = QPushButton("导出")
        self.export_btn.clicked.connect(self.export_log)

        header_layout.addWidget(self.clear_btn)
        header_layout.addWidget(self.export_btn)

        layout.addLayout(header_layout)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setLineWrapMode(QTextEdit.NoWrap)

        layout.addWidget(self.log_text)

        self.append_log("日志系统已初始化", "INFO")

    def append_log(self, message, level="INFO"):
        timestamp = QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss")

        level_colors = {
            "INFO": QColor("#2196f3"),
            "SUCCESS": QColor("#4caf50"),
            "WARNING": QColor("#ff9800"),
            "ERROR": QColor("#f44336"),
            "DEBUG": QColor("#9e9e9e")
        }

        level_display = {
            "INFO": "信息",
            "SUCCESS": "成功",
            "WARNING": "警告",
            "ERROR": "错误",
            "DEBUG": "调试"
        }

        color = level_colors.get(level, QColor("#333333"))
        level_str = level_display.get(level, level)

        formatted_message = f"[{timestamp}] [{level_str}] {message}"
        self.logs.append(formatted_message)

        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.End)

        format = cursor.charFormat()
        format.setForeground(color)
        cursor.setCharFormat(format)

        cursor.insertText(formatted_message + "\n")
        cursor.movePosition(QTextCursor.End)
        self.log_text.setTextCursor(cursor)
        self.log_text.ensureCursorVisible()

    def clear_log(self):
        self.log_text.clear()
        self.logs = []
        self.append_log("日志已清空", "INFO")

    def export_log(self):
        if not self.logs:
            QMessageBox.information(self, "提示", "没有可导出的日志")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出日志", "",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )

        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("=" * 60 + "\n")
                    f.write("音频格式转换器 转换日志\n")
                    f.write(f"导出时间: {QDateTime.currentDateTime().toString('yyyy-MM-dd hh:mm:ss')}\n")
                    f.write("=" * 60 + "\n\n")
                    f.write("\n".join(self.logs))

                QMessageBox.information(self, "成功", f"日志已导出到:\n{file_path}")
                self.append_log(f"日志已导出到: {file_path}", "SUCCESS")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出日志失败:\n{str(e)}")
                self.append_log(f"导出日志失败: {str(e)}", "ERROR")
