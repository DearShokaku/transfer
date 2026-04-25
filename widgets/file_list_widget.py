import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QFileDialog, QMessageBox, QLabel,
    QAbstractItemView, QMenu, QAction
)
from PyQt5.QtCore import Qt, pyqtSignal, QMimeData, QUrl
from PyQt5.QtGui import QDragEnterEvent, QDropEvent, QFont, QColor

from config import SUPPORTED_INPUT_FORMATS
from core.utils import format_file_size, get_audio_info


class FileListWidget(QWidget):
    files_changed = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.files = []
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-radius: 8px;
            }
            QTableWidget {
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                background-color: #ffffff;
                gridline-color: #f0f0f0;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: #1565c0;
            }
            QHeaderView::section {
                background-color: #fafafa;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #e0e0e0;
                font-weight: bold;
                color: #333333;
            }
            QPushButton {
                padding: 8px 16px;
                border-radius: 4px;
                background-color: #2196f3;
                color: white;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #1976d2;
            }
            QPushButton:pressed {
                background-color: #1565c0;
            }
            QPushButton:disabled {
                background-color: #bdbdbd;
            }
            QLabel {
                color: #666666;
                font-size: 12px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        title_label = QLabel("文件列表 - 拖拽文件到此处或点击添加")
        title_label.setFont(QFont("Microsoft YaHei", 11, QFont.Bold))
        title_label.setStyleSheet("color: #333333; background-color: transparent;")
        layout.addWidget(title_label)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "序号", "文件名", "格式", "大小", "时长", "状态"
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Fixed)

        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(2, 70)
        self.table.setColumnWidth(3, 100)
        self.table.setColumnWidth(4, 90)
        self.table.setColumnWidth(5, 100)

        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setDragEnabled(True)
        self.table.setAcceptDrops(True)
        self.table.setDropIndicatorShown(True)
        self.table.setDragDropMode(QAbstractItemView.DragDrop)
        self.table.setDefaultDropAction(Qt.MoveAction)

        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)

        layout.addWidget(self.table)

        button_layout = QHBoxLayout()

        self.add_files_btn = QPushButton("添加文件")
        self.add_files_btn.clicked.connect(self.add_files)

        self.add_folder_btn = QPushButton("添加文件夹")
        self.add_folder_btn.clicked.connect(self.add_folder)

        self.remove_btn = QPushButton("移除选中")
        self.remove_btn.clicked.connect(self.remove_selected)

        self.clear_btn = QPushButton("清空列表")
        self.clear_btn.clicked.connect(self.clear_files)

        button_layout.addWidget(self.add_files_btn)
        button_layout.addWidget(self.add_folder_btn)
        button_layout.addWidget(self.remove_btn)
        button_layout.addWidget(self.clear_btn)
        button_layout.addStretch()

        self.sort_up_btn = QPushButton("上移")
        self.sort_up_btn.clicked.connect(self.move_up)

        self.sort_down_btn = QPushButton("下移")
        self.sort_down_btn.clicked.connect(self.move_down)

        button_layout.addWidget(self.sort_up_btn)
        button_layout.addWidget(self.sort_down_btn)

        layout.addLayout(button_layout)

        self.count_label = QLabel("共 0 个文件")
        self.count_label.setStyleSheet("background-color: transparent;")
        layout.addWidget(self.count_label)

        self.setEnabled(True)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        files_to_add = []

        for url in urls:
            file_path = url.toLocalFile()
            if os.path.isfile(file_path):
                ext = os.path.splitext(file_path)[1][1:].lower()
                if ext in SUPPORTED_INPUT_FORMATS:
                    files_to_add.append(file_path)
            elif os.path.isdir(file_path):
                for root, dirs, files in os.walk(file_path):
                    for f in files:
                        ext = os.path.splitext(f)[1][1:].lower()
                        if ext in SUPPORTED_INPUT_FORMATS:
                            files_to_add.append(os.path.join(root, f))

        if files_to_add:
            self._add_files_to_list(files_to_add)
            event.acceptProposedAction()

    def add_files(self):
        formats = " ".join([f"*.{f}" for f in SUPPORTED_INPUT_FORMATS])
        file_filter = f"音频文件 ({formats});;所有文件 (*.*)"
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择音频文件", "", file_filter
        )
        if files:
            self._add_files_to_list(files)

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder:
            files_to_add = []
            for root, dirs, files in os.walk(folder):
                for f in files:
                    ext = os.path.splitext(f)[1][1:].lower()
                    if ext in SUPPORTED_INPUT_FORMATS:
                        files_to_add.append(os.path.join(root, f))
            if files_to_add:
                self._add_files_to_list(files_to_add)
            else:
                QMessageBox.information(self, "提示", "所选文件夹中没有支持的音频文件")

    def _add_files_to_list(self, files):
        existing_paths = [f['path'] for f in self.files]
        new_count = 0

        for file_path in files:
            if file_path not in existing_paths:
                file_info = self._get_file_info(file_path)
                self.files.append(file_info)
                existing_paths.append(file_path)
                new_count += 1

        self._refresh_table()
        self.files_changed.emit(len(self.files))

        if new_count > 0:
            self.count_label.setText(f"共 {len(self.files)} 个文件")

    def _get_file_info(self, file_path):
        file_name = os.path.basename(file_path)
        ext = os.path.splitext(file_name)[1][1:].upper()
        size = os.path.getsize(file_path)
        size_str = format_file_size(size)

        audio_info = get_audio_info(file_path)
        duration = audio_info.get('duration', 0)
        duration_str = self._format_duration(duration)

        return {
            'path': file_path,
            'name': file_name,
            'format': ext,
            'size': size,
            'size_str': size_str,
            'duration': duration,
            'duration_str': duration_str,
            'status': '等待'
        }

    def _format_duration(self, seconds):
        if seconds <= 0:
            return "--:--"
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"

    def _refresh_table(self):
        self.table.setRowCount(len(self.files))

        for row, file_info in enumerate(self.files):
            self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.table.setItem(row, 1, QTableWidgetItem(file_info['name']))
            self.table.setItem(row, 2, QTableWidgetItem(file_info['format']))
            self.table.setItem(row, 3, QTableWidgetItem(file_info['size_str']))
            self.table.setItem(row, 4, QTableWidgetItem(file_info['duration_str']))

            status_item = QTableWidgetItem(file_info['status'])
            if file_info['status'] == '等待':
                status_item.setForeground(QColor('#666666'))
            elif file_info['status'] == '转换中':
                status_item.setForeground(QColor('#2196f3'))
            elif file_info['status'] == '完成':
                status_item.setForeground(QColor('#4caf50'))
            elif file_info['status'] == '失败':
                status_item.setForeground(QColor('#f44336'))
            self.table.setItem(row, 5, status_item)

    def remove_selected(self):
        rows = sorted(
            set(index.row() for index in self.table.selectedIndexes()),
            reverse=True
        )
        for row in rows:
            del self.files[row]

        self._refresh_table()
        self.count_label.setText(f"共 {len(self.files)} 个文件")
        self.files_changed.emit(len(self.files))

    def clear_files(self):
        if not self.files:
            return

        reply = QMessageBox.question(
            self, '确认清空',
            f"确定要清空列表中的 {len(self.files)} 个文件吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.files = []
            self._refresh_table()
            self.count_label.setText("共 0 个文件")
            self.files_changed.emit(0)

    def move_up(self):
        rows = sorted(set(index.row() for index in self.table.selectedIndexes()))
        if not rows or rows[0] == 0:
            return

        for row in rows:
            if row > 0:
                self.files[row], self.files[row - 1] = self.files[row - 1], self.files[row]

        self._refresh_table()
        self._select_rows([r - 1 if r > 0 else 0 for r in rows])

    def move_down(self):
        rows = sorted(set(index.row() for index in self.table.selectedIndexes()), reverse=True)
        if not rows or rows[0] >= len(self.files) - 1:
            return

        for row in rows:
            if row < len(self.files) - 1:
                self.files[row], self.files[row + 1] = self.files[row + 1], self.files[row]

        self._refresh_table()
        self._select_rows([r + 1 if r < len(self.files) - 1 else len(self.files) - 1 for r in rows])

    def _select_rows(self, rows):
        self.table.clearSelection()
        for row in rows:
            self.table.selectRow(row)

    def show_context_menu(self, pos):
        menu = QMenu(self)

        play_action = QAction("打开文件所在位置", self)
        play_action.triggered.connect(self.open_file_location)
        menu.addAction(play_action)

        menu.addSeparator()

        remove_action = QAction("移除选中", self)
        remove_action.triggered.connect(self.remove_selected)
        menu.addAction(remove_action)

        clear_action = QAction("清空列表", self)
        clear_action.triggered.connect(self.clear_files)
        menu.addAction(clear_action)

        menu.exec_(self.table.viewport().mapToGlobal(pos))

    def open_file_location(self):
        selected_rows = sorted(set(index.row() for index in self.table.selectedIndexes()))
        if not selected_rows:
            return

        row = selected_rows[0]
        file_path = self.files[row]['path']
        folder = os.path.dirname(file_path)

        import subprocess
        if os.name == 'nt':
            os.startfile(folder)
        elif os.name == 'posix':
            subprocess.Popen(['xdg-open', folder])

    def get_all_files(self):
        return [f['path'] for f in self.files]

    def get_file_count(self):
        return len(self.files)

    def update_file_status(self, index, status):
        if 0 <= index < len(self.files):
            self.files[index]['status'] = status
            status_item = self.table.item(index, 5)
            if status_item:
                status_item.setText(status)
                if status == '等待':
                    status_item.setForeground(QColor('#666666'))
                elif status == '转换中':
                    status_item.setForeground(QColor('#2196f3'))
                elif status == '完成':
                    status_item.setForeground(QColor('#4caf50'))
                elif status == '失败':
                    status_item.setForeground(QColor('#f44336'))
