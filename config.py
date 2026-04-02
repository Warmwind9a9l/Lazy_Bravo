import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# 项目根目录（存储所有项目文件）
ROOT_PATH = os.getenv('LAZY_BRAVO_ROOT_PATH', r"D:\AAA工作区\项目管理")

# 数据库路径（独立配置，默认放在项目根目录的 data 子目录）
DB_PATH = os.getenv('LAZY_BRAVO_DB_PATH', os.path.join(os.path.dirname(__file__), 'data'))
DB_FILE = os.path.join(DB_PATH, "creative_manager.db")
SQLITE_TIMEOUT = 20

# 服务端口
SERVER_PORT = int(os.getenv('LAZY_BRAVO_PORT', '5001'))

# PSD 模板路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PSD_TEMPLATE_PATH = os.getenv('LAZY_BRAVO_PSD_TEMPLATE', os.path.join(BASE_DIR, 'resources', '抖音封面竖.psd'))

# TTS 参考音频路径
TTS_REF_AUDIO = os.path.join(BASE_DIR, 'resources', '参考音色降噪.WAV')
TTS_REF_TEXT = "从摄像头定位到最后的拼接调校，每一个角度都经过反复校准。"

# ==================== AI 配置 ====================
AI_BACKEND = os.getenv('LAZY_BRAVO_AI_BACKEND', 'openai')  # dify | openai | ollama
AI_API_KEY = os.getenv('LAZY_BRAVO_AI_API_KEY', '')
AI_API_BASE = os.getenv('LAZY_BRAVO_AI_API_BASE', '')  # Dify/OpenAI 兼容端点
AI_MODEL = os.getenv('LAZY_BRAVO_AI_MODEL', 'gpt-4o-mini')

TEMPLATES = {
    "video": {
        "name": "视频项目",
        "folders": ["01_素材", "02_封面", "03_成品"],
        "tasks": ["封面制作", "脚本撰写", "文案配音", "素材拍摄", "后期剪辑", "平台发布"],
        "docs": ["脚本文案"]
    },
    "photo": {
        "name": "摄影项目",
        "folders": ["01_原片", "02_精修"],
        "tasks": ["客户沟通", "策划设计", "实地拍摄", "后期修图", "客户选片"],
        "docs": ["拍摄计划书"]
    }
}

DEFAULT_TAGS = ["抖音", "小红书", "车衣", "窗膜", "改装", "彩绘"]

# Dify API 配置
DIFY_API_KEY = os.getenv('DIFY_API_KEY', '')
DIFY_API_BASE_URL = os.getenv('DIFY_API_BASE_URL', 'https://api.dify.ai/v1')
DIFY_WORKFLOW_ID = os.getenv('DIFY_WORKFLOW_ID', '')  # 默认工作流 ID

def ensure_directories():
    Path(ROOT_PATH).mkdir(parents=True, exist_ok=True)
    Path(DB_PATH).mkdir(parents=True, exist_ok=True)

def save_config():
    """保存 ROOT_PATH 和 DB_PATH 到 .env 文件，保留其他配置"""
    env_path = os.path.join(os.path.dirname(__file__), '.env')

    # 读取现有配置
    existing_lines = []
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            existing_lines = f.readlines()

    # 更新或添加配置项
    new_lines = []
    root_updated = False
    db_updated = False

    for line in existing_lines:
        if line.startswith('LAZY_BRAVO_ROOT_PATH='):
            new_lines.append(f'LAZY_BRAVO_ROOT_PATH={ROOT_PATH}\n')
            root_updated = True
        elif line.startswith('LAZY_BRAVO_DB_PATH='):
            new_lines.append(f'LAZY_BRAVO_DB_PATH={DB_PATH}\n')
            db_updated = True
        else:
            new_lines.append(line)

    # 如果配置项不存在，添加到文件末尾
    if not root_updated:
        new_lines.append(f'LAZY_BRAVO_ROOT_PATH={ROOT_PATH}\n')
    if not db_updated:
        new_lines.append(f'LAZY_BRAVO_DB_PATH={DB_PATH}\n')

    # 写入文件
    with open(env_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)