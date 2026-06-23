// 类型定义
export interface Project {
  id: number
  title: string
  genre: string
  platform_target: string
  status: string
  summary: string
  inspiration_seed?: Record<string, unknown>
  five_rules?: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface ProjectBrief {
  id: number
  title: string
  genre: string
  status: string
  summary: string
}

export interface Outline {
  id: number
  project_id: number
  version: number
  status: string
  main_plot: string
  volume_plan?: unknown[]
  shuang_rhythm?: unknown[]
  five_rules?: Record<string, unknown>
  content?: Record<string, unknown>
  created_at: string
}

export interface Volume {
  id: number
  project_id: number
  outline_id: number
  volume_no: number
  title: string
  goal?: Record<string, unknown>
  main_conflicts?: unknown[]
  key_events?: unknown[]
  characters?: unknown[]
  shuang_points?: unknown[]
  content: string
  status: string
  created_at: string
}

export interface ChapterOutline {
  id: number
  volume_id: number
  chapter_no: number
  title: string
  goal?: Record<string, unknown>
  scenes?: unknown[]
  entities?: Record<string, unknown>
  emotion_curve?: unknown[]
  chapter_hook: string
  content: string
  status: string
  created_at: string
}

export interface Chapter {
  id: number
  volume_id: number
  chapter_outline_id?: number | null
  chapter_no: number
  title: string
  content: string
  word_count: number
  status: string
  current_version_id?: number | null
  gate_result?: string | null
  created_at: string
  updated_at: string
}

export interface FactSnapshot {
  id: number
  project_id: number
  chapter_id?: number | null
  snapshot_no: number
  prev_snapshot_id?: number | null
  char_state?: Record<string, unknown>
  char_location?: Record<string, unknown>
  char_appearance?: Record<string, unknown>
  conflict_progress?: Record<string, unknown>
  foreshadow_state?: Record<string, unknown>
  item_state?: Record<string, unknown>
  created_at: string
}

export interface ChangeRecord {
  id: number
  chapter_id: number
  change_type: string
  op: string
  target: string
  before?: Record<string, unknown>
  after?: Record<string, unknown>
  applied: boolean
  rejected: boolean
  reject_reason?: string | null
  created_at: string
}

export interface ModelConfig {
  id: number
  task_type: string
  provider: string
  model_name: string
  api_base: string
  temperature: number
  max_tokens: number
  enabled: boolean
}

export interface WorkflowRun {
  id: number
  project_id?: number | null
  chapter_id?: number | null
  graph_name: string
  node: string
  status: string
  error?: string | null
  created_at: string
}

// SSE 事件
export interface SSEEvent {
  type: string
  data: any
}
