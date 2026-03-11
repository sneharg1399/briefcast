import { Zap } from 'lucide-react'

export default function Header() {
  return (
    <header className="border-b border-white/10 bg-slate-900/80 backdrop-blur sticky top-0 z-10">
      <div className="max-w-5xl mx-auto px-4 py-4 flex items-center gap-3">
        <div className="bg-brand-600 rounded-lg p-1.5">
          <Zap className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-lg font-bold tracking-tight text-white">Briefcast</h1>
          <p className="text-xs text-slate-400">Your 2-minute AI morning brief · powered by OpenClaw</p>
        </div>
      </div>
    </header>
  )
}
