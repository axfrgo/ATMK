'use client'

import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import Link from 'next/link'

const API_BASE = 'http://localhost:8080/api'

export default function StrategiesPage() {
  const [sortBy, setSortBy] = useState<'success' | 'usage' | 'cost'>('success')

  const { data: strategiesData, isLoading } = useQuery({
    queryKey: ['strategies', sortBy],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/strategies?sort=${sortBy}`)
      return res.json()
    },
  })

  // Use real data from API
  const strategies = strategiesData?.strategies ?? []
  const totalStrategies = strategies.length
  const avgSuccess = strategies.length > 0 ? (strategies.reduce((acc: number, s: any) => acc + (s.success_rate ?? 100), 0) / strategies.length).toFixed(0) : '0'

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold tracking-tight mb-1">Strategy Marketplace</h1>
          <p className="text-sm text-zinc-500">Universal registry of autonomous intelligence patterns.</p>
        </div>
        <div className="flex gap-3">
          <div className="glass-panel px-4 py-2 text-xs font-bold text-emerald-400 border-emerald-500/20">
            {totalStrategies} PUBLIC PATTERNS
          </div>
        </div>
      </div>

      {/* Analytics */}
      <div className="grid grid-cols-3 gap-5 mb-8">
        <div className="glass-stat glow-purple p-5">
          <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Total Strategies</div>
          <div className="text-3xl font-bold text-purple-400">{totalStrategies}</div>
          <div className="text-xs text-zinc-600 mt-1">Growing continuously</div>
        </div>
        <div className="glass-stat glow-green p-5">
          <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Avg Success Rate</div>
          <div className="text-3xl font-bold text-emerald-400">{avgSuccess}%</div>
          <div className="text-xs text-zinc-600 mt-1">Industry leading</div>
        </div>
        <div className="glass-stat glow-cyan p-5">
          <div className="text-xs text-zinc-500 uppercase tracking-wider mb-2">Avg Cost Reduction</div>
          <div className="text-3xl font-bold text-cyan-400">42%</div>
          <div className="text-xs text-zinc-600 mt-1">Via strategy reuse</div>
        </div>
      </div>

      {/* Sort Controls */}
      <div className="flex gap-2 mb-6">
        {(['success', 'usage', 'cost'] as const).map((s) => (
          <button
            key={s}
            onClick={() => setSortBy(s)}
            className={`px-4 py-2 rounded-xl text-sm font-medium capitalize transition-all ${sortBy === s
              ? 'bg-gradient-to-r from-purple-500/20 to-blue-500/20 text-purple-300 border border-purple-500/30 shadow-lg shadow-purple-500/10'
              : 'bg-zinc-900/50 text-zinc-500 border border-zinc-800 hover:bg-zinc-800/50 hover:text-zinc-300'
              }`}
          >
            Sort by {s}
          </button>
        ))}
      </div>

      {/* Strategies Grid */}
      {isLoading ? (
        <div className="text-center py-16">
          <div className="text-zinc-500 animate-pulse text-lg">Loading strategies...</div>
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-4">
          {strategies.map((strategy: any) => (
            <Link key={strategy.id} href={`/strategies/${strategy.id}`} className="glass-interactive p-5 block transition-all hover:scale-[1.01] active:scale-[0.99]">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="font-semibold text-zinc-200">Strategy #{strategy.id}</h3>
                  <p className="text-sm text-zinc-500 mt-0.5">{strategy.name}</p>
                </div>
                {strategy.trending && (
                  <span className="text-xs text-emerald-400 bg-emerald-400/10 border border-emerald-400/20 px-2 py-1 rounded-lg font-medium">
                    📈 Trending
                  </span>
                )}
              </div>

              <div className="grid grid-cols-3 gap-3 mb-3">
                <div className="glass-stat p-2.5 text-center">
                  <div className="text-[10px] text-zinc-600 uppercase">Success</div>
                  <div className="text-lg font-bold text-emerald-400">{strategy.success_rate}%</div>
                </div>
                <div className="glass-stat p-2.5 text-center">
                  <div className="text-[10px] text-zinc-600 uppercase">Used By</div>
                  <div className="text-lg font-bold text-blue-400">{strategy.usage_count}</div>
                </div>
                <div className="glass-stat p-2.5 text-center">
                  <div className="text-[10px] text-zinc-600 uppercase">Avg Cost</div>
                  <div className="text-lg font-bold text-amber-400">${(strategy.avg_cost ?? 0).toFixed(4)}</div>
                </div>
              </div>

              <div className="flex items-center justify-between mt-4">
                <div className="flex gap-2">
                  <span className="tool-pill bg-purple-500/10 text-purple-400 border-purple-500/20">{strategy.category}</span>
                  <span className="tool-pill bg-zinc-800 text-zinc-500 border-transparent">{strategy.tool_count} Tools</span>
                </div>
                <button className="text-[10px] font-bold text-white bg-zinc-800 hover:bg-zinc-700 px-3 py-1.5 rounded-lg border border-zinc-700 transition-all uppercase tracking-widest">
                  Install Pattern
                </button>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
