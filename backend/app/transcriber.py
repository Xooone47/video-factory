import os
from pathlib import Path
from typing import List
from dataclasses import dataclass


@dataclass
class TranscriptSegment:
    start: float
    end: float
    text: str


class SpeechRecognizer:
    def __init__(self, model_size: str = "small", device: str = "auto"):
        try:
            import whisper_timestamped
            import torch
            
            print(f"正在加载 Whisper 模型 ({model_size})，首次使用需要下载...")
            
            # 强制使用 CPU 模式以避免兼容性问题
            actual_device = "cpu"
            if device == "cuda" and torch.cuda.is_available():
                actual_device = "cuda"
            
            self.model = whisper_timestamped.load_model(model_size, device=actual_device)
            self.available = True
            print("模型加载成功！")
        except Exception as e:
            print(f"Warning: Failed to load Whisper model: {e}")
            print("Please ensure you have internet connection to download the model.")
            self.model = None
            self.available = False

    def transcribe(self, audio_path: Path) -> List[TranscriptSegment]:
        if not self.available:
            raise RuntimeError("语音识别模型加载失败，请检查网络连接")
        
        print("正在进行语音识别...")
        result = self.model.transcribe(str(audio_path), language="zh")
        
        segments = []
        for segment in result["segments"]:
            segments.append(TranscriptSegment(
                start=segment["start"],
                end=segment["end"],
                text=segment["text"].strip()
            ))
        
        return segments
