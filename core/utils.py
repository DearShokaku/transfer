import os
import re
import subprocess
import json
from config import FFPROBE_PATH


def format_file_size(size_bytes):
    if size_bytes == 0:
        return "0 B"
    size_name = ("B", "KB", "MB", "GB", "TB")
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_name[i]}"


def get_audio_info(file_path):
    info = {
        'duration': 0,
        'sample_rate': 0,
        'bit_depth': 0,
        'channels': 0,
        'codec': '',
        'format': ''
    }

    try:
        cmd = [
            FFPROBE_PATH,
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            file_path
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            data = json.loads(result.stdout)

            if 'format' in data:
                fmt = data['format']
                info['duration'] = float(fmt.get('duration', 0))
                info['format'] = fmt.get('format_name', '')

            if 'streams' in data:
                for stream in data['streams']:
                    if stream.get('codec_type') == 'audio':
                        info['codec'] = stream.get('codec_name', '')
                        info['sample_rate'] = int(stream.get('sample_rate', 0))
                        info['channels'] = int(stream.get('channels', 0))

                        bits_per_sample = stream.get('bits_per_sample', 0)
                        if bits_per_sample:
                            info['bit_depth'] = int(bits_per_sample)
                        else:
                            sample_fmt = stream.get('sample_fmt', '')
                            if 's32' in sample_fmt or 'f32' in sample_fmt:
                                info['bit_depth'] = 32
                            elif 's24' in sample_fmt:
                                info['bit_depth'] = 24
                            elif 's16' in sample_fmt:
                                info['bit_depth'] = 16
                        break

    except Exception as e:
        print(f"获取音频信息失败: {e}")

    return info


def parse_ffmpeg_progress(output):
    duration = 0
    time = 0

    duration_match = re.search(r'Duration: (\d{2}):(\d{2}):(\d{2})\.(\d{2})', output)
    if duration_match:
        hours = int(duration_match.group(1))
        minutes = int(duration_match.group(2))
        seconds = int(duration_match.group(3))
        centiseconds = int(duration_match.group(4))
        duration = hours * 3600 + minutes * 60 + seconds + centiseconds / 100

    time_match = re.search(r'time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})', output)
    if time_match:
        hours = int(time_match.group(1))
        minutes = int(time_match.group(2))
        seconds = int(time_match.group(3))
        centiseconds = int(time_match.group(4))
        time = hours * 3600 + minutes * 60 + seconds + centiseconds / 100

    return duration, time


def get_unique_output_path(output_dir, base_name, extension):
    if not output_dir:
        return None

    output_path = os.path.join(output_dir, f"{base_name}.{extension}")

    counter = 1
    while os.path.exists(output_path):
        output_path = os.path.join(output_dir, f"{base_name}_{counter}.{extension}")
        counter += 1

    return output_path
