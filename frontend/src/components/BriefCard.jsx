import { format } from 'date-fns'
import { Send, Eye, Clock, CheckCircle2, XCircle } from 'lucide-react'

/**
 * Displays a single morning brief card.
 */
export default function BriefCard({ brief, compact = false }) {
  if (!brief) return null

  const date = new Date(brief.created_at)

  return (
    <div className="glass rounded-2xl p-5 space-y-4">
      {/* Header row */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs text-slate-400 flex items-center gap-1.5">
            <Clock className="w-3.5 h-3.5" />
            {format(date, "EEEE, MMMM d · h:mm a")}
          </p>
          <p className="mt-0.5 text-sm font-medium text-slate-300">
            Brief #{brief.id}
          </p>
        </div>
        <DeliveryBadge delivered={brief.delivered} error={brief.delivery_error} />
      </div>

      {/* Brief text */}
      {!compact && (
        <div className="bg-slate-900/60 rounded-xl p-4 text-sm text-slate-200 brief-prose leading-7">
          {brief.full_brief}
        </div>
      )}

      {compact && (
        <p className="text-sm text-slate-400 line-clamp-3">{brief.full_brief}</p>
      )}
    </div>
  )
}

function DeliveryBadge({ delivered, error }) {
  if (error) return (
    <span className="flex items-center gap-1 text-xs text-red-400 bg-red-400/10 px-2 py-1 rounded-full">
      <XCircle className="w-3.5 h-3.5" /> Failed
    </span>
  )
  if (delivered) return (
    <span className="flex items-center gap-1 text-xs text-emerald-400 bg-emerald-400/10 px-2 py-1 rounded-full">
      <CheckCircle2 className="w-3.5 h-3.5" /> Sent
    </span>
  )
  return (
    <span className="flex items-center gap-1 text-xs text-yellow-400 bg-yellow-400/10 px-2 py-1 rounded-full">
      <Eye className="w-3.5 h-3.5" /> Preview
    </span>
  )
}
