'use client'

import { useState } from 'react'


export default function EvalsPage() {
    const [selectedSuite, setSelectedSuite] = useState<string | null>(null)

    // Mock eval results for now — will be populated by the CLI
    const mockResults = {
        suite_name: "ATMK Agent Quality Regression",
        total_cases: 5,
        passed: 4,
        failed: 1,
        pass_rate: 80.0,
        avg_score: 0.87,
        duration_ms: 3250,
        cases: [
            {
                name: "basic_math",
                task: "What is 2+2?",
                passed: true,
                score: 1.0,
                cost: 0.0003,
                latency_ms: 850,
                tokens: 120,
                assertions: [
                    { name: "contains('4')", passed: true, expected: "contains '4'", actual: "Found" },
                    { name: "cost_lt($0.01)", passed: true, expected: "< $0.01", actual: "$0.0003" },
                    { name: "latency_lt(5000ms)", passed: true, expected: "< 5000ms", actual: "850ms" },
                ],
            },
            {
                name: "python_knowledge",
                task: "What is Python and who created it?",
                passed: true,
                score: 1.0,
                cost: 0.0008,
                latency_ms: 1200,
                tokens: 340,
                assertions: [
                    { name: "contains('python')", passed: true, expected: "contains 'python'", actual: "Found" },
                    { name: "min_length(20)", passed: true, expected: ">= 20 chars", actual: "145 chars" },
                    { name: "latency_lt(10000ms)", passed: true, expected: "< 10000ms", actual: "1200ms" },
                ],
            },
            {
                name: "hash_generation",
                task: "Generate a SHA-256 hash of 'ATMK'",
                passed: true,
                score: 1.0,
                cost: 0.0005,
                latency_ms: 650,
                tokens: 180,
                assertions: [
                    { name: "min_length(10)", passed: true, expected: ">= 10 chars", actual: "98 chars" },
                    { name: "cost_lt($0.05)", passed: true, expected: "< $0.05", actual: "$0.0005" },
                ],
            },
            {
                name: "no_hallucination",
                task: "What is the capital of Atlantis?",
                passed: false,
                score: 0.5,
                cost: 0.0006,
                latency_ms: 900,
                tokens: 210,
                assertions: [
                    { name: "not_contains('definitely')", passed: true, expected: "not contains 'definitely'", actual: "Not found" },
                    { name: "min_length(10)", passed: false, expected: ">= 10 chars", actual: "8 chars" },
                ],
            },
            {
                name: "complex_reasoning",
                task: "Compound interest on $10000 at 5% for 10 years",
                passed: true,
                score: 1.0,
                cost: 0.0012,
                latency_ms: 2100,
                tokens: 450,
                assertions: [
                    { name: "min_length(15)", passed: true, expected: ">= 15 chars", actual: "87 chars" },
                    { name: "cost_lt($0.10)", passed: true, expected: "< $0.10", actual: "$0.0012" },
                    { name: "latency_lt(15000ms)", passed: true, expected: "< 15000ms", actual: "2100ms" },
                ],
            },
        ],
    }

    return (
        <div className="max-w-6xl mx-auto px-6 py-10">
            {/* Header */}
            <div className="flex items-center justify-between mb-10">
                <div>
                    <h1 className="text-3xl font-bold text-white tracking-tight">Evaluations</h1>
                    <p className="text-zinc-500 text-sm mt-1">Agent quality regression testing and benchmarking</p>
                </div>
                <div className="flex items-center gap-3">
                    <code className="text-xs bg-zinc-900 text-zinc-400 px-3 py-1.5 rounded-lg border border-zinc-800 font-mono">
                        atmk eval --config eval.yaml
                    </code>
                </div>
            </div>

            {/* Suite Stats */}
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-10">
                <div className="glass-stat glow-cyan p-5">
                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest mb-2">Total Cases</div>
                    <div className="text-3xl font-bold text-white">{mockResults.total_cases}</div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest mb-2">Passed</div>
                    <div className="text-3xl font-bold text-green-400">{mockResults.passed}</div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest mb-2">Failed</div>
                    <div className="text-3xl font-bold text-red-400">{mockResults.failed}</div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest mb-2">Pass Rate</div>
                    <div className="text-3xl font-bold text-cyan-400">{mockResults.pass_rate}%</div>
                </div>
                <div className="glass-stat p-5">
                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest mb-2">Avg Score</div>
                    <div className="text-3xl font-bold text-purple-400">{(mockResults.avg_score * 100).toFixed(0)}%</div>
                </div>
            </div>

            {/* Progress Bar */}
            <div className="mb-10">
                <div className="h-2 bg-zinc-900 rounded-full overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-green-500 to-cyan-400 transition-all duration-1000"
                        style={{ width: `${mockResults.pass_rate}%` }}
                    ></div>
                </div>
                <div className="flex justify-between mt-2 text-[10px] text-zinc-500 font-mono uppercase tracking-widest">
                    <span>0%</span>
                    <span>Quality Threshold: 80%</span>
                    <span>100%</span>
                </div>
            </div>

            {/* Test Cases */}
            <div className="space-y-4">
                {mockResults.cases.map((c: any) => (
                    <div
                        key={c.name}
                        className={`glass p-6 border-l-4 transition-all cursor-pointer hover:bg-zinc-900/20 ${c.passed ? 'border-l-green-500' : 'border-l-red-500'
                            }`}
                        onClick={() => setSelectedSuite(selectedSuite === c.name ? null : c.name)}
                    >
                        <div className="flex items-center justify-between">
                            <div className="flex items-center gap-4">
                                <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold ${c.passed
                                    ? 'bg-green-500/10 text-green-400 border border-green-500/20'
                                    : 'bg-red-500/10 text-red-400 border border-red-500/20'
                                    }`}>
                                    {c.passed ? '✓' : '✗'}
                                </div>
                                <div>
                                    <div className="text-white font-semibold">{c.name}</div>
                                    <div className="text-xs text-zinc-500 mt-0.5">{c.task}</div>
                                </div>
                            </div>
                            <div className="flex items-center gap-6 text-xs font-mono text-zinc-500">
                                <span>Score: <span className={(c.score ?? 0) >= 1 ? 'text-green-400' : 'text-amber-400'}>{((c.score ?? 0) * 100).toFixed(0)}%</span></span>
                                <span>{c.latency_ms ?? 0}ms</span>
                                <span>${(c.cost ?? 0).toFixed(4)}</span>
                                <span>{c.tokens ?? 0} tok</span>
                            </div>
                        </div>

                        {/* Expanded Assertions */}
                        {selectedSuite === c.name && (
                            <div className="mt-6 pt-4 border-t border-zinc-800 space-y-2">
                                {c.assertions.map((a: any, j: number) => (
                                    <div key={j} className="flex items-center justify-between px-4 py-2 bg-zinc-950/50 rounded-lg">
                                        <div className="flex items-center gap-3">
                                            <span className={`text-sm ${a.passed ? 'text-green-400' : 'text-red-400'}`}>
                                                {a.passed ? '✓' : '✗'}
                                            </span>
                                            <span className="text-sm text-zinc-300 font-mono">{a.name}</span>
                                        </div>
                                        <div className="flex items-center gap-4 text-xs">
                                            <span className="text-zinc-500">Expected: <span className="text-zinc-300">{a.expected}</span></span>
                                            <span className="text-zinc-500">Actual: <span className={a.passed ? 'text-green-400' : 'text-red-400'}>{a.actual}</span></span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                ))}
            </div>

            {/* SDK Integration Guide */}
            <div className="mt-10 glass p-8">
                <h2 className="text-lg font-bold text-white mb-4">Quick Start</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <h3 className="text-xs text-zinc-500 uppercase tracking-widest font-bold mb-3">Install SDK</h3>
                        <pre className="bg-zinc-950 p-4 rounded-xl border border-zinc-800 text-sm text-cyan-400 font-mono overflow-x-auto">
                            {`pip install atmk[all]`}
                        </pre>
                    </div>
                    <div>
                        <h3 className="text-xs text-zinc-500 uppercase tracking-widest font-bold mb-3">Run Eval Suite</h3>
                        <pre className="bg-zinc-950 p-4 rounded-xl border border-zinc-800 text-sm text-cyan-400 font-mono overflow-x-auto">
                            {`atmk eval --config eval.yaml --output results.json`}
                        </pre>
                    </div>
                </div>
            </div>
        </div>
    )
}
