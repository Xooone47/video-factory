from pathlib import Path
from typing import List, Tuple
import srt
from datetime import timedelta


def parse_edl_for_time_mapping(edl_path: Path) -> List[Tuple[float, float, float]]:
    """
    解析 EDL 文件，获取每个片段的源入点和时间线入点
    
    返回: [(source_in, record_in, record_out), ...]
    """
    mappings = []
    
    with open(edl_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('*'):
                continue
            
            parts = line.split()
            if len(parts) >= 8:
                try:
                    source_in_tc = parts[4]
                    source_out_tc = parts[5]
                    record_in_tc = parts[6]
                    record_out_tc = parts[7]
                    
                    source_in = timecode_to_seconds(source_in_tc)
                    record_in = timecode_to_seconds(record_in_tc)
                    record_out = timecode_to_seconds(record_out_tc)
                    
                    mappings.append((source_in, record_in, record_out))
                except (ValueError, IndexError):
                    continue
    
    return mappings


def timecode_to_seconds(timecode: str) -> float:
    """
    将时间码转换为秒数
    格式: HH:MM:SS:FF (24fps)
    """
    parts = timecode.split(':')
    if len(parts) != 4:
        raise ValueError(f"Invalid timecode format: {timecode}")
    
    hours = int(parts[0])
    minutes = int(parts[1])
    seconds = int(parts[2])
    frames = int(parts[3])
    
    return hours * 3600 + minutes * 60 + seconds + frames / 24.0


def seconds_to_srt_time(seconds: float) -> timedelta:
    """将秒数转换为 SRT 时间格式"""
    return timedelta(seconds=seconds)


def generate_recalculated_srt(
    kept_segments: List,
    edl_path: Path,
    output_path: Path
) -> None:
    """
    生成重新计算时间码的 SRT 文件
    
    对于每个字幕块，计算其在时间线上的时间码：
    时间线开始时间 = 片段时间线入点 + (字幕原始时间 - 片段源入点)
    """
    # 解析 EDL 获取时间映射
    time_mappings = parse_edl_for_time_mapping(edl_path)
    
    if not time_mappings:
        raise ValueError("无法从 EDL 文件解析时间映射")
    
    # 为每个字幕块重新计算时间码
    recalculated_subtitles = []
    
    # 直接根据时间映射生成字幕
    for i, (source_in, record_in, record_out) in enumerate(time_mappings):
        if i < len(kept_segments):
            seg = kept_segments[i]
            # 计算时间线上的时间
            timeline_start = record_in
            timeline_end = record_out
            
            subtitle = srt.Subtitle(
                index=0,  # 稍后重新编号
                start=seconds_to_srt_time(timeline_start),
                end=seconds_to_srt_time(timeline_end),
                content=seg.text.strip()
            )
            recalculated_subtitles.append(subtitle)
    
    # 按时间线时间排序
    recalculated_subtitles.sort(key=lambda x: x.start)
    
    # 重新编号
    for i, subtitle in enumerate(recalculated_subtitles, 1):
        subtitle.index = i
    
    # 写入文件
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(srt.compose(recalculated_subtitles))
