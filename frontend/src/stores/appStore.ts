import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface AppState {
  // 当前项目
  currentProjectId: number | null
  setCurrentProject: (id: number | null) => void
  // 当前章节（编辑器用）
  currentChapterId: number | null
  setCurrentChapter: (id: number | null) => void
  // 全局通知
  toast: { type: 'success' | 'error' | 'info'; message: string } | null
  showToast: (type: 'success' | 'error' | 'info', message: string) => void
  clearToast: () => void
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      currentProjectId: null,
      setCurrentProject: (id) => set({ currentProjectId: id, currentChapterId: null }),
      currentChapterId: null,
      setCurrentChapter: (id) => set({ currentChapterId: id }),
      toast: null,
      showToast: (type, message) => set({ toast: { type, message } }),
      clearToast: () => set({ toast: null }),
    }),
    {
      name: 'novel-app-store',
      partialize: (s) => ({ currentProjectId: s.currentProjectId, currentChapterId: s.currentChapterId }),
    }
  )
)
