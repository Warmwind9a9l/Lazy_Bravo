import os
import sqlite3
import datetime
import sys
import io
import re
import config

# --- 1. 环境与编码优化 ---
# 解决 Windows 终端在显示 Emoji 或中文字符时的叠词/乱码问题
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# --- 核心变量引用 ---
ROOT_PATH = config.ROOT_PATH
DB_FILE = config.DB_FILE
TEMPLATES = config.TEMPLATES
# --- 3. 工具函数 ---

def clean_filename(text):
    """过滤Windows文件名非法字符，防止创建文件夹失败"""
    if not text:
        return ""
    return re.sub(r'[\\/:*?"<>|]', '_', text)

def init_db():
    """初始化数据库架构并优化性能"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 开启 WAL 模式：允许在读取的同时进行写入，大幅减少 "database is locked" 错误
    cursor.execute('PRAGMA journal_mode=WAL;')
    
    # 1. 项目表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        main_title TEXT NOT NULL,
        sub_title TEXT,
        type TEXT NOT NULL,
        folder_path TEXT,
        status INTEGER DEFAULT 0,  -- 0: 进行中, 1: 已完成
        created_at TEXT
    )
    ''')
    
    # 2. 任务表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER,
        task_name TEXT,
        is_completed INTEGER DEFAULT 0,
        FOREIGN KEY (project_id) REFERENCES projects (id)
    )
    ''')
    # 为 project_id 创建索引，保证任务表在数据量大时依然查询飞快
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_tasks_project_id ON tasks (project_id);')

    # 3. 文件表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER,
        file_name TEXT,
        file_path TEXT,
        created_at TEXT,
        FOREIGN KEY (project_id) REFERENCES projects (id)
    )
    ''')
    
    # 4. 标签表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    ''')
    
    # 5. 项目-标签关联表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS project_tag_link (
    project_id INTEGER,
    tag_id INTEGER,
    PRIMARY KEY (project_id, tag_id),
    FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags (id) ON DELETE CASCADE
    )
    ''')
    
    
    
    conn.commit()
    conn.close()
    print("✅ 数据库初始化成功 (已启用WAL模式与索引)")

def init_tag_pool():
    conn = sqlite3.connect(DB_FILE)
    # 插入预设标签，INSERT OR IGNORE 防止重复插入
    for tag in config.DEFAULT_TAGS:
        conn.execute('INSERT OR IGNORE INTO tags (name) VALUES (?)', (tag,))
    conn.commit()
    conn.close()
    print("✅ 标签池初始化成功")

# --- 4. 核心创建函数 ---

def create_project(template_key, main_title, sub_title="", tag_ids=None):
    """
    创建项目逻辑：
    - 路径：ROOT_PATH \ 年 \ 月 \ 月日_主标题_副标题
    - 数据库：分别写入项目、任务、文件表
    """
    if template_key not in TEMPLATES:
        print(f"❌ 找不到模板: {template_key}")
        return

    temp = TEMPLATES[template_key]
    now = datetime.datetime.now()
    
    # 清理非法字符
    safe_main = clean_filename(main_title)
    safe_sub = clean_filename(sub_title)
    
    # 构造年/月多级路径
    year_folder = now.strftime("%Y") 
    month_folder = now.strftime("%m")
    day_prefix = now.strftime("%m%d")
    
    clean_sub_str = f"_{safe_sub}" if safe_sub else ""
    project_folder_name = f"{day_prefix}_{safe_main}{clean_sub_str}"
    
    # 最终物理路径
    full_path = os.path.join(ROOT_PATH, year_folder, month_folder, project_folder_name)

    # 1. 创建物理目录
    try:
        if not os.path.exists(full_path):
            os.makedirs(full_path)
            for sub in temp['folders']:
                os.makedirs(os.path.join(full_path, sub))
            print(f"目录已建立: {full_path}")
        else:
            print(f"目录已存在，将在原目录生成数据: {full_path}")
    except Exception as e:
        print(f"❌ 文件夹创建失败: {e}")
        return

    # 2. 数据库写入 (带 timeout 防锁)
    conn = sqlite3.connect(DB_FILE, timeout=20)
    cursor = conn.cursor()
    
    try:
        # 写入项目表
        cursor.execute('''
            INSERT INTO projects (main_title, sub_title, type, folder_path, created_at, status) 
            VALUES (?, ?, ?, ?, ?, 0)
        ''', (safe_main, safe_sub, template_key, full_path, now.isoformat()))
        pid = cursor.lastrowid
        
        if tag_ids and isinstance(tag_ids, list):
            for t_id in tag_ids:
                # 直接将选中的标签 ID 与项目 ID 存入中间表
                cursor.execute('''
                    INSERT INTO project_tag_link (project_id, tag_id) 
                    VALUES (?, ?)
                ''', (pid, t_id))

        # 3. 写入任务表
        for t_name in temp['tasks']:
            cursor.execute('INSERT INTO tasks (project_id, task_name) VALUES (?, ?)', (pid, t_name))

        # 4. 生成文件并写入文件表
        for doc_base_name in temp['docs']:
            # 文件名：【脚本文案】_项目名_副标题.txt
            fname = f"【{doc_base_name}】_{safe_main}{clean_sub_str}.txt"
            fpath = os.path.join(full_path, fname)

            try:
                with open(fpath, "w", encoding="utf-8") as f:
                    # 什么都不写，或者只写一个空字符串
                    f.write("") 
                print(f"✅ 已创建文档: {fname}")
            except Exception as e:
                print(f"❌ 创建文件失败: {e}")
            
            # 存入数据库的文件名建议带上装饰符，方便前端显示
            db_file_display_name = f"【{doc_base_name}】_{safe_main}{clean_sub_str}"
            
            cursor.execute('''
                INSERT INTO files (project_id, file_name, file_path, created_at) 
                VALUES (?, ?, ?, ?)
            ''', (pid, db_file_display_name, fpath, now.isoformat()))
            print(f"已生成文档: {fname}")

        conn.commit()
        print(f"✨ 项目 '{safe_main}' 处理完成!")
        return pid
        
        # --- 自动打开项目文件夹 (Windows 专享) ---
        # os.startfile(full_path)

    except Exception as e:
        conn.rollback()
        print(f"❌ 数据库写入过程中出错: {e}")
    finally:
        conn.close()


# --- 5. 运行区 ---
if __name__ == "__main__":
    # 确保根目录存在
    if not os.path.exists(ROOT_PATH):
        os.makedirs(ROOT_PATH)
        
    init_db()
    init_tag_pool()
    
    # 示例运行
    create_project("video", "宝马X3车2主专访", "内饰篇2", (1,2,3))