#!/usr/bin/env python3
"""
Hugging Face Spaces 专用API
扩展原有的api.py功能，添加对自定义翻译端点和Whisper Large v3的优化支持
"""

import json
import os
import requests
import tempfile
import uuid
from pathlib import Path
from typing import Optional, Dict, Any

from flask import Flask, request, jsonify, send_file
from videotrans.configure import config
from videotrans.recognition import run as recognition_run
from videotrans.translator import run as translator_run
from videotrans.tts import run as tts_run
from videotrans.hf_config import setup_environment, get_processing_limits

# 设置HF Spaces环境
setup_environment()

# 创建Flask应用
app = Flask(__name__)

# 处理限制
limits = get_processing_limits()

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({
        "status": "healthy",
        "service": "PyVideoTrans HF Spaces",
        "version": "3.91"
    })

@app.route('/hf/whisper', methods=['POST'])
def hf_whisper_recognition():
    """
    使用Hugging Face Whisper Large v3进行语音识别
    """
    try:
        # 检查文件上传
        if 'audio' not in request.files:
            return jsonify({"code": 1, "msg": "No audio file provided"})
        
        audio_file = request.files['audio']
        if audio_file.filename == '':
            return jsonify({"code": 1, "msg": "No file selected"})
        
        # 检查文件大小
        audio_file.seek(0, 2)  # 移动到文件末尾
        file_size = audio_file.tell()
        audio_file.seek(0)  # 重置文件指针
        
        max_size_bytes = 100 * 1024 * 1024  # 100MB
        if file_size > max_size_bytes:
            return jsonify({"code": 1, "msg": "File size exceeds 100MB limit"})
        
        # 保存临时文件
        temp_dir = Path(tempfile.mkdtemp())
        audio_path = temp_dir / f"audio_{uuid.uuid4().hex[:8]}.wav"
        audio_file.save(str(audio_path))
        
        # 获取参数
        source_language = request.form.get('source_language', 'auto')
        model_name = os.environ.get('WHISPER_MODEL', 'openai/whisper-large-v3')
        
        # 执行语音识别
        result = recognition_run(
            split_type=0,
            detect_language=source_language,
            audio_file=str(audio_path),
            cache_folder=str(temp_dir),
            model_name=model_name,
            uuid=str(uuid.uuid4()),
            recogn_type=18,  # CUSTOM_API 类型
            is_cuda=False,
            subtitle_type=0,
            max_speakers=-1
        )
        
        if not result:
            return jsonify({"code": 1, "msg": "Recognition failed"})
        
        # 清理临时文件
        try:
            audio_path.unlink()
            temp_dir.rmdir()
        except:
            pass
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": {
                "text": " ".join([item.get('text', '') for item in result]),
                "segments": result,
                "language": source_language
            }
        })
        
    except Exception as e:
        return jsonify({"code": 1, "msg": f"Error: {str(e)}"})

@app.route('/hf/translate', methods=['POST'])
def hf_custom_translate():
    """
    使用自定义翻译端点进行翻译
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"code": 1, "msg": "No JSON data provided"})
        
        text = data.get('text', '')
        source_lang = data.get('source_lang', 'auto')
        target_lang = data.get('target_lang', 'en')
        translation_endpoint = data.get('translation_endpoint')
        
        if not text:
            return jsonify({"code": 1, "msg": "No text provided for translation"})
        
        # 如果没有提供翻译端点，使用默认的免费翻译服务
        if not translation_endpoint:
            translation_endpoint = os.environ.get('TRANSLATION_API_URL')
        
        if not translation_endpoint:
            return jsonify({"code": 1, "msg": "No translation endpoint provided"})
        
        # 调用自定义翻译API
        response = requests.post(
            translation_endpoint,
            json={
                "text": text,
                "source": source_lang,
                "target": target_lang
            },
            timeout=30
        )
        
        if response.status_code != 200:
            return jsonify({"code": 1, "msg": f"Translation API error: {response.status_code}"})
        
        translated_data = response.json()
        
        # 标准化翻译结果格式
        translated_text = translated_data.get('translated_text', '')
        if not translated_text:
            # 尝试其他可能的字段名
            for field in ['translation', 'result', 'text']:
                translated_text = translated_data.get(field, '')
                if translated_text:
                    break
        
        if not translated_text:
            return jsonify({"code": 1, "msg": "No translation result received"})
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": {
                "original_text": text,
                "translated_text": translated_text,
                "source_lang": source_lang,
                "target_lang": target_lang
            }
        })
        
    except Exception as e:
        return jsonify({"code": 1, "msg": f"Error: {str(e)}"})

@app.route('/hf/tts', methods=['POST'])
def hf_edge_tts():
    """
    使用Edge TTS进行语音合成
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"code": 1, "msg": "No JSON data provided"})
        
        text = data.get('text', '')
        voice = data.get('voice', os.environ.get('EDGE_TTS_VOICE', 'zh-CN-YunjianNeural'))
        output_format = data.get('output_format', 'mp3')
        
        if not text:
            return jsonify({"code": 1, "msg": "No text provided for TTS"})
        
        # 创建临时目录
        temp_dir = Path(tempfile.mkdtemp())
        output_path = temp_dir / f"tts_{uuid.uuid4().hex[:8]}.{output_format}"
        
        # 使用Edge TTS进行语音合成
        from edge_tts import Communicate
        
        communicate = Communicate(text, voice)
        communicate.save_sync(str(output_path))
        
        # 检查文件是否生成成功
        if not output_path.exists():
            return jsonify({"code": 1, "msg": "TTS generation failed"})
        
        # 返回文件
        return send_file(
            str(output_path),
            as_attachment=True,
            download_name=f"tts_{uuid.uuid4().hex[:8]}.{output_format}",
            mimetype=f'audio/{output_format}'
        )
        
    except Exception as e:
        return jsonify({"code": 1, "msg": f"Error: {str(e)}"})

