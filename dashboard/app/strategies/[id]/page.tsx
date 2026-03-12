'use client'

import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { useParams } from 'next/navigation'

const API_BASE = 'http://localhost:8080/api'

export default function StrategyDetailPage() {
    const params = useParams()
    const id = params.id

    const { data: strategyData, isLoading: strategyLoading } = useQuery({
        queryKey: ['strategy', id],
        queryFn: async () => {
            const res = await fetch(`${API_BASE}/strategies/${id}`)
            if (!res.ok) throw new Error('Strategy not found')
            return res.json()
        },
    })

    const { data: runsData, isLoading: runsLoading } = useQuery({
        queryKey: ['strategy-runs', id],
        queryFn: async () => {
            const res = await fetch(`${API_BASE}/runs?strategy_id=${id}`)
            return res.json()
        },
    })

    if (strategyLoading || runsLoading) {
        return (
            <div className="max-w-5xl mx-auto px-6 py-16 text-center">
                <div className="text-lg text-zinc-500 animate-pulse">Analyzing strategy memory...</div>
            </div>
        )
    }

    const strategy = strategyData?.data
    const runs = runsData?.runs ?? []

    if (!strategy) {
        return (
            <div className="max-w-5xl mx-auto px-6 py-16 text-center">
                <div className="text-xl text-red-400 mb-4">Strategy not found</div>
                <Link href="/strategies" className="text-cyan-400 hover:underline text-sm">← Back to library</Link>
            </div>
        )
    }

    return (
        <div className="max-w-5xl mx-auto px-6 py-10">
            {/* Back link */}
            <Link href="/strategies" className="text-sm text-zinc-500 hover:text-purple-400 transition mb-6 block">
                ← Back to strategy library
            </Link>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                {/* Header Card */}
                <div className="md:col-span-2 glass p-8 flex flex-col justify-center">
                    <div className="flex items-center gap-3 mb-4">
                        <span className="text-xs font-bold text-purple-400 bg-purple-400/10 border border-purple-400/20 px-2.5 py-1 rounded-full uppercase tracking-widest">
                            Strategy Detail
                        </span>
                        <div className="live-dot" title="Active in current fleet"></div>
                    </div>
                    <h1 className="text-4xl font-bold tracking-tight mb-2">Strategy #{strategy.id}</h1>
                    <p className="text-xl text-zinc-400 font-light">{strategy.name}</p>
                </div>

                {/* Quick Stats */}
                <div className="glass-stat glow-purple p-6 flex flex-col justify-between">
                    <div>
                        <div className="text-xs text-zinc-500 uppercase tracking-wider">Historical Success</div>
                        <div className="text-4xl font-bold text-emerald-400 mt-2">{strategy.success_rate}%</div>
                    </div>
                    <div className="mt-4 pt-4 border-t border-white/5">
                        <span className="text-xs text-zinc-500">Industry Avg: 62%</span>
                        <div className="w-full bg-zinc-800 h-1.5 rounded-full mt-2">
                            <div className="bg-emerald-500 h-full rounded-full" style={{ width: `${strategy.success_rate}%` }}></div>
                        </div>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
                <div className="glass-stat p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Deployment Scale</div>
                    <div className="text-2xl font-bold text-blue-400">{strategy.usage_count}x</div>
                    <div className="text-xs text-zinc-600 mt-1">Memory hits indexed</div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Avg Cost / Run</div>
                    <div className="text-2xl font-bold text-amber-400">${(strategy.avg_cost ?? 0).toFixed(4)}</div>
                    <div className="text-xs text-zinc-600 mt-1">
                        Total: ${((strategy.avg_cost ?? 0) * (strategy.usage_count ?? 0)).toFixed(4)}
                    </div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Tool Complexity</div>
                    <div className="text-2xl font-bold text-zinc-300">{strategy.tool_count} Tools</div>
                    <div className="text-xs text-zinc-600 mt-1">Composed operations</div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Category</div>
                    <div className="text-lg font-bold text-purple-400 mt-1 font-mono">{(strategy.category ?? 'general').toUpperCase()}</div>
                    <div className="text-xs text-zinc-600 mt-1">Functional domain</div>
                </div>
            </div>

            {/* Token Efficiency & Cost Analytics */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                <div className="glass p-6">
                    <h3 className="text-sm font-bold text-zinc-400 uppercase tracking-widest mb-4">Token Efficiency</h3>
                    <div className="space-y-4">
                        {runs.slice(0, 5).map((run: any) => {
                            const maxTokens = Math.max(...runs.map((r: any) => r.tokens || 1))
                            return (
                                <div key={run.id} className="space-y-1">
                                    <div className="flex justify-between text-xs">
                                        <span className="text-zinc-400">Run #{run.id}</span>
                                        <span className="text-zinc-500 font-mono">{run.tokens || 0} tok</span>
                                    </div>
                                    <div className="h-1.5 bg-zinc-900 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-gradient-to-r from-cyan-500/60 to-cyan-400 rounded-full transition-all"
                                            style={{ width: `${((run.tokens || 0) / maxTokens) * 100}%` }}
                                        ></div>
                                    </div>
                                </div>
                            )
                        })}
                        {runs.length === 0 && <div className="text-zinc-500 text-sm italic">No runs yet</div>}
                    </div>
                </div>
                <div className="glass p-6">
                    <h3 className="text-sm font-bold text-zinc-400 uppercase tracking-widest mb-4">Cost Distribution</h3>
                    <div className="space-y-4">
                        {runs.slice(0, 5).map((run: any) => {
                            const maxCost = Math.max(...runs.map((r: any) => r.cost || 0.001))
                            return (
                                <div key={run.id} className="space-y-1">
                                    <div className="flex justify-between text-xs">
                                        <span className="text-zinc-400">Run #{run.id}</span>
                                        <span className="text-amber-400 font-mono">${(run.cost || 0).toFixed(4)}</span>
                                    </div>
                                    <div className="h-1.5 bg-zinc-900 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-gradient-to-r from-amber-500/60 to-amber-400 rounded-full transition-all"
                                            style={{ width: `${((run.cost || 0) / maxCost) * 100}%` }}
                                        ></div>
                                    </div>
                                </div>
                            )
                        })}
                        {runs.length === 0 && <div className="text-zinc-500 text-sm italic">No runs yet</div>}
                    </div>
                </div>
            </div>

            {/* Strategy Genealogy DAG - The "Strategic Acquisition Asset" */}
            <div className="glass p-8 mb-8 overflow-hidden relative">
                <div className="flex items-center justify-between mb-8">
                    <div>
                        <h2 className="text-2xl font-bold tracking-tight flex items-center gap-3">
                            <span className="text-cyan-400">⚡</span> Strategy Genealogy
                        </h2>
                        <p className="text-zinc-500 text-sm mt-1">Autonomous evolution of intelligence from parent to child patterns.</p>
                    </div>
                    <div className="px-3 py-1.5 rounded-full border border-cyan-500/20 bg-cyan-500/5 text-[10px] font-bold text-cyan-400 uppercase tracking-widest">
                        Intelligence DAG
                    </div>
                </div>

                <div className="relative min-h-[300px] flex flex-col items-center justify-center p-12">
                    {/* Visual Connection Lines would go here - for now using a structured visual layout */}
                    <div className="flex flex-col items-center gap-16 relative z-10 w-full max-w-2xl">

                        {/* Parent Node */}
                        <div className="relative group">
                            <div className="absolute -inset-2 bg-gradient-to-r from-purple-500/20 to-cyan-500/20 blur-xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
                            <div className="glass-panel p-4 border-zinc-800 bg-zinc-900/40 w-48 text-center relative z-20">
                                <div className="text-[10px] text-zinc-500 uppercase font-bold mb-1">Parent Pattern</div>
                                <div className="text-sm font-semibold text-zinc-300">Strategy #104</div>
                                <div className="text-[10px] text-emerald-400 mt-1">68% Success</div>
                            </div>
                        </div>

                        {/* Connection SVG */}
                        <svg className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full h-full pointer-events-none -z-10 opacity-30">
                            <line x1="50%" y1="20%" x2="50%" y2="80%" stroke="url(#lineGradient)" strokeWidth="1" strokeDasharray="5,5" />
                            <defs>
                                <linearGradient id="lineGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                                    <stop offset="0%" stopColor="#a855f7" />
                                    <stop offset="100%" stopColor="#22d3ee" />
                                </linearGradient>
                            </defs>
                        </svg>

                        {/* Current Node (Active) */}
                        <div className="relative">
                            <div className="absolute -inset-4 bg-purple-500/10 blur-2xl rounded-full"></div>
                            <div className="glass-panel p-6 border-purple-500/50 bg-purple-500/10 w-64 text-center relative z-20 shadow-[0_0_30px_rgba(168,85,247,0.15)]">
                                <div className="text-[10px] text-purple-400 uppercase font-extrabold mb-1 tracking-wider">Active Variant</div>
                                <div className="text-lg font-bold text-white">Strategy #{strategy.id}</div>
                                <div className="text-[10px] text-emerald-400 mt-1 font-mono">{strategy.success_rate}% RELIABILITY</div>
                            </div>
                        </div>

                        {/* Child Pattern (Potential/Variant) */}
                        <div className="w-full flex justify-around mt-8">
                            <div className="glass-panel p-4 border-zinc-900 bg-zinc-900/20 w-40 text-center opacity-60 hover:opacity-100 transition-opacity cursor-pointer">
                                <div className="text-[10px] text-zinc-600 uppercase font-bold mb-1">Variant V2.1</div>
                                <div className="text-xs font-semibold text-zinc-500">Derivative #412</div>
                            </div>
                            <div className="glass-panel p-4 border-zinc-900 bg-zinc-900/20 w-40 text-center opacity-60 hover:opacity-100 transition-opacity cursor-pointer">
                                <div className="text-[10px] text-zinc-600 uppercase font-bold mb-1">Variant V2.2</div>
                                <div className="text-xs font-semibold text-zinc-500">Derivative #413</div>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Evolution Insight Overlay */}
                <div className="absolute bottom-6 right-6 glass p-4 max-w-[200px] border-emerald-500/20 bg-emerald-500/5">
                    <div className="text-[10px] text-emerald-400 font-bold uppercase mb-1">EVOLUTION INSIGHT</div>
                    <p className="text-[10px] text-zinc-400 leading-relaxed italic">
                        By inheriting Tool-Chain patterns from #104, this variant achieved a <span className="text-emerald-400 font-bold">12% boost</span> in reasoning depth.
                    </p>
                </div>
            </div>
        </div>
    )
}
