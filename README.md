# Lazy Bravo

**AI 驱动的创作管理系统**

通用型短视频/摄影项目管理工具，集成 AI 能力实现内容创作自动化。

## AI 核心能力

### 文案生成（Dify 工作流）

集成 Dify 工作流，一键生成：
- 口播文案
- 发布标题
- 话题标签

**智能风格匹配**：根据产品品牌调性自动调整文案风格

### 配音合成（Qwen3TTS）

内置 Qwen3TTS 引擎：
- 自动生成配音文件
- 支持情感控制（起伏、稳重等）
- 返回音频时长和生成耗时

### 封面生成

调用 Photoshop 模板，自动填充信息生成封面图。

## 应用场景

当前主要服务于：
- 汽车贴膜/车衣服务
- 汽车改装服务
- 其他短视频创作

## 技术栈

| 模块 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Tailwind CSS |
| 后端 | Python + Flask |
| AI 文案 | Dify 工作流 |
| AI 配音 | Qwen3TTS（内置） |
| 数据库 | SQLite |

## 快速开始

### 安装

```bash
git clone https://github.com/your-repo/Lazy_Bravo.git
cd Lazy_Bravo

# 后端
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 前端
cd frontend && npm install
```

### 配置

```bash
cp .env.example .env
```

编辑 `.env`：
```env
DIFY_API_KEY=app-xxxxxxxxxx
DIFY_API_BASE_URL=https://api.dify.ai/v1
LAZY_BRAVO_ROOT_PATH=D:\Projects
```

### 启动

```bash
python app.py              # 后端 :5001
cd frontend && npm run dev  # 前端 :5173
```

## 项目结构

```
Lazy_Bravo/
├── modules/
│   ├── dify.py           # Dify 文案生成
│   ├── qwen3tts.py       # TTS 配音引擎
│   └── cover_generator.py
├── routes/
│   ├── dify.py           # AI API
│   └── auto.py           # 自动化 API
└── frontend/
```

## API

```bash
POST /api/dify/generate    # AI 文案
POST /api/generate_tts     # 配音生成
POST /api/generate_cover   # 封面生成
```

## License

MIT