# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
事件处理器 - 业务逻辑层
"""

import base64
import io
from typing import Any, Dict, List, Optional, Tuple

import gradio as gr
import numpy as np
from scipy.io.wavfile import write as wav_write

from .utils import audio_to_tuple, parse_audio_input


class TranscriptionHandler:
    """转写处理器"""

    def __init__(self, model_manager, lang_map: Dict[str, str], has_aligner: bool):
        self.model_manager = model_manager
        self.lang_map = lang_map
        self.has_aligner = has_aligner

    def transcribe(
        self, audio_upload: Any, lang_display: str, return_timestamps: bool
    ) -> Tuple:
        """
        执行音频转写
        返回: (检测语言, 转写文本, [时间戳JSON], [HTML可视化])
        """
        audio_obj = parse_audio_input(audio_upload)

        # 语言映射
        language = None
        if lang_display and lang_display != "自动检测":
            language = self.lang_map.get(lang_display, lang_display)

        # 只有在有 aligner 时才返回时间戳
        return_timestamps = bool(return_timestamps) and self.has_aligner

        # 按需获取模型
        asr = self.model_manager.get_model()

        # 调用模型
        results = asr.transcribe(
            audio=audio_obj,
            language=language,
            return_time_stamps=return_timestamps,
        )

        if not isinstance(results, list) or len(results) != 1:
            raise RuntimeError(
                f"模型返回结果异常: {type(results)} "
                f"len={len(results) if isinstance(results, list) else 'N/A'}"
            )

        result = results[0]

        detected_lang = getattr(result, "language", "") or ""
        text = getattr(result, "text", "") or ""

        if self.has_aligner:
            ts_payload = None
            if return_timestamps:
                ts_payload = [
                    dict(
                        text=getattr(t, "text", None),
                        start_time=getattr(t, "start_time", None),
                        end_time=getattr(t, "end_time", None),
                    )
                    for t in (getattr(result, "time_stamps", None) or [])
                ]

            return (
                detected_lang,
                text,
                gr.update(value=ts_payload) if return_timestamps else gr.update(value=None),
                gr.update(value=""),  # 清空HTML可视化
            )
        else:
            return detected_lang, text


class VisualizationHandler:
    """时间戳可视化处理器"""

    @staticmethod
    def create_timestamp_html(audio_upload: Any, timestamps: Any) -> str:
        """
        生成时间戳可视化HTML
        使用 base64 编码的音频切片
        """
        at = audio_to_tuple(audio_upload)
        if at is None:
            raise ValueError("需要音频输入才能生成可视化")

        audio, sr = at

        if not timestamps:
            return "<div style='color:#666'>暂无时间戳数据</div>"

        if not isinstance(timestamps, list):
            raise ValueError("时间戳必须是列表格式")

        html_parts = [
            """
            <details open>
                <summary>时间戳可视化结果</summary>
                <div class="word-alignment-container">
            """
        ]

        for item in timestamps:
            if not isinstance(item, dict):
                continue

            word = str(item.get("text", "") or "")
            start = item.get("start_time", None)
            end = item.get("end_time", None)

            if start is None or end is None:
                continue

            start = float(start)
            end = float(end)

            if end <= start:
                continue

            # 提取音频片段
            start_sample = max(0, int(start * sr))
            end_sample = min(len(audio), int(end * sr))

            if end_sample <= start_sample:
                continue

            segment = audio[start_sample:end_sample]
            segment_i16 = (np.clip(segment, -1.0, 1.0) * 32767.0).astype(np.int16)

            # 编码为 base64
            mem = io.BytesIO()
            wav_write(mem, sr, segment_i16)
            mem.seek(0)
            b64 = base64.b64encode(mem.read()).decode("utf-8")
            audio_src = f"data:audio/wav;base64,{b64}"

            html_parts.append(
                f"""
                <div class="word-box">
                    <div class="word-text">{word}</div>
                    <div class="word-time">{start:.3f} - {end:.3f} 秒</div>
                    <div class="word-audio">
                        <audio controls preload="none" src="{audio_src}"></audio>
                    </div>
                </div>
                """
            )

        html_parts.append("</div></details>")
        return "".join(html_parts)
