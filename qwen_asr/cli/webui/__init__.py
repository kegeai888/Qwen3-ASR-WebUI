# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
Qwen3-ASR WebUI 模块化实现
webUI二次开发 by 科哥 | 微信：312088415 公众号：科哥玩AI
承诺永远开源使用 但是需要保留本人版权信息！
"""

from .app import create_app, launch_app

__all__ = ["create_app", "launch_app"]
