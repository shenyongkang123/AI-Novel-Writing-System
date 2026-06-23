# AI 小说创作系统

> 面向网文作者的 Web 端 AI 长篇小说创作系统。以「状态驱动 + 知识驱动 + 工作流驱动」为核心，解决 AI 长篇创作的前后不一致、AI 味重、缺乏市场导向三大痛点。

当前阶段：**MVP（0–2 月）— 创作中主链路跑通**。从灵感到第一章成文，验证状态驱动核心闭环（6 维事实快照 + 12 类变更声明 + 3 道门禁）。

## 技术栈

| 层面 | 选型 |
|---|---|
| 后端 | FastAPI + SQLAlchemy 2.0(async) + Pydantic v2 + SQLite(WAL) |
| AI 编排 | 自研 async pipeline（按 task_type 路由，OpenAI 兼容流式） |
| 前端 | React 19 + Vite + TypeScript + TanStack Query + Zustand + Tailwind CSS |
| 流式 | SSE（正文逐 token + 变更声明） |

## 核心机制

- **状态驱动**：每章生成后提取 12 类变更声明，经门禁校验后应用到 6 维事实快照，下一章读取快照字段（不靠 LLM 记忆）。
- **6 维快照**：角色状态 / 角色位置 / 角色外貌 / 冲突进度 / 伏笔状态 / 物品状态。
- **3 道门禁**：协议解析 / 引用校验 / 一致性校验。

## 创作主链路（MVP）

```
M5 灵感变现 → M6 大纲设计 → M8 分卷扩写 → M10 章纲扩写
  → M12 章节扩写(流式正文+CHANGES) → M13 门禁(3道) → M15 状态追踪(6维快照)
```

## 快速开始

### 1. 配置模型 Key

```bash
cp .env.example backend/.env
# 编辑 backend/.env，填入你的 LLM API Key（OpenAI 兼容，支持 DeepSeek/Kimi/OpenAI）
```

### 2. 一键启动

**Linux / macOS：**
```bash
bash scripts/start.sh
```

**Windows：**
```bat
scripts\start.bat
```

启动后：
- 前端：http://localhost:5173
- 后端 API 文档：http://localhost:8000/docs

### 3. 手动启动（开发模式）

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 前端（新终端）
cd frontend
pnpm install
pnpm dev
```

## 项目结构

```
backend/app/    后端（API + AI编排 + 门禁 + 状态追踪）
frontend/src/   前端（6个核心页面）
docs/           设计方案 + 架构说明 + 页面截图
scripts/        一键启动脚本
```

详见 `docs/设计方案.md`（完整设计）与 `docs/architecture.md`（MVP 架构决策）。

## 页面预览

原型页面截图见 `docs/screenshots/`：

| 截图 | 页面 |
|---|---|
| 01_projects.png | 项目工作台（项目卡片墙） |
| 02_inspiration.png | 灵感变现（流式渲染） |
| 03_outline.png | 大纲编辑器（五大规则+主线） |
| 04_planning.png | 卷纲/章纲树 |
| 05_snapshot.png | 状态追踪面板（6维可视化） |
| 06_settings.png | 模型配置（按任务类型） |

## 验收标准

- 配置真实 key 后，灵感 → 大纲 → 分卷 → 章纲 → 章节正文完整跑通
- 连续生成多章，6 维快照正确回写，角色位置/能力/伏笔前后一致
- 3 道门禁对矛盾变更能拦截并给出原因
- 6 个前端页面可交互，SSE 流式渲染正文
- 一键脚本可启动前后端

## 实现状态（MVP）

| 模块 | 状态 | 说明 |
|---|---|---|
| M5 灵感变现 | ✅ | 流式生成 + JSON 解析入库 |
| M6 大纲设计 | ✅ | 五大规则 + 主线 + 分卷规划 + 爽点节奏 |
| M8 分卷扩写 | ✅ | 流式 + 结构化入库 |
| M10 章纲扩写 | ✅ | 流式 + 结构化入库 |
| M12 章节扩写 | ✅ | 智能上下文组装 + 正文流式 + CHANGES 解析 |
| M13 门禁(3道) | ✅ | 协议/引用/一致性，9 单测通过 |
| M15 状态追踪(6维) | ✅ | 幂等应用 + deep-merge + 链式快照 |
| 前端 6 页面 | ✅ | 均可交互，SSE 流式渲染 |
| 一键启动 | ✅ | start.sh / start.bat / docker-compose |
