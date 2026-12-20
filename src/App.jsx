import { useCallback, useEffect, useState } from 'react'
import { Activity, FlaskConical, Gauge } from 'lucide-react'

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://127.0.0.1:8000'

const EMPTY_FORM = {
  temperature_c: '36.5',
  ph: '7.3',
  flow_ml_min: '0.5',
  dissolved_oxygen_mg_l: '6.5',
  pressure_kpa: '12',
}

function StatCard({ label, value, unit }) {
  return (
    <div className="card stat">
      <span className="stat-label">{label}</span>
      <span className="stat-value">
        {value} {unit}
      </span>
    </div>
  )
}

export default function App() {
  const [dashboard, setDashboard] = useState(null)
  const [device, setDevice] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  const refresh = useCallback(async () => {
    try {
      const [dashRes, devRes] = await Promise.all([
        fetch(`${API_BASE}/api/dashboard`),
        fetch(`${API_BASE}/api/device/status`),
      ])
      setDashboard(dashRes.ok ? await dashRes.json() : null)
      setDevice(devRes.ok ? await devRes.json() : null)
    } catch {
      setDashboard(null)
      setDevice(null)
    }
  }, [])

  useEffect(() => {
    const initial = setTimeout(refresh, 0)
    const timer = setInterval(refresh, 5000)
    return () => {
      clearTimeout(initial)
      clearInterval(timer)
    }
  }, [refresh])

  const onChange = (event) => setForm({ ...form, [event.target.name]: event.target.value })

  const submitTelemetry = async (event) => {
    event.preventDefault()
    setBusy(true)
    setMessage('')
    const payload = {
      temperature_c: Number(form.temperature_c),
      ph: Number(form.ph),
      flow_ml_min: Number(form.flow_ml_min),
      dissolved_oxygen_mg_l: Number(form.dissolved_oxygen_mg_l),
      pressure_kpa: Number(form.pressure_kpa),
      source: 'manual_entry',
    }
    try {
      const res = await fetch(`${API_BASE}/api/telemetry`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      const body = await res.json()
      setMessage(res.ok ? `Saved. Analysis status: ${body.analysis.status}` : `Request failed (${res.status}).`)
      await refresh()
    } catch {
      setMessage('Could not reach the backend. Is uvicorn running on port 8000?')
    } finally {
      setBusy(false)
    }
  }

  const sendPumpCommand = async (action) => {
    setBusy(true)
    try {
      const res = await fetch(`${API_BASE}/api/control/pump`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action, duration_seconds: 5 }),
      })
      setMessage(res.ok ? `Pump command ${action} accepted.` : `Pump command failed (${res.status}).`)
      await refresh()
    } catch {
      setMessage('Could not reach the backend for the pump command.')
    } finally {
      setBusy(false)
    }
  }

  const latest = dashboard?.latest
  const analysis = dashboard?.analysis

  return (
    <main className="shell">
      <header>
        <h1>
          <Activity size={22} /> Bio-Chip Workspace — Smart Liver-on-a-Chip
        </h1>
        <p className="subtitle">
          Prototype telemetry console. All readings are simulated or manually entered; nothing here is a
          validated clinical or biological measurement.
        </p>
      </header>

      {message && <div className="notice">{message}</div>}

      <section className="grid">
        <div className="card panel">
          <h2>
            <Gauge size={18} /> Live dashboard
          </h2>
          {!dashboard && <p>Waiting for the backend at {API_BASE}…</p>}
          {dashboard && !latest && <p>No telemetry recorded yet. Submit a reading below.</p>}
          {latest && (
            <>
              <div className="stats">
                <StatCard label="Temperature" value={latest.temperature_c} unit="°C" />
                <StatCard label="pH" value={latest.ph} unit="" />
                <StatCard label="Flow" value={latest.flow_ml_min ?? '—'} unit="mL/min" />
                <StatCard label="Dissolved O₂" value={latest.dissolved_oxygen_mg_l ?? '—'} unit="mg/L" />
                <StatCard label="Pressure" value={latest.pressure_kpa ?? '—'} unit="kPa" />
              </div>
              <p className={`status status-${analysis?.status ?? 'unknown'}`}>
                Analysis: {analysis?.status ?? 'unknown'}
                {analysis?.flag_count ? ` (${analysis.flag_count} flag${analysis.flag_count > 1 ? 's' : ''})` : ''}
              </p>
              {analysis?.summary && <p>{analysis.summary}</p>}
              {dashboard.recommendations?.length > 0 && (
                <ul className="recs">
                  {dashboard.recommendations.map((rec) => (
                    <li key={rec}>{rec}</li>
                  ))}
                </ul>
              )}
            </>
          )}
        </div>

        <div className="card panel">
          <h2>
            <FlaskConical size={18} /> Submit a reading
          </h2>
          <form onSubmit={submitTelemetry} className="form">
            {Object.keys(EMPTY_FORM).map((field) => (
              <label key={field}>
                {field.replaceAll('_', ' ')}
                <input name={field} value={form[field]} onChange={onChange} inputMode="decimal" />
              </label>
            ))}
            <button type="submit" disabled={busy}>
              Save reading
            </button>
          </form>
        </div>

        <div className="card panel">
          <h2>Simulated pump control</h2>
          <p>Device: {device?.device ?? 'unavailable'} — pump is {device?.pump ?? 'unknown'}.</p>
          <div className="row">
            <button onClick={() => sendPumpCommand('ON')} disabled={busy}>
              Pump ON
            </button>
            <button onClick={() => sendPumpCommand('OFF')} disabled={busy}>
              Pump OFF
            </button>
          </div>
          <p className="hint">Commands are logged only. No hardware output is activated.</p>
        </div>
      </section>

      <footer>
        Backend API docs: <code>{API_BASE}/docs</code>. See the repository README for run instructions.
      </footer>
    </main>
  )
}
