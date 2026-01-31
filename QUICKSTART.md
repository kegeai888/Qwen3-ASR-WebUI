# Qwen3-ASR 快速开始

## 🚀 一键启动

```bash
# 1. 下载模型（首次使用）
./download_models.sh

# 2. 启动服务（vLLM + WebUI）
./start_app.sh
```

访问 http://localhost:7860 开始使用！

## 📋 可用脚本

| 脚本 | 功能 | 使用方法 |
|------|------|----------|
| `start_app.sh` | 启动 vLLM API 服务器 + WebUI | `./start_app.sh` |
| `stop_app.sh` | 停止所有服务 | `./stop_app.sh` |
| `status.sh` | 查看服务状态 | `./status.sh` |
| `view_logs.sh` | 查看 vLLM 日志 | `./view_logs.sh` |
| `download_models.sh` | 下载模型文件 | `./download_models.sh` |

## 🌐 服务端口

- **WebUI**: http://localhost:7860
- **vLLM API**: http://localhost:8000

## 📚 文档

- **脚本使用指南**: `SCRIPTS_USAGE.md`
- **项目配置说明**: `SETUP_COMPLETE.md`
- **开发指南**: `CLAUDE.md`

## ⚡ 快速命令

```bash
# 启动服务
./start_app.sh

# 查看状态
./status.sh

# 查看日志
./view_logs.sh

# 停止服务
./stop_app.sh
# 或在 start_app.sh 终端按 Ctrl+C
```

## 💡 提示

- 首次启动需要 30-60 秒等待 vLLM 编译
- 至少需要 8GB VRAM
- 日志保存在 `outputs/logs/vllm_server.log`

## 🔧 故障排查

```bash
# 端口被占用
./stop_app.sh

# 查看详细日志
./view_logs.sh

# 检查服务状态
./status.sh
```

更多信息请查看 `SCRIPTS_USAGE.md`
