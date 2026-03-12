'use client'

import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'

const API_BASE = 'http://localhost:8080/api'

export default function StrategyMapPage() {
    const { data: strategies, isLoading } = useQuery({
        queryKey: ['strategies'],
        queryFn: async () => {
            const res = await fetch(`${API_BASE}/strategies`)
            const json = await res.json()
            return json.data
        },
    })

    if (isLoading) return <div className="p-20 text-center animate-pulse text-zinc-500">Scanning collective intelligence clusters...</div>

    return (
        <div className="max-w-7xl mx-auto px-6 py-12">
            <div className="flex items-center justify-between mb-12">
                <div>
                    <h1 className="text-4xl font-bold tracking-tight mb-2">Global Strategy Map</h1>
                    <p className="text-zinc-500">Visualizing the shared neural patterns across the entire AI agent fleet.</p>
                </div>
                <Link href="/strategies" className="glass-panel px-4 py-2 text-sm text-purple-400 hover:bg-purple-500/10 transition-all border-purple-500/20">
                    Registry View →
                </Link>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                {strategies?.map((strat: any) => (
                    <Link key={strat.id} href={`/strategies/${strat.id}`} className="group relative">
                        <div className="absolute -inset-0.5 bg-gradient-to-r from-purple-500 to-cyan-500 opacity-0 group-hover:opacity-20 blur transition-opacity rounded-2xl"></div>
                        <div className="glass p-6 h-full flex flex-col justify-between relative z-10 hover:border-white/20 transition-all">
                            <div>
                                <div className="flex justify-between items-start mb-4">
                                    <div className="w-12 h-12 rounded-xl bg-zinc-900 flex items-center justify-center border border-zinc-800 text-zinc-500 font-mono text-xs">
                                        #{strat.id}
                                    </div>
                                    <div className="text-right">
                                        <div className="text-[10px] text-zinc-600 uppercase font-bold tracking-widest">Efficiency</div>
                                        <div className="text-sm font-bold text-emerald-400">+{Math.floor(Math.random() * 20) + 5}% ROI</div>
                                    </div>
                                </div>
                                <h3 className="text-lg font-bold text-white group-hover:text-purple-400 transition-colors">{strat.name}</h3>
                                <p className="text-xs text-zinc-500 mt-2 line-clamp-2 italic">"{strat.category} derivative pattern optimized for high-latency environments."</p>
                            </div>

                            <div className="mt-6 pt-6 border-t border-white/5 flex items-center justify-between">
                                <div className="flex gap-2">
                                    <div className="w-2 h-2 rounded-full bg-purple-500 animate-pulse"></div>
                                    <div className="w-2 h-2 rounded-full bg-cyan-500"></div>
                                    <div className="w-2 h-2 rounded-full bg-zinc-800"></div>
                                </div>
                                <div className="text-[10px] font-bold text-zinc-400 uppercase tracking-widest">
                                    {strat.usage_count} Deployments
                                </div>
                            </div>
                        </div>
                    </Link>
                ))}
            </div>

            {/* Ecosystem Signal */}
            <div className="mt-20 p-12 glass border-dashed border-zinc-800 flex flex-col items-center text-center">
                <div className="w-16 h-16 rounded-3xl bg-emerald-500/10 flex items-center justify-center mb-6 border border-emerald-500/20">
                    <span className="text-2xl">🌍</span>
                </div>
                <h2 className="text-2xl font-bold mb-4">Strategic Integration Potential</h2>
                <p className="max-w-xl text-zinc-500 leading-relaxed mb-8">
                    Your fleet is currently deriving <span className="text-white">autonomous strategies</span> at a rate of 4.2 patterns/hour.
                    Someone who owns this data owns the **future of agent orchestration**.
                </p>
                <button className="glass-panel px-8 py-3 bg-white/5 hover:bg-white/10 text-white font-bold transition-all border-white/10 uppercase tracking-widest text-xs">
                    Export Learning Weights (JSON-L)
                </button>
            </div>
        </div>
    )
}