@app.route('/hf/pipeline', methods=['POST'])
def hf_full_pipeline():
    """
    完整的语音识别->翻译->语音合成流程
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"code": 1, "msg": "No JSON data provided"})
        
        # 提取参数
        audio_url = data.get('audio_url')
        source_lang = data.get('source_lang', 'auto')
        target_lang = data.get('target_lang', 'en')
        translation_endpoint = data.get('translation_endpoint')
        voice = data.get('voice', os.environ.get('EDGE_TTS_VOICE', 'zh-CN-YunjianNeural'))
        
        if not audio_url:
            return jsonify({"code": 1, "msg": "No audio URL provided"})
        
        # 下载音频文件
        temp_dir = Path(tempfile.mkdtemp())
        audio_path = temp_dir / f"input_{uuid.uuid4().hex[:8]}.wav"
        
        try:
            audio_response = requests.get(audio_url, timeout=60)
            audio_response.raise_for_status()
            
            with open(audio_path, 'wb') as f:
                f.write(audio_response.content)
        except Exception as e:
            return jsonify({"code": 1, "msg": f"Failed to download audio: {str(e)}"})
        
        # 步骤1: 语音识别
        recognition_result = recognition_run(
            split_type=0,
            detect_language=source_lang,
            audio_file=str(audio_path),
            cache_folder=str(temp_dir),
            model_name=os.environ.get('WHISPER_MODEL', 'openai/whisper-large-v3'),
            uuid=str(uuid.uuid4()),
            recogn_type=18,  # CUSTOM_API
            is_cuda=False,
            subtitle_type=0,
            max_speakers=-1
        )
        
        if not recognition_result:
            return jsonify({"code": 1, "msg": "Speech recognition failed"})
        
        original_text = " ".join([item.get('text', '') for item in recognition_result])
        
        # 步骤2: 翻译
        if not translation_endpoint:
            translation_endpoint = os.environ.get('TRANSLATION_API_URL')
        
        if not translation_endpoint:
            return jsonify({"code": 1, "msg": "No translation endpoint provided"})
        
        try:
            translate_response = requests.post(
                translation_endpoint,
                json={
                    "text": original_text,
                    "source": source_lang,
                    "target": target_lang
                },
                timeout=30
            )
            translate_response.raise_for_status()
            translated_data = translate_response.json()
            translated_text = translated_data.get('translated_text', translated_data.get('translation', ''))
        except Exception as e:
            return jsonify({"code": 1, "msg": f"Translation failed: {str(e)}"})
        
        # 步骤3: 语音合成
        tts_path = temp_dir / f"tts_{uuid.uuid4().hex[:8]}.mp3"
        try:
            from edge_tts import Communicate
            communicate = Communicate(translated_text, voice)
            communicate.save_sync(str(tts_path))
        except Exception as e:
            return jsonify({"code": 1, "msg": f"TTS generation failed: {str(e)}"})
        
        # 清理输入文件
        try:
            audio_path.unlink()
        except:
            pass
        
        # 返回结果文件
        return send_file(
            str(tts_path),
            as_attachment=True,
            download_name=f"pipeline_{uuid.uuid4().hex[:8]}.mp3",
            mimetype='audio/mpeg'
        )
        
    except Exception as e:
        return jsonify({"code": 1, "msg": f"Pipeline error: {str(e)}"})

@app.route('/hf/status', methods=['GET'])
def hf_status():
    """获取服务状态和配置信息"""
    return jsonify({
        "status": "running",
        "service": "PyVideoTrans HF Spaces",
        "version": "3.91",
        "endpoints": {
            "/hf/whisper": "语音识别 (Whisper Large v3)",
            "/hf/translate": "自定义翻译",
            "/hf/tts": "Edge TTS语音合成", 
            "/hf/pipeline": "完整流程",
            "/health": "健康检查"
        },
        "config": {
            "whisper_model": os.environ.get('WHISPER_MODEL', 'openai/whisper-large-v3'),
            "edge_voice": os.environ.get('EDGE_TTS_VOICE', 'zh-CN-YunjianNeural'),
            "translation_endpoint": os.environ.get('TRANSLATION_API_URL', ''),
            "max_file_size": "100MB",
            "processing_limits": limits
        }
    })

if __name__ == '__main__':
    host = os.environ.get('API_HOST', '0.0.0.0')
    port = int(os.environ.get('API_PORT', '7860'))
    
    print(f"Starting PyVideoTrans HF Spaces API on {host}:{port}")
    print("Available endpoints:")
    print("  /hf/whisper    - Whisper Large v3语音识别")
    print("  /hf/translate  - 自定义翻译端点")
    print("  /hf/tts        - Edge TTS语音合成")
    print("  /hf/pipeline   - 完整流程")
    print("  /health        - 健康检查")
    print("  /hf/status     - 服务状态")
    
    app.run(host=host, port=port, debug=False)