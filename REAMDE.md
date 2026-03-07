# Video Factory

一个基于 Python 的视频粗剪与字幕生成工具。通过语音识别自动识别视频中的关键词，生成达芬奇（DaVinci Resolve）可识别的 EDL 剪辑文件和字幕文件。

## 功能特点

- 🎬 **自动视频粗剪**：识别 "这段可以" 和 "这段不行" 关键词，自动剪辑视频
- 📝 **生成 EDL 文件**：导出达芬奇可识别的 EDL 剪辑决策列表
- 🎞️ **生成字幕文件**：
  - `*_edl.srt`：配合 EDL 使用的时间线字幕（时间码已重新计算）
  - `*_full.srt`：完整视频的字幕（包含所有内容）
- 🤖 **本地语音识别**：使用 Whisper 模型，无需联网 API

## 使用方式

### 方式一：AI Agent 对话方式（推荐）

在 Trae AI 或支持 Skill 的 Agent 中，直接告诉 Agent：

```
开始视频粗剪
```

Agent 会自动：
1. 检查 `backend/inputs/` 目录中的视频文件
2. 运行视频处理任务
3. 生成 EDL 和 SRT 字幕文件
4. 汇报处理结果

**触发关键词**：
- "开始视频粗剪"
- "视频粗剪"
- "处理视频"
- "生成字幕"

### 方式二：CLI 命令行方式

```bash
cd /Users/dylan/Documents/Projects/video-factory/backend

# 方式1：使用快捷脚本（自动激活虚拟环境）
./run_rough_cut.sh

# 方式2：直接使用 Python
source venv/bin/activate
python video_factory.py process
```

**完整命令示例**：

```bash
# 使用 small 模型（默认）
python video_factory.py process

# 使用 tiny 模型（最快）
python video_factory.py process -m tiny

# 指定输出目录
python video_factory.py process -o ./my_outputs
```

## 准备视频文件

将需要处理的视频文件放入 `backend/inputs/` 目录：

```
backend/inputs/
├── 1.mp4
├── 2.mp4
├── 3.mp4
└── 4.mp4
```

## 输出文件

运行后会在 `backend/outputs/<时间戳>/` 目录下生成：

| 文件 | 描述 |
|------|------|
| `rawcut.edl` | 达芬奇可识别的 EDL 剪辑文件 |
| `rawcut_edl.srt` | 配合 EDL 使用的字幕（时间码已重新计算） |
| `rawcut_full.srt` | 完整视频字幕 |

## 关键词逻辑

系统会删除 "这段可以" 和 "这段不行" **之间** 的内容，关键词本身也会删除：

**示例口播：**
```
今天是2026年3月2日天气阴，这段可以。
我的心情是不好的，这段不行。
我的心情是好的，这段可以。
我今天的计划失去公园，这段可以。
然后我会去看电影，这段不行。
然后我会去喝咖啡，这段可以。
```

**保留内容：**
```
今天是2026年3月2日天气阴
我的心情是好的
我今天的计划失去公园
然后我会去喝咖啡
```

## 安装依赖

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

确保已安装 FFmpeg：
```bash
# macOS
brew install ffmpeg
```

## 项目结构

```
video-factory/
├── .trae/skills/video-factory/  # Agent Skill
├── backend/
│   ├── app/
│   │   ├── rough_cut_video/     # 视频粗剪模块
│   │   │   ├── __init__.py
│   │   │   ├── audio.py        # 音频提取
│   │   │   ├── transcriber.py  # 语音识别
│   │   │   ├── segmenter.py    # 关键词分析
│   │   │   ├── edl_generator.py # EDL生成
│   │   │   ├── srt_generator.py # 字幕生成
│   │   │   └── srt_recalculator.py # 时间码计算
│   │   └── ...
│   ├── inputs/                  # 输入视频
│   ├── outputs/                 # 输出结果
│   ├── run_rough_cut.sh                   # 快捷运行脚本
│   └── video_factory.py         # 主程序
└── REAMDE.md                    # 项目说明
```

## 技术栈

- **语音识别**: OpenAI Whisper (whisper-timestamped)
- **视频处理**: FFmpeg
- **CLI框架**: Click
- **EDL格式**: CMX 3600