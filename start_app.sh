#!/bin/bash
# Qwen3-ASR WebUI 启动脚本
# 使用懒加载模式，模型在首次请求时加载

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
WEBUI_PORT=7860
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${GREEN}=== Qwen3-ASR WebUI 启动脚本 ===${NC}"
echo "工作目录: $SCRIPT_DIR"
echo "WebUI 端口: $WEBUI_PORT"
echo ""

# 函数：检查并释放端口
check_and_free_port() {
    local PORT=$1
    local SERVICE_NAME=$2

    echo -e "${YELLOW}检查 $SERVICE_NAME 端口 $PORT 占用情况...${NC}"
    PID=$(lsof -ti:$PORT 2>/dev/null || true)

    if [ -n "$PID" ]; then
        echo -e "${YELLOW}发现端口 $PORT 被进程 $PID 占用${NC}"

        # 获取进程信息
        PROCESS_INFO=$(ps -p $PID -o comm= 2>/dev/null || echo "未知进程")
        echo "进程信息: $PROCESS_INFO (PID: $PID)"

        # 优雅终止进程
        echo -e "${YELLOW}正在终止进程 $PID...${NC}"
        kill -15 $PID 2>/dev/null || true

        # 等待进程结束（最多 5 秒）
        for i in {1..5}; do
            if ! kill -0 $PID 2>/dev/null; then
                echo -e "${GREEN}进程已优雅终止${NC}"
                break
            fi
            sleep 1
            if [ $i -eq 5 ]; then
                echo -e "${RED}进程未响应，强制终止...${NC}"
                kill -9 $PID 2>/dev/null || true
            fi
        done

        # 等待端口释放
        echo -e "${YELLOW}等待端口释放...${NC}"
        sleep 2

        # 再次检查端口
        if lsof -ti:$PORT >/dev/null 2>&1; then
            echo -e "${RED}错误: 端口 $PORT 仍被占用，请手动检查${NC}"
            exit 1
        fi

        echo -e "${GREEN}端口 $PORT 已释放${NC}"
    else
        echo -e "${GREEN}端口 $PORT 未被占用${NC}"
    fi
    echo ""
}

# 函数：清理 GPU 显存（终止占用 GPU 的进程）
cleanup_gpu() {
    echo -e "${YELLOW}检查 GPU 显存占用情况...${NC}"

    # 获取占用 GPU 的进程 PID（排除 nvidia 驱动进程）
    GPU_PIDS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null | tr -d ' ' || true)

    if [ -z "$GPU_PIDS" ]; then
        echo -e "${GREEN}GPU 显存未被占用${NC}"
        return
    fi

    echo -e "${YELLOW}发现以下进程占用 GPU 显存:${NC}"
    for PID in $GPU_PIDS; do
        if [ -n "$PID" ]; then
            PROCESS_INFO=$(ps -p $PID -o comm=,args= 2>/dev/null || echo "未知进程")
            MEM_USAGE=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>/dev/null | grep "^$PID" | awk -F',' '{print $2}' || echo "未知")
            echo "  PID $PID: $PROCESS_INFO (显存: $MEM_USAGE)"
        fi
    done

    echo -e "${YELLOW}正在终止这些进程以释放 GPU 显存...${NC}"
    for PID in $GPU_PIDS; do
        if [ -n "$PID" ]; then
            echo "  终止进程 $PID..."
            kill -15 $PID 2>/dev/null || true
        fi
    done

    # 等待进程结束
    sleep 3

    # 强制终止仍在运行的进程
    for PID in $GPU_PIDS; do
        if [ -n "$PID" ] && kill -0 $PID 2>/dev/null; then
            echo -e "${RED}  进程 $PID 未响应，强制终止...${NC}"
            kill -9 $PID 2>/dev/null || true
        fi
    done

    sleep 2
    echo -e "${GREEN}GPU 显存已清理${NC}"
    echo ""
}

# [1/5] 清理 GPU 显存
echo -e "${BLUE}=== [1/5] 清理 GPU 显存 ===${NC}"
cleanup_gpu

