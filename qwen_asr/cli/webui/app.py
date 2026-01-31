# coding=utf-8
# Copyright 2026 The Alibaba Qwen team.
# SPDX-License-Identifier: Apache-2.0

"""
主应用入口
"""

import argparse
import json
import os
from typing import Any, Dict, Optional

import torch

from .components import build_ui_layout
from .model_manager import ModelConfig, ModelManager
from .theme import create_theme, get_custom_css


def parse_json_dict(s: Optional[str], *, name: str) -> Dict[str, Any]:
    """解析JSON字符串为字典"""
    if s is None or not str(s).strip():
        return {}
    try:
        obj = json.loads(s)
    except Exception as e:
        raise ValueError(f"{name} 的 JSON 格式无效: {e}")
    if not isinstance(obj, dict):
        raise ValueError(f"{name} 必须是 JSON 对象（字典）")
    return obj


def dtype_from_str(s: str) -> torch.dtype:
    """字符串转 torch.dtype"""
    s = (s or "").strip().lower()
    if s in ("bf16", "bfloat16"):
        return torch.bfloat16
    if s in ("fp16", "float16", "half"):
        return torch.float16
    if s in ("fp32", "float32"):
        return torch.float32
    raise ValueError(f"不支持的数据类型: {s}，请使用 bfloat16/float16/float32")


def coerce_special_types(d: Dict[str, Any]) -> Dict[str, Any]:
    """转换特殊类型（如 dtype 字符串）"""
    out: Dict[str, Any] = {}
    for k, v in d.items():
        if k == "dtype" and isinstance(v, str):
            out[k] = dtype_from_str(v)
        else:
            out[k] = v
    return out


def default_backend_kwargs(backend: str) -> Dict[str, Any]:
    """获取后端默认参数"""
    if backend == "transformers":
        return dict(
            dtype=torch.bfloat16,
            device_map="cuda:0",
            max_inference_batch_size=4,
            max_new_tokens=512,
        )
    else:  # vllm
        return dict(
            gpu_memory_utilization=0.8,
            max_inference_batch_size=4,
            max_new_tokens=4096,
        )


def default_aligner_kwargs() -> Dict[str, Any]:
    """获取对齐器默认参数"""
    return dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
    )


def create_app(
    asr_checkpoint: str,
    backend: str = "transformers",
    aligner_checkpoint: Optional[str] = None,
    backend_kwargs: Optional[Dict[str, Any]] = None,
    aligner_kwargs: Optional[Dict[str, Any]] = None,
    preload_model: bool = True,
) -> Any:
    """
    创建 Gradio 应用

    Args:
        asr_checkpoint: ASR 模型路径或 HF repo id
        backend: 推理后端 (transformers/vllm)
        aligner_checkpoint: ForcedAligner 模型路径（可选）
        backend_kwargs: 后端参数（可选）
        aligner_kwargs: 对齐器参数（可选）
        preload_model: 是否在启动时预加载模型（默认: True）

    Returns:
        gr.Blocks 应用实例
    """
    # 合并参数
    final_backend_kwargs = {**default_backend_kwargs(backend), **(backend_kwargs or {})}
    final_backend_kwargs = coerce_special_types(final_backend_kwargs)

    final_aligner_kwargs = None
    if aligner_checkpoint:
        final_aligner_kwargs = {**default_aligner_kwargs(), **(aligner_kwargs or {})}
        final_aligner_kwargs = coerce_special_types(final_aligner_kwargs)

    # 创建 ModelManager（不加载模型）
    config = ModelConfig(
        asr_checkpoint=asr_checkpoint,
        backend=backend,
        aligner_checkpoint=aligner_checkpoint,
        backend_kwargs=final_backend_kwargs,
        aligner_kwargs=final_aligner_kwargs,
    )
    model_manager = ModelManager(config)

    # 预加载模型
    if preload_model:
        print(f"🚀 正在预加载模型: {asr_checkpoint}")
        model_manager.get_model()
        print(f"✅ 模型加载完成")

    # 构建UI
    demo = build_ui_layout(
        model_manager=model_manager,
        asr_ckpt=asr_checkpoint,
        backend=backend,
        aligner_ckpt=aligner_checkpoint,
    )

    # 在 Gradio 6.0+ 中，theme 和 css 需要存储为属性，在 launch() 时使用
    demo._theme = create_theme()
    demo._css = get_custom_css()

    return demo


