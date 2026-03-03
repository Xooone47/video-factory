#!/bin/bash

# Video Factory 快捷运行脚本

echo "Video Factory - 视频粗剪与字幕生成工具"
echo "===================================="
echo ""

# 检查虚拟环境是否存在
if [ -d "venv" ]; then
    echo "使用虚拟环境 venv..."
    # 激活虚拟环境
    source venv/bin/activate
elif [ -d "env" ]; then
    echo "使用虚拟环境 env..."
    # 激活虚拟环境
    source env/bin/activate
else
    echo "未找到虚拟环境，使用系统 Python..."
fi

echo "正在运行视频处理..."
echo ""

# 运行 video_factory.py process 命令
python3 video_factory.py process

# 检查执行结果
if [ $? -eq 0 ]; then
    echo ""
    echo "处理完成！"
    echo "输出文件位于 outputs/ 目录下"
else
    echo ""
    echo "处理失败，请检查错误信息"
    exit 1
fi

# 退出虚拟环境（如果激活了）
if [ -n "$VIRTUAL_ENV" ]; then
    deactivate
fi
