#!/usr/bin/env python3
"""
Video Factory CLI - 视频粗剪与字幕生成工具
"""

import os
import sys
import json
import shutil
import click
from pathlib import Path
from typing import List, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime

from app.rough_cut_video.audio import extract_audio, get_video_duration
from app.rough_cut_video.transcriber import SpeechRecognizer, TranscriptSegment
from app.rough_cut_video.segmenter import parse_segments, VideoSegment, merge_adjacent_segments
from app.rough_cut_video.edl_generator import generate_edl
from app.rough_cut_video.srt_generator import generate_srt
from app.rough_cut_video.srt_recalculator import generate_recalculated_srt


@dataclass
class ProcessResult:
    job_id: str
    edl_file: str
    srt_file: str
    full_srt_file: str
    kept_segments: List[dict]
    discarded_segments: List[dict]


def process_videos(
    video_paths: List[Path],
    output_dir: Path,
    model_size: str = "small",
    device: str = "auto"
) -> ProcessResult:
    """处理视频文件，生成 EDL 和 SRT"""
    
    job_id = "job_" + os.urandom(4).hex()
    job_dir = output_dir
    job_dir.mkdir(parents=True, exist_ok=True)
    
    # 初始化语音识别器
    click.echo("正在加载语音识别模型...")
    recognizer = SpeechRecognizer(model_size=model_size, device=device)
    if not recognizer.available:
        raise RuntimeError("语音识别模型加载失败，请检查网络连接")
    
    all_kept_segments: List[VideoSegment] = []
    all_discarded_segments: List[VideoSegment] = []
    video_info: List[dict] = []
    time_offset = 0.0
    
    # 处理每个视频
    for i, video_path in enumerate(video_paths):
        click.echo(f"处理视频 {i+1}/{len(video_paths)}: {video_path.name}")
        
        # 提取音频
        click.echo("  提取音频...")
        audio_path = job_dir / f"{video_path.name}.wav"
        extract_audio(video_path, audio_path)
        
        # 获取视频时长
        duration = get_video_duration(video_path)
        video_info.append({
            "filename": video_path.name,
            "duration": duration,
            "offset": time_offset
        })
        
        # 语音识别
        click.echo("  语音识别中...")
        transcripts = recognizer.transcribe(audio_path)
        
        # 调整时间戳
        for seg in transcripts:
            seg.start += time_offset
            seg.end += time_offset
        
        # 每个视频独立处理
        click.echo(f"  分析关键词并分割片段...")
        kept_segments, discarded_segments = parse_segments(transcripts)
        
        # 收集所有保留的片段
        all_kept_segments.extend(kept_segments)
        all_discarded_segments.extend(discarded_segments)
        
        time_offset += duration
    
    # 合并所有保留的片段
    kept_segments = merge_adjacent_segments(all_kept_segments)
    discarded_segments = merge_adjacent_segments(all_discarded_segments)
    
    # 收集所有转录结果
    all_transcripts: List[TranscriptSegment] = []
    time_offset = 0.0
    for i, video_path in enumerate(video_paths):
        # 提取音频
        audio_path = job_dir / f"{video_path.name}.wav"
        
        # 语音识别
        transcripts = recognizer.transcribe(audio_path)
        
        # 调整时间戳
        for seg in transcripts:
            seg.start += time_offset
            seg.end += time_offset
        
        all_transcripts.extend(transcripts)
        
        # 获取视频时长
        duration = get_video_duration(video_path)
        time_offset += duration
    
    # 调试：输出保留片段的时间和来源
    click.echo(f"保留片段数量: {len(kept_segments)}")
    for i, seg in enumerate(kept_segments):
        # 找到片段所属的视频文件
        video_file = None
        for video in video_info:
            if seg.start >= video["offset"] and seg.start < video["offset"] + video["duration"]:
                video_file = video
                break
        video_name = video_file["filename"] if video_file else "Unknown"
        click.echo(f"  片段 {i+1}: {seg.start:.2f}-{seg.end:.2f}s 来自 {video_name}")
    
    # 生成输出文件名
    edl_filename = "rawcut"
    
    # 生成 EDL
    edl_path = job_dir / f"{edl_filename}.edl"
    click.echo(f"生成 EDL 文件: {edl_path.name}")
    generate_edl(kept_segments, video_info, edl_path)
    
    # 生成完整视频的 SRT
    full_srt_path = job_dir / f"{edl_filename}_full.srt"
    click.echo(f"生成完整视频 SRT 文件: {full_srt_path.name}")
    generate_srt(all_transcripts, full_srt_path)
    
    # 生成重新计算时间码的 SRT（用于配合 EDL 使用）
    recalculated_srt_path = job_dir / f"{edl_filename}_edl.srt"
    click.echo(f"生成时间线 SRT 文件: {recalculated_srt_path.name}")
    generate_recalculated_srt(kept_segments, edl_path, recalculated_srt_path)
    
    return ProcessResult(
        job_id=job_id,
        edl_file=str(edl_path),
        srt_file=str(recalculated_srt_path),
        full_srt_file=str(full_srt_path),
        kept_segments=[{"start": s.start, "end": s.end, "text": s.text} for s in kept_segments],
        discarded_segments=[{"start": s.start, "end": s.end, "text": s.text} for s in discarded_segments]
    )


