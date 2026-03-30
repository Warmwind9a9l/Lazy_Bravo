# routes/tags.py
from flask import Blueprint, request, jsonify
import logging

tags_bp = Blueprint('tags', __name__)
logger = logging.getLogger(__name__)

from utils import get_db_connection, handle_errors

# 标签 CRUD
@tags_bp.route('/api/tags', methods=['GET', 'POST', 'DELETE'])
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

# 删除单个标签
@tags_bp.route('/api/tags/<int:tag_id>', methods=['DELETE'])
@handle_errors
def delete_tag(tag_id):
    with get_db_connection() as conn:
        conn.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
        return jsonify({"status": "success"})

# 为项目添加标签
@tags_bp.route('/api/project/<int:pid>/add_tag', methods=['POST'])
@handle_errors
def link_tag(pid):
    tag_id = request.json.get('tag_id')
    with get_db_connection() as conn:
        conn.execute('INSERT OR IGNORE INTO project_tag_link (project_id, tag_id) VALUES (?, ?)', (pid, tag_id))
        return jsonify({"status": "success"})

# 从项目移除标签
@tags_bp.route('/api/project/<int:pid>/remove_tag', methods=['POST'])
@handle_errors
def unlink_tag(pid):
    tag_id = request.json.get('tag_id')
    with get_db_connection() as conn:
        conn.execute('DELETE FROM project_tag_link WHERE project_id = ? AND tag_id = ?', (pid, tag_id))
        return jsonify({"status": "success"})