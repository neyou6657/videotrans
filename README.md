# PyVideoTrans Hugging Face Spaces 部署

基于PyVideoTrans的Hugging Face Spaces部署版本，支持：
- 🤖 Whisper Large v3 语音识别
- 🌐 自定义翻译端点
- 🔊 Edge TTS 语音合成
- 🎬 完整视频处理流程

## 快速开始

### 1. 创建Hugging Face Space
1. 访问 [Hugging Face Spaces](https://huggingface.co/spaces)
2. 选择 "Create new Space"
3. 选择 SDK: `Docker`
4. 复制项目文件

### 2. 配置环境变量
在Space设置中添加：
```bash
WHISPER_MODEL=openai/whisper-large-v3
EDGE_TTS_VOICE=zh-CN-YunjianNeural
API_HOST=0.0.0.0
API_PORT=7860
```

### 3. 选择硬件
- **推荐**: `gpu-t4` (支持CUDA加速)
- **免费**: `cpu-basic` (速度较慢)

## 功能特性

✅ **语音识别**: Whisper Large v3，支持多语言
✅ **翻译服务**: 自定义API端点，兼容多种格式  
✅ **语音合成**: Edge TTS，多种音色选择
✅ **Web界面**: 直观易用的操作界面
✅ **API接口**: 完整的RESTful API
✅ **健康监控**: 实时状态检查

## API端点

| 端点 | 方法 | 功能 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/hf/whisper` | POST | 语音识别 |
| `/hf/translate` | POST | 文本翻译 |
| `/hf/tts` | POST | 语音合成 |
| `/hf/pipeline` | POST | 完整流程 |
| `/hf/status` | GET | 服务状态 |

## 使用示例

### Python调用
```python
import requests

# 语音识别
with open("audio.wav", "rb") as f:
    response = requests.post("https://your-space.hf.space/hf/whisper", 
                           files={"audio": f})
    result = response.json()
    print(result["data"]["text"])

# 翻译
response = requests.post("https://your-space.hf.space/hf/translate",
                        json={"text": "Hello", "source_lang": "en", "target_lang": "zh-cn"})
result = response.json()
print(result["data"]["translated_text"])

# 语音合成
response = requests.post("https://your-space.hf.space/hf/tts",
                        json={"text": "你好", "voice": "zh-CN-YunjianNeural"})
with open("output.mp3", "wb") as f:
    f.write(response.content)
```

### cURL调用
```bash
# 语音识别
curl -X POST https://your-space.hf.space/hf/whisper \
  -F "audio=@test.wav" \
  -F "source_language=auto"

# 翻译
curl -X POST https://your-space.hf.space/hf/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello","source_lang":"en","target_lang":"zh-cn"}'

# 语音合成
curl -X POST https://your-space.hf.space/hf/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello","voice":"en-US-AriaNeural"}' \
  --output output.mp3
```

## 本地开发

### Docker构建
```bash
docker build -t pyvideotrans .
docker run -p 7860:7860 pyvideotrans
```

### 直接运行
```bash
python start.py
```

## 配置说明

### 支持的Whisper模型
- `openai/whisper-large-v3` (推荐)
- `openai/whisper-medium`
- `openai/whisper-small`
- `openai/whisper-tiny`

### Edge TTS语音
- **中文**: `zh-CN-YunjianNeural`, `zh-CN-XiaoxiaoNeural`
- **英文**: `en-US-AriaNeural`, `en-US-GuyNeural`
- **其他**: `ja-JP-NanamiNeural`, `ko-KR-SunHiNeural`

### 自定义翻译API
支持多种翻译服务格式：
- Google Translate格式
- DeepL格式  
- Azure Translator格式
- 自定义API格式

## 性能限制
- 最大文件: 100MB
- 最大处理时间: 30分钟
- 并发请求: 最多3个
- 内存限制: 4GB

## 故障排除

### 构建失败
```bash
docker build --no-cache -t pyvideotrans .
```

### 内存不足
- 选择更大硬件配置
- 使用int8量化: `WHISPER_COMPUTE_TYPE=int8`
- 减少并发数

### 模型下载失败
手动下载模型：
```python
from huggingface_hub import snapshot_download
snapshot_download(repo_id="openai/whisper-large-v3", local_dir="./models")
```

## 技术架构

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Gradio UI     │────│   Flask API      │────│   Whisper Lv3   │
│   (Web界面)     │    │   (RESTful)      │    │   (语音识别)     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                    ┌──────────────────┐
                    │  Custom API      │
                    │  (翻译端点)       │
                    └──────────────────┘
                              │
                    ┌──────────────────┐
                    │   Edge TTS       │
                    │   (语音合成)      │
                    └──────────────────┘
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

---
**注意**: 本项目基于pyVideoTrans开发，专为Hugging Face Spaces优化。