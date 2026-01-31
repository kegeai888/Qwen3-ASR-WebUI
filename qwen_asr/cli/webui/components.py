# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
UI 组件构建器
"""

from typing import Dict, List, Optional, Tuple

import gradio as gr

from .handlers import TranscriptionHandler, VisualizationHandler
from .utils import build_choices_and_map


def create_header() -> gr.Markdown:
    """创建页面头部"""
    header_html = """
    <div class="header-banner">
        <div class="header-title">Qwen3-ASR 语音识别系统</div>
        <div class="header-subtitle">
            webUI二次开发 by 科哥 | 微信：312088415 公众号：科哥玩AI<br>
            承诺永远开源使用 但是需要保留本人版权信息！
        </div>
    </div>
    """
    return gr.HTML(header_html)


def create_info_section(backend: str, asr_ckpt: str, aligner_ckpt: Optional[str]) -> gr.Markdown:
    """创建信息展示区域"""
    aligner_text = aligner_ckpt if aligner_ckpt else "未启用"
    info_md = f"""
### 系统配置信息

- **推理后端**: `{backend}`
- **ASR 模型**: `{asr_ckpt}`
- **时间戳对齐器**: `{aligner_text}`
"""
    return gr.Markdown(info_md)


def create_input_panel(
    lang_choices: List[str], has_aligner: bool
) -> Tuple[gr.Audio, gr.Dropdown, gr.Checkbox]:
    """创建输入控制面板"""
    audio_input = gr.Audio(
        label="音频输入",
        type="numpy",
        sources=["upload", "microphone"],
    )

    lang_dropdown = gr.Dropdown(
        label="语言选择",
        choices=lang_choices,
        value="自动检测",
        interactive=True,
    )

    if has_aligner:
        timestamp_checkbox = gr.Checkbox(
            label="返回时间戳（需要 ForcedAligner）",
            value=True,
        )
    else:
        timestamp_checkbox = gr.State(False)

    return audio_input, lang_dropdown, timestamp_checkbox


def create_output_panel(has_aligner: bool) -> Tuple:
    """创建输出展示面板"""
    detected_lang = gr.Textbox(label="检测到的语言", lines=1, interactive=False)
    result_text = gr.Textbox(label="识别结果", lines=12, interactive=False)

    if has_aligner:
        # render=False to avoid duplicate rendering - will be rendered in right column
        timestamp_json = gr.JSON(label="时间戳数据（JSON格式）", render=False)
        viz_button = gr.Button("可视化时间戳", variant="secondary", size="sm", render=False)
    else:
        timestamp_json = gr.State(None)
        viz_button = gr.State(None)

    return detected_lang, result_text, timestamp_json, viz_button


def create_visualization_panel(has_aligner: bool) -> gr.HTML:
    """创建可视化展示面板"""
    if has_aligner:
        return gr.HTML(label="时间戳可视化")
    else:
        return gr.State("")


def build_ui_layout(
    model_manager,
    asr_ckpt: str,
    backend: str,
    aligner_ckpt: Optional[str] = None,
) -> gr.Blocks:
    """
    构建完整的UI布局
    """
    # 准备语言选项（不需要加载模型）
    supported_langs = model_manager.get_supported_languages()
    lang_choices_display, lang_map = build_choices_and_map(supported_langs)
    lang_choices = ["自动检测"] + lang_choices_display

    has_aligner = bool(aligner_ckpt)

    # 创建处理器
    transcription_handler = TranscriptionHandler(model_manager, lang_map, has_aligner)
    visualization_handler = VisualizationHandler()

    # 构建UI
    with gr.Blocks() as demo:
        # 头部
        create_header()

        # 系统信息
        create_info_section(backend, asr_ckpt, aligner_ckpt)

        # 主要功能区
        with gr.Row():
            # 左侧：输入控制
            with gr.Column(scale=2):
                audio_in, lang_in, ts_in = create_input_panel(lang_choices, has_aligner)
                transcribe_btn = gr.Button("开始识别", variant="primary", size="lg")

            # 中间：基础输出
            with gr.Column(scale=2):
                out_lang, out_text, out_ts, viz_btn = create_output_panel(has_aligner)

            # 右侧：时间戳数据（如果启用）
            if has_aligner:
                with gr.Column(scale=2):
                    gr.Markdown("### 时间戳数据")
                    out_ts.render()
                    viz_btn.render()

        # 可视化区域（全宽）
        if has_aligner:
            with gr.Row():
                out_ts_html = create_visualization_panel(has_aligner)
        else:
            out_ts_html = gr.State("")

        # 绑定事件
        if has_aligner:
            transcribe_btn.click(
                transcription_handler.transcribe,
                inputs=[audio_in, lang_in, ts_in],
                outputs=[out_lang, out_text, out_ts, out_ts_html],
            )
            viz_btn.click(
                visualization_handler.create_timestamp_html,
                inputs=[audio_in, out_ts],
                outputs=[out_ts_html],
            )
        else:
            transcribe_btn.click(
                transcription_handler.transcribe,
                inputs=[audio_in, lang_in, ts_in],
                outputs=[out_lang, out_text],
            )

        # 使用示例
        gr.Markdown(
            """
### 使用说明

1. **上传音频** 或 **使用麦克风录音**
2. **选择语言**（可选，默认自动检测）
3. **点击"开始识别"**
4. 如果启用了时间戳功能，可以点击"可视化时间戳"查看详细结果
"""
        )

    return demo
