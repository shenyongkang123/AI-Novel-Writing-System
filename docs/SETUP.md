# 环境配置指南（Windows / 本地运行）

> 本项目是全栈应用，zip 包只含源码，需先配置运行环境。约 10 分钟完成。

## 一、必装环境

| 环境 | 版本 | 用途 |
|---|---|---|
| Python | 3.10+（推荐 3.11） | 后端 FastAPI |
| Node.js | 18+（推荐 22 LTS） | 前端 Vite |
| pnpm | 随 Node 装 | 前端包管理 |
| LLM API Key | OpenAI 兼容 | AI 生成功能 |

**不需要装**：数据库（SQLite 内置）、Redis、向量库（MVP 未用）。

## 二、安装步骤

### 1. 安装运行时

- **Python**：[python.org](https://www.python.org/downloads/) 下载 3.11，安装时**勾选「Add to PATH」**
- **Node.js**：[nodejs.org](https://nodejs.org/) 下载 22 LTS，默认安装
- **pnpm**：PowerShell 执行 `npm install -g pnpm`

验证：
```powershell
python --version    # 3.11.x
node --version      # v22.x
pnpm --version      # 10.x
```

### 2. 解压项目

解压 `AI-Novel-Writing-System.zip` 到 `F:\AI-Novel-Writing-System`。

### 3. 安装项目依赖

```powershell
cd F:\AI-Novel-Writing-System

# 后端
cd backend
pip install -r requirements.txt
cd ..

# 前端
cd frontend
pnpm install
cd ..
```

> 国内网络可加速：
> - pip: `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`
> - pnpm: `pnpm config set registry https://registry.npmmirror.com`

### 4. 配置 LLM API Key

```powershell
copy .env.example backend\.env
```

编辑 `backend\.env`，填入真实 key（三选一）：

| 提供商 | LLM_BASE_URL | LLM_MODEL |
|---|---|---|
| DeepSeek（推荐） | `https://api.deepseek.com/v1` | `deepseek-chat` |
| Kimi/Moonshot | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` |

示例（DeepSeek）：
```ini
LLM_API_KEY=sk-你的真实key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

### 5. 启动

```powershell
scripts\start.bat
```

或手动分两个终端启动：
```powershell
# 终端1 - 后端
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 终端2 - 前端
cd frontend
pnpm dev
```

访问 http://localhost:5173

## 三、验证

| 检查 | 预期 |
|---|---|
| http://localhost:5173 | 项目工作台页面 |
| http://localhost:8000/docs | FastAPI 接口文档 |
| 新建项目 → 灵感变现 → AI 扩展 | 流式输出（需 key） |
| 不配 key | UI 可用，AI 生成报「未配置 LLM API Key」 |

## 四、常见问题

| 问题 | 解决 |
|---|---|
| `python` 命令找不到 | 重装 Python 勾选「Add to PATH」 |
| pip/pnpm 装包慢 | 切国内镜像（见上） |
| 端口 8000/5173 被占 | 改 `.env` 的 `APP_PORT` 和 `vite.config.ts` 的 port |
| Node 报 preload 错误 | 执行前 `set NODE_OPTIONS=` |
| AI 生成报错 401 | API Key 错误或余额不足 |
| AI 生成报错连不上 | 网络问题，或 `LLM_BASE_URL` 填错 |

## 五、Docker 方式（可选）

如果装了 Docker Desktop，可一键容器化启动：

```powershell
# 先配好 .env 里的 LLM_API_KEY
docker-compose up --build
```

访问 http://localhost:5173（前端 nginx 代理到后端）。
