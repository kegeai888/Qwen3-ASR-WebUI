# Qwen3-ASR 服务管理脚本使用指南

## 概述

本项目提供了一套完整的服务管理脚本，用于启动、停止和监控 Qwen3-ASR 服务。

## 服务架构

启动后会运行两个服务：

1. **vLLM API 服务器** (端口 8000)
   - 提供 OpenAI 兼容的 API 接口
   - 高性能推理引擎
   - 支持批量处理和流式推理

2. **WebUI 界面** (端口 7860)
   - 友好的图形界面
   - 支持麦克风录音和文件上传
   - 支持 52 种语言识别
   - 可选的时间戳对齐功能

## 脚本说明

### 1. start_app.sh - 启动服务

**功能**：
- 自动检查并释放端口占用
- 启动 vLLM 后端服务器（后台运行）
- 启动 WebUI 界面（前台运行）
- 自动配置环境变量

**使用方法**：
```bash
./start_app.sh
```

**启动流程**：
1. 检查端口 8000 和 7860 是否被占用
2. 激活 conda 环境
3. 配置环境变量
4. 启动 vLLM 服务器（后台）
5. 等待 vLLM 服务器就绪（30-60 秒）
6. 启动 WebUI（前台）

**访问地址**：
- vLLM API: http://localhost:8000
- WebUI: http://localhost:7860

**停止服务**：
- 按 `Ctrl+C` 停止 WebUI，同时会自动停止 vLLM 服务器

### 2. stop_app.sh - 停止服务

**功能**：
- 停止所有运行中的 vLLM 和 WebUI 服务
- 清理相关进程
- 释放端口

**使用方法**：
```bash
./stop_app.sh
```

**停止流程**：
1. 停止 vLLM 服务器进程
2. 停止 WebUI 进程
3. 清理其他相关进程
4. 释放端口 8000 和 7860

### 3. status.sh - 查看服务状态

**功能**：
- 检查 vLLM 和 WebUI 服务的运行状态
- 显示进程 PID 和端口信息
- 检查 vLLM 服务器健康状态
- 显示访问地址

**使用方法**：
```bash
./status.sh
```

**输出示例**：
```
=== Qwen3-ASR 服务状态 ===

[1/2] vLLM API 服务器 (端口 8000)
状态: 运行中
PID: 12345
端口: 8000
健康检查: ✓ 正常
版本: 0.14.0
访问地址: http://localhost:8000

[2/2] WebUI 界面 (端口 7860)
状态: 运行中
PID: 12346
端口: 7860
访问地址: http://localhost:7860

========================================
✓ 所有服务正常运行
========================================
```

### 4. view_logs.sh - 查看日志

**功能**：
- 实时查看 vLLM 服务器日志
- 用于调试和监控

**使用方法**：
```bash
./view_logs.sh
```

**退出**：
- 按 `Ctrl+C` 退出日志查看

**日志文件位置**：
- `outputs/logs/vllm_server.log`

## 常见使用场景

### 场景 1: 首次启动

```bash
# 1. 下载模型（如果还没有）
./download_models.sh

# 2. 启动服务
./start_app.sh

# 3. 等待启动完成（30-60 秒）
# 4. 打开浏览器访问 http://localhost:7860
```

### 场景 2: 检查服务状态

```bash
# 查看服务是否正常运行
./status.sh
```

### 场景 3: 查看日志排查问题

```bash
# 实时查看 vLLM 服务器日志
./view_logs.sh

# 或者直接查看日志文件
cat outputs/logs/vllm_server.log
```

### 场景 4: 重启服务

```bash
# 方法 1: 使用 Ctrl+C 停止，然后重新启动
# 在运行 start_app.sh 的终端按 Ctrl+C
./start_app.sh

# 方法 2: 使用 stop_app.sh 停止，然后重新启动
./stop_app.sh
./start_app.sh
```

### 场景 5: 仅停止服务

```bash
# 停止所有服务
./stop_app.sh
```

## 配置说明

### 端口配置

如需修改端口，编辑 `start_app.sh` 和 `stop_app.sh` 中的配置：

