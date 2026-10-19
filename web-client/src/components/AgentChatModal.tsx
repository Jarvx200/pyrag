import { useState } from 'react'
import type { FormEvent } from 'react'
import type { Agent } from './AgentCanvas'

type ChatMessage = {
  role: 'user' | 'agent'
  content: string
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
      if (result.conv_id) setConversationId(result.conv_id)
      setMessages((current) => [...current, { role: 'agent', content: result.reply?.content ?? result.content ?? 'No response received.' }])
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
        <div className="flex min-h-72 flex-1 flex-col gap-3 overflow-y-auto px-6 py-5">
          {messages.length === 0 ? <div className="m-auto text-center text-sm text-base-content/50"><div className="mb-2 text-3xl">✦</div><p>Send a message to start a conversation.</p></div> : messages.map((item, index) => <div key={`${item.role}-${index}`} className={`chat ${item.role === 'user' ? 'chat-end' : 'chat-start'}`}><div className={`chat-bubble ${item.role === 'user' ? 'chat-bubble-primary' : ''}`}>{item.content}</div></div>)}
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
