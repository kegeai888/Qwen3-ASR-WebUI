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


def create_header() -> gr.HTML:
    """创建简洁专业的页面头部 - 蓝紫色渐变居中"""
    header_html = """
    <div class="header-banner">
        <div class="header-main">
            <div class="header-icon">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
                    <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                </svg>
            </div>
            <div class="header-title">Qwen3-ASR 语音识别系统</div>
        </div>
        <div class="header-subtitle">多语言语音识别 · 支持52种语言</div>
        <div class="header-credits">
            webUI二次开发 by 科哥<br>微信：312088415 公众号：科哥玩AI
        </div>
    </div>
    """
    return gr.HTML(header_html)


def create_info_section(backend: str, asr_ckpt: str, aligner_ckpt: Optional[str]) -> gr.HTML:
    """创建系统信息展示区域"""
    aligner_text = aligner_ckpt if aligner_ckpt else "未启用"
    # 提取模型名称（去掉路径）
    asr_name = asr_ckpt.split("/")[-1] if "/" in asr_ckpt else asr_ckpt
    aligner_name = aligner_text.split("/")[-1] if "/" in aligner_text else aligner_text

    info_html = f"""
    <div class="system-info">
        <div><strong>推理后端:</strong> {backend}</div>
        <div><strong>ASR 模型:</strong> {asr_name}</div>
        <div><strong>时间戳对齐器:</strong> {aligner_name}</div>
    </div>
    """
    return gr.HTML(info_html)


def create_model_selector(models_dir: str = "./models") -> Tuple[gr.Dropdown, List[str]]:
    """创建模型选择器"""
    import os

    # 扫描 models 目录
    available_models = []
    if os.path.exists(models_dir):
        for item in os.listdir(models_dir):
            item_path = os.path.join(models_dir, item)
            # 只选择目录，且排除 ForcedAligner
            if os.path.isdir(item_path) and "ForcedAligner" not in item and not item.startswith("."):
                available_models.append(item)

    available_models.sort()  # 排序

    # 默认选择 Qwen3-ASR-1.7B，如果不存在则选择第一个
    default_model = "Qwen3-ASR-1.7B"
    if default_model not in available_models:
        default_model = available_models[0] if available_models else None

    model_dropdown = gr.Dropdown(
        label="选择 ASR 模型",
        choices=available_models,
        value=default_model,
        interactive=True,
    )

    return model_dropdown, available_models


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
        viz_button = gr.Button("📊 可视化时间戳", variant="secondary", size="sm", render=False)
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
    构建完整的UI布局 - 双Tab卡片式设计

    注意: 在 Gradio 6.0+ 中，theme 和 css 参数应该传递给 launch() 方法
    """
    # 准备语言选项（不需要加载模型）
    supported_langs = model_manager.get_supported_languages()
    lang_choices_display, lang_map = build_choices_and_map(supported_langs)
    lang_choices = ["自动检测"] + lang_choices_display

    has_aligner = bool(aligner_ckpt)

    # 创建处理器
    transcription_handler = TranscriptionHandler(model_manager, lang_map, has_aligner)
    visualization_handler = VisualizationHandler()

    # 构建UI（不传递 theme 和 css）
    with gr.Blocks() as demo:
        # 头部
        create_header()

        # ===== 双Tab布局 =====
        with gr.Tabs():
            # ===== Tab 1: 语音识别 =====
            with gr.Tab("🎤 语音识别"):
                with gr.Row():
                    # 左侧：输入卡片
                    with gr.Column(scale=5):
                        gr.HTML("""
                        <div class="card-title">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
                                <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                            </svg>
                            音频输入
                        </div>
                        """)
                        audio_in, lang_in, ts_in = create_input_panel(lang_choices, has_aligner)

                        # 开始识别按钮（主要操作）
                        transcribe_btn = gr.Button(
                            "🎯 开始识别",
                            variant="primary",
                            size="lg",
                            elem_classes=["primary-btn"],
                        )

                    # 右侧：输出卡片
                    with gr.Column(scale=5):
                        gr.HTML("""
                        <div class="card-title">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M14 2H6c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V8l-6-6zm4 18H6V4h7v5h5v11z"/>
                                <path d="M9 13h6v2H9zm0 4h6v2H9z"/>
                            </svg>
                            识别结果
                        </div>
                        """)
                        out_lang, out_text, out_ts, viz_btn = create_output_panel(has_aligner)

                        # 时间戳数据（如果启用对齐器）
                        if has_aligner:
                            with gr.Accordion("📍 时间戳数据", open=False):
                                out_ts.render()
                                viz_btn.render()

                # 可视化区域（全宽）
                if has_aligner:
                    with gr.Row():
                        out_ts_html = create_visualization_panel(has_aligner)
                else:
                    out_ts_html = gr.State("")

                # 使用说明（可折叠）
                with gr.Accordion("📖 使用说明", open=False):
                    gr.Markdown(
                        """
