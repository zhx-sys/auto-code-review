# Auto Code Review

自动代码 Review 工具，支持多语言代码提交后自动执行静态分析，输出四维评分报告（代码风格、代码质量、安全性、可维护性）。

## 功能特性

- **多语言支持**：Python、JavaScript、TypeScript、通用文本
- **四维评分**：风格 / 质量 / 安全 / 可维护性，满分 100
- **多工具集成**：flake8、pylint、bandit、radon、ESLint、semgrep
- **可视化报告**：雷达图 + 问题分级列表 + 源码定位
- **历史管理**：报告存档、筛选、导出 Markdown

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + SQLAlchemy + aiosqlite |
| 前端 | Vue 3 + Element Plus + ECharts |
| 扫描引擎 | flake8 / pylint / bandit / radon / ESLint / semgrep |

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+

### 1. 克隆项目

```bash
git clone https://github.com/zhx-sys/auto-code-review.git
cd auto-code-review
```

### 2. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

### 4. 启动

**终端 1 - 启动后端**（端口 8000）：

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

**终端 2 - 启动前端**（端口 3000）：

```bash
cd frontend
npm run dev
```

浏览器访问 `http://localhost:3000`

### 5. 测试

上传项目根目录的 `test_sample.py`，点击「开始 Review」即可查看完整检测效果。

## 项目结构

```
auto-code-review/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── models.py            # 数据模型
│   │   ├── aggregator.py        # 评分聚合
│   │   ├── tasks.py             # 异步扫描任务
│   │   ├── api/                 # API 路由
│   │   └── scanner/             # 扫描引擎
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── views/               # 页面组件
│       ├── components/          # 通用组件
│       ├── api/                 # 接口封装
│       └── router/              # 路由配置
├── storage/                     # 源码快照 & 报告
└── test_sample.py               # 测试样例
```

## API 概览

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/review` | POST | 提交代码（文件上传 / 文本粘贴） |
| `/api/review/{id}` | GET | 查询任务状态与结果 |
| `/api/review/{id}` | DELETE | 删除任务及报告 |
| `/api/reports` | GET | 历史报告列表 |
| `/api/reports/{id}` | GET | 下载报告（Markdown / JSON） |
| `/api/health` | GET | 健康检查 |

## 评分规则

四个维度各满分 25 分，按问题严重程度扣分：

- Critical：-5 分
- Warning：-2 分
- Info：-1 分

## License

MIT
