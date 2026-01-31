# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Qwen3-ASR 是阿里巴巴 Qwen 团队开发的多语言语音识别系统，支持 52 种语言和方言的 ASR 及语言识别。包含：
- **Qwen3-ASR-1.7B / 0.6B**: 主力 ASR 模型，支持离线/流式推理
- **Qwen3-ForcedAligner-0.6B**: 非自回归强制对齐模型，支持 11 种语言的时间戳预测

## 核心架构

```
qwen_asr/
├── core/
│   ├── transformers_backend/  # Transformers 后端实现
│   │   ├── modeling_qwen3_asr.py          # 模型架构
│   │   ├── configuration_qwen3_asr.py     # 模型配置
│   │   └── processing_qwen3_asr.py        # 音频处理器
│   └── vllm_backend/          # vLLM 后端实现（高性能推理）
│       └── qwen3_asr.py
├── inference/                 # 推理接口层
│   ├── qwen3_asr.py          # ASR 模型统一接口
│   ├── qwen3_forced_aligner.py  # 强制对齐器接口
│   └── utils.py              # 音频处理、语言规范化等工具
└── cli/                      # 命令行工具
    ├── demo.py               # Gradio Web UI
    ├── demo_streaming.py     # 流式推理 Demo
    └── serve.py              # vLLM 服务启动器
```

**双后端设计**:
- `transformers_backend`: 基于 HuggingFace Transformers，易用性优先
- `vllm_backend`: 基于 vLLM，性能优先，支持批处理和流式推理

## 环境配置

```bash
# 基础安装（transformers 后端）
pip install -e .

# 完整安装（包含 vLLM 后端）
pip install -e ".[vllm]"

# 推荐安装 FlashAttention 2（加速推理）
pip install -U flash-attn --no-build-isolation
# 低内存机器使用: MAX_JOBS=4 pip install -U flash-attn --no-build-isolation
```

## 常用命令

### 开发与测试
```bash
# 运行示例代码
python examples/example_qwen3_asr_transformers.py
python examples/example_qwen3_asr_vllm.py
python examples/example_qwen3_asr_vllm_streaming.py
python examples/example_qwen3_forced_aligner.py

# 启动 Gradio Demo（transformers 后端）
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend transformers \
  --cuda-visible-devices 0 \
  --ip 0.0.0.0 --port 8000

# 启动 Gradio Demo（vLLM 后端 + 时间戳）
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --aligner-checkpoint Qwen/Qwen3-ForcedAligner-0.6B \
  --backend vllm \
  --cuda-visible-devices 0 \
  --backend-kwargs '{"gpu_memory_utilization":0.7,"max_inference_batch_size":8}' \
  --aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}' \
  --ip 0.0.0.0 --port 8000

# 启动流式推理 Demo
qwen-asr-demo-streaming \
  --asr-model-path Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.9 \
  --host 0.0.0.0 --port 8000

# 启动 vLLM 服务器
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.8 \
  --host 0.0.0.0 --port 8000
```

### 微调
```bash
# 单 GPU 微调
python finetuning/qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./output \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200

# 多 GPU 微调（torchrun）
export CUDA_VISIBLE_DEVICES=0,1
torchrun --nproc_per_node=2 finetuning/qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./output \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1

# 恢复训练
python finetuning/qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./output \
  --resume 1  # 自动从最新 checkpoint 恢复
```

**微调数据格式** (JSONL):
```jsonl
{"audio":"/path/to/audio.wav","text":"language English<asr_text>Transcription text here."}
{"audio":"/path/to/audio.wav","text":"language Chinese<asr_text>转写文本在这里。"}
{"audio":"/path/to/audio.wav","text":"language None<asr_text>Unknown language text."}
```

### Docker
```bash
# 拉取镜像并启动容器
docker run --gpus all --name qwen3-asr \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -p 8000:80 \
  --mount type=bind,source=/path/to/workspace,target=/data/shared/Qwen3-ASR \
  --shm-size=4gb \
  -it qwenllm/qwen3-asr:latest

# 重新进入容器
docker start qwen3-asr
docker exec -it qwen3-asr bash
```

