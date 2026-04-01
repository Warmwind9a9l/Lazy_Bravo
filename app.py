from flask import Flask, jsonify
from flask_cors import CORS
import logging
import threading
import os

from utils import get_db_connection, handle_errors, validate_project_data, safe_path_join, ps_lock, logger
import manager
import config

# 配置日志文件
log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'server.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()  # 同时输出到控制台
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174", "http://localhost:5175", "http://127.0.0.1:5175"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type"]
    }
})

# ==================== 注册蓝图 ====================
from routes import register_blueprints
register_blueprints(app)

# ==================== 启动入口 ====================
def preload_tts_model():
    """异步预加载 TTS 模型"""
    try:
        from modules.qwen3tts import preload_model
        preload_model()
    except ImportError as e:
        logger.warning(f"TTS 模块未安装，跳过预加载: {e}")
    except Exception as e:
        logger.error(f"TTS 预加载失败: {e}")

if __name__ == '__main__':
    config.ensure_directories()
    manager.init_db()
    manager.init_tag_pool()

    # 异步预加载 TTS 模型（避免阻塞启动）
    threading.Thread(target=preload_tts_model, daemon=True).start()
    logger.info("TTS 模型预加载任务已启动（后台运行）")

    port = config.SERVER_PORT
    logger.info(f"服务已启动: http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, threaded=True, debug=True)