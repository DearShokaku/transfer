import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QComboBox, QSpinBox, QPushButton, QFileDialog, QCheckBox,
    QLineEdit, QRadioButton, QButtonGroup, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor

from config import (
    SUPPORTED_OUTPUT_FORMATS, SAMPLING_RATES, BIT_DEPTHS, DEFAULT_PRESETS
)


class SettingsWidget(QWidget):
    preset_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.output_dir = ""
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-radius: 8px;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 10px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #333333;
            }
            QLabel {
                color: #333333;
                background-color: transparent;
            }
            QComboBox {
                padding: 8px 12px;
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                background-color: #ffffff;
                min-width: 150px;
            }
            QComboBox:hover {
                border-color: #2196f3;
            }
            QComboBox:focus {
                border-color: #2196f3;
            }
            QSpinBox {
                padding: 8px 12px;
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                background-color: #ffffff;
                min-width: 150px;
            }
            QSpinBox:hover {
                border-color: #2196f3;
            }
            QLineEdit {
                padding: 8px 12px;
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                background-color: #fafafa;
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
            QCheckBox {
                color: #333333;
                background-color: transparent;
            }
            QRadioButton {
                color: #333333;
                background-color: transparent;
            }
            QFrame[frameShape="4"] {
                color: #e0e0e0;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        title_label = QLabel("转换设置")
        title_label.setFont(QFont("Microsoft YaHei", 11, QFont.Bold))
        title_label.setStyleSheet("color: #333333; background-color: transparent;")
        layout.addWidget(title_label)

        self._create_preset_group()
        self._create_format_group()
        self._create_quality_group()
        self._create_output_group()

        layout.addStretch()

    def _create_preset_group(self):
        preset_group = QGroupBox("快速预设")
        layout = QVBoxLayout(preset_group)
        layout.setSpacing(8)

        preset_layout = QHBoxLayout()
        preset_label = QLabel("选择预设:")
        self.preset_combo = QComboBox()
        self.preset_combo.addItem("自定义")
        for preset_name in DEFAULT_PRESETS.keys():
            self.preset_combo.addItem(preset_name)
        self.preset_combo.currentIndexChanged.connect(self.on_preset_changed)

        preset_layout.addWidget(preset_label)
        preset_layout.addWidget(self.preset_combo)
        preset_layout.addStretch()

        layout.addLayout(preset_layout)

        self.preset_desc_label = QLabel("")
        self.preset_desc_label.setStyleSheet("color: #666666; font-size: 11px; background-color: transparent;")
        self.preset_desc_label.setWordWrap(True)
        layout.addWidget(self.preset_desc_label)

        self.layout().addWidget(preset_group)

    def _create_format_group(self):
        format_group = QGroupBox("输出格式")
        layout = QVBoxLayout(format_group)
        layout.setSpacing(8)

        format_layout = QHBoxLayout()
        format_label = QLabel("输出格式:")
        self.format_combo = QComboBox()
        for fmt in SUPPORTED_OUTPUT_FORMATS:
            self.format_combo.addItem(fmt.upper())
        self.format_combo.setCurrentText("FLAC")

        format_layout.addWidget(format_label)
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()

        layout.addLayout(format_layout)

        self.layout().addWidget(format_group)

    def _create_quality_group(self):
        quality_group = QGroupBox("音质参数")
        layout = QVBoxLayout(quality_group)
        layout.setSpacing(8)

        sample_layout = QHBoxLayout()
        sample_label = QLabel("采样率 (Hz):")
        self.sample_rate_combo = QComboBox()
        for rate in SAMPLING_RATES:
            if rate >= 1000:
                self.sample_rate_combo.addItem(f"{rate/1000:.1f} kHz", rate)
            else:
                self.sample_rate_combo.addItem(f"{rate} Hz", rate)
        self.sample_rate_combo.setCurrentIndex(3)

        sample_layout.addWidget(sample_label)
        sample_layout.addWidget(self.sample_rate_combo)
        sample_layout.addStretch()

        layout.addLayout(sample_layout)

        bit_layout = QHBoxLayout()
        bit_label = QLabel("位深 (bit):")
        self.bit_depth_combo = QComboBox()
        for depth in BIT_DEPTHS:
            self.bit_depth_combo.addItem(f"{depth} bit", depth)
        self.bit_depth_combo.setCurrentIndex(1)

        bit_layout.addWidget(bit_label)
        bit_layout.addWidget(self.bit_depth_combo)
        bit_layout.addStretch()

        layout.addLayout(bit_layout)

        self.keep_original_check = QCheckBox("保持原始音质参数（不进行重采样）")
        self.keep_original_check.stateChanged.connect(self.on_keep_original_changed)
        layout.addWidget(self.keep_original_check)

        self.layout().addWidget(quality_group)

    def _create_output_group(self):
        output_group = QGroupBox("输出设置")
        layout = QVBoxLayout(output_group)
        layout.setSpacing(8)

        dir_layout = QHBoxLayout()
        dir_label = QLabel("输出目录:")
        self.dir_edit = QLineEdit()
        self.dir_edit.setReadOnly(True)
        self.dir_edit.setPlaceholderText("点击按钮选择输出目录")

        self.browse_btn = QPushButton("浏览...")
        self.browse_btn.clicked.connect(self.browse_output_dir)

        dir_layout.addWidget(dir_label)
        dir_layout.addWidget(self.dir_edit, 1)
        dir_layout.addWidget(self.browse_btn)

        layout.addLayout(dir_layout)

        option_layout = QHBoxLayout()
        self.same_as_source_check = QCheckBox("与源文件同目录")
        self.same_as_source_check.stateChanged.connect(self.on_same_as_source_changed)

        self.create_subdir_check = QCheckBox("创建子文件夹")
        self.create_subdir_check.setEnabled(False)

        option_layout.addWidget(self.same_as_source_check)
        option_layout.addWidget(self.create_subdir_check)
        option_layout.addStretch()

        layout.addLayout(option_layout)

        self.layout().addWidget(output_group)

    def on_preset_changed(self, index):
        preset_name = self.preset_combo.currentText()

        if preset_name == "自定义":
            self.preset_desc_label.setText("自定义设置 - 手动调整所有参数")
            return

        if preset_name in DEFAULT_PRESETS:
            preset = DEFAULT_PRESETS[preset_name]
            self.preset_desc_label.setText(preset.get('description', ''))

            self.format_combo.setCurrentText(preset['format'].upper())

            sample_rate = preset['sampling_rate']
            for i in range(self.sample_rate_combo.count()):
                if self.sample_rate_combo.itemData(i) == sample_rate:
                    self.sample_rate_combo.setCurrentIndex(i)
                    break

            bit_depth = preset['bit_depth']
            for i in range(self.bit_depth_combo.count()):
                if self.bit_depth_combo.itemData(i) == bit_depth:
                    self.bit_depth_combo.setCurrentIndex(i)
                    break

            self.keep_original_check.setChecked(False)
            self.sample_rate_combo.setEnabled(True)
            self.bit_depth_combo.setEnabled(True)

            self.preset_selected.emit(preset_name)

    def on_keep_original_changed(self, state):
        is_checked = state == Qt.Checked
        self.sample_rate_combo.setEnabled(not is_checked)
        self.bit_depth_combo.setEnabled(not is_checked)

    def on_same_as_source_changed(self, state):
        is_checked = state == Qt.Checked
        self.dir_edit.setEnabled(not is_checked)
        self.browse_btn.setEnabled(not is_checked)

    def browse_output_dir(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if folder:
            self.output_dir = folder
            self.dir_edit.setText(folder)

    def get_settings(self):
        settings = {
            'format': self.format_combo.currentText().lower(),
            'sampling_rate': self.sample_rate_combo.currentData(),
            'bit_depth': self.bit_depth_combo.currentData(),
            'keep_original': self.keep_original_check.isChecked(),
        }
        return settings

    def get_output_dir(self):
        if self.same_as_source_check.isChecked():
            return None
        return self.output_dir if self.output_dir else None

    def set_output_dir(self, dir_path):
        if os.path.isdir(dir_path):
            self.output_dir = dir_path
            self.dir_edit.setText(dir_path)
