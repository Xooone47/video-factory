from pathlib import Path
from typing import List
import srt
from datetime import timedelta


def generate_srt(segments: List, output_path: Path) -> None:
    subtitles = []
    
    for i, seg in enumerate(segments, 1):
        subtitle = srt.Subtitle(
            index=i,
            start=timedelta(seconds=seg.start),
            end=timedelta(seconds=seg.end),
            content=seg.text.strip()
        )
        subtitles.append(subtitle)
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(srt.compose(subtitles))
