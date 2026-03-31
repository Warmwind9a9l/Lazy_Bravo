# routes/dify.py - Dify AI API 路由
from flask import Blueprint, request, jsonify
import os
import json
import logging

from utils import handle_errors, get_db_connection
from modules.dify import DifyClient, generate_content, chat_query

dify_bp = Blueprint('dify', __name__)
logger = logging.getLogger(__name__)


@dify_bp.route('/api/dify/generate', methods=['POST'])
@handle_errors
def generate():
    """
    生成文案接口

    Request Body:
        方式一：直接传入内容
        {
            "title": "项目标题/主题",
            "tags": ["标签1", "标签2"],  // 可选
            "workflow_id": "工作流 ID（可选）"
        }

        方式二：传入项目ID，自动获取标题和标签，并写入文本文件
        {
            "project_id": 1,  // 项目ID
            "workflow_id": "工作流 ID（可选）",
            "save_to_file": true  // 可选，默认true，是否写入文件
        }

    Response:
        {
            "status": "success",
            "content": "生成的文案内容",
            "douyin_title": "抖音标题",
            "douyin_tags": "抖音标签",
            "file_saved": true  // 是否已写入文件
        }
    """
    data = request.json

    # 方式二：通过 project_id 获取信息并写入文件
    project_id = data.get('project_id')
    if project_id:
        with get_db_connection() as conn:
            project = conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
            if not project:
                return jsonify({"status": "error", "message": "项目不存在"}), 404

            title = project['main_title']
            sub_title = project['sub_title'] or ''

            # 获取项目标签
            tag_rows = conn.execute('''
                SELECT t.name FROM tags t
                JOIN project_tag_link l ON t.id = l.tag_id
                WHERE l.project_id = ?
            ''', (project_id,)).fetchall()
            tags = [r['name'] for r in tag_rows]

            # 获取文本文件路径
            file_rows = conn.execute('SELECT file_path FROM files WHERE project_id = ?', (project_id,)).fetchall()
            txt_file = None
            for f in file_rows:
                if f['file_path'].lower().endswith('.txt'):
                    txt_file = f['file_path']
                    break

        # 组合完整标题
        full_title = f"{title}_{sub_title}" if sub_title else title
    else:
        # 方式一：直接传入
        title = data.get('title')
        if not title:
            return jsonify({"status": "error", "message": "title 或 project_id 参数必填"}), 400

        full_title = title
        tags = data.get('tags')
        txt_file = None

    workflow_id = data.get('workflow_id')
    save_to_file = data.get('save_to_file', True)

    try:
        result = generate_content(full_title, tags=tags, workflow_id=workflow_id)
        logger.info(f"文案生成成功: 标题 '{full_title}', 标签 {tags}")

        # 写入文件（JSON 格式）
        file_saved = False
        if project_id and save_to_file and txt_file and os.path.exists(txt_file):
            json_content = {
                "douyin_title": result.get('douyin_title', ''),
                "douyin_tags": result.get('douyin_tags', ''),
                "content": result.get('content', '')
            }
            with open(txt_file, 'w', encoding='utf-8') as f:
                json.dump(json_content, f, ensure_ascii=False, indent=2)
            file_saved = True
            logger.info(f"文案已写入文件: {txt_file}")

        return jsonify({
            "status": "success",
            "content": result.get('content', ''),
            "douyin_title": result.get('douyin_title', ''),
            "douyin_tags": result.get('douyin_tags', ''),
            "file_saved": file_saved
        })
    except ValueError as e:
        logger.error(f"Dify 配置错误: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    except Exception as e:
        logger.error(f"Dify API 调用失败: {e}")
        return jsonify({"status": "error", "message": f"API 调用失败: {str(e)}"}), 500


@dify_bp.route('/api/dify/chat', methods=['POST'])
@handle_errors
def chat():
    """
    对话接口

    Request Body:
        {
            "query": "用户问题",
            "conversation_id": "会话 ID（可选，用于多轮对话）"
        }

    Response:
        {
            "status": "success",
            "answer": "AI 回答",
            "conversation_id": "会话 ID"
        }
    """
    data = request.json
    query = data.get('query')

    if not query:
        return jsonify({"status": "error", "message": "query 参数必填"}), 400

    conversation_id = data.get('conversation_id')

    try:
        result = chat_query(query, conversation_id=conversation_id)
        logger.info(f"对话成功: 问题长度 {len(query)}")
        return jsonify({
            "status": "success",
            "answer": result['answer'],
            "conversation_id": result['conversation_id']
        })
    except ValueError as e:
        logger.error(f"Dify 配置错误: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    except Exception as e:
        logger.error(f"Dify API 调用失败: {e}")
        return jsonify({"status": "error", "message": f"API 调用失败: {str(e)}"}), 500


@dify_bp.route('/api/dify/workflow', methods=['POST'])
@handle_errors
def workflow():
    """
    执行工作流接口

    Request Body:
        {
            "inputs": {"key": "value"},
            "workflow_id": "工作流 ID（可选，使用默认配置）"
        }

    Response:
        {
            "status": "success",
            "outputs": {...}
        }
    """
    data = request.json
    inputs = data.get('inputs', {})
    workflow_id = data.get('workflow_id')

    if not inputs:
        return jsonify({"status": "error", "message": "inputs 参数必填"}), 400

    try:
        client = DifyClient()
        result = client.run_workflow(inputs, workflow_id=workflow_id)
        outputs = result.get('data', {}).get('outputs', {})
        logger.info(f"工作流执行成功: workflow_id={workflow_id or 'default'}")
        return jsonify({"status": "success", "outputs": outputs})
    except ValueError as e:
        logger.error(f"Dify 配置错误: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    except Exception as e:
        logger.error(f"Dify API 调用失败: {e}")
        return jsonify({"status": "error", "message": f"API 调用失败: {str(e)}"}), 500


@dify_bp.route('/api/dify/status', methods=['GET'])
@handle_errors
def status():
    """
    检查 Dify 配置状态

    Response:
        {
            "status": "success",
            "configured": true/false,
            "has_workflow": true/false
        }
    """
    import config
    configured = bool(config.DIFY_API_KEY)
    has_workflow = bool(config.DIFY_WORKFLOW_ID)

    return jsonify({
        "status": "success",
        "configured": configured,
        "has_workflow": has_workflow,
        "base_url": config.DIFY_API_BASE_URL if configured else None
    })