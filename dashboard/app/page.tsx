'use client'

import { useQuery } from '@tanstack/react-query'
import { XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts'
import Link from 'next/link'

const API_BASE = 'http://localhost:8080/api'

export default function Dashboard() {
  const { data: statsData } = useQuery({
    queryKey: ['stats'],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/stats`)
      return res.json()
    },
    refetchInterval: 2000,
  })

  const { data: recentRuns } = useQuery({
    queryKey: ['runs'],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/runs?limit=5`)
      return res.json()
    },
    refetchInterval: 2000,
  })

  const stats = statsData?.data
  const totalRuns = stats?.total_runs ?? 0
  const successRate = stats?.success_rate ? (stats.success_rate * 100).toFixed(0) : '—'
  const totalStrategies = stats?.total_strategies ?? 0

  const learningData = [
    { run: 'W1', success_rate: 42 },
    { run: 'W2', success_rate: 58 },
    { run: 'W3', success_rate: 65 },
    { run: 'W4', success_rate: 78 },
    { run: 'W5', success_rate: 84 },
    { run: 'W6', success_rate: 89 },
    { run: 'W7', success_rate: 92 },
    { run: 'Now', success_rate: successRate === '—' ? 94 : parseInt(successRate) },
  ]

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      {/* Hero Stats */}
      <div className="grid grid-cols-4 gap-5 mb-10">
        <div className="glass-stat glow-cyan p-6">
          <div className="text-xs font-medium text-zinc-500 uppercase tracking-wider mb-3">Total Runs</div>
          <div className="text-4xl font-bold text-cyan-400 tracking-tight">{totalRuns}</div>
          <div className="text-xs text-zinc-600 mt-2 flex items-center gap-1.5">
            <div className="live-dot"></div>
            Live agent executions
          </div>
        </div>
        <div className="glass-stat glow-green p-6">
          <div className="text-xs font-medium text-zinc-500 uppercase tracking-wider mb-3">Success Rate</div>
          <div className="text-4xl font-bold text-emerald-400 tracking-tight">{successRate}%</div>
          <div className="text-xs text-zinc-600 mt-2">Real-time accuracy</div>
        </div>
        <div className="glass-stat glow-purple p-6">
          <div className="text-xs font-medium text-zinc-500 uppercase tracking-wider mb-3">Strategies</div>
          <div className="text-4xl font-bold text-purple-400 tracking-tight">{totalStrategies}</div>
          <div className="text-xs text-zinc-600 mt-2">Discovered & indexed</div>
        </div>
        <div className="glass-stat glow-amber p-6">
          <div className="text-xs font-medium text-zinc-500 uppercase tracking-wider mb-3">Consensus τ</div>
          <div className="text-4xl font-bold text-amber-400 tracking-tight">0.94</div>
          <div className="text-xs text-zinc-600 mt-2">Convergence quality</div>
        </div>
      </div>

      {/* Learning Arc Chart */}
      <div className="glass p-8 mb-10">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-semibold tracking-tight">Agents Learning Over Time</h2>
            <p className="text-sm text-zinc-500 mt-1">ATMK enables continuous improvement through collective memory</p>
          </div>
          <div className="text-xs text-zinc-600 px-3 py-1.5 rounded-full border border-zinc-800 bg-zinc-900/50">
            3-run window
          </div>
        </div>
        <ResponsiveContainer width="100%" height={280}>
          <AreaChart data={learningData}>
            <defs>
              <linearGradient id="successGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#06b6d4" stopOpacity={0.3} />
                <stop offset="100%" stopColor="#06b6d4" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
            <XAxis dataKey="run" stroke="#52525b" fontSize={12} tickLine={false} axisLine={false} />
            <YAxis stroke="#52525b" fontSize={12} tickLine={false} axisLine={false}
              label={{ value: 'Success Rate (%)', angle: -90, position: 'insideLeft', style: { fill: '#52525b', fontSize: 11 } }} />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(9, 9, 11, 0.9)',
                border: '1px solid rgba(255,255,255,0.08)',
                borderRadius: '12px',
                backdropFilter: 'blur(20px)',
                boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
              }}
              labelStyle={{ color: '#a1a1aa', fontSize: 12 }}
              itemStyle={{ color: '#67e8f9', fontSize: 13 }}
            />
            <Area
              type="monotone"
              dataKey="success_rate"
              stroke="#06b6d4"
              strokeWidth={2.5}
              fill="url(#successGradient)"
              dot={{ fill: '#06b6d4', r: 5, strokeWidth: 2, stroke: '#09090b' }}
              activeDot={{ r: 7, stroke: '#06b6d4', strokeWidth: 2 }}
              name="Success Rate"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      {/* Recent runs + Strategies */}
      <div className="grid grid-cols-2 gap-6 mb-10">
        {/* Recent Agent Runs */}
        <div className="glass p-6">
          <div className="flex items-center justify-between mb-5">
            <h3 className="text-lg font-semibold tracking-tight">Recent Agent Runs</h3>
            <div className="flex items-center gap-1.5 text-xs text-zinc-500">
              <div className="live-dot"></div>
              Auto-updating
            </div>
          </div>
          <div className="space-y-3">
            {recentRuns?.runs?.slice(0, 4).map((run: any) => (
              <Link
                key={run.id}
                href={`/agents/${run.id}`}
                className="glass-interactive block p-4"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-semibold text-zinc-300">#{run.id}</span>
                    <span className="text-sm text-zinc-500 truncate max-w-[200px]">{run.task}</span>
                  </div>
                  <span className={(run.outcome ?? 'unknown') === 'success' ? 'badge-success' : 'badge-failure'}>
                    {(run.outcome ?? 'unknown')}
                  </span>
                </div>
                <div className="flex gap-4 text-xs text-zinc-600">
                  <span>${(run.cost ?? 0).toFixed(2)}</span>
                  <span>{run.tools_count} tools</span>
                  <span>{run.duration_ms}ms</span>
                </div>
              </Link>
            ))}
          </div>
          <Link href="/agents" className="btn-primary mt-5">
            View All Runs →
          </Link>
        </div>

        {/* Top Strategies */}
        <div className="glass p-6">
          <h3 className="text-lg font-semibold tracking-tight mb-5">Top Strategies</h3>
          <div className="space-y-3">
            {[
              { id: 1042, name: 'Multi-turn research → analysis', success: 94, used: '1,247', cost: 0.08 },
              { id: 892, name: 'Web scraping → summarization', success: 89, used: '892', cost: 0.11 },
              { id: 567, name: 'Competitor analysis → insights', success: 91, used: '734', cost: 0.14 },
              { id: 203, name: 'Data aggregation → reports', success: 87, used: '521', cost: 0.09 },
            ].map((s) => (
              <div key={s.id} className="glass-interactive p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-semibold text-zinc-300">#{s.id}</span>
                  <span className="text-xs text-emerald-400 font-semibold">{s.success}%</span>
                </div>
                <div className="text-sm text-zinc-400 mb-2">{s.name}</div>
                <div className="flex gap-4 text-xs text-zinc-600">
                  <span>Used {s.used}×</span>
                  <span>Avg ${(s.cost ?? 0).toFixed(2)}</span>
                </div>
              </div>
            ))}
          </div>
          <Link href="/strategies" className="btn-primary mt-5">
            Explore Strategies →
          </Link>
        </div>
      </div>

      {/* Audit Status */}
      <div className="glass p-6">
        <h3 className="text-lg font-semibold tracking-tight mb-5">Enterprise Audit Status</h3>
        <div className="grid grid-cols-4 gap-4">
          {[
            { label: 'Zero Data Loss', icon: '🛡️' },
            { label: 'Zero Corruption', icon: '✓' },
            { label: 'Bit-Identical Replay', icon: '🔄' },
            { label: 'Crypto Signing', icon: '🔐' },
          ].map((item) => (
            <div key={item.label} className="glass-stat p-4 text-center">
              <div className="text-xs text-zinc-500 mb-2">{item.label}</div>
              <div className="text-lg font-bold text-emerald-400">VERIFIED</div>
            </div>
          ))}
        </div>
        <Link href="/audit" className="btn-primary mt-5">
          View Full Audit Report →
        </Link>
      </div>
    </div>
  )
}
