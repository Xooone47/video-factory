from pathlib import Path
from typing import List
from dataclasses import dataclass


@dataclass
class EDLEvent:
    edit_number: int
    reel_id: str
    track_type: str
    transition: str
    source_in: float
    source_out: float
    record_in: float
    record_out: float


def frames_to_timecode(frames: float, fps: float = 24.0) -> str:
    total_seconds = frames / fps
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = int(total_seconds % 60)
    frames_remainder = int((total_seconds - int(total_seconds)) * fps)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}:{frames_remainder:02d}"


def seconds_to_frames(seconds: float, fps: float = 24.0) -> int:
    return int(seconds * fps)


def generate_edl(segments: List, video_info: List, output_path: Path, fps: float = 24.0) -> None:
    events: List[EDLEvent] = []
    record_time = 0.0
    
    for i, seg in enumerate(segments, 1):
        duration = seg.end - seg.start
        
        # 找到片段所属的视频文件
        video_file = None
        for video in video_info:
            if seg.start >= video["offset"] and seg.start < video["offset"] + video["duration"]:
                video_file = video
                break
        
        video_filename = video_file["filename"] if video_file else "Unknown"
        reel_id = video_filename[:8].upper() if isinstance(video_filename, str) else "UNKNOWN"
        
        # 计算相对于视频文件的时间
        source_in = seg.start - video_file["offset"] if video_file else seg.start
        source_out = seg.end - video_file["offset"] if video_file else seg.end
        
        event = EDLEvent(
            edit_number=i,
            reel_id=reel_id,
            track_type="V",
            transition="C",
            source_in=source_in,
            source_out=source_out,
            record_in=record_time,
            record_out=record_time + duration
        )
        events.append(event)
        record_time += duration
    
    with open(output_path, "w") as f:
        f.write("TITLE: Raw Cut\n")
        f.write("FCMC: 24\n")
        f.write("\n")
        
        for i, event in enumerate(events):
            # 找到片段所属的视频文件
            video_file = None
            seg = segments[i]
            for video in video_info:
                if seg.start >= video["offset"] and seg.start < video["offset"] + video["duration"]:
                    video_file = video
                    break
            video_filename = video_file["filename"] if video_file else "Unknown"
            
            f.write(f"{event.edit_number:03d}  ")
            f.write(f"{event.reel_id:8s}  ")
            f.write(f"{event.track_type:6s}  ")
            f.write(f"{event.transition:2s}  ")
            f.write(f"{frames_to_timecode(seconds_to_frames(event.source_in, fps), fps)} ")
            f.write(f"{frames_to_timecode(seconds_to_frames(event.source_out, fps), fps)} ")
            f.write(f"{frames_to_timecode(seconds_to_frames(event.record_in, fps), fps)} ")
            f.write(f"{frames_to_timecode(seconds_to_frames(event.record_out, fps), fps)}\n")
            f.write(f"* FROM CLIP NAME: {video_filename}\n")
            f.write("\n")
