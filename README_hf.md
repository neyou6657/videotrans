# Hugging Face Spaces部署配置
# PyVideoTrans - 视频字幕翻译配音工具

这个Space提供了基于Docker的pyVideoTrans部署，集成了：
- Hugging Face Whisper Large v3进行语音识别
- 用户自定义翻译端点
- Edge TTS进行语音合成

## 功能特性

### 语音识别 (Speech-to-Text)
- **Whisper Large v3**: 运行在Hugging Face托管的推理端点上
- 支持多语言自动检测
- 高精度语音转文字

### 翻译 (Translation)
- **自定义翻译API**: 支持用户配置自己的翻译端点
- 兼容多种翻译服务格式
- 支持批量字幕翻译

### 语音合成 (Text-to-Speech)
- **Edge TTS**: 微软提供的免费TTS服务
- 支持多种语言和音色
- 高质量语音生成

## API接口

### 1. 语音识别接口 `/recogn`
```json
{
    "audio_file": "audio.wav",
    "source_language": "auto",
    "model_name": "openai/whisper-large-v3",
    "task": "transcribe"
}
```

### 2. 翻译接口 `/translate`
```json
{
    "text": "要翻译的文本",
    "source_lang": "zh-cn",
    "target_lang": "en",
    "translation_endpoint": "https://your-translation-api.com/translate"
}
```

### 3. 语音合成接口 `/tts`
```json
{
    "text": "要合成的文本",
    "voice": "zh-CN-YunjianNeural",
    "output_format": "mp3"
}
```

### 4. 完整流程接口 `/trans_video`
```json
{
    "video_file": "input.mp4",
    "source_language": "auto",
    "target_language": "en",
    "translation_endpoint": "https://your-translation-api.com/translate",
    "voice": "en-US-AriaNeural"
}
```

## 环境变量配置

在Hugging Face Spaces中设置以下环境变量：

```bash
# 翻译API配置（可选）
TRANSLATION_API_URL=https://your-translation-api.com/translate
TRANSLATION_API_KEY=your_api_key

# Edge TTS配置（可选）
EDGE_TTS_VOICE=zh-CN-YunjianNeural

# Whisper模型配置（可选）
WHISPER_MODEL=openai/whisper-large-v3
HF_TOKEN=your_huggingface_token
```

## 使用说明

### 本地开发
1. 克隆仓库
2. 构建Docker镜像：`docker build -t pyvideotrans .`
3. 运行容器：`docker run -p 7860:7860 pyvideotrans`

### Hugging Face Spaces部署
1. Fork这个Space
2. 在Settings中配置环境变量
3. 等待自动构建完成

### API调用示例

#### Python调用示例
```python
import requests

# 语音识别
audio_data = open("test.wav", "rb")
response = requests.post(
    "https://your-space.hf.space/recogn",
    files={"audio": audio_data}
)
result = response.json()

# 翻译
translation_response = requests.post(
    "https://your-space.hf.space/translate",
    json={
        "text": result["text"],
        "source_lang": "zh-cn", 
        "target_lang": "en",
        "translation_endpoint": "https://api.translate.com/translate"
    }
)

# 语音合成
tts_response = requests.post(
    "https://your-space.hf.space/tts",
    json={
        "text": translation_response["translated_text"],
        "voice": "en-US-AriaNeural",
        "output_format": "mp3"
    }
)
```

## 技术架构

- **前端**: Gradio Web界面
- **后端**: Flask API + Waitress WSGI服务器
- **语音识别**: Hugging Face Transformers (Whisper Large v3)
- **翻译**: 可配置的翻译API端点
- **语音合成**: Edge TTS
- **容器化**: Docker + Hugging Face Spaces

## 限制说明

- 文件大小限制：最大100MB
- 处理时间限制：最长30分钟
- 并发请求：最多3个同时处理

## 许可证

本项目遵循原始pyVideoTrans的许可证条款。

## 贡献

欢迎提交Issue和Pull Request来改进这个部署版本。