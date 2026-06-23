import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, BookOpen, Trash2 } from 'lucide-react'
import { projectsApi } from '../api/client'
import { useAppStore } from '../stores/appStore'
import { Button, Card, Input, Textarea, Badge, Empty, Loading } from '../components/ui'
import type { ProjectBrief } from '../types'

export default function ProjectsPage() {
  const queryClient = useQueryClient()
  const { setCurrentProject, showToast } = useAppStore()
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ title: '', genre: '', summary: '' })

  const { data: projects, isLoading } = useQuery<ProjectBrief[]>({
    queryKey: ['projects'],
    queryFn: projectsApi.list,
  })

  const createMut = useMutation({
    mutationFn: projectsApi.create,
    onSuccess: (p) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      setShowCreate(false)
      setForm({ title: '', genre: '', summary: '' })
      showToast('success', '项目创建成功')
      setCurrentProject(p.id)
    },
    onError: () => showToast('error', '创建失败'),
  })

  const deleteMut = useMutation({
    mutationFn: projectsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      showToast('success', '已删除')
    },
  })

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold">项目工作台</h2>
        <Button onClick={() => setShowCreate(!showCreate)}>
          <Plus size={16} className="inline mr-1" /> 新建项目
        </Button>
      </div>

      {showCreate && (
        <Card className="p-4 mb-6">
          <div className="space-y-3">
            <Input value={form.title} onChange={(v) => setForm({ ...form, title: v })} placeholder="小说标题" />
            <Input value={form.genre} onChange={(v) => setForm({ ...form, genre: v })} placeholder="题材（如：玄幻/都市/科幻）" />
            <Textarea value={form.summary} onChange={(v) => setForm({ ...form, summary: v })} placeholder="一句话简介" rows={2} />
            <div className="flex gap-2">
              <Button onClick={() => createMut.mutate(form)} disabled={!form.title || createMut.isPending}>
                确认创建
              </Button>
              <Button variant="ghost" onClick={() => setShowCreate(false)}>取消</Button>
            </div>
          </div>
        </Card>
      )}

      {isLoading ? (
        <Loading />
      ) : !projects || projects.length === 0 ? (
        <Empty text="暂无项目，点击右上角「新建项目」开始创作" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {projects.map((p) => (
            <Card key={p.id} className="p-4 hover:shadow-md transition-shadow cursor-pointer group">
              <div onClick={() => setCurrentProject(p.id)}>
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-2">
                    <BookOpen size={18} className="text-primary-500" />
                    <h3 className="font-semibold text-lg">{p.title}</h3>
                  </div>
                  <Badge color={p.status === '完结' ? 'green' : p.status === '连载中' ? 'blue' : 'gray'}>
                    {p.status}
                  </Badge>
                </div>
                <p className="text-sm text-gray-500 mt-2 line-clamp-2">{p.summary || '暂无简介'}</p>
                {p.genre && <div className="mt-2"><Badge color="purple">{p.genre}</Badge></div>}
              </div>
              <div className="flex justify-between items-center mt-3 pt-3 border-t border-gray-100">
                <Button size="sm" variant="ghost" onClick={() => setCurrentProject(p.id)}>进入</Button>
                <button
                  className="text-gray-400 hover:text-red-500 opacity-0 group-hover:opacity-100 transition-opacity"
                  onClick={() => { if (confirm('确认删除该项目？')) deleteMut.mutate(p.id) }}
                >
                  <Trash2 size={16} />
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
