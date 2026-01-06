#!/usr/bin/env python3
"""
启动脚本 - 自动检测环境并选择合适的API服务
支持本地开发和Hugging Face Spaces部署
"""

import os
import sys
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def detect_environment():
    """检测运行环境"""
    # 检查是否在Hugging Face Spaces
    if os.environ.get('HF_SPACE') or os.environ.get('SPACE_ID'):
        return 'huggingface'
    
    # 检查是否为Docker环境
    if Path('/.dockerenv').exists():
        return 'docker'
    
    # 检查是否在CI/CD环境
    if os.environ.get('CI') or os.environ.get('GITHUB_ACTIONS'):
        return 'ci'
    
    return 'local'

def start_service():
    """启动相应的服务"""
    env = detect_environment()
    logger.info(f"检测到运行环境: {env}")
    
    if env == 'huggingface':
        logger.info("启动 Hugging Face Spaces 服务...")
        try:
            from hf_gradio import demo
            demo.queue(concurrency_count=3, max_size=10)
            demo.launch(
                server_name="0.0.0.0",
                server_port=7860,
                share=False,
                debug=False,
                show_error=True
            )
        except ImportError as e:
            logger.error(f"导入HF服务失败: {e}")
            logger.info("回退到标准API...")
            from hf_api import app
            app.run(host="0.0.0.0", port=7860, debug=False)
    
    elif env == 'docker':
        logger.info("启动 Docker 服务...")
        try:
            from hf_gradio import demo
            demo.queue(concurrency_count=2, max_size=5)
            demo.launch(
                server_name="0.0.0.0", 
                server_port=7860,
                share=False,
                debug=False,
                show_error=True
            )
        except ImportError:
            logger.info("启动标准API...")
            from hf_api import app
            app.run(host="0.0.0.0", port=7860, debug=False)
    
    else:
        logger.info("启动本地开发服务...")
        try:
            # 尝试启动HF版本
            from hf_gradio import demo
            demo.launch(
                server_name="127.0.0.1",
                server_port=7860,
                share=True,  # 本地开发时可以分享
                debug=True,
                show_error=True
            )
        except ImportError as e:
            logger.warning(f"HF服务导入失败: {e}")
            logger.info("启动原始API...")
            from api import app
            app.run(host="127.0.0.1", port=9011, debug=True)

def check_dependencies():
    """检查依赖"""
    required_packages = [
        'flask', 'gradio', 'edge-tts', 'transformers', 
        'torch', 'requests', 'huggingface_hub'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        logger.warning(f"缺少依赖包: {', '.join(missing)}")
        logger.info("尝试安装缺少的依赖...")
        import subprocess
        for pkg in missing:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
                logger.info(f"已安装: {pkg}")
            except subprocess.CalledProcessError:
                logger.error(f"安装失败: {pkg}")

def main():
    """主函数"""
    print("=" * 60)
    print("🎬 PyVideoTrans - 多环境启动器")
    print("=" * 60)
    
    # 检查依赖
    check_dependencies()
    
    # 设置环境变量
    os.environ.setdefault('PYVIDEOTRANS_ROOT', str(Path(__file__).parent))
    os.environ.setdefault('HF_HOME', str(Path(__file__).parent / 'models'))
    os.environ.setdefault('TRANSFORMERS_CACHE', str(Path(__file__).parent / 'models'))
    
    # 创建必要的目录
    for dir_name in ['models', 'cache', 'logs', 'apidata']:
        Path(os.environ['PYVIDEOTRANS_ROOT']) / dir_name
        Path(os.environ['PYVIDEOTRANS_ROOT'] + f'/{dir_name}').mkdir(exist_ok=True)
    
    # 启动服务
    try:
        start_service()
    except KeyboardInterrupt:
        logger.info("服务已停止")
    except Exception as e:
        logger.error(f"启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()