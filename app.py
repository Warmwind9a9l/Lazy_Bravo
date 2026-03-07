from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from modules.cover_generator import run as generate_ps_cover
import sqlite3
import manager 
import config
import os
import subprocess
import logging
from threading import Lock
from send2trash import send2trash
from contextlib import contextmanager
from functools import wraps

app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type"]
    }
})
ps_lock = Lock()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def handle_errors(f):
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
    conn = sqlite3.connect(manager.DB_FILE, timeout=20)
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
    if not data.get('main_title') or len(data['main_title'].strip()) == 0:
        raise ValueError("项目主标题不能为空")
    if len(data.get('main_title', '')) > 200:
        raise ValueError("项目主标题过长")
    return True

def safe_path_join(base_path, user_path):
    full_path = os.path.abspath(os.path.join(base_path, user_path))
    if not full_path.startswith(os.path.abspath(base_path)):
        raise ValueError("非法路径")
    return full_path

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory(manager.ROOT_PATH, filename)

@app.route('/')
@handle_errors
def index():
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

@app.route('/media/<int:project_id>/get_cover')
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

@app.route('/project/<int:project_id>')
@handle_errors
def project_detail(project_id):
    with get_db_connection() as conn:
        project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
        if not project:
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

@app.route('/api/get_file_content')
@handle_errors
def get_file_content():
    project_id = request.args.get('project_id')
    filename = request.args.get('filename')
    
    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()
        
        if project and filename:
            full_path = safe_path_join(project['folder_path'], filename)
            if os.path.exists(full_path):
                with open(full_path, 'r', encoding='utf-8') as f:
                    return jsonify({"status": "success", "content": f.read()})
        return jsonify({"status": "error", "message": "文件不存在"}), 404

@app.route('/api/save_content', methods=['POST'])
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
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return jsonify({"status": "success"})
            except Exception as e:
                return jsonify({"status": "error", "message": str(e)}), 500
                
        return jsonify({"status": "error", "message": "未找到项目路径"}), 404

@app.route('/create', methods=['POST'])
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

@app.route('/update_task', methods=['POST'])
@handle_errors
def update_task():
    data = request.json
    with get_db_connection() as conn:
        conn.execute('UPDATE tasks SET is_completed = ? WHERE id = ?', 
                    (1 if data['completed'] else 0, data['id']))
        
        project_id_row = conn.execute('SELECT project_id FROM tasks WHERE id = ?', (data['id'],)).fetchone()
        pid = project_id_row['project_id']
        
        total = conn.execute('SELECT COUNT(*) FROM tasks WHERE project_id = ?', (pid,)).fetchone()[0]
        done = conn.execute('SELECT COUNT(*) FROM tasks WHERE project_id = ? AND is_completed = 1', (pid,)).fetchone()[0]
        
        new_status = 1 if (total > 0 and total == done) else 0
        conn.execute('UPDATE projects SET status = ? WHERE id = ?', (new_status, pid))
        
        return jsonify({"status": "success", "project_status": new_status})

@app.route('/open_folder/<int:project_id>')
@handle_errors
def open_folder(project_id):
    with get_db_connection() as conn:
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()
        
        if project and os.path.exists(project['folder_path']):
            abs_path = os.path.abspath(project['folder_path'])
            
            subprocess.Popen(f'explorer "{abs_path}"')
            
            try:
                folder_name = os.path.basename(abs_path)
                ps_cmd = f'powershell -Command "$wshell = New-Object -ComObject WScript.Shell; $wshell.AppActivate(\'{folder_name}\')"'
                subprocess.run(ps_cmd, shell=True)
            except:
                pass
                
            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": "文件夹不存在"}), 404

@app.route('/open_file/<int:file_id>')
@handle_errors
def open_file(file_id):
    with get_db_connection() as conn:
        file_info = conn.execute('SELECT file_path FROM files WHERE id = ?', (file_id,)).fetchone()
        
        if file_info and os.path.exists(file_info['file_path']):
            os.startfile(file_info['file_path'])
            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": "文件不存在"}), 404

@app.route('/api/delete_project/<int:project_id>', methods=['DELETE'])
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

@app.route('/api/tags/<int:tag_id>', methods=['DELETE'])
@handle_errors
def delete_tag(tag_id):
    with get_db_connection() as conn:
        conn.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
        return jsonify({"status": "success"})

@app.route('/api/run_auto', methods=['POST'])
@handle_errors
def run_auto_task():
    params = request.json
    action_type = params.get('type')
    project_id = params.get('project_id')

    if action_type == 'ps_cover':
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
            
@app.route('/api/tags', methods=['GET', 'POST', 'DELETE'])
@handle_errors
def handle_tags():
    with get_db_connection() as conn:
        if request.method == 'GET':
            tags = conn.execute('SELECT * FROM tags').fetchall()
            return jsonify([dict(t) for t in tags])
        
        if request.method == 'POST':
            name = request.json.get('name')
            conn.execute('INSERT OR IGNORE INTO tags (name) VALUES (?)', (name,))
            return jsonify({"status": "success"})

        if request.method == 'DELETE':
            tag_id = request.json.get('id')
            conn.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
            return jsonify({"status": "success"})
    
@app.route('/api/project/<int:pid>/add_tag', methods=['POST'])
@handle_errors
def link_tag(pid):
    tag_id = request.json.get('tag_id')
    with get_db_connection() as conn:
        conn.execute('INSERT OR IGNORE INTO project_tag_link (project_id, tag_id) VALUES (?, ?)', (pid, tag_id))
        return jsonify({"status": "success"})

@app.route('/api/project/<int:pid>/remove_tag', methods=['POST'])
@handle_errors
def unlink_tag(pid):
    tag_id = request.json.get('tag_id')
    with get_db_connection() as conn:
        conn.execute('DELETE FROM project_tag_link WHERE project_id = ? AND tag_id = ?', (pid, tag_id))
        return jsonify({"status": "success"})

if __name__ == '__main__':
    config.ensure_directories()
    manager.init_db()
    manager.init_tag_pool()
    
    logger.info(f"服务已启动: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, threaded=True)