# routes/files.py
from flask import Blueprint, request, jsonify, send_from_directory
import os
import json
import logging

files_bp = Blueprint('files', __name__)
logger = logging.getLogger(__name__)

from utils import get_db_connection, handle_errors, safe_path_join

# 获取文件内容
@files_bp.route('/api/get_file_content')
@handle_errors
def get_file_content():
    project_id = request.args.get('project_id')
    filename = request.args.get('filename')

    # 参数验证
    if not project_id:
        return jsonify({"status": "error", "message": "缺少项目 ID"}), 400
    if not filename:
        return jsonify({"status": "error", "message": "缺少文件名"}), 400

    # 验证文件名后缀（只允许文本文件）
    if not filename.lower().endswith('.txt'):
        return jsonify({"status": "error", "message": "只支持读取文本文件"}), 400

    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()

        if not project:
            return jsonify({"status": "error", "message": "项目不存在"}), 404

        if project and filename:
            # 如果 filename 已经有 .txt 后缀，不再添加
            if filename.lower().endswith('.txt'):
                full_path = safe_path_join(project['folder_path'], filename)
            else:
                full_path = safe_path_join(project['folder_path'], filename + '.txt')
            if os.path.exists(full_path):
                with open(full_path, 'r', encoding='utf-8') as f:
                    raw_content = f.read()

                # 尝试解析 JSON 格式
                try:
                    data = json.loads(raw_content)
                    # 如果是 JSON 格式，返回结构化数据
                    return jsonify({
                        "status": "success",
                        "content": data.get('content', ''),
                        "douyin_title": data.get('douyin_title', ''),
                        "douyin_tags": data.get('douyin_tags', ''),
                        "format": "json"
                    })
                except json.JSONDecodeError:
                    # 不是 JSON，返回纯文本
                    return jsonify({
                        "status": "success",
                        "content": raw_content,
                        "douyin_title": "",
                        "douyin_tags": "",
                        "format": "text"
                    })
        return jsonify({"status": "error", "message": "文件不存在"}), 404

# 保存文件内容
@files_bp.route('/api/save_content', methods=['POST'])
@handle_errors
def save_content():
    data = request.json
    project_id = data.get('project_id')
    filename = data.get('file_id')
    content = data.get('content')

    if not project_id or not filename:
        return jsonify({"status": "error", "message": "缺少必要参数"}), 400

    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()

        if project and project['folder_path']:
            full_path = safe_path_join(project['folder_path'], filename)

            try:
                # 读取现有文件内容（如果存在）
                existing_data = {}
                if os.path.exists(full_path):
                    with open(full_path, 'r', encoding='utf-8') as f:
                        raw_content = f.read()
                    try:
                        existing_data = json.loads(raw_content)
                    except json.JSONDecodeError:
                        # 原文件不是 JSON，将原内容作为 content
                        existing_data = {'content': raw_content}

                # 合并内容：保留 douyin_title 和 douyin_tags，更新 content
                existing_data['content'] = content

                # 写入文件（JSON 格式）
                with open(full_path, 'w', encoding='utf-8') as f:
                    json.dump(existing_data, f, ensure_ascii=False, indent=2)

                return jsonify({"status": "success"})
            except Exception as e:
                return jsonify({"status": "error", "message": str(e)}), 500

        return jsonify({"status": "error", "message": "未找到项目路径"}), 404

# 获取项目封面
@files_bp.route('/media/<int:project_id>/get_cover')
@handle_errors
def serve_project_cover(project_id):
    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()

        if not project or not project['folder_path']:
            return '', 204

        base_path = project['folder_path']
        target_dir = os.path.join(base_path, "03_成品")

        if not os.path.exists(target_dir):
            return '', 204

        target_file = None

        for root, dirs, files in os.walk(target_dir):
            for f in files:
                if "封面" in f and f.lower().endswith(('.jpg', '.png', '.jpeg')):
                    target_file = f
                    final_dir = root
                    break
            if target_file: break

        if target_file:
            return send_from_directory(final_dir, target_file)

        return '', 204

# 打开文件
@files_bp.route('/api/files/<int:file_id>/open')
@handle_errors
def open_file(file_id):
    with get_db_connection() as conn:
        file_info = conn.execute('SELECT file_path FROM files WHERE id = ?', (file_id,)).fetchone()

        if file_info and os.path.exists(file_info['file_path']):
            os.startfile(file_info['file_path'])
            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": "文件不存在"}), 404

# 获取项目音频
@files_bp.route('/media/<int:project_id>/get_audio')
@handle_errors
def serve_project_audio(project_id):
    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()

    if not project or not project['folder_path']:
        return jsonify({"status": "error", "message": "项目不存在"}), 404

    audio_path = os.path.join(project['folder_path'], "01_素材", "audio.wav")

    if not os.path.exists(audio_path):
        return jsonify({"status": "error", "message": "音频文件不存在"}), 404

    return send_from_directory(os.path.dirname(audio_path), os.path.basename(audio_path))