**快速开始：**
1. 上传音频文件或使用麦克风录音
2. 选择语言（可选，默认自动检测）
3. 点击"开始识别"按钮

**高级功能：**
- 在"模型管理"标签页可以切换不同的 ASR 模型
- 如果启用了时间戳功能，可以展开"时间戳数据"查看详细结果
- 点击"可视化时间戳"可以查看每个词的时间对齐

**注意事项：**
- 支持的音频格式：WAV, MP3, FLAC, M4A 等
- 最大音频长度：5 分钟
"""
                    )

            # ===== Tab 2: 模型管理 =====
            with gr.Tab("⚙️ 模型管理"):
                with gr.Row():
                    # 左侧：模型切换
                    with gr.Column(scale=1):
                        gr.HTML("""
                        <div class="card-title">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                            </svg>
                            模型切换
                        </div>
                        """)
                        model_selector, available_models = create_model_selector()
                        switch_btn = gr.Button(
                            "🔄 切换模型",
                            variant="primary",
                            size="lg",
                            elem_classes=["primary-btn"],
                        )
                        switch_status = gr.Textbox(
                            label="切换状态",
                            lines=2,
                            interactive=False,
                            elem_classes=["status-text"],
                        )

                    # 右侧：系统信息
                    with gr.Column(scale=1):
                        gr.HTML("""
                        <div class="card-title">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M11 17h2v-6h-2v6zm1-15C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zM11 9h2V7h-2v2z"/>
                            </svg>
                            系统信息
                        </div>
                        """)
                        create_info_section(backend, asr_ckpt, aligner_ckpt)

                        # 模型加载状态
                        gr.HTML("""
                        <div class="card-title" style="margin-top: 24px;">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/>
                            </svg>
                            模型加载状态
                        </div>
                        """)
                        model_status_display = gr.HTML(
                            value=_get_model_status_html(model_manager),
                            elem_classes=["model-status"],
                        )

                        # 刷新状态按钮
                        refresh_btn = gr.Button(
                            "🔄 刷新状态",
                            variant="secondary",
                            size="sm",
                        )

                # 说明
                gr.Markdown(
                    """
---
**说明：**
- 选择模型后点击"切换模型"，新模型将在下次识别时自动加载
- 切换模型时，旧模型会被卸载以释放显存
- 模型首次加载可能需要一些时间，请耐心等待
"""
                )

        # ===== 绑定事件 =====
        # 模型切换事件
        def handle_model_switch(selected_model):
            """处理模型切换"""
            import os
            models_dir = "./models"
            new_model_path = os.path.join(models_dir, selected_model)
            # 转换为绝对路径（vLLM 需要绝对路径）
            new_model_path = os.path.abspath(new_model_path)

            try:
                # 切换模型
                result = model_manager.switch_model(new_model_path)
                return f"✓ {result}（新模型将在下次识别时加载）"
            except Exception as e:
                return f"✗ 切换失败: {str(e)}"

        switch_btn.click(
            handle_model_switch,
            inputs=[model_selector],
            outputs=[switch_status],
        )

        # 刷新状态事件
        def refresh_model_status():
            """刷新模型状态"""
            return _get_model_status_html(model_manager)

        refresh_btn.click(
            refresh_model_status,
            inputs=[],
            outputs=[model_status_display],
        )

        # 转写事件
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

    return demo


def _get_model_status_html(model_manager) -> str:
    """获取模型加载状态的HTML"""
    is_loaded = model_manager.is_loaded()
    current_path = model_manager.config.asr_checkpoint

    if is_loaded:
        status_icon = "✅"
        status_text = "已加载"
        status_color = "#22c55e"
    else:
        status_icon = "⏳"
        status_text = "未加载（将在首次识别时加载）"
        status_color = "#f59e0b"

    model_name = current_path.split("/")[-1] if current_path else "未设置"

    return f"""
    <div class="model-status-card">
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
            <span style="font-size: 20px;">{status_icon}</span>
            <span style="color: {status_color}; font-weight: 600;">{status_text}</span>
        </div>
        <div style="font-size: 13px; color: #64748b;">
            当前模型: <strong style="color: #1e293b;">{model_name}</strong>
        </div>
    </div>
    """