```bash
WEBUI_PORT=7860    # WebUI 端口
VLLM_PORT=8000     # vLLM API 端口
```

### GPU 配置

默认使用 GPU 0，如需修改，编辑 `start_app.sh` 中的环境变量：

```bash
export CUDA_VISIBLE_DEVICES=0  # 修改为其他 GPU 编号
```

### vLLM 参数配置

在 `start_app.sh` 中修改 vLLM 服务器参数：

```bash
qwen-asr-serve ./models/Qwen3-ASR-1.7B \
    --gpu-memory-utilization 0.7 \      # GPU 内存使用率
    --max-model-len 65536 \             # 最大序列长度
    --max-num-seqs 64 \                 # 最大并发序列数
    --host 0.0.0.0 \
    --port $VLLM_PORT
```

### WebUI 参数配置

在 `start_app.sh` 中修改 WebUI 参数：

```bash
python -m qwen_asr.cli.webui.app \
    --backend-kwargs '{"gpu_memory_utilization":0.7,"max_inference_batch_size":64,"max_new_tokens":2048}' \
    --aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}'
```

## 故障排查

### 问题 1: 端口被占用

**症状**：启动失败，提示端口被占用

**解决方法**：
```bash
# 方法 1: 使用 stop_app.sh 清理
./stop_app.sh

# 方法 2: 手动查找并终止进程
lsof -ti:8000 | xargs kill -9
lsof -ti:7860 | xargs kill -9
```

### 问题 2: vLLM 服务器启动超时

**症状**：等待 vLLM 服务器启动超过 60 秒

**解决方法**：
```bash
# 1. 查看日志
./view_logs.sh

# 2. 检查 GPU 内存
nvidia-smi

# 3. 降低 GPU 内存使用率
# 编辑 start_app.sh，将 --gpu-memory-utilization 从 0.7 改为 0.5
```

### 问题 3: WebUI 无法访问

**症状**：浏览器无法打开 http://localhost:7860

**解决方法**：
```bash
# 1. 检查服务状态
./status.sh

# 2. 检查防火墙设置
# 3. 尝试使用 127.0.0.1:7860 或服务器 IP 地址
```

### 问题 4: 模型加载失败

**症状**：日志显示模型文件不存在

**解决方法**：
```bash
# 1. 检查模型文件是否存在
ls -la models/

# 2. 重新下载模型
./download_models.sh
```

## API 使用示例

### vLLM API 调用示例

```bash
# 健康检查
curl http://localhost:8000/health

# 查看版本
curl http://localhost:8000/version

# 转写音频（OpenAI 兼容 API）
curl -X POST http://localhost:8000/v1/audio/transcriptions \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/audio.wav" \
  -F "model=Qwen3-ASR-1.7B"
```

### Python 调用示例

```python
import requests

# 转写音频
url = "http://localhost:8000/v1/audio/transcriptions"
files = {"file": open("audio.wav", "rb")}
data = {"model": "Qwen3-ASR-1.7B"}

response = requests.post(url, files=files, data=data)
print(response.json())
```

## 性能优化建议

1. **GPU 内存优化**：
   - 如果 GPU 内存充足，可以提高 `gpu_memory_utilization` 到 0.8-0.9
   - 如果内存不足，降低到 0.5-0.6

2. **批处理优化**：
   - 增加 `max_num_seqs` 可以提高并发处理能力
   - 增加 `max_inference_batch_size` 可以提高批量推理性能

3. **长音频处理**：
   - 增加 `max_new_tokens` 到 4096 或更高
   - 增加 `max_model_len` 以支持更长的输入

## 注意事项

1. **首次启动**：vLLM 服务器首次启动需要编译 CUDA 图，可能需要 30-60 秒
2. **GPU 要求**：至少需要 8GB VRAM 才能同时运行 vLLM 和 WebUI
3. **网络访问**：如需外网访问，请配置防火墙和安全组规则
4. **日志管理**：定期清理 `outputs/logs/` 目录下的日志文件

## 更多信息

- 项目文档：`CLAUDE.md`
- 配置完成报告：`SETUP_COMPLETE.md`
- 官方文档：https://github.com/QwenLM/Qwen3-ASR
