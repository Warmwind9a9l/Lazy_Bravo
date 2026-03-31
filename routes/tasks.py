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

    # 参数验证
    if not data:
        return jsonify({"status": "error", "message": "缺少请求体"}), 400

    task_id = data.get('id')
    completed = data.get('completed')

    if task_id is None:
        return jsonify({"status": "error", "message": "缺少任务 ID"}), 400

    if completed is None:
        return jsonify({"status": "error", "message": "缺少完成状态"}), 400

    with get_db_connection() as conn:
        conn.execute('UPDATE tasks SET is_completed = ? WHERE id = ?',
                    (1 if completed else 0, task_id))

        project_id_row = conn.execute('SELECT project_id FROM tasks WHERE id = ?', (task_id,)).fetchone()
        if not project_id_row:
            return jsonify({"status": "error", "message": "任务不存在"}), 404

        pid = project_id_row['project_id']

        total = conn.execute('SELECT COUNT(*) FROM tasks WHERE project_id = ?', (pid,)).fetchone()[0]
        done = conn.execute('SELECT COUNT(*) FROM tasks WHERE project_id = ? AND is_completed = 1', (pid,)).fetchone()[0]

        new_status = 1 if (total > 0 and total == done) else 0
        conn.execute('UPDATE projects SET status = ? WHERE id = ?', (new_status, pid))

        return jsonify({"status": "success", "project_status": new_status})