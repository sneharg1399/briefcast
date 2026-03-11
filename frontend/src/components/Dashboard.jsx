import { useState, useEffect } from 'react'
import { Play, Eye, RefreshCw, History } from 'lucide-react'
import toast from 'react-hot-toast'
import BriefCard from './BriefCard'
import { generateBrief, previewBrief, fetchHistory } from '../api/briefApi'

export default function Dashboard() {
  const [latestBrief, setLatestBrief] = useState(null)
  const [history, setHistory] = useState([])
  const [historyLoading, setHistoryLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [previewing, setPreviewing] = useState(false)
  const [city, setCity] = useState('')

  const loadHistory = () => {
    setHistoryLoading(true)
    fetchHistory(10)
      .then(({ data }) => setHistory(data))
      .catch(() => toast.error('Could not load history'))
      .finally(() => setHistoryLoading(false))
  }

  useEffect(() => { loadHistory() }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const handleGenerate = async () => {
    setGenerating(true)
    try {
      const { data } = await generateBrief({
        city: city || null,
        include_weather: true,
        include_calendar: true,
        include_news: true,
      })
      setLatestBrief(data)
      loadHistory()
      toast.success('Brief generated & sent to Telegram!')
    } catch (err) {
      toast.error(err?.response?.data?.detail || 'Generation failed')
    } finally {
      setGenerating(false)
    }
  }

  const handlePreview = async () => {
    setPreviewing(true)
    try {
      const { data } = await previewBrief({
        city: city || null,
        include_weather: true,
        include_calendar: true,
        include_news: true,
      })
      setLatestBrief(data)
      toast.success('Preview ready!')
    } catch (err) {
      toast.error(err?.response?.data?.detail || 'Preview failed')
    } finally {
      setPreviewing(false)
    }
  }

  return (
    <div className="space-y-8">
      {/* ── Controls ─────────────────────────────────────────────── */}
      <div className="glass rounded-2xl p-6 space-y-4">
        <h2 className="text-slate-200 font-semibold text-sm">Morning Brief Controls</h2>

        <div className="flex flex-col sm:flex-row gap-3">
          <input
            type="text"
            placeholder="Override city (optional)"
            value={city}
            onChange={(e) => setCity(e.target.value)}
            className="input-field flex-1"
          />
          <button
            onClick={handlePreview}
            disabled={previewing || generating}
            className="flex items-center justify-center gap-2 bg-slate-700 hover:bg-slate-600 text-white text-sm font-medium px-5 py-2.5 rounded-xl transition disabled:opacity-50 whitespace-nowrap"
          >
            {previewing
              ? <RefreshCw className="w-4 h-4 animate-spin" />
              : <Eye className="w-4 h-4" />}
            Preview
          </button>
          <button
            onClick={handleGenerate}
            disabled={previewing || generating}
            className="flex items-center justify-center gap-2 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium px-5 py-2.5 rounded-xl transition disabled:opacity-50 whitespace-nowrap"
          >
            {generating
              ? <RefreshCw className="w-4 h-4 animate-spin" />
              : <Play className="w-4 h-4" />}
            Generate &amp; Send
          </button>
        </div>

        <p className="text-xs text-slate-500">
          Briefs are automatically delivered every morning via the scheduler.
          Use the controls above to manually generate or preview a brief.
        </p>
      </div>

      {/* ── Latest brief ─────────────────────────────────────────── */}
      {latestBrief && (
        <div>
          <h2 className="text-slate-400 text-xs font-semibold uppercase tracking-widest mb-3">
            Latest Brief
          </h2>
          <BriefCard brief={latestBrief} />
        </div>
      )}

      {/* ── History ──────────────────────────────────────────────── */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-slate-400 text-xs font-semibold uppercase tracking-widest flex items-center gap-1.5">
            <History className="w-3.5 h-3.5" /> Recent History
          </h2>
          <button onClick={loadHistory}
            className="text-xs text-slate-500 hover:text-slate-300 flex items-center gap-1 transition">
            <RefreshCw className="w-3 h-3" /> Refresh
          </button>
        </div>

        {historyLoading ? (
          <div className="text-center text-slate-500 py-12">
            <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2" />
            Loading history…
          </div>
        ) : history.length === 0 ? (
          <div className="glass rounded-2xl p-8 text-center text-slate-500 text-sm">
            No briefs yet. Generate your first one above!
          </div>
        ) : (
          <div className="space-y-3">
            {history.map((b) => (
              <BriefCard key={b.id} brief={b} compact />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
