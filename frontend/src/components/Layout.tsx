import { NavLink, useLocation } from 'react-router-dom'
import { BookOpen, Lightbulb, ListTree, FileText, GitBranch, LayoutGrid, Settings } from 'lucide-react'
import { useAppStore } from '../stores/appStore'

const navItems = [
  { to: '/', icon: LayoutGrid, label: '项目工作台', always: true },
  { to: '/inspiration', icon: Lightbulb, label: '灵感变现', needProject: true },
  { to: '/outline', icon: BookOpen, label: '大纲编辑器', needProject: true },
  { to: '/planning', icon: ListTree, label: '卷纲/章纲树', needProject: true },
  { to: '/chapter', icon: FileText, label: '章节编辑器', needProject: true },
  { to: '/snapshot', icon: GitBranch, label: '状态追踪', needProject: true },
  { to: '/settings', icon: Settings, label: '模型配置', always: true },
]

export function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()
  const { currentProjectId, toast, clearToast } = useAppStore()

  return (
    <div className="flex h-screen overflow-hidden">
      {/* 侧边栏 */}
      <aside className="w-56 bg-gray-900 text-gray-300 flex flex-col flex-shrink-0">
        <div className="p-4 border-b border-gray-800">
          <h1 className="text-white font-bold text-lg flex items-center gap-2">
            <BookOpen size={20} className="text-primary-500" />
            AI 小说创作
          </h1>
          <p className="text-xs text-gray-500 mt-1">状态驱动 · MVP</p>
        </div>
        <nav className="flex-1 py-2 overflow-y-auto">
          {navItems.map((item) => {
            const disabled = item.needProject && !currentProjectId
            if (disabled) {
              return (
                <div
                  key={item.to}
                  className="flex items-center gap-3 px-4 py-2.5 text-sm text-gray-600 cursor-not-allowed"
                  title="请先选择项目"
                >
                  <item.icon size={18} />
                  {item.label}
                </div>
              )
            }
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-2.5 text-sm transition-colors ${
                    isActive ? 'bg-primary-600 text-white' : 'hover:bg-gray-800'
                  }`
                }
              >
                <item.icon size={18} />
                {item.label}
              </NavLink>
            )
          })}
        </nav>
        {currentProjectId && (
          <div className="p-3 border-t border-gray-800 text-xs text-gray-500">
            当前项目 ID: {currentProjectId}
          </div>
        )}
      </aside>

      {/* 主内容 */}
      <main className="flex-1 overflow-auto">
        <div className="max-w-6xl mx-auto p-6">{children}</div>
      </main>

      {/* Toast */}
      {toast && (
        <div
          className={`fixed bottom-6 right-6 px-4 py-3 rounded-md shadow-lg text-sm text-white z-50 ${
            toast.type === 'success' ? 'bg-green-600' : toast.type === 'error' ? 'bg-red-600' : 'bg-gray-800'
          }`}
          onClick={clearToast}
        >
          {toast.message}
        </div>
      )}
      {/* 路由调试（开发期） */}
      <div className="hidden">{location.pathname}</div>
    </div>
  )
}
