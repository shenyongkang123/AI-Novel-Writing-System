import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { ListTree, Plus, ChevronRight, ChevronDown, Wand2, Loader2, FileText } from 'lucide-react'
import { volumesApi, outlinesApi, chaptersApi } from '../api/client'
import { useAppStore } from '../stores/appStore'
import { useSSE } from '../hooks/useSSE'
import { Button, Card, Badge, Empty, Loading, Input } from '../components/ui'
import type { Volume, ChapterOutline, Chapter } from '../types'

export default function PlanningTreePage() {
  const navigate = useNavigate()
  const { currentProjectId, showToast, setCurrentChapter } = useAppStore()
  const queryClient = useQueryClient()
  const [expandedVolume, setExpandedVolume] = useState<number | null>(null)
  const [rawText, setRawText] = useState('')
  const [streamingVol, setStreamingVol] = useState<number | null>(null)

  const { data: outline } = useQuery({
    queryKey: ['outline', currentProjectId],
    queryFn: () => outlinesApi.getByProject(currentProjectId!),
    enabled: !!currentProjectId,
  })

  const { data: volumes, isLoading } = useQuery<Volume[]>({
    queryKey: ['volumes', currentProjectId],
    queryFn: () => volumesApi.byProject(currentProjectId!),
    enabled: !!currentProjectId,
  })

  const createVolumeMut = useMutation({
    mutationFn: () => {
      const nextNo = (volumes?.length || 0) + 1
      return volumesApi.create(outline!.id, nextNo)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['volumes', currentProjectId] })
      showToast('success', '已新建卷')
    },
    onError: () => showToast('error', '需先创建大纲'),
  })

  const sse = useSSE({
    onDelta: (t) => setRawText((p) => p + t),
    onDone: () => {
      queryClient.invalidateQueries({ queryKey: ['volumes', currentProjectId] })
      queryClient.invalidateQueries({ queryKey: ['chapter-outlines', streamingVol] })
      setStreamingVol(null)
      showToast('success', '章纲生成完成')
    },
    onError: (m) => { setStreamingVol(null); showToast('error', m) },
  })

  const expandVolume = async (volId: number) => {
    setExpandedVolume(expandedVolume === volId ? null : volId)
  }

  const handleExpandVolume = (volId: number) => {
    setRawText('')
    setStreamingVol(volId)
    sse.start(`/volumes/${volId}/expand`)
  }

  const handleGenChapterOutline = (volId: number) => {
    const nextNo = 1 // 简化：实际应查询已有数量
    setRawText('')
    setStreamingVol(volId)
    sse.start(`/volumes/${volId}/chapter-outlines/generate`, undefined)
    // 注：章纲数由后端递增，这里用 query param
  }

  if (!outline) {
    return (
      <div>
        <h2 className="text-2xl font-bold mb-6">卷纲 / 章纲树</h2>
        <Card className="p-8 text-center text-gray-500">请先在「大纲编辑器」创建大纲</Card>
      </div>
    )
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <ListTree className="text-primary-500" />
          <h2 className="text-2xl font-bold">卷纲 / 章纲树</h2>
        </div>
        <Button onClick={() => createVolumeMut.mutate()} disabled={createVolumeMut.isPending}>
          <Plus size={16} className="inline mr-1" /> 新建卷
        </Button>
      </div>
      <p className="text-sm text-gray-500 mb-6">大纲 → 卷 → 章纲 → 章节 四层规划</p>

      {isLoading ? (
        <Loading />
      ) : !volumes || volumes.length === 0 ? (
        <Empty text="暂无卷，点击右上角「新建卷」开始" />
      ) : (
        <div className="space-y-3">
          {volumes.map((vol) => (
            <Card key={vol.id} className="overflow-hidden">
              <div
                className="flex items-center justify-between p-4 cursor-pointer hover:bg-gray-50"
                onClick={() => expandVolume(vol.id)}
              >
                <div className="flex items-center gap-2">
                  {expandedVolume === vol.id ? <ChevronDown size={18} /> : <ChevronRight size={18} />}
                  <Badge color="blue">第{vol.volume_no}卷</Badge>
                  <span className="font-medium">{vol.title}</span>
                  <Badge color={vol.status === '生效' ? 'green' : 'gray'}>{vol.status}</Badge>
                </div>
                <div className="flex gap-2" onClick={(e) => e.stopPropagation()}>
                  <Button size="sm" variant="ghost" onClick={() => handleExpandVolume(vol.id)} disabled={sse.streaming}>
                    {streamingVol === vol.id && sse.streaming ? <Loader2 size={14} className="animate-spin" /> : <Wand2 size={14} />}
                    扩写卷纲
                  </Button>
                  <Button size="sm" variant="ghost" onClick={() => handleGenChapterOutline(vol.id)} disabled={sse.streaming}>
                    生成章纲
                  </Button>
                </div>
              </div>

              {expandedVolume === vol.id && (
                <div className="border-t border-gray-100 p-4 bg-gray-50">
                  {vol.content && (
                    <div className="mb-3">
                      <div className="text-xs text-gray-500 mb-1">卷纲内容</div>
                      <p className="text-sm whitespace-pre-wrap">{vol.content}</p>
                    </div>
                  )}
                  <ChapterOutlineList volumeId={vol.id} />
                </div>
              )}
            </Card>
          ))}
        </div>
      )}

      {sse.streaming && rawText && (
        <Card className="p-4 mt-4 bg-blue-50 border-blue-200">
          <p className="text-xs text-blue-600 mb-2">流式生成中...</p>
          <pre className="text-xs whitespace-pre-wrap font-mono max-h-60 overflow-auto">{rawText}</pre>
        </Card>
      )}
    </div>
  )
}

