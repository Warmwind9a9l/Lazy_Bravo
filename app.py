from flask import Flask, render_template, request, jsonify, send_from_directory # type: ignore
from modules.cover_generator import run as generate_ps_cover
import sqlite3
import manager 
import os
import subprocess
from threading import Lock  # <--- 添加这一行
from send2trash import send2trash  # 导入回收站库

app = Flask(__name__)
ps_lock = Lock()  # <--- 添加这一行，初始化线程锁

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
        if p.get('created_at'):
            # 取前10位，即 "2026-02-02"
            p['display_date'] = p['created_at'][:10]
        else:
            p['display_date'] = "未知日期"
        tag_rows = conn.execute('''
            SELECT t.name FROM tags t 
            JOIN project_tag_link l ON t.id = l.tag_id 
            WHERE l.project_id = ?
        ''', (p['id'],)).fetchall()
        p['tags'] = [r['name'] for r in tag_rows]
        # 获取关联任务
        tasks = conn.execute('SELECT * FROM tasks WHERE project_id = ?', (p['id'],)).fetchall()
        p['tasks'] = [dict(t) for t in tasks]
        # 获取关联文件
        files = conn.execute('SELECT * FROM files WHERE project_id = ?', (p['id'],)).fetchall()
        p['files'] = [dict(f) for f in files]
        projects.append(p)
        
    conn.close()
    return render_template('index.html', projects=projects)

# 增加一个路由，允许前端访问项目文件夹下的图片
@app.route('/media/<int:project_id>/get_cover')
def serve_project_cover(project_id):
    conn = get_db_connection()
    project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()
    conn.close()
    
    if not project or not project['folder_path']:
        return '', 204 

    # 1. 构造“03_成品”文件夹的绝对路径
    base_path = project['folder_path']
    target_dir = os.path.join(base_path, "03_成品")
    
    # 2. 检查该文件夹是否存在
    if not os.path.exists(target_dir):
        return '', 204

    target_file = None

    # 3. 仅在“03_成品”目录下检索
    # 如果确定封面就在该目录下，不含子目录，可以用 os.listdir 性能更好
    # 如果“03_成品”下还有子目录，则继续使用 os.walk
    for root, dirs, files in os.walk(target_dir):
        for f in files:
            # 逻辑：文件名包含“封面”且后缀匹配
            if "封面" in f and f.lower().endswith(('.jpg', '.png', '.jpeg')):
                target_file = f
                final_dir = root
                break
        if target_file: break

    # 4. 返回结果
    if target_file:
        return send_from_directory(final_dir, target_file)
    
    return '', 204



@app.route('/project/<int:project_id>')
def project_detail(project_id):
    conn = get_db_connection()
    # 1. 查询项目基本信息
    project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    if not project:
        conn.close()
        return "项目不存在", 404
    project = dict(project)

    # 2. 实时扫描物理文件夹 (关键步骤)
    scanned_files = []
    folder_path = project.get('folder_path')
    
    if folder_path and os.path.exists(folder_path):
        # 遍历项目文件夹及其子文件夹
        for root, dirs, filenames in os.walk(folder_path):
            for filename in filenames:
                # 构造文件信息字典，模拟数据库结构
                file_info = {
                    "id": filename,  # 物理读取时，暂时用文件名作为 ID
                    "file_name": filename,
                    "file_path": os.path.join(root, filename)
                }
                scanned_files.append(file_info)

    # 3. 筛选出 .txt 文件给 Tab 栏显示
    txt_files = [f for f in scanned_files if f['file_name'].lower().endswith('.txt')]

    # 4. 获取初始显示的第一个文件内容
    content = ""
    current_file_id = ""
    if txt_files:
        current_file_id = txt_files[0]['file_name'] # 使用文件名作为当前标识
        try:
            with open(txt_files[0]['file_path'], 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            content = f"读取失败: {str(e)}"

    # 5. 获取任务列表 (数据库中依然保留任务)
    tasks = [dict(row) for row in conn.execute('SELECT * FROM tasks WHERE project_id = ?', (project_id,)).fetchall()]
    conn.close()

    # 6. 返回页面，确保所有变量都定义了
    return render_template('detail.html', 
                            project=project, 
                            tasks=tasks, 
                            files=scanned_files,   # 解决 Undefined 报错的关键
                            txt_files=txt_files, 
                            content=content, 
                            current_file_id=current_file_id)

# 获取物理文件内容
@app.route('/api/get_file_content')
def get_file_content():
    project_id = request.args.get('project_id')
    filename = request.args.get('filename')
    
    conn = get_db_connection()
    project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()
    conn.close()
    
    if project and filename:
        full_path = os.path.join(project['folder_path'], filename)
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8') as f:
                return jsonify({"status": "success", "content": f.read()})
    return jsonify({"status": "error", "message": "文件不存在"}), 404

# 保存物理文件内容
@app.route('/api/save_content', methods=['POST'])
def save_content():
    data = request.json
    project_id = data.get('project_id')
    # 因为现在没有数据库 ID，这里的 file_id 其实是前端传过来的文件名
    filename = data.get('file_id') 
    content = data.get('content')

    if not project_id or not filename:
        return jsonify({"status": "error", "message": "缺少必要参数"}), 400

    conn = get_db_connection()
    project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()
    conn.close()

    if project and project['folder_path']:
        # 拼接物理路径
        full_path = os.path.join(project['folder_path'], filename)
        
        try:
            # 写入物理文件
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return jsonify({"status": "success"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
            
    return jsonify({"status": "error", "message": "未找到项目路径"}), 404
# --- 操作接口 ---

@app.route('/create', methods=['POST'])
def create_project():
    data = request.json
    # 直接交给 manager 一站式处理：创建文件夹、创建项目、绑定标签、创建任务、创建文档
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

@app.route('/api/delete_project/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    conn = get_db_connection()
    try:
        # 1. 查询项目获取文件夹路径
        project = conn.execute('SELECT folder_path FROM projects WHERE id = ?', (project_id,)).fetchone()
        
        if not project:
            return jsonify({"status": "error", "message": "项目不存在"}), 404

        path = project['folder_path']

        # 2. 移至回收站
        if path and os.path.exists(path):
            try:
                # 使用 send2trash 替代 shutil.rmtree
                send2trash(os.path.abspath(path)) 
                print(f"项目文件夹已移至回收站: {path}")
            except Exception as e:
                # 如果文件正在被 Photoshop 或资源管理器占用，会抛出异常
                print(f"无法移至回收站 (文件可能被占用): {e}")
                return jsonify({"status": "error", "message": "文件夹被占用，请先关闭相关程序后再删除"}), 403

        # 3. 删除数据库记录 (ON DELETE CASCADE 会自动清理任务和标签)
        conn.execute('DELETE FROM projects WHERE id = ?', (project_id,))
        conn.commit()
        
        return jsonify({"status": "success"})
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "message": str(e)})
    finally:
        conn.close()

@app.route('/api/tags/<int:tag_id>', methods=['DELETE'])
def delete_tag(tag_id):
    conn = get_db_connection()
    try:
        # 执行删除
        conn.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
        conn.commit()
        return jsonify({"status": "success"})
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "message": str(e)})
    finally:
        conn.close()
        
