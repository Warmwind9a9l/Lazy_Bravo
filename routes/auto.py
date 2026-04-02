# routes/auto.py
from flask import Blueprint, request, jsonify
import os
import threading
import logging

auto_bp = Blueprint('auto', __name__)
logger = logging.getLogger(__name__)

from utils import get_db_connection, handle_errors, ps_lock
from modules.cover_generator import run as generate_ps_cover
import config

# TTS 任务状态存储
tts_tasks = {}  # {project_id: {"status": "processing/completed/failed", "result": {...}}}

# 生成封面
@auto_bp.route('/api/generate_cover', methods=['POST'])
@handle_errors
def generate_cover():
    params = request.json

    # 参数验证
    if not params:
        return jsonify({"status": "error", "message": "缺少请求体"}), 400

    project_id = params.get('project_id')
    if project_id is None:
        return jsonify({"status": "error", "message": "缺少项目 ID"}), 400

    with get_db_connection() as conn:
        project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()

    if not project:
        return jsonify({"status": "error", "message": "项目不存在"})

    info = {
        "车型": project['main_title'],
        "服务/角色": project['sub_title'] or "展示",
        "封面文件夹绝对路径": os.path.join(project['folder_path'], "02_封面"),
        "成品文件夹路径": os.path.join(project['folder_path'], "03_成品")
    }

    logger.info(f"尝试竞争锁...")
    with ps_lock:
        try:
            logger.info(f"线程 {project_id} 已锁定 PS 资源，准备执行...")
            generate_ps_cover(info)
            return jsonify({"status": "success"})
        except Exception as e:
            logger.error(f"任务执行中崩溃: {e}")
            return jsonify({"status": "error", "message": str(e)})

# 生成配音
@auto_bp.route('/api/generate_tts', methods=['POST'])
@handle_errors
def generate_tts():
    params = request.json

    # 参数验证
    if not params:
        return jsonify({"status": "error", "message": "缺少请求体"}), 400

    project_id = params.get('project_id')
    if project_id is None:
        return jsonify({"status": "error", "message": "缺少项目 ID"}), 400

    with get_db_connection() as conn:
        project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()

    if not project:
        return jsonify({"status": "error", "message": "项目不存在"})

    # 启动后台线程处理TTS生成
    thread = threading.Thread(target=generate_tts_async, args=(project_id,))
    thread.daemon = True
    thread.start()

    return jsonify({
        "status": "success",
        "message": "TTS 生成任务已启动，请稍后在项目文件夹的 01_素材 目录中查看结果"
    })

def generate_tts_async(project_id):
    """异步处理TTS生成"""
    tts_tasks[project_id] = {"status": "processing"}
    try:
        with get_db_connection() as conn:
            project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()

        if not project:
            tts_tasks[project_id] = {"status": "failed", "error": "项目不存在"}
            return

        # 从项目文件夹中找到文本文件
        text_file = None
        for root, dirs, files in os.walk(project['folder_path']):
            for file in files:
                if file.lower().endswith('.txt'):
                    text_file = os.path.join(root, file)
                    break
            if text_file:
                break

        if not text_file:
            logger.error(f"项目 {project_id} 中未找到文本文件")
            tts_tasks[project_id] = {"status": "failed", "error": "未找到文本文件"}
            return

        # 读取文件内容，只提取 content 字段用于 TTS
        import json
        with open(text_file, 'r', encoding='utf-8') as f:
            raw_content = f.read()

        try:
            data = json.loads(raw_content)
            tts_text = data.get('content', raw_content)
            # content 字段可能又是嵌套的 JSON，需要二次解析
            try:
                inner_data = json.loads(tts_text)
                tts_text = inner_data.get('content', tts_text)
            except json.JSONDecodeError:
                pass  # content 不是嵌套JSON，直接使用
        except json.JSONDecodeError:
            tts_text = raw_content  # 兼容纯文本格式

        from modules.qwen3tts import generate_voice
        tts_output = os.path.join(project['folder_path'], "01_素材", "audio.wav")
        result = generate_voice(
            text=tts_text,
            ref_audio=config.TTS_REF_AUDIO,  # 使用默认参考音频
            ref_text=config.TTS_REF_TEXT,    # 使用默认参考文本
            instruct="要有起伏",
            output_file=tts_output
        )

        tts_tasks[project_id] = {
            "status": "completed",
            "result": {
                "voice_duration": round(result['voice_duration'], 2),
                "generate_time": round(result['generate_time'], 2),
                "audio_path": tts_output
            }
        }
        logger.info(f"TTS 生成完成: 项目 {project_id}, 时长: {result['voice_duration']:.2f}秒, 生成时间: {result['generate_time']:.2f}秒")
    except Exception as e:
        logger.error(f"TTS 生成崩溃: {e}")
        tts_tasks[project_id] = {"status": "failed", "error": str(e)}

# 查询 TTS 任务状态
@auto_bp.route('/api/tts_status/<project_id>')
@handle_errors
def get_tts_status(project_id):
    task = tts_tasks.get(project_id)
    if not task:
        return jsonify({"status": "not_started"})
    return jsonify(task)