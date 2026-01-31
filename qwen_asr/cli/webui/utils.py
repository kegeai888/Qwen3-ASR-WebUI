# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
工具函数集合
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


def title_case_display(s: str) -> str:
    """将字符串转换为标题格式"""
    s = (s or "").strip()
    s = s.replace("_", " ")
    return " ".join([w[:1].upper() + w[1:] if w else "" for w in s.split()])


def build_choices_and_map(items: Optional[List[str]]) -> Tuple[List[str], Dict[str, str]]:
    """构建选择列表和映射字典"""
    if not items:
        return [], {}
    display = [title_case_display(x) for x in items]
    mapping = {d: r for d, r in zip(display, items)}
    return display, mapping


def normalize_audio(wav, eps=1e-12, clip=True) -> np.ndarray:
    """归一化音频数据到 [-1, 1] 范围"""
    x = np.asarray(wav)

    if np.issubdtype(x.dtype, np.integer):
        info = np.iinfo(x.dtype)
        if info.min < 0:
            y = x.astype(np.float32) / max(abs(info.min), info.max)
        else:
            mid = (info.max + 1) / 2.0
            y = (x.astype(np.float32) - mid) / mid
    elif np.issubdtype(x.dtype, np.floating):
        y = x.astype(np.float32)
        m = np.max(np.abs(y)) if y.size else 0.0
        if m > 1.0 + 1e-6:
            y = y / (m + eps)
    else:
        raise TypeError(f"不支持的数据类型: {x.dtype}")

    if clip:
        y = np.clip(y, -1.0, 1.0)

    if y.ndim > 1:
        y = np.mean(y, axis=-1).astype(np.float32)

    return y


def audio_to_tuple(audio: Any) -> Optional[Tuple[np.ndarray, int]]:
    """
    解析 Gradio 音频输入
    支持格式:
      - {"sampling_rate": int, "data": np.ndarray}
      - (sr, np.ndarray)
    返回: (wav_float32_mono, sr)
    """
    if audio is None:
        return None

    if isinstance(audio, dict) and "sampling_rate" in audio and "data" in audio:
        sr = int(audio["sampling_rate"])
        wav = normalize_audio(audio["data"])
        return wav, sr

    if isinstance(audio, tuple) and len(audio) == 2:
        a0, a1 = audio
        if isinstance(a0, int):
            sr = int(a0)
            wav = normalize_audio(a1)
            return wav, sr
        if isinstance(a1, int):
            wav = normalize_audio(a0)
            sr = int(a1)
            return wav, sr

    return None


def parse_audio_input(audio: Any) -> Tuple[np.ndarray, int]:
    """解析音频输入，失败时抛出异常"""
    if audio is None:
        raise ValueError("音频输入不能为空")

    result = audio_to_tuple(audio)
    if result is not None:
        return result

    raise ValueError("不支持的音频输入格式")


def get_output_path(extension: str = "txt", prefix: str = "outputs") -> str:
    """
    生成带时间戳的输出文件路径

    Args:
        extension: 文件扩展名（不含点号），如 "txt", "wav", "json"
        prefix: 文件名前缀，默认 "outputs"

    Returns:
        str: 完整的输出文件路径，格式为 outputs/{prefix}_YYYYMMDDHHmmss.{ext}

    Examples:
        >>> get_output_path("wav")
        'outputs/outputs_20260131142530.wav'
        >>> get_output_path("json", "result")
        'outputs/result_20260131142530.json'
    """
    # 获取项目根目录（向上三级：utils.py -> webui -> cli -> qwen_asr -> root）
    root_dir = Path(__file__).parent.parent.parent.parent
    output_dir = root_dir / "outputs"

    # 确保目录存在
    output_dir.mkdir(exist_ok=True)

    # 生成时间戳
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

    # 构建文件名
    filename = f"{prefix}_{timestamp}.{extension}"

    return str(output_dir / filename)
