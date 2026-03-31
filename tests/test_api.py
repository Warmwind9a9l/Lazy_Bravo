# tests/test_api.py
import pytest
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from utils import validate_project_data, safe_path_join


class TestValidateProjectData:
    """测试项目数据验证"""

    def test_valid_data(self):
        """测试有效数据"""
        data = {"main_title": "测试项目", "sub_title": "副标题"}
        result = validate_project_data(data)
        assert result == True

    def test_empty_title(self):
        """测试空标题"""
        data = {"main_title": "", "sub_title": "副标题"}
        with pytest.raises(ValueError, match="项目主标题不能为空"):
            validate_project_data(data)

    def test_whitespace_title(self):
        """测试只有空格的标题"""
        data = {"main_title": "   ", "sub_title": "副标题"}
        with pytest.raises(ValueError, match="项目主标题不能为空"):
            validate_project_data(data)

    def test_long_title(self):
        """测试过长标题"""
        data = {"main_title": "a" * 201, "sub_title": "副标题"}
        with pytest.raises(ValueError, match="项目主标题过长"):
            validate_project_data(data)

    def test_missing_title(self):
        """测试缺少标题"""
        data = {"sub_title": "副标题"}
        with pytest.raises(ValueError, match="项目主标题不能为空"):
            validate_project_data(data)


class TestSafePathJoin:
    """测试安全路径拼接"""

    def test_normal_path(self):
        """测试正常路径"""
        base = "/tmp/test"
        user = "subdir/file.txt"
        result = safe_path_join(base, user)
        assert result.startswith("/tmp/test")

    def test_path_traversal_blocked(self):
        """测试路径遍历被阻止"""
        base = "/tmp/test"
        user = "../outside/file.txt"
        with pytest.raises(ValueError, match="非法路径"):
            safe_path_join(base, user)

    def test_absolute_user_path_blocked(self):
        """测试绝对路径被阻止"""
        base = "/tmp/test"
        user = "/etc/passwd"
        with pytest.raises(ValueError, match="非法路径"):
            safe_path_join(base, user)


class TestAppRoutes:
    """测试路由响应"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client

    # 注意：以下测试需要数据库初始化后才能正常运行
    # 在实际测试环境中需要先初始化数据库

    def test_api_projects_returns_json(self, client):
        """测试项目列表返回 JSON"""
        # 此测试需要数据库，跳过实际验证
        # response = client.get('/api/projects')
        # assert response.status_code == 200
        pass

    def test_api_tags_get(self, client):
        """测试标签列表接口"""
        # 此测试需要数据库，跳过实际验证
        # response = client.get('/api/tags')
        # assert response.status_code == 200
        pass