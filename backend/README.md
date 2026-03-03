# Video Factory

一个基于 Python 的视频粗剪与字幕生成工具。通过语音识别自动识别视频中的关键词，生成达芬奇（DaVinci Resolve）可识别的 EDL 剪辑文件和字幕文件。

## 功能特点

- 🎬 **自动视频粗剪**：识别 "这段可以" 和 "这段不行" 关键词，自动剪辑视频
- 📝 **生成 EDL 文件**：导出达芬奇可识别的 EDL 剪辑决策列表
- 🎞️ **生成字幕文件**：
  - `*_edl.srt`：配合 EDL 使用的时间线字幕（时间码已重新计算）
  - `*_full.srt`：完整视频的字幕（包含所有内容）
- 🤖 **本地语音识别**：使用 Whisper 模型，无需联网 API

## 安装

### 1. 克隆项目

```bash
cd /Users/dylan/Documents/Projects/video-factory/backend
```

### 2. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 或 venv\Scripts\activate  # Windows
```

### 3. 安装依赖（包含 Whisper）

```bash
pip install -r requirements.txt
```

这会安装所有必需的 Python 包，包括：
- `whisper-timestamped` - 语音识别（自动下载 Whisper 模型）
- `pydub` - 音频处理
- `srt` - 字幕生成
- `click` - CLI 框架

### 4. 安装 ffmpeg（系统依赖）

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows
# 下载并安装：https://ffmpeg.org/download.html
```

## 使用方法

### 准备视频文件

将需要处理的视频文件放入 `inputs` 目录：

```bash
/Users/dylan/Documents/Projects/video-factory/backend/inputs/
├── video1.mp4
├── video2.mp4
└── ...
```

### 基本使用

处理 `inputs` 目录中的所有视频文件：

```bash
source venv/bin/activate
python video_factory.py process
```

### 指定模型

使用不同的 Whisper 模型（tiny/base/small/medium/large）：

```bash
# 使用 tiny 模型（最快，精度较低）
python video_factory.py process -m tiny

# 使用 base 模型（平衡速度和精度）
python video_factory.py process -m base

# 使用 small 模型（推荐，较好的精度）
python video_factory.py process -m small

# 使用 medium/large 模型（最慢，最高精度）
python video_factory.py process -m medium
```

### 指定输出目录

```bash
python video_factory.py process -o /path/to/output
```

### 指定计算设备

```bash
# 使用 CPU（默认）
python video_factory.py process -d cpu

# 使用 CUDA（如果有 NVIDIA GPU）
python video_factory.py process -d cuda
```

### 完整命令示例

```bash
# 使用 small 模型，输出到指定目录
python video_factory.py process -m small -o ./my_outputs

# 使用 base 模型，CUDA 加速
python video_factory.py process -m base -d cuda
```

## 输出文件

运行后会在 `outputs/YYYYMMDD_HHMMSS/` 目录下生成：

```
outputs/20260303_130651/
├── a.edl           # EDL 剪辑决策列表（导入达芬奇）
├── a_edl.srt       # 配合 EDL 使用的字幕（时间码已重新计算）
├── a_full.srt      # 完整视频字幕（包含所有识别内容）
├── a.mp4           # 视频副本
└── a.mp4.wav       # 提取的音频文件
```

## 工作流程

1. **准备视频**：将视频放入 `inputs` 目录
2. **口播录制**：在视频中口播内容，使用关键词标记：
   - "这段可以" - 标记保留片段的开始
   - "这段不行" - 标记删除片段的开始
3. **运行处理**：执行 `python video_factory.py process`
4. **导入达芬奇**：
   - 将生成的 `.edl` 文件导入达芬奇
   - 将生成的 `*_edl.srt` 字幕文件导入达芬奇时间线

## 关键词逻辑

系统会删除 "这段可以" 和 "这段不行" **之间** 的内容，保留其他所有内容：

**示例口播：**
```
今天是2026年3月2日，天气阴，这段可以。
我的心情是不好的，这段不行。
我的心情是好的，这段可以。
我今天的计划是去公园，这段可以。
然后我会去看电影，这段不行。
然后我会去喝咖啡。
```

**保留内容：**
```
今天是2026年3月2日，天气阴，
我的心情是好的，
我今天的计划是去公园，
然后我会去喝咖啡。
```

## 命令帮助

```bash
python video_factory.py --help
python video_factory.py process --help
```

## 模型说明

| 模型 | 大小 | 速度 | 精度 | 适用场景 |
|------|------|------|------|----------|
| tiny | 39 MB | 最快 | 较低 | 快速测试 |
| base | 74 MB | 快 | 中等 | 平衡选择 |
| small | 244 MB | 中等 | 较好 | **推荐** |
| medium | 769 MB | 慢 | 好 | 高精度需求 |
| large | 1550 MB | 最慢 | 最好 | 专业需求 |

首次使用某个模型时会自动下载。

## 系统要求

- Python 3.8+
- ffmpeg
- 至少 4GB 内存（使用 small 模型）
- 磁盘空间：根据模型大小预留 1-2GB

## 注意事项

1. 视频文件需包含清晰的口播语音
2. 关键词 "这段可以" 和 "这段不行" 需要清晰发音
3. 首次运行会自动下载 Whisper 模型
4. 处理时间取决于视频长度和选择的模型

## 许可证

MIT License
