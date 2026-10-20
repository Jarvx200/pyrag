import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import type { Agent } from './AgentCanvas'

type ChatMessage = {
  role: 'user' | 'agent'
  content: string
}

type ConversationMessage = {
  id: number
  content: string
  sender: string
}

type Conversation = {
  id: number
  date: string
  title: string
}

type AgentChatModalProps = {
  agent: Agent
  apiBase: string
  companyId: string
  onClose: () => void
  onError: (message: string) => void
}

export function AgentChatModal({ agent, apiBase, companyId, onClose, onError }: AgentChatModalProps) {
  const [conversationId, setConversationId] = useState<number>()
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [loadingConversation, setLoadingConversation] = useState(false)
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [loadingConversations, setLoadingConversations] = useState(true)

  const loadConversation = useCallback(async (id: number, signal?: AbortSignal) => {
    setLoadingConversation(true)
    try {
      const response = await fetch(`${apiBase}/api/v1/agent/company/${companyId}/agent/${agent.id}/conv/${id}`, { signal })
      if (!response.ok) throw new Error(`Could not load conversation (${response.status})`)
      const conversation = await response.json() as ConversationMessage[]
      setMessages(conversation.map((item) => ({
        role: item.sender.toUpperCase() === 'USER' ? 'user' : 'agent',
        content: item.content,
      })))
    } catch (requestError) {
      if (requestError instanceof DOMException && requestError.name === 'AbortError') return
      onError(requestError instanceof Error ? requestError.message : 'Could not load conversation')
    } finally {
      if (!signal?.aborted) setLoadingConversation(false)
    }
  }, [agent.id, apiBase, companyId, onError])

  useEffect(() => {
    const loadConversations = async () => {
      try {
        const response = await fetch(`${apiBase}/api/v1/agent/company/${companyId}/agent/${agent.id}/conversations`)
        if (!response.ok) throw new Error(`Could not load conversations (${response.status})`)
        const data = await response.json() as Conversation[]
        setConversations(data)
        const initialConversationId = data.at(-1)?.id
        setConversationId(initialConversationId)
        if (initialConversationId) await loadConversation(initialConversationId)
      } catch (requestError) {
        onError(requestError instanceof Error ? requestError.message : 'Could not load conversations')
      } finally {
        setLoadingConversations(false)
      }
    }
    void loadConversations()
  }, [agent.id, apiBase, companyId, loadConversation, onError])

  const sendMessage = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const message = text.trim()
    if (!message || sending) return

    setMessages((current) => [...current, { role: 'user', content: message }])
    setText('')
    setSending(true)
    try {
      const endpoint = conversationId
        ? `${apiBase}/api/v1/agent/company/${companyId}/agent/${agent.id}/query/${conversationId}`
        : `${apiBase}/api/v1/agent/company/${companyId}/agent/${agent.id}/query`
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: message }),
      })
      if (!response.ok) throw new Error(`Could not send message (${response.status})`)
      const result = await response.json() as { conv_id?: number; reply?: { content: string }; content?: string }
      const nextConversationId = conversationId ?? result.conv_id
      if (!nextConversationId) throw new Error('The API did not return a conversation ID')
      setConversationId(nextConversationId)
      if (!conversationId) {
        setConversations((current) => [{ id: nextConversationId, date: new Date().toISOString(), title: 'Unnamed' }, ...current])
      }
      await loadConversation(nextConversationId)
    } catch (requestError) {
      onError(requestError instanceof Error ? requestError.message : 'Could not send message')
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="modal modal-open z-30">
      <div className="modal-box flex max-h-[80vh] max-w-2xl flex-col p-0">
        <div className="flex items-center gap-3 border-b border-base-300 px-6 py-4">
          <div className="grid size-10 place-items-center rounded-xl bg-secondary font-bold text-secondary-content">{agent.provider_company.slice(0, 1)}</div>
          <div className="min-w-0 flex-1"><h2 className="font-bold">{agent.name}</h2><p className="truncate text-xs text-base-content/50">{agent.provider_company} · {agent.slug}</p></div>
          <button className="btn btn-sm btn-circle btn-ghost" onClick={onClose}>✕</button>
        </div>
        <div className="border-b border-base-300 px-6 py-3">
          <select
            className="select select-bordered select-sm w-full"
            value={conversationId ?? ''}
            disabled={loadingConversations || sending}
            onChange={(event) => {
              const value = event.target.value
              setMessages([])
              setConversationId(value ? Number(value) : undefined)
              if (value) void loadConversation(Number(value))
            }}
          >
            <option value="">{loadingConversations ? 'Loading conversations...' : 'New conversation'}</option>
            {conversations.map((conversation) => (
              <option key={conversation.id} value={conversation.id}>
                {conversation.title} · {new Date(conversation.date).toLocaleString()}
              </option>
            ))}
          </select>
        </div>
        <div className="flex min-h-72 flex-1 flex-col gap-3 overflow-y-auto px-6 py-5">
          {loadingConversation ? <div className="m-auto"><span className="loading loading-spinner text-primary" /></div> : messages.length === 0 ? <div className="m-auto text-center text-sm text-base-content/50"><div className="mb-2 text-3xl">✦</div><p>Send a message to start a conversation.</p></div> : messages.map((item, index) => <div key={`${item.role}-${index}`} className={`chat ${item.role === 'user' ? 'chat-end' : 'chat-start'}`}><div className={`chat-bubble ${item.role === 'user' ? 'chat-bubble-primary' : ''}`}>{item.content}</div></div>)}
          {sending && <div className="chat chat-start"><div className="chat-bubble"><span className="loading loading-dots loading-sm" /></div></div>}
        </div>
        <form className="flex gap-2 border-t border-base-300 p-4" onSubmit={sendMessage}>
          <input className="input input-bordered input-sm flex-1" value={text} onChange={(event) => setText(event.target.value)} placeholder={`Message ${agent.name}...`} disabled={sending} />
          <button className="btn btn-primary btn-sm" disabled={!text.trim() || sending}>Send</button>
        </form>
      </div>
      <div className="modal-backdrop" onClick={onClose} />
    </div>
  )
}
