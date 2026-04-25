import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QMenuBar, QMenu, QToolBar, QStatusBar, QMessageBox
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QFont

from config import BASE_DIR
from widgets.file_list_widget import FileListWidget
from widgets.settings_widget import SettingsWidget
from widgets.progress_widget import ProgressWidget
from widgets.log_widget import LogWidget
from core.converter import AudioConverter


class AudioConverterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.converter = AudioConverter()
        self.init_ui()
        self.connect_signals()

    def init_ui(self):
        self.setWindowTitle("音频格式转换器")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QMenuBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
                padding: 2px;
            }
            QMenuBar::item {
                padding: 5px 12px;
                border-radius: 3px;
            }
            QMenuBar::item:selected {
                background-color: #e3f2fd;
            }
            QToolBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
                padding: 5px;
                spacing: 8px;
            }
            QToolBar QToolButton {
                padding: 8px 16px;
                border-radius: 4px;
                background-color: #4caf50;
                color: white;
                font-weight: bold;
            }
            QToolBar QToolButton:hover {
                background-color: #43a047;
            }
            QToolBar QToolButton:pressed {
                background-color: #388e3c;
            }
            QStatusBar {
                background-color: #ffffff;
                border-top: 1px solid #e0e0e0;
                color: #666666;
            }
        """)

        self.create_menu_bar()
        self.create_tool_bar()
        self.create_central_widget()
        self.create_status_bar()

    def create_menu_bar(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("文件(&F)")
        file_menu.addAction("添加文件", self.add_files)
        file_menu.addAction("添加文件夹", self.add_folder)
        file_menu.addSeparator()
        file_menu.addAction("清空列表", self.clear_files)
        file_menu.addSeparator()
        file_menu.addAction("退出", self.close)

        edit_menu = menubar.addMenu("编辑(&E)")
        edit_menu.addAction("上移选中项", self.move_up)
        edit_menu.addAction("下移选中项", self.move_down)
        edit_menu.addSeparator()
        edit_menu.addAction("移除选中项", self.remove_selected)

        view_menu = menubar.addMenu("视图(&V)")
        view_menu.addAction("显示日志", self.toggle_log)

        help_menu = menubar.addMenu("帮助(&H)")
        help_menu.addAction("关于", self.show_about)

    def create_tool_bar(self):
        toolbar = self.addToolBar("主工具栏")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))

        toolbar.addAction("添加文件", self.add_files)
        toolbar.addAction("添加文件夹", self.add_folder)
        toolbar.addSeparator()
        toolbar.addAction("清空列表", self.clear_files)
        toolbar.addSeparator()
        toolbar.addAction("开始转换", self.start_conversion)
        toolbar.addAction("停止转换", self.stop_conversion)

    def create_central_widget(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        left_splitter = QSplitter(Qt.Vertical)
        right_splitter = QSplitter(Qt.Vertical)

        self.file_list_widget = FileListWidget()
        self.progress_widget = ProgressWidget()
        self.settings_widget = SettingsWidget()
        self.log_widget = LogWidget()

        left_splitter.addWidget(self.file_list_widget)
        left_splitter.addWidget(self.progress_widget)
        left_splitter.setSizes([500, 200])

        right_splitter.addWidget(self.settings_widget)
        right_splitter.addWidget(self.log_widget)
        right_splitter.setSizes([400, 300])

        main_layout.addWidget(left_splitter, 2)
        main_layout.addWidget(right_splitter, 1)

    def create_status_bar(self):
        self.statusbar = self.statusBar()
        self.statusbar.showMessage("就绪 - 请添加音频文件开始转换")

    def connect_signals(self):
        self.file_list_widget.files_changed.connect(self.on_files_changed)
        self.settings_widget.preset_selected.connect(self.on_preset_selected)
        self.converter.progress_signal.connect(self.progress_widget.update_progress)
        self.converter.log_signal.connect(self.log_widget.append_log)
        self.converter.finished_signal.connect(self.on_conversion_finished)

    def add_files(self):
        self.file_list_widget.add_files()
        self.update_status()

    def add_folder(self):
        self.file_list_widget.add_folder()
        self.update_status()

    def clear_files(self):
        self.file_list_widget.clear_files()
        self.update_status()

    def remove_selected(self):
        self.file_list_widget.remove_selected()
        self.update_status()

    def move_up(self):
        self.file_list_widget.move_up()

    def move_down(self):
        self.file_list_widget.move_down()

    def toggle_log(self):
        self.log_widget.setVisible(not self.log_widget.isVisible())

    def show_about(self):
        QMessageBox.about(
            self,
            "关于音频格式转换器",
            """
            <h2>音频格式转换器 v1.0</h2>
            <p>基于 Python + PyQt5 + FFmpeg 开发的专业音频转换工具</p>
            <h3>支持格式：</h3>
            <p>输入：WAV, FLAC, MP3, AAC, OGG, M4A, APE, WMA, DSD (DSF/DFF)</p>
            <p>输出：WAV, FLAC, MP3, AAC, OGG, M4A</p>
            <h3>功能特性：</h3>
            <ul>
                <li>批量转换，高效处理</li>
                <li>支持采样率/位深调节</li>
                <li>实时进度监控</li>
                <li>拖拽导入，操作简便</li>
            </ul>
            <p style='color: #666;'>© 2024 Audio Converter Studio</p>
            """
        )

    def on_files_changed(self, count):
        self.update_status()

    def on_preset_selected(self, preset_name):
        self.log_widget.append_log(f"已选择预设: {preset_name}", "INFO")

    def update_status(self):
        count = self.file_list_widget.get_file_count()
        if count == 0:
            self.statusbar.showMessage("就绪 - 请添加音频文件开始转换")
        else:
            self.statusbar.showMessage(f"已添加 {count} 个文件，准备就绪")

    def start_conversion(self):
        files = self.file_list_widget.get_all_files()
        if not files:
            QMessageBox.warning(self, "提示", "请先添加要转换的音频文件")
            return

        settings = self.settings_widget.get_settings()
        output_dir = self.settings_widget.get_output_dir()

        if not output_dir:
            QMessageBox.warning(self, "提示", "请选择输出目录")
            return

        self.log_widget.append_log(f"开始转换 {len(files)} 个文件...", "INFO")
        self.log_widget.append_log(f"输出格式: {settings['format']}", "INFO")
        self.log_widget.append_log(f"采样率: {settings['sampling_rate']} Hz", "INFO")
        self.log_widget.append_log(f"位深: {settings['bit_depth']} bit", "INFO")

        self.progress_widget.reset()
        self.converter.start_conversion(files, settings, output_dir)

    def stop_conversion(self):
        self.converter.stop_conversion()
        self.log_widget.append_log("用户已停止转换", "WARNING")

    def on_conversion_finished(self, success_count, failed_count):
        self.log_widget.append_log(
            f"转换完成！成功: {success_count}, 失败: {failed_count}",
            "SUCCESS" if failed_count == 0 else "WARNING"
        )
        if failed_count > 0:
            QMessageBox.warning(
                self, "转换完成",
                f"转换完成！\n成功: {success_count} 个\n失败: {failed_count} 个\n请查看日志获取详细信息"
            )
        else:
            QMessageBox.information(
                self, "转换完成",
                f"转换完成！\n成功转换 {success_count} 个文件"
            )

    def closeEvent(self, event):
        if self.converter.is_running():
            reply = QMessageBox.question(
                self, '确认退出',
                "转换正在进行中，确定要退出吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.converter.stop_conversion()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    font = QFont("Microsoft YaHei", 9)
    app.setFont(font)

    window = AudioConverterApp()
    window.show()

    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
