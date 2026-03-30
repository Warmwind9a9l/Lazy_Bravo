# routes/tasks.py
from flask import Blueprint, request, jsonify
import logging

tasks_bp = Blueprint('tasks', __name__)
logger = logging.getLogger(__name__)

from utils import get_db_connection, handle_errors

# 更新任务状态
@tasks_bp.route('/api/tasks/update', methods=['POST'])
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