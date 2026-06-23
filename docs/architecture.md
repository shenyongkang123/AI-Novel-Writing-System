# 架构说明（MVP）

> 本文档说明 MVP 阶段的技术架构决策与实现要点。完整设计方案见 `设计方案.md`。

## 分层架构

```
前端 (React/Vite)
  │ REST + SSE
后端 API 层 (FastAPI Router)
  │
应用服务层 (services/ 用例编排)
  │
AI 编排层 (ai/ pipeline + gateway) + 门禁层 (guards/)
  │
数据层 (SQLAlchemy ORM → SQLite WAL)
```

## 核心架构决策

### 1. 自研 async pipeline（不引入 LangGraph）

**理由**：
- MVP 流程是线性 pipeline（M5→M6→M8→M10→M12→M13→M15），节点间状态已由数据库表持久化
- LangGraph 的 `SqliteSaver` 在并发写场景与业务表竞争 SQLite 单写锁，反而放大瓶颈
- 自研只需 `asyncio` + `workflow_runs` 表即可满足断点续跑/状态可见/失败重试

`workflow_runs` 表记录每个节点的 `node / status / input_ref / output_ref / error`，支持从上一成功节点重跑。

### 2. 6 维事实快照（状态驱动核心）

`FactSnapshot` 每章一行，6 个维度平铺为 JSON 字段：

| 维度 | 字段 | 内容 |
|---|---|---|
| 1 | `char_state` | 各角色境界/能力/心理状态 |
| 2 | `char_location` | 各角色当前位置 |
| 3 | `char_appearance` | 各角色外貌档案（防描写矛盾） |
| 4 | `conflict_progress` | 各冲突线状态 |
| 5 | `foreshadow_state` | 伏笔 埋/收/逾期 |
| 6 | `item_state` | 物品持有与状态 |

`prev_snapshot_id` 形成链式回溯。**下一章生成时读取最新快照字段注入 prompt，不依赖 LLM 记忆**——这是写到 3000 章依然连贯的关键。

### 3. 12 类变更声明（AI 每章必须交付）

章节正文流式输出后追加 `---CHANGES---` 分隔的 JSON：

```json
[
  {"type": "char_state", "op": "update", "target": "c1", "before": {...}, "after": {...}},
  {"type": "foreshadow_state", "op": "update", "target": "f3", "before": {"status":"planted"}, "after": {"status":"resolved"}}
]
```

经门禁校验通过后，deep-merge 应用到快照生成新版本。幂等键 `(chapter_id, change_type, target, op)` 唯一约束。

### 4. 3 道门禁（章节落地前）

| 门禁 | 检查内容 |
|---|---|
| 协议解析 | CHANGES 段存在 + JSON 合法 + 12 类枚举合法 + Pydantic 契约 |
| 引用校验 | target 必须在快照/实体表存在；create 时 target 不应已存在 |
| 一致性校验 | 规则引擎纯函数：位置连续性/能力守恒/伏笔单向流转/物品守恒 |

门禁为纯函数 `(prev_snapshot, change) -> Violation|None`，失败一次性返回所有违规，便于单测与扩展。

### 5. 模型路由网关

按 `task_type` 路由到不同 provider/model，配置存 `model_configs` 表可热更新：

```
task_type: inspiration / outline / volume / chapter_outline / chapter / guard / state_extract
```

OpenAI 兼容 client，支持 DeepSeek/Kimi/OpenAI。流式 SSE 返回。

## SSE 事件类型

| 事件 | 数据 | 时机 |
|---|---|---|
| `delta` | 正文 token | 章节正文逐 token |
| `changes` | 变更声明数组 | 正文结束后的 CHANGES |
| `gate_result` | 门禁结果 | 3 道门禁执行后 |
| `snapshot` | 应用后快照 | 变更应用后 |
| `error` | 错误信息 | 任何失败 |
| `done` | 完成标记 | 流程结束 |

## 关键风险对策

| 风险 | 对策 |
|---|---|
| SQLite 并发写 | WAL 模式 + 写串行化(`asyncio.Lock`) + 流式期间不持写事务 |
| 结构化输出不可靠 | `response_format:json_schema` 优先 → 降级正则+Pydantic+2 次重试 |
| LLM 上下文超长 | 快照按维度裁剪注入（在场角色+活跃伏笔） |
| 无 API key | 仅真实模型模式；无 key 时 AI 端点返回明确错误，其余 UI/CRUD 可交互 |

## 后续演进路径（非 MVP）

- 向量库：pgvector → Qdrant（Repository 抽象切换）
- 数据库：SQLite → PostgreSQL（ORM 保证平滑迁移）
- 编排：自研 pipeline → LangGraph（如需复杂条件分支/并行）
- 编辑器：简化版 → Plate(Slate) 富文本
- 创作前/后阶段模块（M1-M4, M16-M19）
