# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
模型管理器 - 实现懒加载
"""

import threading
import time
from typing import Any, Dict, List, Optional


class ModelConfig:
    """模型配置"""

    def __init__(
        self,
        asr_checkpoint: str,
        backend: str,
        aligner_checkpoint: Optional[str] = None,
        backend_kwargs: Optional[Dict[str, Any]] = None,
        aligner_kwargs: Optional[Dict[str, Any]] = None,
    ):
        self.asr_checkpoint = asr_checkpoint
        self.backend = backend
        self.aligner_checkpoint = aligner_checkpoint
        self.backend_kwargs = backend_kwargs or {}
        self.aligner_kwargs = aligner_kwargs or {}


class ModelManager:
    """模型管理器 - 按需加载模型"""

    def __init__(self, config: ModelConfig):
        self.config = config
        self._model = None
        self._lock = threading.Lock()
        self._last_used = None

    def get_model(self):
        """按需加载并返回模型"""
        with self._lock:
            if self._model is None:
                self._model = self._load_model()
            self._last_used = time.time()
            return self._model

    def _load_model(self):
        """实际加载模型"""
        from qwen_asr import Qwen3ASRModel

        config = self.config
        forced_aligner = config.aligner_checkpoint
        forced_aligner_kwargs = config.aligner_kwargs if forced_aligner else None

        if config.backend == "transformers":
            return Qwen3ASRModel.from_pretrained(
                config.asr_checkpoint,
                forced_aligner=forced_aligner,
                forced_aligner_kwargs=forced_aligner_kwargs,
                **config.backend_kwargs,
            )
        else:  # vllm
            return Qwen3ASRModel.LLM(
                model=config.asr_checkpoint,
                forced_aligner=forced_aligner,
                forced_aligner_kwargs=forced_aligner_kwargs,
                **config.backend_kwargs,
            )

    def is_loaded(self) -> bool:
        """检查模型是否已加载"""
        return self._model is not None

    def get_supported_languages(self) -> List[str]:
        """获取支持的语言列表（不需要加载模型）"""
        from qwen_asr.inference.utils import SUPPORTED_LANGUAGES

        return list(SUPPORTED_LANGUAGES)
