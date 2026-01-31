# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
主题配置与样式定义
"""

import gradio as gr


def create_theme() -> gr.Theme:
    """创建自定义主题"""
    return gr.themes.Soft(
        font=[gr.themes.GoogleFont("Source Sans Pro"), "Arial", "sans-serif"],
        primary_hue="blue",
        secondary_hue="cyan",
    )


def get_custom_css() -> str:
    """获取自定义CSS样式"""
    return """
    /* 全局容器 */
    .gradio-container {
        max-width: 90% !important;
        margin: 0 auto !important;
    }

    /* 标题区域 */
    .header-banner {
        background: linear-gradient(135deg, #7dd3fc 0%, #38bdf8 50%, #0ea5e9 100%);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    .header-title {
        font-size: 32px;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 12px;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
    }

    .header-subtitle {
        font-size: 14px;
        color: #ffffff;
        font-weight: 600;
        text-shadow: 1px 1px 3px rgba(0, 0, 0, 0.4);
        line-height: 1.8;
    }

    /* 卡片样式 */
    .card-panel {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        border: 1px solid #e5e7eb;
    }

    /* 时间戳可视化 */
    .word-alignment-container {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 14px;
    }

    .word-box {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 10px;
        background-color: #f9f9f9;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.06);
        text-align: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .word-box:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.12);
    }

    .word-text {
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 5px;
        color: #1e293b;
    }

    .word-time {
        font-size: 12px;
        color: #666;
        margin-bottom: 8px;
    }

    .word-audio audio {
        width: 140px;
        height: 30px;
    }

    details {
        border: 1px solid #ddd;
        border-radius: 6px;
        padding: 10px;
        background-color: #f7f7f7;
    }

    summary {
        font-weight: 700;
        cursor: pointer;
        color: #0c4a6e;
    }
    """
