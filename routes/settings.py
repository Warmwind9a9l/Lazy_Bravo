# routes/settings.py
from flask import Blueprint, request, jsonify
import os
import logging

settings_bp = Blueprint('settings', __name__)
logger = logging.getLogger(__name__)

import config
from utils import handle_errors

# 获取当前配置
@settings_bp.route('/api/settings')
@handle_errors
def get_settings():
    return jsonify({
        "root_path": config.ROOT_PATH,
        "db_path": config.DB_PATH
    })

# 更新配置
@settings_bp.route('/api/settings', methods=['POST'])
@handle_errors
def update_settings():
    data = request.json

    new_root = data.get('root_path')
    new_db = data.get('db_path')

    if new_root:
        config.ROOT_PATH = new_root
    if new_db:
        config.DB_PATH = new_db
        config.DB_FILE = os.path.join(new_db, "creative_manager.db")

    # 保存到 .env 文件
    config.save_config()
    config.ensure_directories()

    logger.info(f"配置已更新: ROOT_PATH={config.ROOT_PATH}, DB_PATH={config.DB_PATH}")

    return jsonify({
        "status": "success",
        "root_path": config.ROOT_PATH,
        "db_path": config.DB_PATH
    })