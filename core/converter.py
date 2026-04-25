import os
import subprocess
import re
from PyQt5.QtCore import QThread, pyqtSignal, QObject

from config import FFMPEG_PATH
from core.utils import parse_ffmpeg_progress, get_unique_output_path


class ConverterSignals(QObject):
    progress_signal = pyqtSignal(str, float, float, int, int)
    log_signal = pyqtSignal(str, str)
    finished_signal = pyqtSignal(int, int)


class AudioConverter(QThread):
    def __init__(self):
        super().__init__()
        self.signals = ConverterSignals()
        self._is_running = False
        self._should_stop = False
        self.files = []
        self.settings = {}
        self.output_dir = ""
        self.success_count = 0
        self.failed_count = 0

        self.progress_signal = self.signals.progress_signal
        self.log_signal = self.signals.log_signal
        self.finished_signal = self.signals.finished_signal

    def start_conversion(self, files, settings, output_dir):
        if self._is_running:
            self.log_signal.emit("转换正在进行中，请等待完成", "WARNING")
            return

        self.files = files
        self.settings = settings
        self.output_dir = output_dir
        self._is_running = True
        self._should_stop = False
        self.success_count = 0
        self.failed_count = 0

        self.start()

    def stop_conversion(self):
        self._should_stop = True

    def is_running(self):
        return self._is_running

    def run(self):
        total_files = len(self.files)

        for index, file_path in enumerate(self.files):
            if self._should_stop:
                self.log_signal.emit("用户已停止转换", "WARNING")
                break

            self._convert_single_file(file_path, index, total_files)

        self._is_running = False
        self.finished_signal.emit(self.success_count, self.failed_count)

    def _convert_single_file(self, file_path, index, total_files):
        file_name = os.path.basename(file_path)
        base_name = os.path.splitext(file_name)[0]
        output_format = self.settings.get('format', 'flac')

        if self.output_dir:
            output_path = get_unique_output_path(self.output_dir, base_name, output_format)
        else:
            input_dir = os.path.dirname(file_path)
            output_path = get_unique_output_path(input_dir, base_name, output_format)

        if not output_path:
            self.log_signal.emit(f"无法确定输出路径: {file_name}", "ERROR")
            self.failed_count += 1
            return

        cmd = self._build_ffmpeg_command(file_path, output_path)

        if not cmd:
            self.log_signal.emit(f"不支持的格式转换: {file_name}", "ERROR")
            self.failed_count += 1
            return

        self.log_signal.emit(f"开始转换: {file_name}", "INFO")
        self.log_signal.emit(f"输出: {output_path}", "DEBUG")

        cmd_str = ' '.join(f'"{c}"' if ' ' in c else c for c in cmd)
        self.log_signal.emit(f"命令: {cmd_str}", "DEBUG")

        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )

            total_duration = 0
            while True:
                if self._should_stop:
                    process.terminate()
                    process.wait()
                    self.log_signal.emit(f"转换已终止: {file_name}", "WARNING")
                    return

                line = process.stdout.readline()
                if not line and process.poll() is not None:
                    break

                if line:
                    duration, current_time = parse_ffmpeg_progress(line)
                    if duration > 0:
                        total_duration = duration
                    if total_duration > 0 and current_time > 0:
                        file_progress = (current_time / total_duration) * 100
                        overall_progress = ((index + file_progress / 100) / total_files) * 100

                        self.progress_signal.emit(
                            file_name,
                            file_progress,
                            overall_progress,
                            index + 1,
                            total_files
                        )

            process.wait()

            if process.returncode == 0:
                self.success_count += 1
                self.log_signal.emit(f"转换成功: {file_name}", "SUCCESS")

                overall_progress = ((index + 1) / total_files) * 100
                self.progress_signal.emit(
                    file_name,
                    100.0,
                    overall_progress,
                    index + 1,
                    total_files
                )
            else:
                self.failed_count += 1
                self.log_signal.emit(f"转换失败: {file_name} (返回码: {process.returncode})", "ERROR")

        except Exception as e:
            self.failed_count += 1
            self.log_signal.emit(f"转换出错: {file_name} - {str(e)}", "ERROR")

    def _build_ffmpeg_command(self, input_path, output_path):
        format = self.settings.get('format', 'flac')
        sampling_rate = self.settings.get('sampling_rate', 44100)
        bit_depth = self.settings.get('bit_depth', 16)
        keep_original = self.settings.get('keep_original', False)

        ext = os.path.splitext(output_path)[1][1:].lower()
        if ext != format:
            output_path = os.path.splitext(output_path)[0] + f".{format}"

        cmd = [FFMPEG_PATH, '-y', '-i', input_path]

        if not keep_original:
            cmd.extend(['-ar', str(sampling_rate)])

        sample_fmt = self._get_sample_fmt(format, bit_depth)
        if sample_fmt:
            cmd.extend(['-acodec', self._get_codec(format)])
            if sample_fmt != 'copy':
                cmd.extend(['-sample_fmt', sample_fmt])

        if format == 'mp3':
            if 'bitrate' in self.settings:
                cmd.extend(['-b:a', self.settings['bitrate']])
            else:
                cmd.extend(['-b:a', '320k'])
                cmd.extend(['-q:a', '0'])

        if format == 'aac':
            cmd.extend(['-b:a', '256k'])

        cmd.append(output_path)

        return cmd

    def _get_codec(self, format):
        codecs = {
            'wav': 'pcm_s16le',
            'flac': 'flac',
            'mp3': 'libmp3lame',
            'aac': 'aac',
            'ogg': 'libvorbis',
            'm4a': 'aac'
        }
        return codecs.get(format, 'copy')

    def _get_sample_fmt(self, format, bit_depth):
        if format in ['mp3', 'aac', 'ogg', 'm4a']:
            return None

        sample_fmts = {
            16: 's16',
            24: 's32',
            32: 's32'
        }

        return sample_fmts.get(bit_depth, 's16')
