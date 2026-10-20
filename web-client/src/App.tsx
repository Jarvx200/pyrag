import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { AgentCanvas, type Agent } from './components/AgentCanvas'
import { CreateAgentModal, type AgentForm, type ProviderModel } from './components/CreateAgentModal'
import { AgentChatModal } from './components/AgentChatModal'
import { AgentRagModal } from './components/AgentRagModal'
import { EditAgentModal, type AgentEditForm } from './components/EditAgentModal'

const apiBase = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '')
const companyId = import.meta.env.VITE_COMPANY_ID ?? '1'

const initialForm: AgentForm = { name: '', description: '', providerModelId: '', egressKey: '' }

function App() {
  const [agents, setAgents] = useState<Agent[]>([])
  const [selectedId, setSelectedId] = useState<number>()
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState(initialForm)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [providers, setProviders] = useState<string[]>([])
  const [providerModels, setProviderModels] = useState<ProviderModel[]>([])
  const [selectedProvider, setSelectedProvider] = useState('')
  const [chatAgent, setChatAgent] = useState<Agent>()
  const [ragAgent, setRagAgent] = useState<Agent>()
  const [editAgent, setEditAgent] = useState<Agent>()
  const [editForm, setEditForm] = useState<AgentEditForm>({ name: '', description: '', active: true, egressKey: '' })

  const deleteAgent = async (agent: Agent) => {
    if (!window.confirm(`Delete ${agent.name}? This cannot be undone.`)) return
    try {
      const response = await fetch(`${apiBase}/api/v1/agent/company/${companyId}/agent/${agent.id}`, { method: 'DELETE' })
      if (!response.ok) throw new Error(`Could not delete agent (${response.status})`)
      setAgents((current) => current.filter((item) => item.id !== agent.id))
      setSelectedId((current) => current === agent.id ? undefined : current)
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : 'Could not delete agent')
    }
  }

  const openEditAgent = (agent: Agent) => {
    setEditAgent(agent)
    setEditForm({ name: agent.name, description: agent.description, active: agent.active, egressKey: '' })
  }

  const updateAgent = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!editAgent) return
    setSaving(true)
    setError('')
    try {
      const payload: Record<string, string | boolean> = {
        name: editForm.name,
        description: editForm.description,
        active: editForm.active,
      }
      if (editForm.egressKey.trim()) payload.egress_key = editForm.egressKey
      const response = await fetch(`${apiBase}/api/v1/agent/company/${companyId}/agent/${editAgent.id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!response.ok) throw new Error(`Could not update agent (${response.status})`)
      setAgents((current) => current.map((agent) => agent.id === editAgent.id ? { ...agent, name: editForm.name, description: editForm.description, active: editForm.active } : agent))
      setEditAgent(undefined)
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : 'Could not update agent')
    } finally {
      setSaving(false)
    }
  }

  useEffect(() => {
    const loadAgents = async () => {
      try {
        const response = await fetch(`${apiBase}/api/v1/agent/company/${companyId}`)
        if (!response.ok) throw new Error(`Could not load agents (${response.status})`)
        const data = (await response.json()) as Agent[]
        setAgents(data)
        setSelectedId(data[0]?.id)
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : 'Could not load agents')
      } finally {
        setLoading(false)
      }
    }
    void loadAgents()
  }, [])

  useEffect(() => {
    const loadProviders = async () => {
      try {
        const response = await fetch(`${apiBase}/api/v1/agent/providers`)
        if (!response.ok) throw new Error(`Could not load providers (${response.status})`)
        const data = (await response.json()) as string[]
        setProviders(data)
        setSelectedProvider(data[0] ?? '')
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : 'Could not load providers')
      }
    }
    void loadProviders()
  }, [])

  useEffect(() => {
    if (!selectedProvider) return
    const loadModels = async () => {
      try {
        const response = await fetch(`${apiBase}/api/v1/agent/providers/${encodeURIComponent(selectedProvider)}/models`)
        if (!response.ok) throw new Error(`Could not load models (${response.status})`)
        const data = (await response.json()) as ProviderModel[]
        setProviderModels(data)
        setForm((current) => ({ ...current, providerModelId: data[0] ? String(data[0].id) : '' }))
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : 'Could not load models')
      }
    }
    void loadModels()
  }, [selectedProvider])

  const createAgent = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      const response = await fetch(`${apiBase}/api/v1/agent/company/${companyId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: form.name,
          description: form.description,
          provider_model_id: Number(form.providerModelId),
          egress_key: form.egressKey,
          key_id: null,
        }),
      })
      if (!response.ok) throw new Error(`Could not create agent (${response.status})`)

      const result = (await response.json()) as { id: number }
      const model = providerModels.find((item) => String(item.id) === form.providerModelId)
      const newAgent = { id: result.id, name: form.name, description: form.description, active: true, provider_company: selectedProvider, slug: model?.model_name ?? form.providerModelId }
      setAgents((current) => [...current, newAgent])
      setSelectedId(result.id)
      setShowCreate(false)
      setForm(initialForm)
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : 'Could not create agent')
    } finally {
      setSaving(false)
    }
  }

  return (
    <main className="relative min-h-screen overflow-hidden bg-base-200 text-base-content">
      <div className="canvas-dots absolute inset-0" />

      <div className="absolute left-6 top-6 z-10 flex items-center gap-3 rounded-box bg-base-100/90 px-4 py-3 shadow-lg backdrop-blur">
        <span className="grid size-8 place-items-center rounded-lg bg-primary text-lg font-black italic text-primary-content">p</span>
        <div><h1 className="font-bold leading-none tracking-tight">Agent canvas</h1><p className="mt-1 text-xs text-base-content/50">Build your AI workspace</p></div>
      </div>

      <div className="absolute right-6 top-6 z-10 flex items-center gap-3">
        <div className="badge badge-success badge-outline gap-2 bg-base-100/80 py-3 text-xs"><span className="size-1.5 rounded-full bg-success" /> API connected</div>
        <button className="btn btn-primary btn-sm shadow-lg" onClick={() => { setError(''); setShowCreate(true) }}>＋ New agent</button>
      </div>

      <section className="relative min-h-screen" aria-label="Agent canvas">
        <AgentCanvas agents={agents} loading={loading} selectedId={selectedId} onSelect={setSelectedId} onChat={setChatAgent} onRag={setRagAgent} onDelete={deleteAgent} onEdit={openEditAgent} onCreate={() => setShowCreate(true)} />
      </section>

      {error && <div role="alert" className="alert alert-error fixed bottom-6 left-6 z-20 w-auto max-w-sm shadow-lg"><span>{error}</span></div>}

      {showCreate && <CreateAgentModal form={form} providers={providers} providerModels={providerModels} selectedProvider={selectedProvider} saving={saving} onClose={() => setShowCreate(false)} onSubmit={createAgent} onFormChange={setForm} onProviderChange={setSelectedProvider} />}
      {chatAgent && <AgentChatModal agent={chatAgent} apiBase={apiBase} companyId={companyId} onClose={() => setChatAgent(undefined)} onError={setError} />}
      {ragAgent && <AgentRagModal agent={ragAgent} apiBase={apiBase} companyId={companyId} onClose={() => setRagAgent(undefined)} onError={setError} />}
      {editAgent && <EditAgentModal agent={editAgent} form={editForm} saving={saving} onClose={() => setEditAgent(undefined)} onSubmit={updateAgent} onFormChange={setEditForm} />}
    </main>
  )
}

export default App
