export type Agent = {
  id: number
  name: string
  description: string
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
  onCreate: () => void
}

export function AgentCanvas({ agents, loading, selectedId, onSelect, onChat, onRag, onCreate }: AgentCanvasProps) {
  return (
    <div className="absolute left-1/2 top-1/2 w-full max-w-5xl -translate-x-1/2 -translate-y-1/2 px-8">
      {loading ? (
        <div className="flex justify-center"><span className="loading loading-spinner loading-lg text-primary" /></div>
      ) : agents.length === 0 ? (
        <div className="hero rounded-box border border-base-300 bg-base-100/70 py-20 text-center shadow-xl backdrop-blur">
          <div className="hero-content"><div className="max-w-md"><div className="mx-auto mb-5 grid size-16 place-items-center rounded-2xl bg-primary/10 text-3xl text-primary">✦</div><h2 className="text-2xl font-bold">Your canvas is empty</h2><p className="py-4 text-base-content/60">Create an agent and start assembling your AI workspace.</p><button className="btn btn-primary" onClick={onCreate}>Create your first agent</button></div></div>
        </div>
      ) : (
        <div className="flex flex-wrap items-center justify-center gap-5">
          {agents.map((agent) => (
            <button key={agent.id} className={`card w-64 border bg-base-100 text-left shadow-xl transition hover:-translate-y-1 hover:border-primary ${selectedId === agent.id ? 'border-primary ring-2 ring-primary/20' : 'border-base-300'}`} onClick={() => onSelect(agent.id)}>
              <div className="card-body gap-3 p-5">
                <div className="flex items-start justify-between"><div className="grid size-10 place-items-center rounded-xl bg-secondary font-bold text-secondary-content">{agent.provider_company.slice(0, 1)}</div><span className="badge badge-success badge-xs">active</span></div>
                <div><h2 className="card-title text-base">{agent.name}</h2><p className="mt-1 text-xs text-base-content/50">{agent.provider_company} · {agent.slug}</p></div>
                <p className="line-clamp-2 text-xs leading-relaxed text-base-content/60">{agent.description || 'No description added yet.'}</p>
                <span className="btn btn-primary btn-xs mt-1 w-fit" onClick={(event) => { event.stopPropagation(); onChat(agent) }}>Chat with agent</span>
                <span className="btn btn-outline btn-secondary btn-xs mt-1 w-fit" onClick={(event) => { event.stopPropagation(); onRag(agent) }}>RAG stores</span>
              </div>
            </button>
          ))}
          <button className="card w-64 border border-dashed border-primary/40 bg-base-100/50 text-left transition hover:bg-base-100" onClick={onCreate}>
            <div className="card-body items-center justify-center gap-2 p-5 text-center"><span className="text-3xl text-primary">＋</span><h2 className="font-semibold">Add an agent</h2><p className="text-xs text-base-content/50">Connect a new capability</p></div>
          </button>
        </div>
      )}
    </div>
  )
}
