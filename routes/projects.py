# routes/projects.py
from flask import Blueprint, request, jsonify, send_from_directory
import sqlite3
import os
import subprocess
import logging
from send2trash import send2trash

projects_bp = Blueprint('projects', __name__)
logger = logging.getLogger(__name__)

# 导入公共模块
import manager
from utils import get_db_connection, handle_errors, validate_project_data

# 静态资源路由
@projects_bp.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory(manager.ROOT_PATH, filename)

# 获取所有项目
@projects_bp.route('/api/projects')
@handle_errors
def get_projects():
    with get_db_connection() as conn:
        all_rows = conn.execute('SELECT * FROM projects ORDER BY created_at DESC').fetchall()

        projects = []
        for row in all_rows:
            p = dict(row)
            if p.get('created_at'):
                p['display_date'] = p['created_at'][:10]
            else:
                p['display_date'] = "未知日期"
            tag_rows = conn.execute('''
                SELECT t.name FROM tags t
                JOIN project_tag_link l ON t.id = l.tag_id
                WHERE l.project_id = ?
            ''', (p['id'],)).fetchall()
            p['tags'] = [r['name'] for r in tag_rows]
            tasks = conn.execute('SELECT * FROM tasks WHERE project_id = ?', (p['id'],)).fetchall()
            p['tasks'] = [dict(t) for t in tasks]
            files = conn.execute('SELECT * FROM files WHERE project_id = ?', (p['id'],)).fetchall()
            p['files'] = [dict(f) for f in files]
            projects.append(p)

        return jsonify(projects)

# 获取项目详情
@projects_bp.route('/api/projects/<int:project_id>')
@handle_errors
def get_project_detail(project_id):
    logger.info(f"收到项目详情请求，project_id={project_id}, type={type(project_id)}")
    with get_db_connection() as conn:
        project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
        if not project:
            logger.warning(f"项目不存在，project_id={project_id}")
            return jsonify({"error": "项目不存在"}), 404
        project = dict(project)

        scanned_files = []
        folder_path = project.get('folder_path')

        if folder_path and os.path.exists(folder_path):
            for root, dirs, filenames in os.walk(folder_path):
                for filename in filenames:
                    file_info = {
                        "id": filename,
                        "file_name": filename,
                        "file_path": os.path.join(root, filename)
                    }
                    scanned_files.append(file_info)

        txt_files = [f for f in scanned_files if f['file_name'].lower().endswith('.txt')]

        content = ""
        current_file_id = ""
        if txt_files:
            current_file_id = txt_files[0]['file_name']
            try:
                with open(txt_files[0]['file_path'], 'r', encoding='utf-8') as f:
                    content = f.read()
            except Exception as e:
                content = f"读取失败: {str(e)}"

        tasks = [dict(row) for row in conn.execute('SELECT * FROM tasks WHERE project_id = ?', (project_id,)).fetchall()]

        tag_rows = conn.execute('''
            SELECT t.id, t.name FROM tags t
            JOIN project_tag_link l ON t.id = l.tag_id
            WHERE l.project_id = ?
        ''', (project_id,)).fetchall()
        project['tag_ids'] = [r['id'] for r in tag_rows]
        project['tags'] = [r['name'] for r in tag_rows]

        return jsonify({
            "project": project,
            "tasks": tasks,
            "files": scanned_files,
            "txt_files": txt_files,
            "content": content,
            "current_file_id": current_file_id
        })

# 创建项目
@projects_bp.route('/api/projects/create', methods=['POST'])
@handle_errors
def create_project():
    data = request.json

    try:
        validate_project_data(data)
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400

    pid = manager.create_project(
        data['template'],
        data['main_title'],
        data['sub_title'],
        tag_ids=data.get('tag_ids', [])
    )

    if pid:
        return jsonify({"status": "success", "id": pid})
    return jsonify({"status": "error", "message": "创建失败"})

# 删除项目
@projects_bp.route('/api/projects/<int:project_id>/delete', methods=['DELETE'])
@handle_errors
def delete_project(project_id):
    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()

        if not project:
            return jsonify({"status": "error", "message": "项目不存在"}), 404

        path = project['folder_path']

        if path and os.path.exists(path):
            try:
                send2trash(os.path.abspath(path))
                logger.info(f"项目文件夹已移至回收站: {path}")
            except Exception as e:
                logger.error(f"无法移至回收站 (文件可能被占用): {e}")
                return jsonify({"status": "error", "message": "文件夹被占用，请先关闭相关程序后再删除"}), 403

        conn.execute('DELETE FROM projects WHERE id = ?', (project_id,))

        return jsonify({"status": "success"})

# 打开项目文件夹
@projects_bp.route('/api/projects/<int:project_id>/open_folder')
@handle_errors
def open_folder(project_id):
    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()

        if project and os.path.exists(project['folder_path']):
            abs_path = os.path.abspath(project['folder_path'])

            subprocess.run(['explorer', abs_path])

            try:
                folder_name = os.path.basename(abs_path)
                subprocess.run([
                    'powershell', '-Command',
                    f"$wshell = New-Object -ComObject WScript.Shell; $wshell.AppActivate('{folder_name}')"
                ])
            except:
                pass

            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": "文件夹不存在"}), 404