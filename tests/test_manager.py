# tests/test_manager.py
import pytest
import os
import tempfile
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import manager
from config import TEMPLATES


class TestCleanFilename:
    """测试文件名清理函数"""

    def test_clean_filename_normal(self):
        """测试正常文件名"""
        result = manager.clean_filename("正常文件名")
        assert result == "正常文件名"

    def test_clean_filename_with_special_chars(self):
        """测试包含特殊字符的文件名"""
        result = manager.clean_filename("文件名/包含\\特殊:字符?*<>|")
        assert "/" not in result
        assert "\\" not in result
        assert ":" not in result
        assert "?" not in result
        assert "*" not in result
        assert "<" not in result
        assert ">" not in result
        assert "|" not in result

    def test_clean_filename_empty(self):
        """测试空文件名"""
        result = manager.clean_filename("")
        assert result == ""

    def test_clean_filename_none(self):
        """测试 None 输入"""
        result = manager.clean_filename(None)
        assert result == ""


class TestTemplates:
    """测试模板配置"""

    def test_video_template_exists(self):
        """测试视频模板存在"""
        assert "video" in TEMPLATES
        assert TEMPLATES["video"]["name"] == "视频项目"

    def test_photo_template_exists(self):
        """测试照片模板存在"""
        assert "photo" in TEMPLATES
        assert TEMPLATES["photo"]["name"] == "摄影项目"

    def test_template_has_folders(self):
        """测试模板包含文件夹配置"""
        for key, template in TEMPLATES.items():
            assert "folders" in template
            assert isinstance(template["folders"], list)
            assert len(template["folders"]) > 0

    def test_template_has_tasks(self):
        """测试模板包含任务配置"""
        for key, template in TEMPLATES.items():
            assert "tasks" in template
            assert isinstance(template["tasks"], list)
            assert len(template["tasks"]) > 0