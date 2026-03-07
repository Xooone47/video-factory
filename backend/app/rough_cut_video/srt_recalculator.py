from pathlib import Path
from typing import List, Tuple
import srt
from datetime import timedelta


def parse_edl_for_time_mapping(edl_path: Path) -> List[Tuple[float, float, float]]:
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
    parts = timecode.split(':')
    if len(parts) != 4:
        raise ValueError(f"Invalid timecode format: {timecode}")
    
    hours = int(parts[0])
    minutes = int(parts[1])
    seconds = int(parts[2])
    frames = int(parts[3])
    
    return hours * 3600 + minutes * 60 + seconds + frames / 24.0


def seconds_to_srt_time(seconds: float) -> timedelta:
    return timedelta(seconds=seconds)


def generate_recalculated_srt(
    kept_segments: List,
    edl_path: Path,
    output_path: Path
) -> None:
    time_mappings = parse_edl_for_time_mapping(edl_path)
    
    if not time_mappings:
        raise ValueError("无法从 EDL 文件解析时间映射")
    
    recalculated_subtitles = []
    
    for i, (source_in, record_in, record_out) in enumerate(time_mappings):
        if i < len(kept_segments):
            seg = kept_segments[i]
            timeline_start = record_in
            timeline_end = record_out
            
            subtitle = srt.Subtitle(
                index=0,
                start=seconds_to_srt_time(timeline_start),
                end=seconds_to_srt_time(timeline_end),
                content=seg.text.strip()
            )
            recalculated_subtitles.append(subtitle)
    
    recalculated_subtitles.sort(key=lambda x: x.start)
    
    for i, subtitle in enumerate(recalculated_subtitles, 1):
        subtitle.index = i
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(srt.compose(recalculated_subtitles))
