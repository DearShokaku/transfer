import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FFMPEG_PATH = 'ffmpeg'
FFPROBE_PATH = 'ffprobe'

SUPPORTED_INPUT_FORMATS = [
    'wav', 'flac', 'mp3', 'aac', 'ogg', 'm4a', 'ape', 'wma',
    'dsf', 'dff', 'dsd'
]

SUPPORTED_OUTPUT_FORMATS = [
    'wav', 'flac', 'mp3', 'aac', 'ogg', 'm4a'
]

SAMPLING_RATES = [44100, 48000, 88200, 96000, 176400, 192000]
BIT_DEPTHS = [16, 24, 32]

DEFAULT_PRESETS = {
    '无损高音质': {
        'format': 'flac',
        'sampling_rate': 96000,
        'bit_depth': 24,
        'description': '96kHz/24bit FLAC，适用于高保真音频'
    },
    'CD音质': {
        'format': 'wav',
        'sampling_rate': 44100,
        'bit_depth': 16,
        'description': '44.1kHz/16bit WAV，标准CD音质'
    },
    '便携高品质': {
        'format': 'mp3',
        'sampling_rate': 44100,
        'bit_depth': 16,
        'bitrate': '320k',
        'description': '320kbps MP3，音质与体积平衡'
    },
    '专业录音': {
        'format': 'wav',
        'sampling_rate': 192000,
        'bit_depth': 32,
        'description': '192kHz/32bit WAV，专业级录音质量'
    }
}
