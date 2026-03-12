'use client'

import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { useState } from 'react'

const API_BASE = 'http://localhost:8080/api'

export default function AgentsPage() {
  const [filter, setFilter] = useState<'all' | 'success' | 'failed'>('all')

  const { data: runs, isLoading } = useQuery({
    queryKey: ['all-runs', filter],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/runs?outcome=${filter === 'all' ? '' : filter}`)
      return res.json()
    },
    refetchInterval: 2000,
  })

  return (
    <div className="max-w-6xl mx-auto px-6 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight mb-1">Agent Run Explorer</h1>
        <p className="text-sm text-zinc-500">Browse all agent executions and their learned strategies</p>
      </div>

      {/* Filters */}
      <div className="flex gap-2 mb-8">
        {(['all', 'success', 'failed'] as const).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-xl text-sm font-medium capitalize transition-all ${filter === f
              ? 'bg-gradient-to-r from-cyan-500/20 to-blue-500/20 text-cyan-300 border border-cyan-500/30 shadow-lg shadow-cyan-500/10'
              : 'bg-zinc-900/50 text-zinc-500 border border-zinc-800 hover:bg-zinc-800/50 hover:text-zinc-300'
              }`}
          >
            {f}
          </button>
        ))}
      </div>

      {/* Runs Grid */}
      {isLoading ? (
        <div className="text-center py-16">
          <div className="text-zinc-500 animate-pulse text-lg">Loading runs...</div>
        </div>
      ) : (
        <div className="space-y-3">
          {runs?.runs?.map((run: any) => (
            <Link
              key={run.id}
              href={`/agents/${run.id}`}
              className="glass-interactive block p-5"
            >
              <div className="flex items-start justify-between mb-3">
                <div>
                  <div className="flex items-center gap-3">
                    <h3 className="text-lg font-semibold text-zinc-200">Run #{run.id}</h3>
                    <span className="text-xs text-zinc-600 font-mono">{run.agent_id}</span>
                  </div>
                  <p className="text-sm text-zinc-500 mt-1">{run.task}</p>
                </div>
                <span className={(run.outcome ?? 'unknown') === 'success' ? 'badge-success' : 'badge-failure'}>
                  {(run.outcome ?? 'unknown')}
                </span>
              </div>

              <div className="flex gap-8 text-sm">
                <div>
                  <span className="text-xs text-zinc-600">Tools</span>
                  <div className="font-semibold text-cyan-400">{run.tools_count}</div>
                </div>
                <div>
                  <span className="text-xs text-zinc-600">Cost</span>
                  <div className="font-semibold text-amber-400">${(run.cost ?? 0).toFixed(4)}</div>
                </div>
                <div>
                  <span className="text-xs text-zinc-600">Duration</span>
                  <div className="font-semibold text-blue-400">{run.duration_ms}ms</div>
                </div>
                <div>
                  <span className="text-xs text-zinc-600">Strategies</span>
                  <div className="font-semibold text-purple-400">{run.strategies_created}</div>
                </div>
              </div>

              {run.tools && (
                <div className="mt-3 flex flex-wrap gap-2">
                  {run.tools.split(',').map((tool: string, i: number) => (
                    <span key={i} className="tool-pill">{tool.trim()}</span>
                  ))}
                </div>
              )}
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