def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="qwen-asr-webui",
        description="Qwen3-ASR WebUI - 模块化中文界面",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument(
        "--asr-checkpoint",
        required=True,
        help="ASR 模型路径或 HuggingFace repo id",
    )
    parser.add_argument(
        "--aligner-checkpoint",
        default=None,
        help="ForcedAligner 模型路径（可选，启用时间戳功能）",
    )
    parser.add_argument(
        "--backend",
        default="transformers",
        choices=["transformers", "vllm"],
        help="推理后端（默认: transformers）",
    )
    parser.add_argument(
        "--cuda-visible-devices",
        default="0",
        help="设置 CUDA_VISIBLE_DEVICES（默认: 0）",
    )
    parser.add_argument(
        "--backend-kwargs",
        default=None,
        help="后端参数（JSON格式）",
    )
    parser.add_argument(
        "--aligner-kwargs",
        default=None,
        help="对齐器参数（JSON格式）",
    )

    # Gradio 服务器参数
    parser.add_argument("--ip", default="0.0.0.0", help="服务器IP（默认: 0.0.0.0）")
    parser.add_argument("--port", type=int, default=8000, help="服务器端口（默认: 8000）")
    parser.add_argument("--share", action="store_true", help="创建公开分享链接")
    parser.add_argument("--concurrency", type=int, default=16, help="并发数（默认: 16）")

    # HTTPS 参数
    parser.add_argument("--ssl-certfile", default=None, help="SSL 证书文件路径")
    parser.add_argument("--ssl-keyfile", default=None, help="SSL 密钥文件路径")
    parser.add_argument("--ssl-verify", action="store_true", default=True, help="验证SSL证书")

    return parser


def launch_app(args: argparse.Namespace) -> int:
    """启动应用"""
    # 设置 CUDA 设备
    cuda_devices = (args.cuda_visible_devices or "").strip()
    if cuda_devices:
        os.environ["CUDA_VISIBLE_DEVICES"] = cuda_devices

    # 设置离线模式，避免 vLLM 尝试从 HuggingFace 获取模型信息
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"

    # 解析参数
    backend_kwargs = parse_json_dict(args.backend_kwargs, name="--backend-kwargs")
    aligner_kwargs = parse_json_dict(args.aligner_kwargs, name="--aligner-kwargs")

    # 将相对路径转换为绝对路径（vLLM 需要绝对路径）
    asr_checkpoint = args.asr_checkpoint
    if asr_checkpoint and not asr_checkpoint.startswith("/") and os.path.exists(asr_checkpoint):
        asr_checkpoint = os.path.abspath(asr_checkpoint)

    aligner_checkpoint = args.aligner_checkpoint
    if aligner_checkpoint and not aligner_checkpoint.startswith("/") and os.path.exists(aligner_checkpoint):
        aligner_checkpoint = os.path.abspath(aligner_checkpoint)

    # 创建应用
    demo = create_app(
        asr_checkpoint=asr_checkpoint,
        backend=args.backend,
        aligner_checkpoint=aligner_checkpoint,
        backend_kwargs=backend_kwargs,
        aligner_kwargs=aligner_kwargs,
    )

    # 启动参数
    launch_kwargs: Dict[str, Any] = dict(
        server_name=args.ip,
        server_port=args.port,
        share=args.share,
        ssl_verify=args.ssl_verify,
    )

    # 在 Gradio 6.0+ 中，theme 和 css 通过 launch() 传递
    if hasattr(demo, '_theme'):
        launch_kwargs['theme'] = demo._theme
    if hasattr(demo, '_css'):
        launch_kwargs['css'] = demo._css

    if args.ssl_certfile:
        launch_kwargs["ssl_certfile"] = args.ssl_certfile
    if args.ssl_keyfile:
        launch_kwargs["ssl_keyfile"] = args.ssl_keyfile

    # 启动服务
    demo.queue(default_concurrency_limit=args.concurrency).launch(**launch_kwargs)
    return 0


def main(argv=None) -> int:
    """主函数"""
    parser = build_parser()
    args = parser.parse_args(argv)
    return launch_app(args)


if __name__ == "__main__":
    raise SystemExit(main())
