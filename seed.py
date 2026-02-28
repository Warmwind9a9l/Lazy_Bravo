import manager  # 确保 manager.py 在同一目录下
import random

def batch_generate_projects(count=30):
    """批量生成测试项目"""
    
    # 定义一些随机词库，让数据看起来真实一点
    topics = ["成都", "上海", "大理", "露营", "探店", "穿搭", "数码", "开箱", "Vlog", "街拍"]
    keywords = ["火锅", "咖啡", "复古", "极简", "大自然", "深夜食堂", "好物分享", "日常", "攻略"]
    names = ["张小姐", "李先生", "王老师", "赵女士", "小周"]

    templates = list(manager.TEMPLATES.keys())

    print(f"🚀 开始批量生成 {count} 个项目...")

    for i in range(count):
        # 随机选择模板
        tpl = random.choice(templates)
        
        if tpl == "short_video":
            main = f"{random.choice(topics)}{random.choice(keywords)}"
            sub = f"第{i+1}期"
        else:
            main = f"{random.choice(names)}写真"
            sub = random.choice(["古风", "法式", "室内", "外景"])

        # 调用你 manager.py 中的逻辑
        # 这会自动创建文件夹、.txt 文件、写入数据库
        try:
            manager.create_project(tpl, main, sub)
            print(f"  [{i+1}/{count}] 成功生成: {main}_{sub}")
        except Exception as e:
            print(f"  [{i+1}/{count}] 失败: {e}")

    print("\n✅ 批量生成任务已完成！请刷新 Flask 页面查看。")

if __name__ == "__main__":
    # 执行前建议确认 manager.ROOT_PATH 路径是否正确
    batch_generate_projects(30)