@app.route('/api/run_auto', methods=['POST'])
def run_auto_task():
    params = request.json
    action_type = params.get('type')
    project_id = params.get('project_id')

    if action_type == 'ps_cover':
        # 1. 先进行数据库查询（不需要锁，查询很快）
        conn = get_db_connection()
        project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
        conn.close()

        if not project:
            return jsonify({"status": "error", "message": "项目不存在"})

        # 2. 准备数据
        info = {
            "车型": project['main_title'],
            "服务/角色": project['sub_title'] or "展示",
            "封面文件夹绝对路径": os.path.join(project['folder_path'], "02_封面"),
            "成品文件夹路径": os.path.join(project['folder_path'], "03_成品")
        }

        # 3. 使用线程锁保护 Photoshop 操作 (关键修改)
        # 如果此时有另一个线程正在运行 PS，这个线程会在这里阻塞等待
        print("DEBUG: 尝试竞争锁...")
        with ps_lock:
            try:
                print(f"DEBUG: 线程 {project_id} 已锁定 PS 资源，准备执行...")
                generate_ps_cover(info) 
                return jsonify({"status": "success"})
            except Exception as e:
                print(f"DEBUG: 任务执行中崩溃: {e}")
                return jsonify({"status": "error", "message": str(e)})
            
@app.route('/api/tags', methods=['GET', 'POST', 'DELETE'])
def handle_tags():
    conn = get_db_connection()
    if request.method == 'GET':
        tags = conn.execute('SELECT * FROM tags').fetchall()
        return jsonify([dict(t) for t in tags])
    
    if request.method == 'POST':
        name = request.json.get('name')
        conn.execute('INSERT OR IGNORE INTO tags (name) VALUES (?)', (name,))
        conn.commit()
        return jsonify({"status": "success"})

    if request.method == 'DELETE':
        tag_id = request.json.get('id')
        conn.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
        conn.commit()
        return jsonify({"status": "success"})
    
@app.route('/api/project/<int:pid>/add_tag', methods=['POST'])
def link_tag(pid):
    tag_id = request.json.get('tag_id')
    conn = get_db_connection()
    try:
        # 使用 INSERT OR IGNORE 防止重复绑定导致的主键冲突
        conn.execute('INSERT OR IGNORE INTO project_tag_link (project_id, tag_id) VALUES (?, ?)', (pid, tag_id))
        conn.commit()
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        conn.close()

# 详情页专用：解除项目标签绑定
@app.route('/api/project/<int:pid>/remove_tag', methods=['POST'])
def unlink_tag(pid):
    tag_id = request.json.get('tag_id')
    conn = get_db_connection()
    conn.execute('DELETE FROM project_tag_link WHERE project_id = ? AND tag_id = ?', (pid, tag_id))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

if __name__ == '__main__':
    # 确保根目录存在
    if not os.path.exists(manager.ROOT_PATH):
        os.makedirs(manager.ROOT_PATH)
    
    print(f"服务已启动: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)