## 关键设计模式

### 1. 音频输入规范化
`inference/utils.py::normalize_audios()` 统一处理多种音频输入格式：
- 本地路径: `"/path/to/audio.wav"`
- URL: `"https://example.com/audio.wav"`
- Base64: `"data:audio/wav;base64,..."`
- NumPy 数组: `(np.ndarray, sample_rate)`

### 2. 语言处理
- `SUPPORTED_LANGUAGES`: 52 种语言的规范化映射（含方言）
- `normalize_language_name()`: 将用户输入转为模型内部格式
- `merge_languages()`: 合并多语言检测结果（如 "Chinese,English"）

### 3. 批处理策略
- `max_inference_batch_size`: 限制单次推理的批大小，防止 OOM
- `chunk_list()`: 自动分块处理大批量输入

### 4. 流式推理状态管理
`ASRStreamingState` 维护流式推理的上下文：
- `unfixed_chunk_num`: 前 N 个 chunk 不使用历史作为 prefix
- `unfixed_token_num`: 回退最后 K 个 token 以减少边界抖动
- `buffer`: 缓冲未满一个 chunk 的音频样本

### 5. 强制对齐集成
ASR 模型可选集成 ForcedAligner：
```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(dtype=torch.bfloat16, device_map="cuda:0"),
)
results = model.transcribe(audio="...", return_time_stamps=True)
```

## 重要约束

1. **音频长度限制**:
   - ASR: `MAX_ASR_INPUT_SECONDS = 300` (5 分钟)
   - ForcedAligner: `MAX_FORCE_ALIGN_INPUT_SECONDS = 300` (5 分钟)

2. **采样率**: 所有音频统一重采样至 `SAMPLE_RATE = 16000` Hz

3. **vLLM 多进程**: 使用 vLLM 后端时，必须将代码包裹在 `if __name__ == '__main__':` 中

4. **FlashAttention 要求**: 仅支持 `torch.float16` 或 `torch.bfloat16`

5. **CUDA 设备选择**: vLLM 不支持 `cuda:0` 风格，需通过 `CUDA_VISIBLE_DEVICES` 环境变量控制

## 模型下载

```bash
# ModelScope（推荐国内用户）
pip install -U modelscope
modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
modelscope download --model Qwen/Qwen3-ASR-0.6B --local_dir ./Qwen3-ASR-0.6B
modelscope download --model Qwen/Qwen3-ForcedAligner-0.6B --local_dir ./Qwen3-ForcedAligner-0.6B

# Hugging Face
pip install -U "huggingface_hub[cli]"
huggingface-cli download Qwen/Qwen3-ASR-1.7B --local-dir ./Qwen3-ASR-1.7B
huggingface-cli download Qwen/Qwen3-ASR-0.6B --local-dir ./Qwen3-ASR-0.6B
huggingface-cli download Qwen/Qwen3-ForcedAligner-0.6B --local-dir ./Qwen3-ForcedAligner-0.6B
```

## 性能优化建议

1. **批处理**: 使用 vLLM 后端 + 大 `max_inference_batch_size` (如 128)
2. **GPU 内存**: 调整 `gpu_memory_utilization` (推荐 0.7-0.9)
3. **长音频**: 设置更大的 `max_new_tokens` (默认 256，长音频建议 2048-4096)
4. **FlashAttention**: 安装后显著降低内存占用并加速推理

## 故障排查

- **vLLM spawn 错误**: 确保代码在 `if __name__ == '__main__':` 块内
- **OOM**: 降低 `max_inference_batch_size` 或 `gpu_memory_utilization`
- **时间戳不准**: 检查音频是否超过 5 分钟，或语言是否在 ForcedAligner 支持列表内
- **浏览器麦克风权限**: Gradio Demo 需通过 HTTPS 访问（使用 `--ssl-certfile` 和 `--ssl-keyfile`）
