---
name: "video-factory"
description: "视频粗剪与字幕生成工具。Invoke when user says '开始视频粗剪', asks for video editing, subtitle generation, or processing videos with keywords like '这段可以' and '这段不行'."
---

# Video Factory - 视频粗剪与字幕生成工具

This skill provides video粗剪 (rough cutting) and subtitle generation functionality using voice recognition.

## 触发条件

当用户说以下内容时，自动触发此Skill：
- "开始视频粗剪"
- "视频粗剪"
- "处理视频"
- "生成字幕"
- 其他与视频编辑、字幕生成相关的请求

## 功能概述

- 基于关键词"这段可以"和"这段不行"进行视频粗剪
- 生成达芬奇(Davinci Resolve)可识别的EDL文件
- 生成SRT字幕文件（完整版和时间线对齐版）
- 支持多视频批量处理
- 使用Whisper进行语音识别

## 项目结构

```
video-factory/
├── backend/
│   ├── app/
│   │   ├── rough_cut_video/     # 视频粗剪模块
│   │   │   ├── __init__.py
│   │   │   ├── audio.py           # 音频提取和视频信息获取
│   │   │   ├── transcriber.py     # 语音识别
│   │   │   ├── segmenter.py      # 关键词片段分析
│   │   │   ├── edl_generator.py  # EDL文件生成
│   │   │   ├── srt_generator.py   # SRT字幕生成
│   │   │   └── srt_recalculator.py # 时间码重新计算
│   │   └── config.py             # 配置文件
│   ├── inputs/                   # 输入视频目录
│   ├── outputs/                 # 输出文件目录
│   ├── run_rough_cut.sh                   # 快捷运行脚本
│   ├── video_factory.py         # 主CLI应用
│   └── requirements.txt          # 依赖列表
```

## 使用方法

### 1. 运行视频处理

在 `backend` 目录下执行：

```bash
cd backend
./run_rough_cut.sh
```

或直接使用Python：

```bash
cd backend
python3 video_factory.py process
```

### 2. 输入视频

将视频文件放入 `backend/inputs/` 目录，支持的格式：
- mp4
- mov
- avi
- mkv
- webm

视频会按文件名自然排序处理（1.mp4, 2.mp4, 3.mp4...）。

### 3. 输出文件

处理完成后，在 `backend/outputs/<timestamp>/` 目录下生成：

| 文件 | 描述 |
|------|------|
| `rawcut.edl` | 达芬奇可识别的EDL剪辑文件 |
| `rawcut_edl.srt` | 与EDL时间线对齐的字幕文件 |
| `rawcut_full.srt` | 完整视频的字幕文件 |

## 关键词逻辑

- **"这段可以"**：标记保留片段，关键词本身会被删除
- **"这段不行"**：标记删除片段，关键词本身也会被删除
- 删除"这段可以"和"这段不行"之间的所有内容
- 每个视频独立处理，互不干扰

### 用例示例

**输入视频内容：**
```
1.mp4:
今天是2026年3月2日天气阴，这段可以。
我的心情是不好的，这段不行。
我的心情是好的，这段可以。
我今天的计划失去公园，这段可以。
然后我会去看电影，这段不行。
然后我会去喝咖啡，这段可以。
```

**输出（删除"这段可以"和"这段不行"之间的内容）：**
```
今天是2026年3月2日天气阴
我的心情是好的
我今天的计划失去公园
然后我会去喝咖啡
```

## 技术栈

- **语音识别**: OpenAI Whisper (whisper-timestamped)
- **视频处理**: FFmpeg
- **CLI框架**: Click
- **EDL格式**: CMX 3600

## 依赖安装

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 注意事项

1. 首次运行需要下载Whisper模型（约几十MB）
2. 确保已安装FFmpeg
3. 虚拟环境会自动激活（通过run_rough_cut.sh）
