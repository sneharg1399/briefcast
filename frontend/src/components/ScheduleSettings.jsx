import { useState, useEffect } from 'react'
import { Settings, Save, RefreshCw } from 'lucide-react'
import toast from 'react-hot-toast'
import { getSettings, updateSchedule } from '../api/briefApi'

const TIMEZONES = [
  'America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles',
  'America/Sao_Paulo', 'Europe/London', 'Europe/Paris', 'Europe/Berlin',
  'Asia/Kolkata', 'Asia/Tokyo', 'Asia/Shanghai', 'Australia/Sydney',
]

export default function ScheduleSettings() {
  const [form, setForm] = useState({
    brief_hour: 6, brief_minute: 30,
    brief_timezone: 'America/New_York',
    telegram_chat_id: '', default_city: '',
    news_country: 'us', weather_units: 'metric',
  })
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    setLoading(true)
    getSettings()
      .then(({ data }) => setForm(prev => ({ ...prev, ...data })))
      .catch((err) => {
        console.warn('Settings fetch failed (backend may not be running):', err?.message)
        toast.error('Could not load settings — backend offline?')
      })
      .finally(() => setLoading(false))
  }, [])

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      await updateSchedule({
        ...form,
        brief_hour: Number(form.brief_hour),
        brief_minute: Number(form.brief_minute),
      })
      toast.success('Schedule updated!')
    } catch {
      toast.error('Failed to update schedule')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return (
    <div className="glass rounded-2xl p-6 flex items-center gap-3 text-slate-400">
      <RefreshCw className="w-4 h-4 animate-spin" /> Loading settings…
    </div>
  )

  return (
    <div className="glass rounded-2xl p-6 space-y-5">
      <div className="flex items-center gap-2 text-slate-200 font-semibold">
        <Settings className="w-4 h-4 text-brand-500" />
        Schedule &amp; Preferences
      </div>

      <form onSubmit={handleSave} className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Time */}
        <Field label="Hour (0–23)">
          <input type="number" name="brief_hour" min="0" max="23"
            value={form.brief_hour} onChange={handleChange}
            className="input-field" />
        </Field>
        <Field label="Minute (0–59)">
          <input type="number" name="brief_minute" min="0" max="59"
            value={form.brief_minute} onChange={handleChange}
            className="input-field" />
        </Field>

        {/* Timezone */}
        <Field label="Timezone" className="sm:col-span-2">
          <select name="brief_timezone" value={form.brief_timezone} onChange={handleChange}
            className="input-field">
            {TIMEZONES.map(tz => <option key={tz} value={tz}>{tz}</option>)}
          </select>
        </Field>

        {/* City */}
        <Field label="Default City">
          <input type="text" name="default_city" placeholder="e.g. London"
            value={form.default_city} onChange={handleChange}
            className="input-field" />
        </Field>

        {/* Units */}
        <Field label="Weather Units">
          <select name="weather_units" value={form.weather_units} onChange={handleChange}
            className="input-field">
            <option value="metric">Metric (°C)</option>
            <option value="imperial">Imperial (°F)</option>
          </select>
        </Field>

        {/* News country */}
        <Field label="News Country Code">
          <input type="text" name="news_country" placeholder="us"
            value={form.news_country} onChange={handleChange}
            className="input-field" maxLength={2} />
        </Field>

        {/* Telegram */}
        <Field label="Telegram Chat ID">
          <input type="text" name="telegram_chat_id" placeholder="e.g. 123456789"
            value={form.telegram_chat_id} onChange={handleChange}
            className="input-field" />
        </Field>

        <div className="sm:col-span-2 flex justify-end">
          <button type="submit" disabled={saving}
            className="flex items-center gap-2 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium px-5 py-2.5 rounded-xl transition disabled:opacity-50">
            {saving ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
            Save Schedule
          </button>
        </div>
      </form>
    </div>
  )
}

function Field({ label, children, className = '' }) {
  return (
    <label className={`block space-y-1 ${className}`}>
      <span className="text-xs text-slate-400 font-medium">{label}</span>
      {children}
    </label>
  )
}
