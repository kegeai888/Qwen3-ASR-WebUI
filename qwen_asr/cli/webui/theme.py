# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
主题配置与样式定义
"""

import gradio as gr


def create_theme() -> gr.Theme:
    """创建自定义主题 - 专业蓝色调"""
    return gr.themes.Soft(
        font=[gr.themes.GoogleFont("Inter"), "Arial", "sans-serif"],
        primary_hue="blue",
        secondary_hue="blue",
        neutral_hue="slate",
    ).set(
        body_background_fill="#f8fafc",
        body_background_fill_dark="*neutral_900",
        button_primary_background_fill="linear-gradient(90deg, #3b82f6, #2563eb)",
        button_primary_background_fill_hover="linear-gradient(90deg, #2563eb, #1d4ed8)",
        button_primary_text_color="white",
        block_title_text_weight="600",
        block_border_width="1px",
        block_shadow="0 1px 3px rgba(0, 0, 0, 0.1)",
        block_border_color="#e2e8f0",
    )


def get_custom_css() -> str:
    """获取自定义CSS样式 - 卡片式专业设计"""
    return """
    /* 全局容器 */
    .gradio-container {
        max-width: 1400px !important;
        width: 90% !important;
        margin: 0 auto !important;
        padding: 24px !important;
        background: #f8fafc !important;
    }

    .main {
        max-width: 100% !important;
    }

    /* ===== 头部横幅 - 蓝紫色渐变居中 ===== */
    .header-banner {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #6B73FF 100%);
        border-radius: 12px;
        padding: 32px;
        margin-bottom: 24px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.35);
    }

    .header-main {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 8px;
    }

    .header-icon {
        width: 44px;
        height: 44px;
        background: rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .header-icon svg {
        width: 26px;
        height: 26px;
        color: white;
    }

    .header-title {
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        margin: 0;
        letter-spacing: 1px;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
    }

    .header-subtitle {
        font-size: 15px;
        color: rgba(255, 255, 255, 0.9);
        margin: 0 0 16px 0;
        font-weight: 500;
    }

    .header-credits {
        font-size: 12px;
        color: rgba(255, 255, 255, 0.75);
        line-height: 1.6;
        padding-top: 12px;
        border-top: 1px solid rgba(255, 255, 255, 0.2);
        width: 100%;
        max-width: 300px;
    }

    /* ===== 内容卡片 ===== */
    .content-card {
        background: #ffffff;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        padding: 20px;
        height: 100%;
    }

    .card-title {
        font-size: 16px;
        font-weight: 600;
        color: #1e293b;
        margin: 0 0 16px 0;
        padding-bottom: 12px;
        border-bottom: 1px solid #e2e8f0;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .card-title svg {
        width: 20px;
        height: 20px;
        color: #3b82f6;
    }

    /* ===== 设置区域 ===== */
    .settings-section {
        background: #f8fafc;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 16px;
    }

    /* ===== 主按钮样式 ===== */
    .primary-btn {
        background: linear-gradient(90deg, #3b82f6, #2563eb) !important;
        border: none !important;
        color: white !important;
        font-weight: 600 !important;
        padding: 12px 24px !important;
        border-radius: 8px !important;
        font-size: 16px !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3) !important;
    }

    .primary-btn:hover {
        background: linear-gradient(90deg, #2563eb, #1d4ed8) !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4) !important;
        transform: translateY(-1px) !important;
    }

    /* ===== 组件间距优化 ===== */
    .block {
        padding: 8px !important;
    }

    .form {
        gap: 12px !important;
    }

    .row {
        gap: 24px !important;
    }

    .column {
        padding: 0 !important;
        min-width: 0 !important;
    }

    /* ===== Accordion 样式 ===== */
    .accordion {
        border: 1px solid #e2e8f0 !important;
        border-radius: 8px !important;
        background: #ffffff !important;
    }

    /* ===== 输入组件优化 ===== */
    .input-audio, .output-textbox {
        width: 100% !important;
    }

    textarea {
        min-height: 180px !important;
        border-radius: 8px !important;
    }

    /* ===== 下拉框和复选框 ===== */
    select, .dropdown {
        border-radius: 8px !important;
    }

    /* ===== 时间戳可视化 ===== */
    .word-alignment-container {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 16px;
        padding: 16px;
        background: #f8fafc;
        border-radius: 8px;
    }

    .word-box {
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px;
        background-color: #ffffff;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
        text-align: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .word-box:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
        border-color: #3b82f6;
    }

    .word-text {
        font-size: 16px;
        font-weight: 600;
        margin-bottom: 4px;
        color: #1e293b;
    }

    .word-time {
        font-size: 11px;
        color: #64748b;
        margin-bottom: 8px;
    }

    .word-audio audio {
        width: 130px;
        height: 28px;
    }

    /* ===== 详情/折叠样式 ===== */
    details {
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px;
        background-color: #ffffff;
    }

    summary {
        font-weight: 600;
        cursor: pointer;
        color: #1e293b;
        padding: 4px 0;
    }

    summary:hover {
        color: #3b82f6;
    }

    /* ===== 状态文本框 ===== */
    .status-text input {
        font-size: 13px !important;
        color: #64748b !important;
    }

    /* ===== 系统信息样式 ===== */
    .system-info {
        font-size: 13px;
        color: #64748b;
        line-height: 1.8;
    }

    .system-info strong {
        color: #1e293b;
    }

    /* ===== Tab 样式 ===== */
    .tabs {
        border: none !important;
        background: transparent !important;
    }

    .tab-nav {
        border-bottom: 2px solid #e2e8f0 !important;
        background: transparent !important;
        gap: 0 !important;
    }

    .tab-nav button {
        border: none !important;
        border-bottom: 3px solid transparent !important;
        background: transparent !important;
        padding: 12px 24px !important;
        font-weight: 500 !important;
        color: #64748b !important;
        transition: all 0.2s ease !important;
        margin-bottom: -2px !important;
    }

    .tab-nav button:hover {
        color: #3b82f6 !important;
        background: rgba(59, 130, 246, 0.05) !important;
    }

    .tab-nav button.selected {
        color: #3b82f6 !important;
        border-bottom-color: #3b82f6 !important;
        font-weight: 600 !important;
    }

    .tabitem {
        border: none !important;
        padding: 24px 0 !important;
        background: transparent !important;
    }

    /* ===== 模型状态卡片 ===== */
    .model-status-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 16px;
        margin-top: 8px;
    }

    /* ===== 响应式调整 ===== */
    @media (max-width: 768px) {
        .header-banner {
            padding: 24px 16px;
        }

        .header-title {
            font-size: 22px;
        }

        .header-subtitle {
            font-size: 13px;
        }

        .gradio-container {
            width: 95% !important;
            padding: 16px !important;
        }
    }
    """
