import { BookOpen, CheckCircle2, MessageCircle, Pencil, Plus, Sparkles, Trash2, XCircle } from 'lucide-react'

export type Agent = {
  id: number
  name: string
  description: string
  active: boolean
  provider_company: string
  slug: string
}

type AgentCanvasProps = {
  agents: Agent[]
  loading: boolean
  selectedId?: number
  onSelect: (id: number) => void
  onChat: (agent: Agent) => void
  onRag: (agent: Agent) => void
  onDelete: (agent: Agent) => void
  onEdit: (agent: Agent) => void
  onCreate: () => void
}

export function AgentCanvas({ agents, loading, selectedId, onSelect, onChat, onRag, onDelete, onEdit, onCreate }: AgentCanvasProps) {
  return (
    <div className="absolute inset-0 flex items-center justify-center overflow-y-auto px-4 py-24 sm:px-8">
      {loading ? (
        <div className="flex justify-center"><span className="loading loading-spinner loading-lg text-primary" /></div>
      ) : agents.length === 0 ? (
        <div className="hero w-full max-w-xl rounded-box border border-base-300 bg-base-100/70 py-12 text-center shadow-xl backdrop-blur sm:py-20">
          <div className="hero-content"><div className="max-w-md"><div className="mx-auto mb-5 grid size-16 place-items-center rounded-2xl bg-primary/10 text-primary" aria-hidden="true"><Sparkles size={30} strokeWidth={1.8} /></div><h2 className="text-2xl font-bold">Your canvas is empty</h2><p className="py-4 text-base-content/60">Create an agent and start assembling your AI workspace.</p><button className="btn btn-primary" onClick={onCreate}><Plus size={16} /> Create your first agent</button></div></div>
        </div>
      ) : (
        <div className="grid w-full max-w-6xl grid-cols-[repeat(auto-fit,minmax(min(100%,15rem),1fr))] gap-4 sm:gap-5">
          {agents.map((agent) => (
            <article key={agent.id} className={`card min-w-0 border bg-base-100 text-left shadow-xl transition hover:-translate-y-1 hover:border-primary ${agent.active ? '' : 'opacity-75'} ${selectedId === agent.id ? 'border-primary ring-2 ring-primary/20' : 'border-base-300'}`} onClick={() => onSelect(agent.id)} onKeyDown={(event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); onSelect(agent.id) } }} role="button" tabIndex={0} aria-label={`Select ${agent.name}`}>
              <div className="card-body gap-3 p-4 sm:p-5">
                <div className="flex items-start justify-between"><div className="grid size-10 shrink-0 place-items-center rounded-xl bg-secondary font-bold uppercase text-secondary-content">{agent.provider_company.slice(0, 1)}</div><div className="flex items-center gap-2"><span className={`badge badge-xs ${agent.active ? 'badge-success' : 'badge-ghost'}`}>{agent.active ? <><CheckCircle2 size={11} /> Active</> : <><XCircle size={11} /> Inactive</>}</span><button className="btn btn-ghost btn-xs px-1 text-base-content/50 hover:text-primary" title={`Edit ${agent.name}`} aria-label={`Edit ${agent.name}`} onClick={(event) => { event.stopPropagation(); onEdit(agent) }}><Pencil size={14} /></button><button className="btn btn-ghost btn-xs px-1 text-base-content/50 hover:text-error" title={`Delete ${agent.name}`} aria-label={`Delete ${agent.name}`} onClick={(event) => { event.stopPropagation(); onDelete(agent) }}><Trash2 size={14} /></button></div></div>
                <div className="min-w-0"><h2 className="truncate text-base font-bold">{agent.name}</h2><p className="mt-1 truncate text-xs text-base-content/50">{agent.provider_company} · {agent.slug}</p></div>
                <p className="line-clamp-2 text-xs leading-relaxed text-base-content/60">{agent.description || 'No description added yet.'}</p>
                <div className="mt-1 grid grid-cols-2 gap-2"><button className="btn btn-primary btn-xs" disabled={!agent.active} title={agent.active ? 'Start a conversation' : 'Activate this agent to chat'} onClick={(event) => { event.stopPropagation(); onChat(agent) }}><MessageCircle size={13} /> Chat</button><button className="btn btn-outline btn-secondary btn-xs" onClick={(event) => { event.stopPropagation(); onRag(agent) }}><BookOpen size={13} /> Knowledge</button></div>
              </div>
            </article>
          ))}
          <button className="card min-h-52 border border-dashed border-primary/40 bg-base-100/50 text-left transition hover:bg-base-100" onClick={onCreate}>
            <div className="card-body items-center justify-center gap-2 p-5 text-center"><span className="text-primary" aria-hidden="true"><Plus size={30} strokeWidth={1.8} /></span><h2 className="font-semibold">Add an agent</h2><p className="text-xs text-base-content/50">Connect a new capability</p></div>
          </button>
        </div>
      )}
    </div>
  )
}
