# 使用Python 3.10作为基础镜像
FROM python:3.10-slim

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 设置工作目录
WORKDIR /home/engine/project

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    wget \
    curl \
    build-essential \
    libsndfile1 \
    libsndfile1-dev \
    portaudio19-dev \
    python3-pyaudio \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY pyproject.toml uv.lock ./

# 安装Python依赖
RUN pip install --upgrade pip setuptools wheel
RUN pip install uv
RUN uv pip install --system -r pyproject.toml

# 复制项目文件
COPY . .

# 创建必要的目录
RUN mkdir -p /home/engine/project/models \
    /home/engine/project/cache \
    /home/engine/project/apidata \
    /home/engine/project/logs

# 设置环境变量指向项目目录
ENV PYVIDEOTRANS_ROOT=/home/engine/project
ENV TRANSFORMERS_CACHE=/home/engine/project/models
ENV HF_HOME=/home/engine/project/models

# 暴露端口
EXPOSE 7860

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:7860/health || exit 1

# 启动命令
CMD ["python", "api.py"]