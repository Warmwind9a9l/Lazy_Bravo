import os
from pathlib import Path

ROOT_PATH = os.getenv('LAZY_BRAVO_ROOT_PATH', r"D:\AAA工作区\项目管理")
DB_FILE = os.path.join(ROOT_PATH, "creative_manager.db")
SQLITE_TIMEOUT = 20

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

def ensure_directories():
    Path(ROOT_PATH).mkdir(parents=True, exist_ok=True)
    Path(DB_FILE).parent.mkdir(parents=True, exist_ok=True)