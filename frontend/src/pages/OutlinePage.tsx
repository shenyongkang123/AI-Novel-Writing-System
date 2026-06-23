import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { BookOpen, Loader2, Wand2, Save } from 'lucide-react'
import { outlinesApi, projectsApi } from '../api/client'
import { useAppStore } from '../stores/appStore'
import { useSSE } from '../hooks/useSSE'
import { Button, Card, Textarea, Badge, Loading } from '../components/ui'
import type { Outline } from '../types'

const RULE_KEYS = ['worldview', 'characters', 'factions', 'locations', 'plot'] as const

export default function OutlinePage() {
  const { currentProjectId, showToast } = useAppStore()
  const queryClient = useQueryClient()
  const [rawText, setRawText] = useState('')

  const { data: project } = useQuery({
    queryKey: ['project', currentProjectId],
    queryFn: () => projectsApi.get(currentProjectId!),
    enabled: !!currentProjectId,
  })

  const { data: outline, isLoading } = useQuery<Outline>({
    queryKey: ['outline', currentProjectId],
    queryFn: () => outlinesApi.getByProject(currentProjectId!),
    enabled: !!currentProjectId,
  })

  const createOutlineMut = useMutation({
    mutationFn: () => outlinesApi.create(currentProjectId!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['outline', currentProjectId] })
      showToast('success', '已创建空大纲')
    },
    onError: () => showToast('error', '创建失败（可能已存在）'),
  })

  const updateMut = useMutation({
    mutationFn: (data: Record<string, unknown>) => outlinesApi.update(outline!.id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['outline', currentProjectId] })
      showToast('success', '已保存')
    },
  })

  const sse = useSSE({
    onDelta: (token) => setRawText((prev) => prev + token),
    onDone: () => {
      queryClient.invalidateQueries({ queryKey: ['outline', currentProjectId] })
      queryClient.invalidateQueries({ queryKey: ['project', currentProjectId] })
      showToast('success', '大纲生成完成')
    },
    onError: (msg) => showToast('error', msg),
  })

  const handleGenerate = () => {
    setRawText('')
    sse.start(`/projects/${currentProjectId}/outline/generate`)
  }

  if (isLoading) return <Loading />
  if (!outline) {
    return (
      <div>
        <h2 className="text-2xl font-bold mb-6">大纲编辑器</h2>
        <Card className="p-8 text-center">
          <p className="text-gray-500 mb-4">该项目尚无大纲</p>
          <Button onClick={() => createOutlineMut.mutate()} disabled={createOutlineMut.isPending}>
            创建大纲
          </Button>
          <p className="text-xs text-gray-400 mt-3">或直接用 AI 生成（需配置模型 key）</p>
        </Card>
      </div>
    )
  }

  const fiveRules = (outline.five_rules || {}) as Record<string, string>

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <BookOpen className="text-primary-500" />
          <h2 className="text-2xl font-bold">大纲编辑器</h2>
          <Badge color={outline.status === '生效' ? 'green' : 'gray'}>{outline.status}</Badge>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => updateMut.mutate({ status: '生效' })}>
            标记生效
          </Button>
          <Button onClick={handleGenerate} disabled={sse.streaming}>
            {sse.streaming ? <Loader2 size={16} className="inline mr-1 animate-spin" /> : <Wand2 size={16} className="inline mr-1" />}
            {sse.streaming ? '生成中' : 'AI 生成大纲'}
          </Button>
        </div>
      </div>
      <p className="text-sm text-gray-500 mb-6">五大规则 · 故事主线 · 分卷规划 · 爽点节奏</p>

      {sse.streaming && rawText && (
        <Card className="p-4 mb-6 bg-blue-50 border-blue-200">
          <p className="text-xs text-blue-600 mb-2">AI 流式生成中...</p>
          <pre className="text-xs whitespace-pre-wrap font-mono max-h-60 overflow-auto">{rawText}</pre>
        </Card>
      )}

      <div className="space-y-6">
        {/* 五大规则 */}
        <Card className="p-4">
          <h3 className="font-semibold mb-3">五大规则</h3>
          <div className="space-y-3">
            {RULE_KEYS.map((key) => (
              <div key={key}>
                <label className="block text-xs text-gray-500 mb-1">
                  {{ worldview: '世界观', characters: '角色', factions: '势力', locations: '地点', plot: '剧情规则' }[key]}
                </label>
                <Textarea
                  value={fiveRules[key] || ''}
                  onChange={(v) => {
                    const next = { ...fiveRules, [key]: v }
                    updateMut.mutate({ five_rules: next })
                  }}
                  rows={3}
                />
              </div>
            ))}
          </div>
        </Card>

        {/* 故事主线 */}
        <Card className="p-4">
          <h3 className="font-semibold mb-3">故事主线</h3>
          <Textarea
            value={outline.main_plot || ''}
            onChange={(v) => updateMut.mutate({ main_plot: v })}
            rows={5}
            placeholder="故事主线（起承转合）"
          />
        </Card>

        {/* 分卷规划 & 爽点节奏 */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Card className="p-4">
            <h3 className="font-semibold mb-3">分卷规划</h3>
            <pre className="text-xs bg-gray-50 p-2 rounded max-h-48 overflow-auto">
              {JSON.stringify(outline.volume_plan || [], null, 2)}
            </pre>
          </Card>
          <Card className="p-4">
            <h3 className="font-semibold mb-3">爽点节奏图</h3>
            <pre className="text-xs bg-gray-50 p-2 rounded max-h-48 overflow-auto">
              {JSON.stringify(outline.shuang_rhythm || [], null, 2)}
            </pre>
          </Card>
        </div>
      </div>
    </div>
  )
}
