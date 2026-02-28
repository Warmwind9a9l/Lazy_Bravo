from flask import Flask, render_template, request, jsonify, send_from_directory
from modules.cover_generator import run as generate_ps_cover
import sqlite3
import manager 
import os
import subprocess

app = Flask(__name__)

# --- 数据库核心配置 ---

def get_db_connection():
    """建立连接并开启 WAL 模式，确保读写不冲突"""
    conn = sqlite3.connect(manager.DB_FILE, timeout=20)
    # 允许在读取时进行写入，大幅减少 "database is locked" 错误
    conn.execute('PRAGMA journal_mode=WAL;')
    conn.row_factory = sqlite3.Row
    return conn

# --- 静态资源映射 (关键：用于详情页预览本地素材) ---

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    """将本地 D:\MyCreativeProjects 映射为 web 路径"""
    return send_from_directory(manager.ROOT_PATH, filename)

# --- 核心路由 ---

@app.route('/')
def index():
    conn = get_db_connection()
    # 获取项目，并手动转换为字典以支持前端灵活调用
    all_rows = conn.execute('SELECT * FROM projects ORDER BY created_at DESC').fetchall()
    
    projects = []
    for row in all_rows:
        p = dict(row)
        # 获取关联任务
        tasks = conn.execute('SELECT * FROM tasks WHERE project_id = ?', (p['id'],)).fetchall()
        p['tasks'] = [dict(t) for t in tasks]
        # 获取关联文件
        files = conn.execute('SELECT * FROM files WHERE project_id = ?', (p['id'],)).fetchall()
        p['files'] = [dict(f) for f in files]
        projects.append(p)
        
    conn.close()
    return render_template('index.html', projects=projects)



@app.route('/project/<int:project_id>')
def project_detail(project_id):
    conn = get_db_connection()
    # 转换逻辑同前，确保 JSON 序列化不出错
    project = dict(conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone())
    tasks = [dict(r) for r in conn.execute('SELECT * FROM tasks WHERE project_id = ?', (project_id,)).fetchall()]
    files = [dict(r) for r in conn.execute('SELECT * FROM files WHERE project_id = ?', (project_id,)).fetchall()]
    
    # 尝试读取第一个文案文件的内容
    content = ""
    txt_file = next((f for f in files if f['file_name'].endswith('.txt')), None)
    if txt_file and os.path.exists(txt_file['file_path']):
        with open(txt_file['file_path'], 'r', encoding='utf-8') as f:
            content = f.read()
    
    conn.close()
    # 注意：这里我们返回 detail.html，但 detail.html 里将不再包含 <html> 和 <body>
    return render_template('detail.html', project=project, tasks=tasks, files=files, content=content)

@app.route('/api/save_content', methods=['POST'])
def save_content():
    """实时保存文案内容到本地文件"""
    data = request.json
    project_id = data.get('project_id')
    new_text = data.get('content')
    
    conn = get_db_connection()
    # 找到对应的文案文件路径
    f_info = conn.execute("SELECT file_path FROM files WHERE project_id = ? AND file_name LIKE '%文案%'", (project_id,)).fetchone()
    conn.close()
    
    if f_info and os.path.exists(f_info['file_path']):
        with open(f_info['file_path'], 'w', encoding='utf-8') as f:
            f.write(new_text)
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "未找到对应的文案文件"})

# --- 操作接口 ---

@app.route('/create', methods=['POST'])
def create():
    data = request.json
    manager.create_project(
        data['template'], 
        data['main_title'], 
        data.get('sub_title', "")
    )
    return jsonify({"status": "success"})

@app.route('/update_task', methods=['POST'])
def update_task():
    data = request.json
    conn = get_db_connection()
    try:
        # 更新任务状态
        conn.execute('UPDATE tasks SET is_completed = ? WHERE id = ?', 
                    (1 if data['completed'] else 0, data['id']))
        
        # 获取项目 ID 并同步更新项目总状态
        project_id_row = conn.execute('SELECT project_id FROM tasks WHERE id = ?', (data['id'],)).fetchone()
        pid = project_id_row['project_id']
        
        total = conn.execute('SELECT COUNT(*) FROM tasks WHERE project_id = ?', (pid,)).fetchone()[0]
        done = conn.execute('SELECT COUNT(*) FROM tasks WHERE project_id = ? AND is_completed = 1', (pid,)).fetchone()[0]
        
        new_status = 1 if (total > 0 and total == done) else 0
        conn.execute('UPDATE projects SET status = ? WHERE id = ?', (new_status, pid))
        
        conn.commit()
        return jsonify({"status": "success", "project_status": new_status})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        conn.close()

# --- 文件与目录交互 (Windows 增强) ---

@app.route('/open_folder/<int:project_id>')
def open_folder(project_id):
    conn = get_db_connection()
    project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()
    conn.close()
    
    if project and os.path.exists(project['folder_path']):
        abs_path = os.path.abspath(project['folder_path'])
        
        # 1. 打开资源管理器并选中（或直接打开）
        # 使用 explorer 命令比 os.startfile 更容易获得窗口焦点
        subprocess.Popen(f'explorer "{abs_path}"')
        
        # 2. PowerShell 强力置顶：通过文件夹名寻找窗口并激活
        try:
            folder_name = os.path.basename(abs_path)
            ps_cmd = f'powershell -Command "$wshell = New-Object -ComObject WScript.Shell; $wshell.AppActivate(\'{folder_name}\')"'
            subprocess.run(ps_cmd, shell=True)
        except:
            pass
            
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "文件夹不存在"}), 404

@app.route('/open_file/<int:file_id>')
def open_file(file_id):
    conn = get_db_connection()
    file_info = conn.execute('SELECT file_path FROM files WHERE id = ?', (file_id,)).fetchone()
    conn.close()
    
    if file_info and os.path.exists(file_info['file_path']):
        os.startfile(file_info['file_path'])
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "文件不存在"}), 404

# --- 未来功能预留接口 ---

@app.route('/api/add_task', methods=['POST'])
def add_task():
    data = request.json
    conn = get_db_connection()
    conn.execute('INSERT INTO tasks (project_id, task_name, is_completed) VALUES (?, ?, 0)', 
                 (data['project_id'], data['task_name']))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

@app.route('/api/run_auto', methods=['POST'])
def run_auto_task():
    params = request.json
    action_type = params.get('type')
    project_id = params.get('project_id')

    if action_type == 'ps_cover':
        conn = get_db_connection()
        # 从数据库查询项目详情
        project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
        conn.close()

        if not project:
            return jsonify({"status": "error", "message": "项目不存在"})

        try:
            # 构造封面脚本需要的参数
            # 对应 manager.py 中的 02_封面 和 03_成品
            info = {
                "车型": project['main_title'],
                "服务/角色": project['sub_title'] or "展示",
                "封面文件夹绝对路径": os.path.join(project['folder_path'], "02_封面"),
                "成品文件夹路径": os.path.join(project['folder_path'], "03_成品")
            }

            # 执行你提供的 cover_generator.py
            # 注意：需要确保 cover_generator.run() 接受参数，见下文
            generate_ps_cover(info) 

            return jsonify({"status": "success"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})

    return jsonify({"status": "error", "message": "未知指令"})


if __name__ == '__main__':
    # 确保根目录存在
    if not os.path.exists(manager.ROOT_PATH):
        os.makedirs(manager.ROOT_PATH)
    
    print(f"服务已启动: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)