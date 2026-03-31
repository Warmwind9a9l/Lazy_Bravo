# modules/dify.py - Dify API 客户端模块
import requests
import logging
import uuid
import config

logger = logging.getLogger(__name__)


class DifyClient:
    """Dify API 客户端"""

    def __init__(self, api_key=None, base_url=None):
        self.api_key = api_key or config.DIFY_API_KEY
        self.base_url = base_url or config.DIFY_API_BASE_URL
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

    def _generate_user_id(self):
        """生成唯一用户标识"""
        return str(uuid.uuid4())

    def chat(self, query, user=None, conversation_id=None, inputs=None):
        """
        对话接口 - 发送消息并获取 AI 响应

        Args:
            query: 用户输入的问题
            user: 用户标识（可选，自动生成）
            conversation_id: 会话 ID（可选，用于多轮对话）
            inputs: 额外输入变量（可选）

        Returns:
            dict: 包含 answer, conversation_id, messages 等字段
        """
        if not self.api_key:
            raise ValueError("DIFY_API_KEY 未配置")

        url = f"{self.base_url}/chat-messages"
        payload = {
            'query': query,
            'user': user or self._generate_user_id(),
            'response_mode': 'blocking',
            'inputs': inputs or {}
        }
        if conversation_id:
            payload['conversation_id'] = conversation_id

        response = requests.post(url, headers=self.headers, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()

    def completion(self, inputs, user=None, response_mode='blocking'):
        """
        文本补全接口 - 生成文本内容

        Args:
            inputs: 输入变量字典（如 {'content': '原始内容', 'style': '文案风格'}）
            user: 用户标识（可选）
            response_mode: 'blocking' 或 'streaming'

        Returns:
            dict: 包含 answer 等字段
        """
        if not self.api_key:
            raise ValueError("DIFY_API_KEY 未配置")

        url = f"{self.base_url}/completion-messages"
        payload = {
            'inputs': inputs,
            'user': user or self._generate_user_id(),
            'response_mode': response_mode
        }

        response = requests.post(url, headers=self.headers, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()

    def run_workflow(self, inputs, user=None, workflow_id=None):
        """
        执行工作流

        Args:
            inputs: 输入变量字典
            user: 用户标识（可选）
            workflow_id: 工作流 ID（可选，默认使用配置）

        Returns:
            dict: 工作流执行结果
        """
        if not self.api_key:
            raise ValueError("DIFY_API_KEY 未配置")

        workflow_id = workflow_id or config.DIFY_WORKFLOW_ID
        if not workflow_id:
            raise ValueError("DIFY_WORKFLOW_ID 未配置")

        url = f"{self.base_url}/workflows/run"
        payload = {
            'inputs': inputs,
            'user': user or self._generate_user_id(),
            'response_mode': 'blocking'
        }

        logger.info(f"执行工作流: {workflow_id}")
        response = requests.post(url, headers=self.headers, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()

    def get_conversation_history(self, conversation_id, user):
        """
        获取对话历史

        Args:
            conversation_id: 会话 ID
            user: 用户标识

        Returns:
            dict: 对话历史记录
        """
        url = f"{self.base_url}/messages"
        params = {
            'conversation_id': conversation_id,
            'user': user
        }

        response = requests.get(url, headers=self.headers, params=params, timeout=30)
        response.raise_for_status()
        return response.json()


# 默认客户端实例
_client = None


def get_client():
    """获取默认客户端实例"""
    global _client
    if _client is None:
        _client = DifyClient()
    return _client


def generate_content(title, tags=None, workflow_id=None):
    """
    生成文案内容（便捷函数）

    Args:
        title: 项目标题/主题
        tags: 标签列表（可选，如 ["抖音", "车衣"]）
        workflow_id: 工作流 ID（可选）

    Returns:
        dict: 包含文案、抖音标题、抖音标签等
    """
    client = get_client()

    inputs = {'title': title}
    if tags:
        inputs['tags'] = ','.join(tags) if isinstance(tags, list) else tags

    # 优先使用工作流，若无配置则使用文本补全
    if workflow_id or config.DIFY_WORKFLOW_ID:
        result = client.run_workflow(inputs, workflow_id=workflow_id)
        outputs = result.get('data', {}).get('outputs', {})
        return {
            'content': outputs.get('content', ''),
            'douyin_title': outputs.get('douyin_title', ''),
            'douyin_tags': outputs.get('douyin_tags', '')
        }
    else:
        result = client.completion(inputs)
        return {'content': result.get('answer', '')}


def chat_query(query, conversation_id=None):
    """
    对话查询（便捷函数）

    Args:
        query: 用户问题
        conversation_id: 会话 ID（可选，用于多轮对话）

    Returns:
        dict: 包含 answer 和 conversation_id
    """
    client = get_client()
    result = client.chat(query, conversation_id=conversation_id)
    return {
        'answer': result.get('answer', ''),
        'conversation_id': result.get('conversation_id', '')
    }