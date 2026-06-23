import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Sparkles, Loader2 } from 'lucide-react'
import { projectsApi } from '../api/client'
import { useAppStore } from '../stores/appStore'
import { useSSE } from '../hooks/useSSE'
import { Button, Card, Textarea, Input, Badge } from '../components/ui'

export default function InspirationPage() {
  const { currentProjectId, showToast } = useAppStore()
  const [seed, setSeed] = useState('')
  const [genre, setGenre] = useState('')
  const [result, setResult] = useState('')
  const [parsed, setParsed] = useState<any>(null)

  const { data: project } = useQuery({
    queryKey: ['project', currentProjectId],
    queryFn: () => projectsApi.get(currentProjectId!),
    enabled: !!currentProjectId,
  })

  const sse = useSSE({
    onDelta: (token) => setResult((prev) => prev + token),
    onDone: (data) => {
      showToast('success', '灵感扩展完成')
      setParsed(data)
    },
    onError: (msg) => showToast('error', msg),
  })

  const handleGenerate = () => {
    if (!seed.trim()) {
      showToast('error', '请输入灵感片段')
      return
    }
    setResult('')
    setParsed(null)
    sse.start(`/projects/${currentProjectId}/inspiration`, { seed, genre })
  }

  return (
    <div>
      <div className="flex items-center gap-2 mb-2">
        <Sparkles className="text-amber-500" />
        <h2 className="text-2xl font-bold">灵感变现</h2>
      </div>
      <p className="text-sm text-gray-500 mb-6">把脑海中的灵感片段扩展为完整故事主线设定</p>

      {project?.inspiration_seed && Object.keys(project.inspiration_seed).length > 0 && (
        <Card className="p-4 mb-6 bg-green-50 border-green-200">
          <p className="text-sm text-green-800 font-medium mb-2">已保存的灵感设定</p>
          <pre className="text-xs text-gray-700 overflow-auto max-h-40">
            {JSON.stringify(project.inspiration_seed, null, 2)}
          </pre>
        </Card>
      )}

      <Card className="p-4 mb-6">
        <label className="block text-sm font-medium mb-2">灵感片段</label>
        <Textarea
          value={seed}
          onChange={setSeed}
          placeholder="例如：一个少年在祖传的破剑里发现了一个被囚禁万年的剑灵，剑灵教他失传的御剑术，但每次使用都会吸取他的寿命..."
          rows={4}
        />
        <label className="block text-sm font-medium mt-3 mb-2">题材方向（可选）</label>
        <Input value={genre} onChange={setGenre} placeholder="如：玄幻修仙 / 都市异能 / 科幻" />
        <div className="mt-4">
          <Button onClick={handleGenerate} disabled={sse.streaming || !seed.trim()}>
            {sse.streaming ? (
              <>
                <Loader2 size={16} className="inline mr-1 animate-spin" /> 生成中...
              </>
            ) : (
              <>
                <Sparkles size={16} className="inline mr-1" /> AI 扩展灵感
              </>
            )}
          </Button>
          {sse.streaming && (
            <Button variant="ghost" onClick={sse.stop} className="ml-2">停止</Button>
          )}
        </div>
      </Card>

      {(result || parsed) && (
        <Card className="p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold">扩展结果</h3>
            {parsed && <Badge color="green">已解析</Badge>}
          </div>
          {parsed ? (
            <div className="space-y-3">
              {parsed.main_plot && (
                <div>
                  <div className="text-xs text-gray-500 mb-1">故事主线</div>
                  <p className="text-sm">{String(parsed.main_plot)}</p>
                </div>
              )}
              <div className="grid grid-cols-2 gap-3">
                {parsed.core_conflict && <Field label="核心冲突" value={parsed.core_conflict} />}
                {parsed.protagonist && <Field label="主角雏形" value={parsed.protagonist} />}
                {parsed.selling_point && <Field label="卖点定位" value={parsed.selling_point} />}
                {parsed.genre && <Field label="题材" value={parsed.genre} />}
              </div>
            </div>
          ) : (
            <pre className="text-sm whitespace-pre-wrap font-mono">{result}</pre>
          )}
        </Card>
      )}
    </div>
  )
}

function Field({ label, value }: { label: string; value: unknown }) {
  return (
    <div>
      <div className="text-xs text-gray-500 mb-1">{label}</div>
      <p className="text-sm">{String(value ?? '')}</p>
    </div>
  )
}
