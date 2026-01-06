# PyVideoTrans Hugging Face Spaces 部署指南

## 🚀 快速部署

### 1. Fork Hugging Face Space
1. 访问 [Hugging Face Spaces](https://huggingface.co/spaces)
2. 点击 "Create new Space"
3. 选择 "Docker" SDK
4. 复制本项目文件到你的Space

### 2. 配置环境变量
在Space设置中添加以下环境变量：

```bash
# 必需配置
WHISPER_MODEL=openai/whisper-large-v3
EDGE_TTS_VOICE=zh-CN-YunjianNeural
API_HOST=0.0.0.0
API_PORT=7860

# 可选配置
TRANSLATION_API_URL=https://your-translation-api.com/translate
TRANSLATION_API_KEY=your_api_key
HF_TOKEN=your_huggingface_token
```

### 3. 选择硬件
推荐配置：
- **GPU版**: `gpu-t4` 或 `gpu-a10g` (支持CUDA加速)
- **CPU版**: `cpu-basic` (免费，但速度较慢)

### 4. 部署完成
Space会自动构建Docker镜像并启动服务。

## 📋 功能特性

### ✅ 支持的功能
- [x] Whisper Large v3 语音识别
- [x] 自定义翻译端点
- [x] Edge TTS 语音合成
- [x] 完整处理流程
- [x] Web界面操作
- [x] RESTful API
- [x] 健康监控

### 📊 性能限制
- 最大文件大小：100MB
- 最大处理时间：30分钟
- 并发请求：最多3个
- 内存限制：4GB

## 🔧 自定义配置

### 修改默认设置
编辑 `videotrans/hf_config.py` 文件：

```python
# 修改默认Whisper模型
WHISPER_MODEL = "openai/whisper-large-v3"  # 或其他模型

# 修改默认语音
EDGE_TTS_VOICE = "zh-CN-YunjianNeural"

# 修改处理限制
PROCESSING_LIMITS = {
    "max_concurrent_tasks": 3,
    "max_video_duration": 3600,  # 1小时
    "timeout": 1800,  # 30分钟
}
```

### 支持的翻译API格式
自定义翻译端点需要支持以下格式：

```json
POST /translate
{
    "text": "要翻译的文本",
    "source": "源语言代码",
    "target": "目标语言代码"
}
```

响应格式：
```json
{
    "translated_text": "翻译结果",
    "source_lang": "zh-cn",
    "target_lang": "en"
}
```

## 🛠️ 本地开发

### Docker构建
```bash
# 构建镜像
docker build -t pyvideotrans .

# 运行容器
docker run -p 7860:7860 -e WHISPER_MODEL=openai/whisper-large-v3 pyvideotrans
```

### 直接运行
```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python start.py
```

## 📚 API使用示例

### Python客户端
```python
import requests
import json

BASE_URL = "https://your-space.hf.space"

# 1. 健康检查
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# 2. 语音识别
with open("audio.wav", "rb") as f:
    response = requests.post(
        f"{BASE_URL}/hf/whisper",
        files={"audio": f},
        data={"source_language": "auto"}
    )
result = response.json()
print("识别结果:", result["data"]["text"])

# 3. 文本翻译
response = requests.post(
    f"{BASE_URL}/hf/translate",
    json={
        "text": "你好，世界！",
        "source_lang": "zh-cn",
        "target_lang": "en"
    }
)
result = response.json()
print("翻译结果:", result["data"]["translated_text"])

# 4. 语音合成
response = requests.post(
    f"{BASE_URL}/hf/tts",
    json={
        "text": "Hello, world!",
        "voice": "en-US-AriaNeural",
        "output_format": "mp3"
    }
)
with open("output.mp3", "wb") as f:
    f.write(response.content)

# 5. 完整流程
response = requests.post(
    f"{BASE_URL}/hf/pipeline",
    json={
        "audio_url": "https://example.com/input.wav",
        "source_lang": "auto",
        "target_lang": "en",
        "voice": "en-US-AriaNeural"
    }
)
with open("output.mp3", "wb") as f:
    f.write(response.content)
```

### cURL命令
```bash
# 健康检查
curl https://your-space.hf.space/health

# 语音识别
curl -X POST https://your-space.hf.space/hf/whisper \
  -F "audio=@test.wav" \
  -F "source_language=auto"

# 文本翻译
curl -X POST https://your-space.hf.space/hf/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello","source_lang":"en","target_lang":"zh-cn"}'

# 语音合成
curl -X POST https://your-space.hf.space/hf/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello","voice":"en-US-AriaNeural"}' \
  --output output.mp3
```

## 🎯 支持的模型和语音

### Whisper模型
- `openai/whisper-large-v3` (推荐)
- `openai/whisper-medium`
- `openai/whisper-small`
- `openai/whisper-tiny`

### Edge TTS语音
#### 中文
- `zh-CN-YunjianNeural` (云健)
- `zh-CN-XiaoxiaoNeural` (晓晓)
- `zh-CN-XiaoyiNeural` (晓伊)

#### 英文
- `en-US-AriaNeural` (Aria)
- `en-US-GuyNeural` (Guy)
- `en-US-JennyNeural` (Jenny)

#### 其他语言
- `ja-JP-NanamiNeural` (日语)
- `ko-KR-SunHiNeural` (韩语)
- `fr-FR-DeniseNeural` (法语)
- `de-DE-KatjaNeural` (德语)

## 🔍 故障排除

### 常见问题

#### 1. 构建失败
```bash
# 检查Dockerfile语法
docker build --no-cache -t pyvideotrans .

# 检查依赖版本
pip freeze | grep -E "(torch|transformers|gradio)"
```

#### 2. 内存不足
- 选择更大的硬件配置
- 减少并发任务数量
- 使用int8量化模式

#### 3. 模型下载失败
```bash
# 手动下载模型
from huggingface_hub import snapshot_download
snapshot_download(
    repo_id="openai/whisper-large-v3",
    local_dir="./models"
)
```

#### 4. 翻译API错误
- 检查API端点URL格式
- 验证API密钥
- 查看响应格式是否匹配

### 调试模式
```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 性能优化

### GPU加速
```yaml
# huggingface.yaml
hardware: gpu-t4
variables:
  WHISPER_DEVICE: "cuda"
  WHISPER_COMPUTE_TYPE: "float16"
```

### 内存优化
```python
# 使用较小的模型
WHISPER_MODEL = "openai/whisper-small"

# 启用量化
WHISPER_COMPUTE_TYPE = "int8"
```

### 批处理
```python
# 启用批处理模式
batch_size = 4
concurrency_count = 3
```

## 🤝 贡献指南

1. Fork本项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 📄 许可证

本项目遵循MIT许可证。

## 📞 支持

如有问题，请在GitHub上创建Issue或联系维护者。