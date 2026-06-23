import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { modelConfigsApi } from '../api/client'
import { Card, Input, Button, Badge, Loading } from '../components/ui'
import { useAppStore } from '../stores/appStore'
import type { ModelConfig } from '../types'

const TASK_LABELS: Record<string, string> = {
  inspiration: '灵感变现',
  outline: '大纲设计',
  volume: '分卷扩写',
  chapter_outline: '章纲扩写',
  chapter: '章节扩写',
  guard: '门禁',
  state_extract: '状态提取',
}

export default function SettingsPage() {
  const queryClient = useQueryClient()
  const { showToast } = useAppStore()
  const { data: configs, isLoading } = useQuery<ModelConfig[]>({
    queryKey: ['model-configs'],
    queryFn: modelConfigsApi.list,
  })

  const upsertMut = useMutation({
    mutationFn: (vars: { taskType: string; data: Record<string, unknown> }) =>
      modelConfigsApi.upsert(vars.taskType, vars.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['model-configs'] })
      showToast('success', '配置已保存')
    },
  })

  if (isLoading) return <Loading />

  const taskTypes = Object.keys(TASK_LABELS)

  return (
    <div>
      <h2 className="text-2xl font-bold mb-2">模型配置</h2>
      <p className="text-sm text-gray-500 mb-6">
        按「任务类型」配置不同模型（OpenAI 兼容，支持 DeepSeek/Kimi/OpenAI）。
        留空则使用 <code className="bg-gray-100 px-1 rounded">.env</code> 中的默认配置。
      </p>

      <Card className="p-4 mb-6 bg-amber-50 border-amber-200">
        <p className="text-sm text-amber-800">
          <strong>默认配置</strong>在 <code>backend/.env</code> 中设置：
          <code className="block mt-1 bg-white px-2 py-1 rounded text-xs">
            LLM_API_KEY=sk-xxx<br />
            LLM_BASE_URL=https://api.deepseek.com/v1<br />
            LLM_MODEL=deepseek-chat
          </code>
        </p>
      </Card>

      <div className="space-y-3">
        {taskTypes.map((tt) => {
          const cfg = configs?.find((c) => c.task_type === tt)
          return (
            <Card key={tt} className="p-4">
              <ConfigRow
                taskType={tt}
                label={TASK_LABELS[tt]}
                cfg={cfg}
                onSave={(data) => upsertMut.mutate({ taskType: tt, data })}
                saving={upsertMut.isPending}
              />
            </Card>
          )
        })}
      </div>
    </div>
  )
}

function ConfigRow({
  taskType,
  label,
  cfg,
  onSave,
  saving,
}: {
  taskType: string
  label: string
  cfg?: ModelConfig
  onSave: (data: Record<string, unknown>) => void
  saving: boolean
}) {
  const [model, setModel] = useState(cfg?.model_name || '')
  const [apiBase, setApiBase] = useState(cfg?.api_base || '')
  const [temp, setTemp] = useState(String(cfg?.temperature ?? 0.8))

  return (
    <div>
      <div className="flex items-center gap-2 mb-3">
        <span className="font-medium">{label}</span>
        <Badge color="gray">{taskType}</Badge>
        {cfg?.enabled ? <Badge color="green">已配置</Badge> : <Badge color="yellow">用默认</Badge>}
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
        <Input value={model} onChange={setModel} placeholder="模型名（如 deepseek-chat）" />
        <Input value={apiBase} onChange={setApiBase} placeholder="API Base（留空用默认）" />
        <Input value={temp} onChange={setTemp} placeholder="温度（0-1）" />
      </div>
      <div className="mt-2">
        <Button
          size="sm"
          onClick={() =>
            onSave({
              model_name: model,
              api_base: apiBase,
              temperature: parseFloat(temp) || 0.8,
              enabled: true,
            })
          }
          disabled={saving}
        >
          保存
        </Button>
      </div>
    </div>
  )
}
