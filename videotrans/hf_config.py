#!/usr/bin/env python3
"""
Hugging Face Spaces部署配置
支持Whisper Large v3、自定义翻译端点和Edge TTS
"""

import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# HF Spaces配置
HF_SPACE_CONFIG = {
    "title": "PyVideoTrans - 视频字幕翻译配音工具",
    "sdk": "docker",
    "sdk_version": "3.0.2",
    "hardware": "cpu-basic",  # 或 "gpu-t4", "gpu-a10g" 等
    "language": ["zh", "en"],
    "tags": ["video", "translation", "tts", "whisper", "speech"],
    "licence": "mit",
    "emoji": "🎬",
    "call_id": "gradio",
}

# 环境变量配置
ENV_VARS = {
    # 翻译API配置
    "TRANSLATION_API_URL": "",
    "TRANSLATION_API_KEY": "",
    "TRANSLATION_API_MODEL": "",
    
    # Edge TTS配置  
    "EDGE_TTS_VOICE": "zh-CN-YunjianNeural",
    "EDGE_TTS_RATE": "+0%",
    "EDGE_TTS_VOLUME": "+0%",
    "EDGE_TTS_PITCH": "+0Hz",
    
    # Whisper模型配置
    "WHISPER_MODEL": "openai/whisper-large-v3",
    "WHISPER_DEVICE": "cpu",  # cpu或cuda
    "WHISPER_COMPUTE_TYPE": "int8",  # int8, float16, float32
    
    # API配置
    "API_HOST": "0.0.0.0",
    "API_PORT": "7860",
    "MAX_FILE_SIZE": "100MB",
    "MAX_PROCESSING_TIME": "1800",  # 30分钟
    
    # Hugging Face配置
    "HF_TOKEN": "",
    "HF_HOME": "/home/engine/project/models",
    "TRANSFORMERS_CACHE": "/home/engine/project/models",
}

# 文件上传配置
UPLOAD_CONFIG = {
    "max_file_size": "100MB",
    "allowed_extensions": [".mp4", ".avi", ".mov", ".mkv", ".mp3", ".wav", ".m4a", ".flac", ".srt", ".vtt"],
    "temp_dir": "/tmp/videotrans_uploads",
}

# 处理限制
PROCESSING_LIMITS = {
    "max_concurrent_tasks": 3,
    "max_video_duration": 3600,  # 1小时
    "max_audio_duration": 3600,  # 1小时
    "memory_limit": "4GB",
    "timeout": 1800,  # 30秒
}

def get_hf_space_config() -> Dict[str, Any]:
    """获取Hugging Face Spaces配置"""
    return HF_SPACE_CONFIG.copy()

def get_env_vars() -> Dict[str, str]:
    """获取环境变量配置"""
    return ENV_VARS.copy()

def get_upload_config() -> Dict[str, Any]:
    """获取文件上传配置"""
    config = UPLOAD_CONFIG.copy()
    # 创建临时目录
    Path(config["temp_dir"]).mkdir(parents=True, exist_ok=True)
    return config

def get_processing_limits() -> Dict[str, Any]:
    """获取处理限制配置"""
    return PROCESSING_LIMITS.copy()

def setup_environment():
    """设置环境变量"""
    for key, default_value in ENV_VARS.items():
        if key not in os.environ:
            os.environ[key] = default_value
    
    # 设置模型缓存目录
    cache_dir = os.environ.get("HF_HOME", "/home/engine/project/models")
    Path(cache_dir).mkdir(parents=True, exist_ok=True)
    
    logger.info("Hugging Face Spaces环境配置完成")

if __name__ == "__main__":
    setup_environment()
    print("HF Spaces配置:")
    print(f"配置: {get_hf_space_config()}")
    print(f"环境变量: {get_env_vars()}")
    print(f"上传配置: {get_upload_config()}")
    print(f"处理限制: {get_processing_limits()}")