function ChapterOutlineList({ volumeId }: { volumeId: number }) {
  const navigate = useNavigate()
  const { showToast, setCurrentChapter } = useAppStore()
  const queryClient = useQueryClient()
  const { data: chapterOutlines } = useQuery<ChapterOutline[]>({
    queryKey: ['chapter-outlines', volumeId],
    queryFn: () => volumesApi.chapterOutlines(volumeId),
  })
  const { data: chapters } = useQuery<Chapter[]>({
    queryKey: ['chapters', volumeId],
    queryFn: () => chaptersApi.byVolume(volumeId),
  })

  const createChapterMut = useMutation({
    mutationFn: (coId: number) => chaptersApi.createForOutline(coId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chapters', volumeId] })
      showToast('success', '章节记录已创建')
    },
  })

  if (!chapterOutlines || chapterOutlines.length === 0) {
    return <p className="text-sm text-gray-400">暂无章纲，点击「生成章纲」</p>
  }

  return (
    <div className="space-y-2">
      <div className="text-xs text-gray-500 mb-1">章纲列表</div>
      {chapterOutlines.map((co) => {
        const chapter = chapters?.find((c) => c.chapter_outline_id === co.id)
        return (
          <div key={co.id} className="flex items-center justify-between bg-white p-3 rounded border border-gray-200">
            <div className="flex items-center gap-2">
              <FileText size={14} className="text-gray-400" />
              <span className="text-sm font-medium">第{co.chapter_no}章 {co.title}</span>
              {chapter && <Badge color={chapter.status === '已发布' ? 'green' : 'yellow'}>{chapter.status}</Badge>}
            </div>
            <div className="flex gap-1">
              {!chapter && (
                <Button size="sm" variant="ghost" onClick={() => createChapterMut.mutate(co.id)}>
                  建章节
                </Button>
              )}
              {chapter && (
                <Button size="sm" variant="ghost" onClick={() => {
                  setCurrentChapter(chapter.id)
                  navigate('/chapter')
                }}>
                  编辑
                </Button>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}
