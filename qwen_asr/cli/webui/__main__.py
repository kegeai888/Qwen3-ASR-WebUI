#!/usr/bin/env python3
# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
Qwen3-ASR WebUI 启动脚本
webUI二次开发 by 科哥 | 微信：312088415 公众号：科哥玩AI
承诺永远开源使用 但是需要保留本人版权信息！

使用示例:
    python -m qwen_asr.cli.webui.app --asr-checkpoint ./models/Qwen3-ASR-1.7B
    python -m qwen_asr.cli.webui.app --asr-checkpoint ./models/Qwen3-ASR-1.7B --aligner-checkpoint ./models/Qwen3-ForcedAligner-0.6B
    python -m qwen_asr.cli.webui.app --backend vllm --asr-checkpoint ./models/Qwen3-ASR-1.7B --port 7860
"""

from qwen_asr.cli.webui.app import main

if __name__ == "__main__":
    raise SystemExit(main())
