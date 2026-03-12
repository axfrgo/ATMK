'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Key, Plus, Trash2, Copy, Check, Shield } from 'lucide-react'

const API_BASE = 'http://localhost:8080/api'

export default function SettingsPage() {
    const queryClient = useQueryClient()
    const [newKeyName, setNewKeyName] = useState('')
    const [generatedKey, setGeneratedKey] = useState<string | null>(null)
    const [copied, setCopied] = useState(false)

    const { data: keysData, isLoading } = useQuery({
        queryKey: ['api-keys'],
        queryFn: async () => {
            const res = await fetch(`${API_BASE}/keys`)
            return res.json()
        }
    })

    const createKeyMutation = useMutation({
        mutationFn: async (name: string) => {
            const res = await fetch(`${API_BASE}/keys`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name })
            })
            if (!res.ok) throw new Error('Generation failed')
            return res.json()
        },
        onSuccess: (data) => {
            if (data.success) {
                setGeneratedKey(data.key)
                queryClient.invalidateQueries({ queryKey: ['api-keys'] })
                setNewKeyName('')
            }
        },
        onError: (error: any) => {
            alert(error.message || 'Failed to create key')
        }
    })

    const revokeKeyMutation = useMutation({
        mutationFn: async (id: number) => {
            const res = await fetch(`${API_BASE}/keys/${id}`, {
                method: 'DELETE'
            })
            if (!res.ok) throw new Error('Revocation failed')
            return res.json()
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['api-keys'] })
        },
        onError: (error: any) => {
            alert(error.message || 'Failed to revoke key')
        }
    })

    const copyToClipboard = (text: string) => {
        navigator.clipboard.writeText(text)
        setCopied(true)
        setTimeout(() => setCopied(false), 2000)
    }

    const keys = keysData?.data || []

    return (
        <div className="max-w-5xl mx-auto px-6 py-10">
            <div className="flex items-center gap-3 mb-10">
                <div className="p-3 bg-zinc-900/50 rounded-xl border border-zinc-800">
                    <Shield className="w-6 h-6 text-zinc-400" />
                </div>
                <div>
                    <h1 className="text-3xl font-bold text-white tracking-tight">Security & API Keys</h1>
                    <p className="text-zinc-500 text-sm">Manage your access tokens and project security</p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Key Generation */}
                <div className="lg:col-span-1 space-y-6">
                    <div className="glass-panel p-6">
                        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                            <Plus className="w-4 h-4 text-cyan-400" />
                            Generate New Key
                        </h2>
                        <div className="space-y-4">
                            <div>
                                <label className="text-xs font-medium text-zinc-500 uppercase tracking-wider block mb-2">Key Name</label>
                                <input
                                    type="text"
                                    value={newKeyName}
                                    onChange={(e) => setNewKeyName(e.target.value)}
                                    placeholder="e.g. Production Agent"
                                    className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-4 py-2.5 text-zinc-300 focus:outline-none focus:border-cyan-500/50 transition-colors"
                                />
                            </div>
                            <button
                                onClick={() => createKeyMutation.mutate(newKeyName)}
                                disabled={!newKeyName || createKeyMutation.isPending}
                                className="w-full bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-zinc-950 font-bold py-2.5 rounded-lg transition-all shadow-[0_0_20px_rgba(34,211,238,0.2)]"
                            >
                                {createKeyMutation.isPending ? 'Generating...' : 'Create Secret Key'}
                            </button>
                        </div>
                    </div>

                    {generatedKey && (
                        <div className="glass-panel p-6 border-cyan-500/30 bg-cyan-500/5 animate-in fade-in slide-in-from-top-4 duration-500">
                            <h3 className="text-sm font-bold text-cyan-400 mb-3 flex items-center justify-between">
                                Successfully Generated
                                <button onClick={() => setGeneratedKey(null)} className="text-zinc-500 hover:text-white">×</button>
                            </h3>
                            <p className="text-xs text-zinc-400 mb-4">
                                Make sure to copy your secret API key now. You won't be able to see it again.
                            </p>
                            <div className="relative group">
                                <div className="bg-zinc-950 p-3 rounded-lg border border-zinc-800 font-mono text-xs text-zinc-300 break-all pr-12">
                                    {generatedKey}
                                </div>
                                <button
                                    onClick={() => copyToClipboard(generatedKey)}
                                    className="absolute right-2 top-2 p-1.5 bg-zinc-900 hover:bg-zinc-800 rounded-md border border-zinc-800 transition-colors"
                                >
                                    {copied ? <Check className="w-4 h-4 text-green-400" /> : <Copy className="w-4 h-4 text-zinc-400" />}
                                </button>
                            </div>
                        </div>
                    )}
                </div>

                {/* Keys List */}
                <div className="lg:col-span-2">
                    <div className="glass-panel overflow-hidden">
                        <div className="p-6 border-b border-zinc-800 bg-zinc-900/20">
                            <h2 className="text-lg font-semibold text-white flex items-center gap-2">
                                <Key className="w-4 h-4 text-zinc-400" />
                                Active API Keys
                            </h2>
                        </div>

                        <div className="divide-y divide-zinc-800">
                            {isLoading ? (
                                <div className="p-12 text-center text-zinc-500">Loading keys...</div>
                            ) : keys.length === 0 ? (
                                <div className="p-12 text-center text-zinc-500">No active keys found. Create one to get started.</div>
                            ) : (
                                keys.map((key: any) => (
                                    <div key={key.id} className="p-6 flex items-center justify-between hover:bg-zinc-900/10 transition-colors">
                                        <div className="space-y-1">
                                            <div className="text-white font-medium flex items-center gap-2">
                                                {key.name}
                                                <span className="text-[10px] px-1.5 py-0.5 bg-green-500/10 text-green-400 border border-green-500/20 rounded-full font-bold uppercase tracking-widest">Active</span>
                                            </div>
                                            <div className="flex items-center gap-4 text-xs font-mono text-zinc-500">
                                                <span>{key.key_prefix}</span>
                                                <span>•</span>
                                                <span>Created {new Date(key.created_at).toLocaleDateString()}</span>
                                            </div>
                                        </div>
                                        <button
                                            onClick={() => revokeKeyMutation.mutate(key.id)}
                                            className="p-2.5 text-zinc-500 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-all"
                                            title="Revoke Key"
                                        >
                                            <Trash2 className="w-5 h-5" />
                                        </button>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>

                    <div className="mt-6 flex items-start gap-3 p-4 bg-orange-500/5 border border-orange-500/20 rounded-xl">
                        <div className="p-1.5 bg-orange-500/10 rounded-md">
                            <Shield className="w-4 h-4 text-orange-500" />
                        </div>
                        <div>
                            <p className="text-xs font-bold text-orange-500 uppercase tracking-wider mb-1">Security Best Practice</p>
                            <p className="text-xs text-zinc-400 leading-relaxed">
                                Do not share your API keys in public repositories or client-side code. Use environment variables on your agent runners to manage sensitive credentials securely.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}
