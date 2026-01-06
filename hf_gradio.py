#!/usr/bin/env python3
"""
Gradio Web界面 - 专为Hugging Face Spaces设计
提供用户友好的界面来使用Whisper Large v3、自定义翻译和Edge TTS
"""

import gradio as gr
import os
import tempfile
import requests
import json
from pathlib import Path
import time

# 配置Gradio
CSS = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
}

.header {
    text-align: center;
    padding: 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 10px;
    margin-bottom: 20px;
}

.status-box {
    background: #f0f2f6;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 15px;
    margin: 10px 0;
}

.endpoint-info {
    background: #e3f2fd;
    border-left: 4px solid #2196f3;
    padding: 10px;
    margin: 10px 0;
}
"""

def check_health():
    """检查服务健康状态"""
    try:
        response = requests.get("http://localhost:7860/health", timeout=5)
        if response.status_code == 200:
            return "✅ 服务正常运行", "green"
        else:
            return "❌ 服务异常", "red"
    except:
        return "❌ 服务未启动", "red"

def whisper_recognize(audio_file, source_language, model_name):
    """Whisper语音识别"""
    if not audio_file:
        return "", "请上传音频文件"
    
    try:
        with open(audio_file, 'rb') as f:
            files = {'audio': f}
            data = {
                'source_language': source_language
            }
            response = requests.post(
                "http://localhost:7860/hf/whisper", 
                files=files, 
                data=data,
                timeout=300
            )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('code') == 0:
                return result['data']['text'], "识别成功"
            else:
                return "", f"识别失败: {result.get('msg', '未知错误')}"
        else:
            return "", f"请求失败: {response.status_code}"
    except Exception as e:
        return "", f"错误: {str(e)}"

def translate_text(text, source_lang, target_lang, translation_endpoint):
    """翻译文本"""
    if not text.strip():
        return "", "请输入要翻译的文本"
    
    try:
        data = {
            "text": text,
            "source_lang": source_lang,
            "target_lang": target_lang
        }
        if translation_endpoint:
            data["translation_endpoint"] = translation_endpoint
        
        response = requests.post(
            "http://localhost:7860/hf/translate",
            json=data,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('code') == 0:
                return result['data']['translated_text'], "翻译成功"
            else:
                return "", f"翻译失败: {result.get('msg', '未知错误')}"
        else:
            return "", f"请求失败: {response.status_code}"
    except Exception as e:
        return "", f"错误: {str(e)}"

def edge_tts_synthesize(text, voice, output_format):
    """Edge TTS语音合成"""
    if not text.strip():
        return None, "请输入要合成的文本"
    
    try:
        data = {
            "text": text,
            "voice": voice,
            "output_format": output_format
        }
        
        response = requests.post(
            "http://localhost:7860/hf/tts",
            json=data,
            timeout=60
        )
        
        if response.status_code == 200:
            # 保存音频文件
            temp_dir = Path(tempfile.mkdtemp())
            audio_path = temp_dir / f"tts_{int(time.time())}.{output_format}"
            
            with open(audio_path, 'wb') as f:
                f.write(response.content)
            
            return str(audio_path), "语音合成成功"
        else:
            return None, f"请求失败: {response.status_code}"
    except Exception as e:
        return None, f"错误: {str(e)}"

def full_pipeline(audio_url, source_lang, target_lang, translation_endpoint, voice):
    """完整流程：识别->翻译->合成"""
    if not audio_url:
        return None, "请输入音频URL"
    
    try:
        data = {
            "audio_url": audio_url,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "voice": voice
        }
        if translation_endpoint:
            data["translation_endpoint"] = translation_endpoint
        
        response = requests.post(
            "http://localhost:7860/hf/pipeline",
            json=data,
            timeout=600  # 10分钟超时
        )
        
        if response.status_code == 200:
            # 保存音频文件
            temp_dir = Path(tempfile.mkdtemp())
            audio_path = temp_dir / f"pipeline_{int(time.time())}.mp3"
            
            with open(audio_path, 'wb') as f:
                f.write(response.content)
            
            return str(audio_path), "完整流程处理成功"
        else:
            return None, f"请求失败: {response.status_code}"
    except Exception as e:
        return None, f"错误: {str(e)}"

# 创建Gradio界面
with gr.Blocks(css=CSS, title="PyVideoTrans HF Spaces") as demo:
    
    # 标题
    gr.HTML("""
    <div class="header">
        <h1>🎬 PyVideoTrans - 视频字幕翻译配音工具</h1>
        <p>基于Hugging Face Whisper Large v3 + 自定义翻译 + Edge TTS</p>
    </div>
    """)
    
    # 服务状态
    with gr.Row():
        status_display = gr.Textbox(label="服务状态", value="检查中...", interactive=False)
        status_color = gr.ColorPicker(label="状态颜色", value="#28a745", interactive=False)
    
    # 定期更新状态
    demo.load(fn=check_health, outputs=[status_display, status_color], every=30)
    
    # 主要功能标签页
    with gr.Tabs():
        
        # 标签页1: Whisper语音识别
        with gr.TabItem("🎤 语音识别 (Whisper Large v3)"):
            with gr.Row():
                with gr.Column():
                    audio_input = gr.Audio(label="上传音频文件", type="filepath")
                    source_language = gr.Dropdown(
                        choices=["auto", "zh-cn", "en", "ja", "ko", "fr", "de", "es", "ru"],
                        value="auto",
                        label="源语言"
                    )
                    model_name = gr.Textbox(
                        value="openai/whisper-large-v3",
                        label="模型名称",
                        info="可修改为其他Whisper模型"
                    )
                    recognize_btn = gr.Button("开始识别", variant="primary")
                
                with gr.Column():
                    recognized_text = gr.Textbox(
                        label="识别结果",
                        lines=10,
                        placeholder="识别结果将显示在这里..."
                    )
                    status_text = gr.Textbox(label="状态", interactive=False)
            
            recognize_btn.click(
                fn=whisper_recognize,
                inputs=[audio_input, source_language, model_name],
                outputs=[recognized_text, status_text]
            )
        
        # 标签页2: 翻译
        with gr.TabItem("🌐 文本翻译"):
            with gr.Row():
                with gr.Column():
                    source_lang_select = gr.Dropdown(
                        choices=["auto", "zh-cn", "en", "ja", "ko", "fr", "de", "es", "ru", "it", "pt"],
                        value="zh-cn",
                        label="源语言"
                    )
                    target_lang_select = gr.Dropdown(
                        choices=["en", "zh-cn", "ja", "ko", "fr", "de", "es", "ru", "it", "pt"],
                        value="en",
                        label="目标语言"
                    )
                    translation_endpoint = gr.Textbox(
                        label="自定义翻译端点 (可选)",
                        placeholder="https://your-translation-api.com/translate",
                        info="留空使用默认翻译服务"
                    )
                    text_input = gr.Textbox(
                        label="要翻译的文本",
                        lines=8,
                        placeholder="输入要翻译的文本..."
                    )
                    translate_btn = gr.Button("开始翻译", variant="primary")
                
                with gr.Column():
                    translated_text = gr.Textbox(
                        label="翻译结果",
                        lines=8,
                        placeholder="翻译结果将显示在这里..."
                    )
                    translate_status = gr.Textbox(label="状态", interactive=False)
            
            translate_btn.click(
                fn=translate_text,
                inputs=[text_input, source_lang_select, target_lang_select, translation_endpoint],
                outputs=[translated_text, translate_status]
            )
        
        # 标签页3: Edge TTS语音合成
        with gr.TabItem("🔊 语音合成 (Edge TTS)"):
            with gr.Row():
                with gr.Column():
                    tts_text = gr.Textbox(
                        label="要合成的文本",
                        lines=6,
                        placeholder="输入要转换为语音的文本..."
                    )
                    voice_select = gr.Dropdown(
                        choices=[
                            "zh-CN-YunjianNeural", "zh-CN-XiaoxiaoNeural", "zh-CN-XiaoyiNeural",
                            "en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural",
                            "ja-JP-NanamiNeural", "ko-KR-SunHiNeural"
                        ],
                        value="zh-CN-YunjianNeural",
                        label="语音角色"
                    )
                    output_format = gr.Dropdown(
                        choices=["mp3", "wav", "flac"],
                        value="mp3",
                        label="输出格式"
                    )
                    tts_btn = gr.Button("开始合成", variant="primary")
                
                with gr.Column():
                    audio_output = gr.Audio(label="生成的音频", type="filepath")
                    tts_status = gr.Textbox(label="状态", interactive=False)
            
            tts_btn.click(
                fn=edge_tts_synthesize,
                inputs=[tts_text, voice_select, output_format],
                outputs=[audio_output, tts_status]
            )
        
        # 标签页4: 完整流程
        with gr.TabItem("🚀 完整流程"):
            gr.HTML("""
            <div class="endpoint-info">
                <h4>完整流程说明</h4>
                <p>1. 输入音频URL → 2. 自动语音识别 → 3. 翻译文本 → 4. 语音合成</p>
                <p>支持音频格式：mp3, wav, m4a, flac等</p>
            </div>
            """)
            
            with gr.Row():
                with gr.Column():
                    pipeline_audio_url = gr.Textbox(
                        label="音频URL",
                        placeholder="https://example.com/audio.wav",
                        info="输入可访问的音频文件URL"
                    )
                    pipeline_source_lang = gr.Dropdown(
                        choices=["auto", "zh-cn", "en", "ja", "ko", "fr", "de", "es", "ru"],
                        value="auto",
                        label="源语言"
                    )
                    pipeline_target_lang = gr.Dropdown(
                        choices=["en", "zh-cn", "ja", "ko", "fr", "de", "es", "ru"],
                        value="en",
                        label="目标语言"
                    )
                    pipeline_voice = gr.Dropdown(
                        choices=["zh-CN-YunjianNeural", "en-US-AriaNeural", "ja-JP-NanamiNeural"],
                        value="en-US-AriaNeural",
                        label="配音角色"
                    )
                    pipeline_translate_endpoint = gr.Textbox(
                        label="自定义翻译端点 (可选)",
                        placeholder="https://your-translation-api.com/translate"
                    )
                    pipeline_btn = gr.Button("开始完整流程", variant="primary")
                
                with gr.Column():
                    pipeline_output = gr.Audio(label="最终音频", type="filepath")
                    pipeline_status = gr.Textbox(label="状态", interactive=False)
            
            pipeline_btn.click(
                fn=full_pipeline,
                inputs=[
                    pipeline_audio_url, pipeline_source_lang, pipeline_target_lang,
                    pipeline_translate_endpoint, pipeline_voice
                ],
                outputs=[pipeline_output, pipeline_status]
            )
        
        # 标签页5: API文档
        with gr.TabItem("📚 API文档"):
            gr.HTML("""
            <div class="endpoint-info">
                <h4>API端点说明</h4>
                
                <h5>1. 语音识别</h5>
                <p><code>POST /hf/whisper</code></p>
                <p>支持文件上传，格式：multipart/form-data</p>
                
                <h5>2. 文本翻译</h5>
                <p><code>POST /hf/translate</code></p>
                <p>支持自定义翻译端点</p>
                
                <h5>3. 语音合成</h5>
                <p><code>POST /hf/tts</code></p>
                <p>基于Edge TTS，支持多种语音</p>
                
                <h5>4. 完整流程</h5>
                <p><code>POST /hf/pipeline</code></p>
                <p>识别→翻译→合成的完整流程</p>
                
                <h5>5. 健康检查</h5>
                <p><code>GET /health</code></p>
                
                <h5>6. 服务状态</h5>
                <p><code>GET /hf/status</code></p>
            </div>
            """)
            
            # 显示当前配置
            with gr.Row():
                with gr.Column():
                    gr.Markdown("### 当前配置")
                    config_display = gr.JSON(
                        label="配置信息",
                        value={
                            "whisper_model": os.environ.get('WHISPER_MODEL', 'openai/whisper-large-v3'),
                            "edge_voice": os.environ.get('EDGE_TTS_VOICE', 'zh-CN-YunjianNeural'),
                            "translation_endpoint": os.environ.get('TRANSLATION_API_URL', '未配置'),
                            "max_file_size": "100MB"
                        }
                    )

# 启动界面
if __name__ == "__main__":
    # 在Hugging Face Spaces上自动设置
    server_name = "0.0.0.0"
    server_port = 7860
    
    print("启动 PyVideoTrans Gradio 界面...")
    print(f"访问地址: http://localhost:{server_port}")
    
    demo.launch(
        server_name=server_name,
        server_port=server_port,
        share=False,
        debug=False,
        show_error=True,
        quiet=False
    )