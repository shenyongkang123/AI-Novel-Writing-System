import { useQuery } from '@tanstack/react-query'
import { GitBranch, Users, MapPin, Eye, Swords, Clock, Package } from 'lucide-react'
import { snapshotsApi, changesApi } from '../api/client'
import { useAppStore } from '../stores/appStore'
import { Card, Badge, Empty, Loading } from '../components/ui'
import type { FactSnapshot, ChangeRecord } from '../types'

export default function SnapshotPage() {
  const { currentProjectId } = useAppStore()

  const { data: snapshots, isLoading } = useQuery<FactSnapshot[]>({
    queryKey: ['snapshots', currentProjectId],
    queryFn: () => snapshotsApi.byProject(currentProjectId!),
    enabled: !!currentProjectId,
  })

  const { data: changes } = useQuery<ChangeRecord[]>({
    queryKey: ['changes-project', currentProjectId],
    queryFn: () => changesApi.byProject(currentProjectId!),
    enabled: !!currentProjectId,
  })

  if (isLoading) return <Loading />

  const latest = snapshots && snapshots.length > 0 ? snapshots[snapshots.length - 1] : null

  return (
    <div>
      <div className="flex items-center gap-2 mb-2">
        <GitBranch className="text-primary-500" />
        <h2 className="text-2xl font-bold">状态追踪面板</h2>
      </div>
      <p className="text-sm text-gray-500 mb-6">6 维事实快照 · 每章回写 · 不靠 LLM 记忆</p>

      {!latest ? (
        <Empty text="暂无快照，生成章节并门禁通过后自动产生" />
      ) : (
        <>
          <Card className="p-3 mb-6 flex items-center gap-4 text-sm">
            <Badge color="blue">最新快照 #{latest.snapshot_no}</Badge>
            <span className="text-gray-500">章节 ID: {latest.chapter_id || '-'}</span>
            <span className="text-gray-500">共 {snapshots?.length} 份快照</span>
            <span className="text-gray-500">共 {changes?.length || 0} 条变更记录</span>
          </Card>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* 维1: 角色状态 */}
            <DimCard
              icon={Users}
              title="角色状态"
              color="blue"
              data={latest.char_state}
              render={(v) => (
                <div>
                  <div className="font-medium">{v.realm || '未知境界'}</div>
                  {v.abilities && <div className="text-xs text-gray-500">能力: {(v.abilities as string[]).join('、')}</div>}
                  {v.mood && <div className="text-xs text-gray-500">心境: {v.mood}</div>}
                </div>
              )}
            />

            {/* 维2: 角色位置 */}
            <DimCard
              icon={MapPin}
              title="角色位置"
              color="green"
              data={latest.char_location}
              render={(v) => (
                <span>{typeof v === 'string' ? v : (v as any)?.location || JSON.stringify(v)}</span>
              )}
            />

            {/* 维3: 角色外貌 */}
            <DimCard
              icon={Eye}
              title="角色外貌"
              color="purple"
              data={latest.char_appearance}
              render={(v) => (
                <span className="text-xs">{JSON.stringify(v)}</span>
              )}
            />

            {/* 维4: 冲突进度 */}
            <DimCard
              icon={Swords}
              title="冲突进度"
              color="red"
              data={latest.conflict_progress}
              render={(v) => (
                <div>
                  <Badge color={(v as any).status === '进行中' ? 'yellow' : 'gray'}>
                    {(v as any).status || (v as any).stage || '未知'}
                  </Badge>
                  {(v as any).progress && <span className="text-xs ml-2">{(v as any).progress}</span>}
                </div>
              )}
            />

            {/* 维5: 伏笔状态 */}
            <DimCard
              icon={Clock}
              title="伏笔状态"
              color="yellow"
              data={latest.foreshadow_state}
              render={(v) => {
                const status = (v as any).status
                const color = status === 'resolved' ? 'green' : status === 'advanced' ? 'blue' : 'yellow'
                return <Badge color={color}>{status || '未知'}</Badge>
              }}
            />

            {/* 维6: 物品状态 */}
            <DimCard
              icon={Package}
              title="物品状态"
              color="gray"
              data={latest.item_state}
              render={(v) => (
                <div>
                  <div className="font-medium">{(v as any).name || '-'}</div>
                  <div className="text-xs text-gray-500">持有: {(v as any).owner || '-'} · 状态: {(v as any).status || '-'}</div>
                </div>
              )}
            />
          </div>

          {/* 快照历史 */}
          <Card className="p-4 mt-6">
            <h3 className="font-semibold mb-3">快照历史链（{snapshots?.length}）</h3>
            <div className="space-y-1 max-h-60 overflow-auto">
              {(snapshots || []).slice().reverse().map((s) => (
                <div key={s.id} className="flex items-center gap-2 text-xs py-1 border-b border-gray-50">
                  <Badge color="blue">#{s.snapshot_no}</Badge>
                  <span className="text-gray-500">章节 {s.chapter_id || '-'}</span>
                  <span className="text-gray-400 ml-auto">{s.created_at?.slice(0, 19)}</span>
                </div>
              ))}
            </div>
          </Card>
        </>
      )}
    </div>
  )
}

function DimCard({
  icon: Icon,
  title,
  color,
  data,
  render,
}: {
  icon: any
  title: string
  color: string
  data?: Record<string, unknown> | null
  render: (v: any) => React.ReactNode
}) {
  const entries = data ? Object.entries(data) : []
  return (
    <Card className="p-4">
      <div className="flex items-center gap-2 mb-3">
        <Icon size={16} className={`text-${color}-500`} />
        <h3 className="font-semibold text-sm">{title}</h3>
        <Badge color={color}>{entries.length}</Badge>
      </div>
      {entries.length === 0 ? (
        <p className="text-xs text-gray-400">（空）</p>
      ) : (
        <div className="space-y-2">
          {entries.map(([key, val]) => (
            <div key={key} className="flex items-start gap-2 p-2 bg-gray-50 rounded">
              <code className="text-xs text-gray-600 bg-white px-1 rounded">{key}</code>
              <div className="flex-1 text-sm">{render(val)}</div>
            </div>
          ))}
        </div>
      )}
    </Card>
  )
}
