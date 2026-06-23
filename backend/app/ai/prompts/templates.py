"""Prompt 模板（Jinja2）。

按 task_type 组织：灵感/大纲/分卷/章纲/章节/状态提取。
所有 AI 产出的章节正文后必须追加 ---CHANGES--- 分隔的变更声明。
"""
from __future__ import annotations

from jinja2 import Template

# ===== M5 灵感变现 =====
INSPIRATION_PROMPT = Template("""你是资深网文策划。请将下面的灵感片段扩展为完整的故事主线设定。

【灵感片段】
{{ seed }}

{% if genre %}【题材方向】{{ genre }}{% endif %}

请输出（用 ```json 代码块包裹）：
{
  "main_plot": "故事主线（200-400字，包含起承转合）",
  "core_conflict": "核心冲突",
  "protagonist": "主角雏形（身份/性格/目标）",
  "selling_point": "卖点定位（爽点/差异化）",
  "genre": "具体题材标签"
}
""")


# ===== M6 大纲设计 =====
OUTLINE_PROMPT = Template("""你是资深网文架构师。基于以下灵感设定，设计完整小说大纲，包含五大规则、故事主线、分卷规划、爽点节奏图。

【灵感设定】
{{ inspiration }}

{% if existing_rules %}【已有设定参考】
{{ existing_rules }}
{% endif %}

请输出（```json 代码块）：
{
  "five_rules": {
    "worldview": "世界观设定（含硬约束，如'凡人不可飞行'）",
    "characters": "主要角色设定（主角+3-5配角，含能力/性格/关系）",
    "factions": "势力设定",
    "locations": "重要地点设定",
    "plot": "剧情规则（爽点机制/升级体系等）"
  },
  "main_plot": "故事主线（500字左右）",
  "volume_plan": [
    {"volume_no": 1, "title": "卷名", "goal": "本卷目标", "key_events": ["关键事件1","关键事件2"]}
  ],
  "shuang_rhythm": [
    {"chapter_range": "1-10", "shuang_point": "爽点描述", "intensity": "高/中/低"}
  ]
}
""")


# ===== M8 分卷扩写 =====
VOLUME_PROMPT = Template("""你是资深网文架构师。基于大纲，扩写第 {{ volume_no }} 卷的卷纲。

【大纲主线】
{{ main_plot }}

【五大规则】
{{ five_rules }}

【本卷规划】
{{ volume_plan }}

请扩写本卷的：目标、主要冲突、关键事件、出场角色、爽点节点。
输出（```json 代码块）：
{
  "title": "卷标题",
  "goal": {"summary": "本卷目标"},
  "main_conflicts": [{"id": "cf1", "description": "冲突描述"}],
  "key_events": ["关键事件1", "关键事件2"],
  "characters": ["c1", "c2"],
  "shuang_points": [{"chapter": 5, "point": "爽点描述"}],
  "content": "卷纲正文（300-500字）"
}
""")


# ===== M10 章纲扩写 =====
CHAPTER_OUTLINE_PROMPT = Template("""你是资深网文章节策划。基于卷纲，扩写第 {{ chapter_no }} 章的章纲。

【卷纲】
{{ volume_content }}

【五大规则摘要】
{{ five_rules_brief }}

{% if prev_summary %}【上一章摘要】
{{ prev_summary }}
{% endif %}

请扩写本章：目标、场景编排、出场实体、情绪曲线、章尾钩子。
输出（```json 代码块）：
{
  "title": "章节标题",
  "goal": {"summary": "本章目标"},
  "scenes": [{"scene": 1, "description": "场景描述", "location": "地点", "characters": ["c1"]}],
  "entities": {"characters": ["c1","c2"], "locations": ["l1"]},
  "emotion_curve": [{"phase": "开端", "emotion": "期待"}, {"phase": "高潮", "emotion": "震撼"}],
  "chapter_hook": "章尾钩子（吸引继续阅读）",
  "content": "章纲正文（200-300字）"
}
""")


# ===== M12 章节扩写（核心）=====
CHAPTER_PROMPT = Template("""你是顶级网文写手。请根据任务包撰写本章正文。

【本章章纲】
目标：{{ chapter_goal }}
场景编排：{{ scenes }}
出场实体：{{ entities }}
情绪曲线：{{ emotion_curve }}
章尾钩子：{{ chapter_hook }}

【五大规则切片】
{{ five_rules_brief }}

{% if prev_content_tail %}【上一章结尾】
{{ prev_content_tail }}
{% endif %}

【当前事实快照（必须遵守，不得矛盾）】
{{ fact_snapshot }}

{% if active_foreshadows %}【未关闭伏笔（本章可推进或回收）】
{{ active_foreshadows }}
{% endif %}

{% if active_conflicts %}【活跃冲突】
{{ active_conflicts }}
{% endif %}

===== 写作要求 =====
1. 字数 2000-3500 字，网文节奏，章尾留钩子。
2. 严格遵守事实快照：角色位置/能力/外貌/物品/伏笔状态不得与快照矛盾。
3. 不得出现快照中不存在的角色/物品（除非本章合理引入并登记）。
4. 正文写完后，必须追加变更声明段，用 ---CHANGES--- 分隔。

===== 输出格式 =====
（正文内容...）

---CHANGES---
[
  {"type": "char_state", "op": "update", "target": "c1", "before": {"realm": "练气"}, "after": {"realm": "筑基", "key_event": "突破"}},
  {"type": "char_location", "op": "update", "target": "c1", "before": {"location": "宗门"}, "after": {"location": "烈焰谷"}},
  {"type": "foreshadow_state", "op": "update", "target": "f1", "before": {"status": "planted"}, "after": {"status": "resolved"}},
  {"type": "item_state", "op": "create", "target": "it1", "after": {"name": "天命剑", "owner": "c1", "status": "active"}}
]

变更类型可选：char_state / char_location / char_appearance / char_relation / conflict_progress / foreshadow_state / item_state / plot_node / location_state / faction_state / timeline / event_memory
op 可选：create / update / delete
target 为实体 id（如 c1、f1、it1），create 时用新 id。
""")


# ===== 状态提取（备用，当 CHANGES 缺失时从正文提取）=====
STATE_EXTRACT_PROMPT = Template("""你是状态追踪助手。请从以下章节正文中提取发生了哪些状态变更。

【章节正文】
{{ content }}

【当前事实快照】
{{ fact_snapshot }}

请输出变更声明（```json 代码块，数组）：
[
  {"type": "char_state", "op": "update", "target": "c1", "before": {}, "after": {}}
]
仅提取明确发生的变化，不要臆测。无变更时返回 []。
""")
