import { useCallback, useRef, useState } from 'react'
import type { SSEEvent } from '../types'

interface UseSSEOptions {
  onEvent?: (event: SSEEvent) => void
  onDelta?: (token: string) => void
  onDone?: (data: any) => void
  onError?: (message: string) => void
}

interface UseSSEReturn {
  start: (url: string, body?: unknown) => Promise<void>
  streaming: boolean
  stop: () => void
}

/**
 * SSE 流式请求 hook。
 * 后端用 text/event-stream，这里用 fetch + ReadableStream 解析（支持 POST body）。
 */
export function useSSE(options: UseSSEOptions = {}): UseSSEReturn {
  const [streaming, setStreaming] = useState(false)
  const abortRef = useRef<AbortController | null>(null)

  const start = useCallback(
    async (url: string, body?: unknown) => {
      setStreaming(true)
      const controller = new AbortController()
      abortRef.current = controller
      try {
        const resp = await fetch(`/api/v1${url}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: body ? JSON.stringify(body) : undefined,
          signal: controller.signal,
        })
        if (!resp.ok || !resp.body) {
          const text = await resp.text().catch(() => '')
          throw new Error(text || `HTTP ${resp.status}`)
        }
        const reader = resp.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          buffer += decoder.decode(value, { stream: true })
          // 解析 SSE 帧（以 \n\n 分隔）
          const frames = buffer.split('\n\n')
          buffer = frames.pop() || ''
          for (const frame of frames) {
            const evt = parseSSEFrame(frame)
            if (!evt) continue
            options.onEvent?.(evt)
            if (evt.type === 'delta' && evt.data?.token) options.onDelta?.(evt.data.token)
            if (evt.type === 'error') options.onError?.(evt.data?.message || '生成失败')
            if (evt.type === 'done') options.onDone?.(evt.data)
          }
        }
      } catch (e: any) {
        if (e.name !== 'AbortError') {
          options.onError?.(e.message || '请求失败')
        }
      } finally {
        setStreaming(false)
        abortRef.current = null
      }
    },
    [options]
  )

  const stop = useCallback(() => {
    abortRef.current?.abort()
    setStreaming(false)
  }, [])

  return { start, streaming, stop }
}

function parseSSEFrame(frame: string): SSEEvent | null {
  const lines = frame.split('\n')
  let type = 'message'
  let dataStr = ''
  for (const line of lines) {
    if (line.startsWith('event:')) type = line.slice(6).trim()
    else if (line.startsWith('data:')) dataStr += line.slice(5).trim()
  }
  if (!dataStr) return null
  let data: any = dataStr
  try {
    data = JSON.parse(dataStr)
  } catch {
    // 非 JSON，保留原字符串
  }
  return { type, data }
}