# [2/5] 检查端口占用
echo -e "${BLUE}=== [2/5] 检查端口占用 ===${NC}"
check_and_free_port $WEBUI_PORT "WebUI"

# [3/5] 激活 conda 环境
echo -e "${BLUE}=== [3/5] 激活 conda 环境 ===${NC}"
# 初始化 conda（如果需要）
if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/miniconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/anaconda3/etc/profile.d/conda.sh"
fi

# 激活 base 环境
conda activate base 2>/dev/null || true
echo -e "${GREEN}Python 版本: $(python --version)${NC}"
echo ""

# [4/5] 配置环境变量
echo -e "${BLUE}=== [4/5] 配置环境变量 ===${NC}"
export HF_ENDPOINT=http://hf.x-gpu.com
export CUDA_VISIBLE_DEVICES=0
echo "HF_ENDPOINT=$HF_ENDPOINT"
echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"
echo ""

# [5/5] 启动 WebUI
echo -e "${BLUE}=== [5/5] 启动 WebUI ===${NC}"
cd "$SCRIPT_DIR"

# 创建日志目录
mkdir -p outputs/logs

# 检查 webui 模块是否存在
if [ -d "qwen_asr/cli/webui" ]; then
    echo "使用重构版 WebUI（懒加载模式）"
    echo -e "${YELLOW}正在启动 WebUI (端口 $WEBUI_PORT)...${NC}"
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}WebUI 启动中！${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo -e "WebUI 界面:      ${BLUE}http://localhost:$WEBUI_PORT${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "${YELLOW}提示: 模型将在首次转写请求时加载（约 60-90 秒）${NC}"
    echo -e "${YELLOW}提示: 按 Ctrl+C 停止服务${NC}"
    echo ""

    # 设置清理函数
    cleanup() {
        echo ""
        echo -e "${YELLOW}正在停止服务...${NC}"
        echo -e "${GREEN}服务已停止${NC}"
        exit 0
    }

    # 注册清理函数
    trap cleanup SIGINT SIGTERM

    # 启动 WebUI（前台运行）
    python -m qwen_asr.cli.webui.app \
        --asr-checkpoint ./models/Qwen3-ASR-1.7B \
        --aligner-checkpoint ./models/Qwen3-ForcedAligner-0.6B \
        --backend vllm \
        --cuda-visible-devices 0 \
        --backend-kwargs '{"gpu_memory_utilization":0.7,"max_inference_batch_size":64,"max_new_tokens":2048}' \
        --aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}' \
        --ip 0.0.0.0 \
        --port $WEBUI_PORT
else
    echo "使用原版 demo.py（懒加载模式）"
    echo -e "${YELLOW}正在启动 WebUI (端口 $WEBUI_PORT)...${NC}"
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}WebUI 启动中！${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo -e "WebUI 界面:      ${BLUE}http://localhost:$WEBUI_PORT${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "${YELLOW}提示: 模型将在首次转写请求时加载（约 60-90 秒）${NC}"
    echo -e "${YELLOW}提示: 按 Ctrl+C 停止服务${NC}"
    echo ""

    # 设置清理函数
    cleanup() {
        echo ""
        echo -e "${YELLOW}正在停止服务...${NC}"
        echo -e "${GREEN}服务已停止${NC}"
        exit 0
    }

    # 注册清理函数
    trap cleanup SIGINT SIGTERM

    # 启动 WebUI（前台运行）
    qwen-asr-demo \
        --asr-checkpoint ./models/Qwen3-ASR-1.7B \
        --aligner-checkpoint ./models/Qwen3-ForcedAligner-0.6B \
        --backend vllm \
        --cuda-visible-devices 0 \
        --backend-kwargs '{"gpu_memory_utilization":0.7,"max_inference_batch_size":64,"max_new_tokens":2048}' \
        --aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}' \
        --ip 0.0.0.0 \
        --port $WEBUI_PORT
fi
