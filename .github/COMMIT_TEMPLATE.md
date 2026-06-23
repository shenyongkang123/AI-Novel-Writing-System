# 提交信息规范（Conventional Commits）

本项目遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范。

## 格式

```
<type>(<scope>): <subject>

<body>
```

## type 取值

| type | 说明 |
|---|---|
| feat | 新功能 |
| fix | 修复缺陷 |
| docs | 文档变更 |
| style | 代码格式（不影响功能） |
| refactor | 重构（非新增功能/非修复缺陷） |
| perf | 性能优化 |
| test | 测试相关 |
| chore | 构建/工具/依赖等杂务 |
| ci | CI 配置 |

## scope 取值

`backend` / `frontend` / `ai` / `guards` / `snapshot` / `api` / `docs` / `build` 等

## 示例

```
feat(ai): 实现章节扩写节点与CHANGES流式解析
fix(guards): 修复一致性校验伏笔状态回退误判
docs: 补充架构说明文档
chore: 项目初始化与预设管理
```
