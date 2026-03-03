from dataclasses import dataclass
from typing import List, Tuple


KEYWORD_KEEP = "这段可以"
KEYWORD_DISCARD = "这段不行"


@dataclass
class VideoSegment:
    start: float
    end: float
    text: str


def parse_segments(transcript_segments: List) -> Tuple[List[VideoSegment], List[VideoSegment]]:
    """
    根据关键词分割视频片段
    
    逻辑：
    - 删除【这段可以】和【这段不行】中间的片段
    - 关键词的部分也删除
    - 每个视频是独立处理的，互不干扰
    - 如果单个视频中没有关键词，则保留整个视频
    """
    kept_segments: List[VideoSegment] = []
    discarded_segments: List[VideoSegment] = []
    
    # 处理每个片段
    for i, seg in enumerate(transcript_segments):
        seg_start = seg.start
        seg_end = seg.end
        seg_text = seg.text.strip()
        
        # 检查是否包含关键词
        if KEYWORD_KEEP in seg_text:
            # 包含"这段可以"，保留关键词之前的内容
            # 找到关键词的位置
            keyword_index = seg_text.find(KEYWORD_KEEP)
            if keyword_index > 0:
                # 提取关键词之前的内容
                clean_text = seg_text[:keyword_index].strip()
                # 移除末尾的标点符号
                while clean_text and clean_text[-1] in [',', '.', '，', '。']:
                    clean_text = clean_text[:-1].strip()
                if clean_text:
                    kept_segments.append(VideoSegment(
                        start=seg_start,
                        end=seg_end,
                        text=clean_text
                    ))
            # 关键词本身删除
            discarded_segments.append(VideoSegment(
                start=seg_start,
                end=seg_end,
                text=KEYWORD_KEEP
            ))
        elif KEYWORD_DISCARD in seg_text:
            # 包含"这段不行"，删除整个片段
            clean_text = seg_text.replace(KEYWORD_DISCARD, "").strip()
            if clean_text:
                discarded_segments.append(VideoSegment(
                    start=seg_start,
                    end=seg_end,
                    text=clean_text
                ))
            # 关键词本身删除
            discarded_segments.append(VideoSegment(
                start=seg_start,
                end=seg_end,
                text=KEYWORD_DISCARD
            ))
        else:
            # 非关键词片段，检查是否应该保留
            # 检查后面是否有"这段不行"关键词
            should_keep = True
            for j in range(i+1, len(transcript_segments)):
                next_seg = transcript_segments[j]
                if KEYWORD_DISCARD in next_seg.text:
                    # 后面有"这段不行"，不保留
                    should_keep = False
                    break
                elif KEYWORD_KEEP in next_seg.text:
                    # 后面有"这段可以"，保留
                    should_keep = True
                    break
            
            if should_keep:
                kept_segments.append(VideoSegment(
                    start=seg_start,
                    end=seg_end,
                    text=seg_text
                ))
            else:
                discarded_segments.append(VideoSegment(
                    start=seg_start,
                    end=seg_end,
                    text=seg_text
                ))
    
    return merge_adjacent_segments(kept_segments), merge_adjacent_segments(discarded_segments)


def merge_adjacent_segments(segments: List[VideoSegment], gap_threshold: float = 0.5) -> List[VideoSegment]:
    if not segments:
        return []
    
    merged = [segments[0]]
    
    for seg in segments[1:]:
        last = merged[-1]
        if seg.start - last.end <= gap_threshold:
            merged[-1] = VideoSegment(
                start=last.start,
                end=seg.end,
                text=last.text + seg.text
            )
        else:
            merged.append(seg)
    
    return merged
