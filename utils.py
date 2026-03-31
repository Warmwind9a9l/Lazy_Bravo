# utils.py - 公共工具函数
import sqlite3
import os
import logging
from threading import Lock
from contextlib import contextmanager
from functools import wraps
from flask import jsonify

import config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Photoshop 锁，防止并发调用
ps_lock = Lock()

def handle_errors(f):
    """统一错误处理装饰器"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except sqlite3.Error as e:
            logger.error(f"数据库错误: {str(e)}")
            return jsonify({"status": "error", "message": f"数据库错误: {str(e)}"}), 500
        except Exception as e:
            logger.error(f"未知错误: {str(e)}")
            return jsonify({"status": "error", "message": str(e)}), 500
    return wrapper

@contextmanager
def get_db_connection():
    """数据库连接上下文管理器"""
    conn = sqlite3.connect(config.DB_FILE, timeout=config.SQLITE_TIMEOUT)
    conn.execute('PRAGMA journal_mode=WAL;')
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def validate_project_data(data):
    """验证项目数据"""
    if not data.get('main_title') or len(data['main_title'].strip()) == 0:
        raise ValueError("项目主标题不能为空")
    if len(data.get('main_title', '')) > 200:
        raise ValueError("项目主标题过长")
    return True

def safe_path_join(base_path, user_path):
    """安全路径拼接，防止路径遍历"""
    full_path = os.path.abspath(os.path.join(base_path, user_path))
    if not full_path.startswith(os.path.abspath(base_path)):
        raise ValueError("非法路径")
    return full_path