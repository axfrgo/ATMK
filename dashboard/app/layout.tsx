import type { Metadata } from 'next'
import './globals.css'
import Providers from './providers'

export const metadata: Metadata = {
  title: 'ATMK Control Hub',
  description: 'Agent Experience Infrastructure - Real-time Memory & Learning',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body suppressHydrationWarning>
        <Providers>
          <div className="min-h-screen flex flex-col relative z-10">
            {/* Glass Navigation */}
            <nav className="glass-nav sticky top-0 z-50">
              <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-400 to-blue-500 flex items-center justify-center shadow-lg shadow-cyan-500/20">
                    <span className="text-sm font-bold text-white">⚡</span>
                  </div>
                  <span className="text-lg font-bold tracking-tight text-white">ATMK</span>
                  <span className="text-lg font-light tracking-tight text-zinc-500">Control Hub</span>
                </div>
                <div className="flex items-center gap-1">
                  <a href="/" className="nav-link">Dashboard</a>
                  <a href="/agents" className="nav-link">Agents</a>
                  <a href="/strategies" className="nav-link">Strategies</a>
                  <a href="/audit" className="nav-link">Audit</a>
                  <a href="/evals" className="nav-link">Evals</a>
                  <a href="/settings" className="nav-link">Settings</a>
                  <div className="ml-4 flex items-center gap-2 text-xs text-zinc-500">
                    <div className="live-dot"></div>
                    <span>Live</span>
                  </div>
                </div>
              </div>
            </nav>
            <main className="flex-1">
              {children}
            </main>
          </div>
        </Providers>
      </body>
    </html>
  )
}