@click.group()
def cli():
    """Video Factory - 视频粗剪与字幕生成工具"""
    pass


@cli.command()
@click.argument('video_files', nargs=-1, required=False)
@click.option('-o', '--output', default='./outputs', help='输出目录', type=click.Path(path_type=Path))
@click.option('-m', '--model', default='small', help='Whisper 模型大小 (tiny/base/small/medium/large)')
@click.option('-d', '--device', default='auto', help='计算设备 (cpu/cuda/auto)')
@click.option('--json', 'output_json', is_flag=True, help='以 JSON 格式输出结果')
def process(video_files: List[str], output: Path, model: str, device: str, output_json: bool):
    """处理视频文件，生成 EDL 和 SRT
    
    默认使用 inputs 文件夹中的所有视频文件
    """
    
    inputs_dir = Path(__file__).parent / "inputs"
    
    if not video_files:
        video_files = [f.name for f in inputs_dir.iterdir() if f.suffix.lower() in ['.mp4', '.mov', '.avi', '.mkv', '.webm']]
        if not video_files:
            click.echo(f"错误: inputs 目录中没有视频文件", err=True)
            sys.exit(1)
        # 按名称自然排序（支持数字文件名）
        try:
            from natsort import natsorted
            video_files = natsorted(video_files)
        except ImportError:
            video_files.sort()
        click.echo(f"使用 inputs 目录中的视频: {', '.join(video_files)}")
    
    video_paths = []
    for filename in video_files:
        video_path = inputs_dir / filename
        if not video_path.exists():
            click.echo(f"错误: 文件不存在: {video_path}", err=True)
            sys.exit(1)
        video_paths.append(video_path)
    
    # 创建输出目录（格式：outputs/YYYYMMDD_HHMMSS）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = output / timestamp
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        result = process_videos(
            video_paths=video_paths,
            output_dir=output_dir,
            model_size=model,
            device=device
        )
        
        if output_json:
            click.echo(json.dumps(asdict(result), ensure_ascii=False, indent=2))
        else:
            click.echo("\n" + "="*50)
            click.echo("处理完成!")
            click.echo("="*50)
            click.echo(f"任务 ID: {result.job_id}")
            click.echo(f"EDL 文件: {result.edl_file}")
            click.echo(f"EDL 字幕 SRT 文件: {result.srt_file}")
            click.echo(f"完整视频 SRT 文件: {result.full_srt_file}")
            click.echo(f"保留片段: {len(result.kept_segments)} 个")
            click.echo(f"删除片段: {len(result.discarded_segments)} 个")
            
    except Exception as e:
        click.echo(f"错误: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('video_file', type=click.Path(exists=True, path_type=Path))
@click.option('-m', '--model', default='small', help='Whisper 模型大小')
@click.option('-d', '--device', default='auto', help='计算设备')
def transcribe(video_file: Path, model: str, device: str):
    """仅进行语音识别，输出文字结果"""
    
    click.echo("正在加载语音识别模型...")
    recognizer = SpeechRecognizer(model_size=model, device=device)
    if not recognizer.available:
        raise RuntimeError("语音识别模型加载失败")
    
    # 提取音频
    audio_path = video_file.parent / f"{video_file.name}.temp.wav"
    click.echo("提取音频...")
    extract_audio(video_file, audio_path)
    
    # 语音识别
    click.echo("识别中...")
    transcripts = recognizer.transcribe(audio_path)
    
    # 清理临时文件
    audio_path.unlink(missing_ok=True)
    
    # 输出结果
    click.echo("\n识别结果:")
    click.echo("-" * 50)
    for seg in transcripts:
        click.echo(f"[{seg.start:.2f}s - {seg.end:.2f}s] {seg.text}")


@cli.command()
def version():
    """显示版本信息"""
    click.echo("Video Factory v0.1.0")


if __name__ == '__main__':
    cli()
