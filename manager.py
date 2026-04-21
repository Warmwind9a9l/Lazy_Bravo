import os
import sqlite3
import datetime
import sys
import io
import re
import config
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT_PATH = config.ROOT_PATH
DB_FILE = config.DB_FILE
TEMPLATES = config.TEMPLATES

def clean_filename(text):
    if not text:
        return ""
    return re.sub(r'[\\/:*?"<>|]', '_', text)

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('PRAGMA journal_mode=WAL;')
    cursor.execute('PRAGMA foreign_keys = ON;')  # 启用外键约束
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        main_title TEXT NOT NULL,
        sub_title TEXT,
        type TEXT NOT NULL,
        folder_path TEXT,
        status INTEGER DEFAULT 0,
        created_at TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER,
        task_name TEXT,
        is_completed INTEGER DEFAULT 0,
        FOREIGN KEY (project_id) REFERENCES projects (id)
    )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_tasks_project_id ON tasks (project_id);')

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
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    ''')
    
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
    logger.info("数据库初始化成功 (已启用WAL模式与索引)")

def init_tag_pool():
    conn = sqlite3.connect(DB_FILE)
    for tag in config.DEFAULT_TAGS:
        conn.execute('INSERT OR IGNORE INTO tags (name) VALUES (?)', (tag,))
    conn.commit()
    conn.close()
    logger.info("标签池初始化成功")

def create_project(template_key, main_title, sub_title="", tag_ids=None):
    if template_key not in TEMPLATES:
        logger.error(f"找不到模板: {template_key}")
        return None

    temp = TEMPLATES[template_key]
    now = datetime.datetime.now()
    
    safe_main = clean_filename(main_title)
    safe_sub = clean_filename(sub_title)
    
    year_folder = now.strftime("%Y") 
    month_folder = now.strftime("%m")
    day_prefix = now.strftime("%m%d")
    
    # 项目类型简称映射
    type_short_name = {"video": "视频", "photo": "摄影"}
    type_prefix = type_short_name.get(template_key, template_key)

    clean_sub_str = f"_{safe_sub}" if safe_sub else ""
    project_folder_name = f"{day_prefix}_{type_prefix}_{safe_main}{clean_sub_str}"
    
    full_path = os.path.join(ROOT_PATH, year_folder, month_folder, project_folder_name)

    try:
        if not os.path.exists(full_path):
            os.makedirs(full_path)
            for sub in temp['folders']:
                os.makedirs(os.path.join(full_path, sub))
            logger.info(f"目录已建立: {full_path}")
        else:
            logger.info(f"目录已存在，将在原目录生成数据: {full_path}")
    except Exception as e:
        logger.error(f"文件夹创建失败: {e}")
        return None

    conn = sqlite3.connect(DB_FILE, timeout=20)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO projects (main_title, sub_title, type, folder_path, created_at, status) 
            VALUES (?, ?, ?, ?, ?, 0)
        ''', (safe_main, safe_sub, template_key, full_path, now.isoformat()))
        pid = cursor.lastrowid
        
        if tag_ids and isinstance(tag_ids, list):
            for t_id in tag_ids:
                cursor.execute('''
                    INSERT INTO project_tag_link (project_id, tag_id) 
                    VALUES (?, ?)
                ''', (pid, t_id))

        for t_name in temp['tasks']:
            cursor.execute('INSERT INTO tasks (project_id, task_name) VALUES (?, ?)', (pid, t_name))

        for doc_base_name in temp['docs']:
            fname = f"【{doc_base_name}】_{safe_main}{clean_sub_str}.txt"
            fpath = os.path.join(full_path, fname)

            try:
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write("")
                logger.info(f"已创建文档: {fname}")
            except Exception as e:
                logger.error(f"创建文件失败: {e}")
            
            db_file_display_name = f"【{doc_base_name}】_{safe_main}{clean_sub_str}"
            
            cursor.execute('''
                INSERT INTO files (project_id, file_name, file_path, created_at) 
                VALUES (?, ?, ?, ?)
            ''', (pid, db_file_display_name, fpath, now.isoformat()))

        conn.commit()
        logger.info(f"项目 '{safe_main}' 处理完成!")
        return pid

    except Exception as e:
        conn.rollback()
        logger.error(f"数据库写入过程中出错: {e}")
        return None
    finally:
        conn.close()

def ensure_root_directory():
    if not os.path.exists(ROOT_PATH):
        os.makedirs(ROOT_PATH)
        logger.info(f"根目录已创建: {ROOT_PATH}")