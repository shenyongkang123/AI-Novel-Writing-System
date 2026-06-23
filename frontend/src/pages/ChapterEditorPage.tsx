import { useState, useEffect, useRef } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { FileText, Wand2, Loader2, ShieldCheck, ShieldAlert, Save } from 'lucide-react'
import { chaptersApi, changesApi } from '../api/client'
import { useAppStore } from '../stores/appStore'
import { useSSE } from '../hooks/useSSE'
import { Button, Card, Badge, Empty, Loading, Textarea } from '../components/ui'
import type { Chapter, ChangeRecord } from '../types'

export default function ChapterEditorPage() {
  const { currentProjectId, currentChapterId, showToast, setCurrentChapter } = useAppStore()
  const queryClient = useQueryClient()
  const [content, setContent] = useState('')
  const [gateInfo, setGateInfo] = useState<any>(null)
  const [genContent, setGenContent] = useState('')
  const editorRef = useRef<HTMLTextAreaElement>(null)

  const { data: chapters, isLoading } = useQuery<Chapter[]>({
    queryKey: ['chapters-project', currentProjectId],
    queryFn: () => chaptersApi.byProject(currentProjectId!),
    enabled: !!currentProjectId,
  })

  const { data: chapter } = useQuery<Chapter>({
    queryKey: ['chapter', currentChapterId],
    queryFn: () => chaptersApi.get(currentChapterId!),
    enabled: !!currentChapterId,
  })

  const { data: changes } = useQuery<ChangeRecord[]>({
    queryKey: ['changes', currentChapterId],
    queryFn: () => changesApi.byChapter(currentChapterId!),
    enabled: !!currentChapterId,
  })

  useEffect(() => {
    if (chapter) {
      setContent(chapter.content)
      setGateInfo(chapter.gate_result ? { passed: chapter.status === '已发布', detail: chapter.gate_result } : null)
    }
  }, [chapter])

  const saveMut = useMutation({
    mutationFn: (data: Record<string, unknown>) => chaptersApi.update(currentChapterId!, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chapter', currentChapterId] })
      queryClient.invalidateQueries({ queryKey: ['chapters-project', currentProjectId] })
      showToast('success', '已保存')
    },
  })

  const sse = useSSE({
    onDelta: (t) => setGenContent((p) => p + t),
    onEvent: (evt) => {
      if (evt.type === 'changes') setGateInfo({ changes: evt.data?.changes })
      if (evt.type === 'gate_result') setGateInfo(evt.data)
      if (evt.type === 'snapshot') {
        queryClient.invalidateQueries({ queryKey: ['chapter', currentChapterId] })
      }
    },
    onDone: (data) => {
      queryClient.invalidateQueries({ queryKey: ['chapter', currentChapterId] })
      queryClient.invalidateQueries({ queryKey: ['changes', currentChapterId] })
      queryClient.invalidateQueries({ queryKey: ['chapters-project', currentProjectId] })
      showToast(data?.status === '已发布' ? 'success' : 'error', `章节状态: ${data?.status || '完成'}`)
    },
    onError: (m) => showToast('error', m),
  })

  const handleGenerate = () => {
    if (!currentChapterId) {
      showToast('error', '请先选择章节')
      return
    }
    setGenContent('')
    setGateInfo(null)
    sse.start(`/chapters/${currentChapterId}/generate`)
  }

  const wordCount = content.length

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <FileText className="text-primary-500" />
          <h2 className="text-2xl font-bold">章节编辑器</h2>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => saveMut.mutate({ content })} disabled={!currentChapterId}>
            <Save size={16} className="inline mr-1" /> 保存
          </Button>
          <Button onClick={handleGenerate} disabled={sse.streaming || !currentChapterId}>
            {sse.streaming ? <Loader2 size={16} className="inline mr-1 animate-spin" /> : <Wand2 size={16} className="inline mr-1" />}
            {sse.streaming ? '生成中' : 'AI 生成章节'}
          </Button>
        </div>
      </div>
      <p className="text-sm text-gray-500 mb-6">简化富文本 · AI 流式续写 · 字数统计 · 门禁结果</p>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        {/* 左侧章节列表 */}
        <Card className="p-3 lg:col-span-1 h-fit">
          <h3 className="text-sm font-medium mb-2">章节列表</h3>
          {isLoading ? (
            <Loading />
          ) : !chapters || chapters.length === 0 ? (
            <p className="text-xs text-gray-400">暂无章节，请先在「卷纲/章纲树」生成</p>
          ) : (
            <div className="space-y-1 max-h-96 overflow-auto">
              {chapters.map((ch) => (
                <div
                  key={ch.id}
                  onClick={() => { setCurrentChapter(ch.id); setGenContent('') }}
                  className={`p-2 rounded cursor-pointer text-sm ${
                    currentChapterId === ch.id ? 'bg-primary-50 text-primary-700' : 'hover:bg-gray-50'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span>第{ch.chapter_no}章 {ch.title}</span>
                    <Badge color={ch.status === '已发布' ? 'green' : ch.status === '门禁失败' ? 'red' : 'yellow'}>
                      {ch.status}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* 右侧编辑区 */}
        <div className="lg:col-span-3 space-y-4">
          {!currentChapterId ? (
            <Empty text="← 请从左侧选择一个章节" />
          ) : (
            <>
              {chapter && (
                <div className="flex items-center gap-2 text-sm">
                  <Badge color="blue">第{chapter.chapter_no}章</Badge>
                  <span className="font-medium">{chapter.title}</span>
                  <Badge color={chapter.status === '已发布' ? 'green' : chapter.status === '门禁失败' ? 'red' : 'gray'}>
                    {chapter.status}
                  </Badge>
                  <span className="text-gray-400 ml-auto">{wordCount} 字</span>
                </div>
              )}

              {sse.streaming && genContent && (
                <Card className="p-3 bg-blue-50 border-blue-200">
                  <p className="text-xs text-blue-600 mb-1">AI 流式生成中...</p>
                  <pre className="text-sm whitespace-pre-wrap font-mono max-h-72 overflow-auto">{genContent}</pre>
                </Card>
              )}

              <Card className="p-4">
                <label className="block text-xs text-gray-500 mb-2">正文</label>
                <Textarea
                  value={content}
                  onChange={setContent}
                  rows={18}
                  placeholder="章节正文..."
                  className="font-serif"
                />
              </Card>

              {/* 门禁结果 */}
              {gateInfo && (
                <Card className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    {gateInfo.passed ? (
                      <ShieldCheck className="text-green-600" size={18} />
                    ) : (
                      <ShieldAlert className="text-red-600" size={18} />
                    )}
                    <h3 className="font-semibold">门禁结果</h3>
                    <Badge color={gateInfo.passed ? 'green' : 'red'}>
                      {gateInfo.passed ? '通过' : '未通过'}
                    </Badge>
                  </div>
                  {gateInfo.detail && (
                    <p className="text-sm text-gray-700 whitespace-pre-wrap">{String(gateInfo.detail)}</p>
                  )}
                  {gateInfo.gates && (
                    <div className="space-y-2 mt-2">
                      {gateInfo.gates.map((g: any, i: number) => (
                        <div key={i} className="text-sm">
                          <Badge color={g.passed ? 'green' : 'red'}>{g.gate}</Badge>
                          {g.violations?.map((v: any, j: number) => (
                            <p key={j} className="text-xs text-red-600 ml-2 mt-1">• {v.message}</p>
                          ))}
                        </div>
                      ))}
                    </div>
                  )}
                </Card>
              )}

              {/* 变更记录 */}
              {changes && changes.length > 0 && (
                <Card className="p-4">
                  <h3 className="font-semibold mb-2">变更声明（{changes.length} 条）</h3>
                  <div className="space-y-1 max-h-60 overflow-auto">
                    {changes.map((c) => (
                      <div key={c.id} className="text-xs flex items-center gap-2 py-1 border-b border-gray-50">
                        <Badge color={c.applied ? 'green' : c.rejected ? 'red' : 'yellow'}>{c.change_type}</Badge>
                        <Badge color="gray">{c.op}</Badge>
                        <span className="font-mono">{c.target}</span>
                        {c.rejected && <span className="text-red-500">{c.reject_reason}</span>}
                      </div>
                    ))}
                  </div>
                </Card>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}
