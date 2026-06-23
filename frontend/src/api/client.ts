import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
})

export default api

// ===== 项目 =====
export const projectsApi = {
  list: () => api.get('/projects').then((r) => r.data),
  get: (id: number) => api.get(`/projects/${id}`).then((r) => r.data),
  create: (data: { title: string; genre?: string; summary?: string }) =>
    api.post('/projects', data).then((r) => r.data),
  update: (id: number, data: Record<string, unknown>) =>
    api.patch(`/projects/${id}`, data).then((r) => r.data),
  delete: (id: number) => api.delete(`/projects/${id}`),
}

// ===== 大纲 =====
export const outlinesApi = {
  getByProject: (projectId: number) =>
    api.get(`/outlines/by-project/${projectId}`).then((r) => r.data),
  create: (projectId: number) =>
    api.post(`/outlines/by-project/${projectId}`).then((r) => r.data),
  update: (id: number, data: Record<string, unknown>) =>
    api.patch(`/outlines/${id}`, data).then((r) => r.data),
}

// ===== 卷 =====
export const volumesApi = {
  byProject: (projectId: number) =>
    api.get(`/volumes/by-project/${projectId}`).then((r) => r.data),
  get: (id: number) => api.get(`/volumes/${id}`).then((r) => r.data),
  create: (outlineId: number, volumeNo: number, title?: string) =>
    api
      .post(`/outlines/${outlineId}/volumes`, null, { params: { volume_no: volumeNo, title } })
      .then((r) => r.data),
  update: (id: number, data: Record<string, unknown>) =>
    api.patch(`/volumes/${id}`, data).then((r) => r.data),
  chapterOutlines: (volumeId: number) =>
    api.get(`/volumes/${volumeId}/chapter-outlines`).then((r) => r.data),
  createChapterOutline: (volumeId: number, chapterNo: number, title?: string) =>
    api
      .post(`/volumes/${volumeId}/chapter-outlines`, { chapter_no: chapterNo, title: title || '' })
      .then((r) => r.data),
  updateChapterOutline: (coId: number, data: Record<string, unknown>) =>
    api.patch(`/volumes/chapter-outlines/${coId}`, data).then((r) => r.data),
}

// ===== 章节 =====
export const chaptersApi = {
  byVolume: (volumeId: number) =>
    api.get(`/chapters/by-volume/${volumeId}`).then((r) => r.data),
  byProject: (projectId: number) =>
    api.get(`/chapters/by-project/${projectId}`).then((r) => r.data),
  get: (id: number) => api.get(`/chapters/${id}`).then((r) => r.data),
  update: (id: number, data: Record<string, unknown>) =>
    api.patch(`/chapters/${id}`, data).then((r) => r.data),
  createForOutline: (coId: number) =>
    api.post(`/chapter-outlines/${coId}/chapter`).then((r) => r.data),
}

// ===== 快照 =====
export const snapshotsApi = {
  byProject: (projectId: number) =>
    api.get(`/snapshots/by-project/${projectId}`).then((r) => r.data),
  latest: (projectId: number) =>
    api.get(`/snapshots/latest/${projectId}`).then((r) => r.data),
}

// ===== 变更记录 =====
export const changesApi = {
  byChapter: (chapterId: number) =>
    api.get(`/changes/by-chapter/${chapterId}`).then((r) => r.data),
  byProject: (projectId: number) =>
    api.get(`/changes/by-project/${projectId}`).then((r) => r.data),
}

// ===== 模型配置 =====
export const modelConfigsApi = {
  list: () => api.get('/model-configs').then((r) => r.data),
  upsert: (taskType: string, data: Record<string, unknown>) =>
    api.put(`/model-configs/${taskType}`, data).then((r) => r.data),
}

// ===== 工作流 =====
export const workflowApi = {
  list: (params: { project_id?: number; chapter_id?: number }) =>
    api.get('/workflow-runs', { params }).then((r) => r.data),
}

// ===== 根信息 =====
export const rootApi = {
  info: () => api.get('/').then((r) => r.data),
}
