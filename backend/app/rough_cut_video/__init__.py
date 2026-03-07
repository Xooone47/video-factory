"""
Video Factory - 视频粗剪模块
"""

from .transcriber import SpeechRecognizer, TranscriptSegment
from .segmenter import parse_segments, VideoSegment, merge_adjacent_segments
from .edl_generator import generate_edl
from .srt_generator import generate_srt
from .srt_recalculator import generate_recalculated_srt
from .audio import extract_audio, get_video_duration
