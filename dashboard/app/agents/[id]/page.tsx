'use client'

import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { useParams } from 'next/navigation'
import { Activity as TraceIcon } from 'lucide-react'
import clsx from 'clsx'

const API_BASE = 'http://localhost:8080/api'

export default function RunDetailPage() {
    const params = useParams()
    const id = params.id

    const { data: response, isLoading, error } = useQuery({
        queryKey: ['run', id],
        queryFn: async () => {
            const res = await fetch(`${API_BASE}/runs/${id}`)
            if (!res.ok) throw new Error('Run not found')
            return res.json()
        },
        refetchInterval: 3000,
    })

    if (isLoading) {
        return (
            <div className="max-w-4xl mx-auto px-6 py-16 text-center">
                <div className="text-lg text-zinc-500 animate-pulse">Loading run details...</div>
            </div>
        )
    }

    if (error || !response?.data) {
        return (
            <div className="max-w-4xl mx-auto px-6 py-16 text-center">
                <div className="text-xl text-red-400 mb-4">Run not found</div>
                <Link href="/agents" className="text-cyan-400 hover:underline text-sm">← Back to all runs</Link>
            </div>
        )
    }

    const run = response?.data?.run
    const trace = response?.data?.trace || []

    return (
        <div className="max-w-4xl mx-auto px-6 py-10">
            {/* Back link */}
            <Link href="/agents" className="text-sm text-zinc-500 hover:text-cyan-400 transition mb-6 block">
                ← Back to all runs
            </Link>

            {/* Header */}
            <div className="glass p-6 mb-6">
                <div className="flex items-center justify-between mb-3">
                    <h1 className="text-3xl font-bold tracking-tight">Run #{run.id}</h1>
                    <span className={(run.outcome ?? 'unknown') === 'success' ? 'badge-success' : 'badge-failure'} style={{ fontSize: 14, padding: '6px 16px' }}>
                        {(run.outcome ?? 'unknown').toUpperCase()}
                    </span>
                </div>
                <p className="text-zinc-400">{run.task}</p>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                <div className="glass-stat glow-cyan p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Agent ID</div>
                    <div className="text-sm font-semibold text-cyan-400 font-mono truncate">{run.agent_id}</div>
                </div>
                <div className="glass-stat glow-amber p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Tokens</div>
                    <div className="text-2xl font-bold text-amber-400">{run.tokens ?? 0}</div>
                    <div className="text-xs text-zinc-600 mt-1">Cost: ${(run.cost ?? 0).toFixed(4)}</div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Duration</div>
                    <div className="text-2xl font-bold text-blue-400">{run.duration_ms}ms</div>
                    <div className="text-xs text-zinc-600 mt-1">Network & Proc</div>
                </div>
                <div className="glass-stat glow-purple p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Tools Used</div>
                    <div className="text-2xl font-bold text-purple-400">{run.tools_count}</div>
                    <div className="text-xs text-zinc-600 mt-1">Atomic operations</div>
                </div>
            </div>

            {/* Strategy & Memory Link */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                <div className="glass p-6">
                    <h2 className="text-lg font-semibold tracking-tight mb-4 flex items-center gap-2">
                        <span className="text-purple-400">🧠</span> Memory Trace
                    </h2>
                    {run.strategy_id ? (
                        <Link href={`/strategies/${run.strategy_id}`} className="block glass-interactive p-4 border-purple-500/20 bg-purple-500/5 group">
                            <div className="flex items-center justify-between">
                                <div>
                                    <div className="text-xs text-purple-400 uppercase font-bold tracking-widest mb-1">Retrieved Strategy</div>
                                    <div className="text-sm font-semibold text-white group-hover:text-purple-300 transition">Strategy #{run.strategy_id}</div>
                                </div>
                                <div className="text-xl group-hover:translate-x-1 transition-transform">→</div>
                            </div>
                        </Link>
                    ) : (
                        <div className="p-4 rounded-xl border border-zinc-800 bg-zinc-900/50">
                            <div className="text-xs text-zinc-500 uppercase font-bold tracking-widest mb-1">Cold Start</div>
                            <div className="text-sm text-zinc-400 italic">No existing memory pattern matched.</div>
                        </div>
                    )}
                </div>

                <div className="glass p-6">
                    <h2 className="text-lg font-semibold tracking-tight mb-4 flex items-center gap-2">
                        <span className="text-emerald-400">✨</span> Strategy Impact
                    </h2>
                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <div className="text-[10px] text-zinc-500 uppercase tracking-wider">New Store</div>
                            <div className="text-2xl font-bold text-emerald-400">{run.strategies_created}</div>
                        </div>
                        <div>
                            <div className="text-[10px] text-zinc-500 uppercase tracking-wider">Memory Hits</div>
                            <div className="text-2xl font-bold text-purple-400">{run.strategies_used}</div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Execution Trace Tree */}
            <div className="glass p-8 mb-8">
                <h2 className="text-xl font-bold text-white mb-8 flex items-center gap-2">
                    <TraceIcon className="w-5 h-5 text-cyan-400" />
                    Execution Trace Tree
                </h2>

                <div className="relative pl-8 space-y-12 after:absolute after:left-[11px] after:top-2 after:bottom-2 after:w-px after:bg-zinc-800">
                    {trace.length === 0 ? (
                        <div className="text-zinc-500 py-4 italic">No trace data available for this run.</div>
                    ) : (
                        trace.map((step: any) => (
                            <div key={step.id} className="relative transition-all group">
                                {/* Node Dot */}
                                <div className={clsx(
                                    "absolute -left-[30px] w-6 h-6 rounded-full border-4 border-zinc-950 z-10 flex items-center justify-center transition-all",
                                    step.step_type === 'llm_call' ? "bg-cyan-500 shadow-[0_0_10px_rgba(34,211,238,0.5)]" :
                                        step.step_type === 'tool_call' ? "bg-amber-500 shadow-[0_0_10px_rgba(245,158,11,0.5)]" :
                                            step.step_type === 'tool_result' ? "bg-green-500 shadow-[0_0_10px_rgba(34,197,94,0.5)]" : "bg-zinc-500"
                                )}>
                                </div>

                                <div className="space-y-3">
                                    <div className="flex items-center justify-between">
                                        <div className="flex items-center gap-3">
                                            <span className={clsx(
                                                "text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded-full border",
                                                step.step_type === 'llm_call' ? "bg-cyan-500/10 text-cyan-400 border-cyan-500/20" :
                                                    step.step_type === 'tool_call' ? "bg-amber-500/10 text-amber-400 border-amber-500/20" :
                                                        step.step_type === 'tool_result' ? "bg-green-500/10 text-green-400 border-green-500/20" : "bg-zinc-500/10 text-zinc-400 border-zinc-500/20"
                                            )}>
                                                {step.step_type.replace('_', ' ')}
                                            </span>
                                            <span className="text-xs text-zinc-500 font-mono">STEP {step.step_index}</span>
                                        </div>
                                        <div className="flex items-center gap-4 text-[10px] text-zinc-500 font-mono">
                                            {step.tokens > 0 && <span>{step.tokens} TOKENS</span>}
                                            {step.duration_ms > 0 && <span>{step.duration_ms}MS</span>}
                                        </div>
                                    </div>

                                    <div className="glass p-4 bg-zinc-900/40 border-zinc-800/50 group-hover:border-zinc-700/50 transition-colors">
                                        <pre className="text-sm text-zinc-300 whitespace-pre-wrap font-sans leading-relaxed">
                                            {typeof step.content === 'string'
                                                ? (step.content.startsWith('{') || step.content.startsWith('[') ? JSON.stringify(JSON.parse(step.content), null, 2) : step.content)
                                                : JSON.stringify(step.content, null, 2)}
                                        </pre>
                                    </div>

                                    {/* Waterfall Latency Bar */}
                                    {step.duration_ms > 0 && (
                                        <div className="h-0.5 w-full bg-zinc-900 rounded-full overflow-hidden">
                                            <div
                                                className="h-full bg-gradient-to-r from-cyan-500/20 to-cyan-500/60"
                                                style={{ width: `${Math.min(100, (step.duration_ms / (run.duration_ms || 1000)) * 100)}%` }}
                                            ></div>
                                        </div>
                                    )}
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>
        </div>
    )
}
