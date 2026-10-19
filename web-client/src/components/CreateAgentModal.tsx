import type { FormEvent } from 'react'

export type AgentForm = {
  name: string
  description: string
  providerModelId: string
  egressKey: string
}

export type ProviderModel = {
  id: number
  model_name: string
  model_slug: string
}

type CreateAgentModalProps = {
  form: AgentForm
  providers: string[]
  providerModels: ProviderModel[]
  selectedProvider: string
  saving: boolean
  onClose: () => void
  onSubmit: (event: FormEvent<HTMLFormElement>) => void
  onFormChange: (form: AgentForm) => void
  onProviderChange: (provider: string) => void
}

export function CreateAgentModal({
  form,
  providers,
  providerModels,
  selectedProvider,
  saving,
  onClose,
  onSubmit,
  onFormChange,
  onProviderChange,
}: CreateAgentModalProps) {
  return (
    <div className="modal modal-open z-30">
      <div className="modal-box max-w-md">
        <button className="btn btn-sm btn-circle btn-ghost absolute right-3 top-3" onClick={onClose}>✕</button>
        <div className="mb-6"><div className="badge badge-primary badge-outline mb-2">NEW NODE</div><h2 className="text-2xl font-bold">Create an agent</h2><p className="mt-1 text-sm text-base-content/60">Give your new capability a name and a model.</p></div>
        <form className="grid gap-4" onSubmit={onSubmit}>
          <label className="form-control"><span className="label-text text-xs font-semibold">Agent name</span><input className="input input-bordered input-sm mt-1" required minLength={3} value={form.name} onChange={(event) => onFormChange({ ...form, name: event.target.value })} placeholder="Research assistant" /></label>
          <label className="form-control"><span className="label-text text-xs font-semibold">Description</span><textarea className="textarea textarea-bordered mt-1 text-sm" required rows={3} value={form.description} onChange={(event) => onFormChange({ ...form, description: event.target.value })} placeholder="What should this agent help with?" /></label>
          <label className="form-control"><span className="label-text text-xs font-semibold">Provider</span><select className="select select-bordered select-sm mt-1" required value={selectedProvider} onChange={(event) => onProviderChange(event.target.value)}>{providers.map((provider) => <option key={provider} value={provider}>{provider}</option>)}</select></label>
          <label className="form-control"><span className="label-text text-xs font-semibold">Model</span><select className="select select-bordered select-sm mt-1" required value={form.providerModelId} onChange={(event) => onFormChange({ ...form, providerModelId: event.target.value })}>{providerModels.map((model) => <option key={model.id} value={model.id}>{model.model_name}</option>)}</select></label>
          <label className="form-control"><span className="label-text text-xs font-semibold">Egress API key</span><input className="input input-bordered input-sm mt-1" required type="password" value={form.egressKey} onChange={(event) => onFormChange({ ...form, egressKey: event.target.value })} placeholder="Provider key" /></label>
          <div className="modal-action mt-2"><button type="button" className="btn btn-ghost btn-sm" onClick={onClose}>Cancel</button><button className="btn btn-primary btn-sm" disabled={saving}>{saving ? <span className="loading loading-spinner loading-xs" /> : 'Create agent'}</button></div>
        </form>
      </div>
      <div className="modal-backdrop" onClick={onClose} />
    </div>
  )
}
