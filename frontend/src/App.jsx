import { useEffect, useState } from 'react'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'
const WS_BASE = API_BASE.replace(/^http/, 'ws')

const starterSos = {
  tourist_id: 'tourist-001',
  latitude: '34.7997',
  longitude: '72.5728',
  description: 'Lost tourist requesting assistance near Malam Jabba.',
}

const starterRegistration = {
  full_name: 'Aiko Tanaka',
  passport_no: `JP${Math.floor(Math.random() * 900000) + 100000}`,
  nationality: 'Japan',
  hotel_name: 'Serena Swat Hotel',
  district: 'Swat',
}

function App() {
  const [activeView, setActiveView] = useState('command')
  const [analytics, setAnalytics] = useState(null)
  const [incidents, setIncidents] = useState([])
  const [pois, setPois] = useState([])
  const [marketplace, setMarketplace] = useState([])
  const [alerts, setAlerts] = useState([])
  const [registrations, setRegistrations] = useState([])
  const [eventFeed, setEventFeed] = useState([])
  const [sosForm, setSosForm] = useState(starterSos)
  const [registrationForm, setRegistrationForm] = useState(starterRegistration)
  const [chatMessage, setChatMessage] = useState('Plan a safe heritage trip with a hotel.')
  const [chatLog, setChatLog] = useState([])
  const [wsOnline, setWsOnline] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const loadData = async () => {
    const [analyticsRes, incidentRes, poiRes, marketRes, alertRes, registrationRes] = await Promise.all([
      fetch(`${API_BASE}/api/v1/analytics`),
      fetch(`${API_BASE}/api/v1/incidents`),
      fetch(`${API_BASE}/api/v1/pois`),
      fetch(`${API_BASE}/api/v1/marketplace`),
      fetch(`${API_BASE}/api/v1/alerts`),
      fetch(`${API_BASE}/api/v1/registrations`),
    ])

    setAnalytics(await analyticsRes.json())
    setIncidents(await incidentRes.json())
    setPois(await poiRes.json())
    setMarketplace(await marketRes.json())
    setAlerts(await alertRes.json())
    setRegistrations(await registrationRes.json())
  }

  useEffect(() => {
    // oxlint-disable-next-line react/set-state-in-effect
    loadData().catch((err) => setError(err.message))

    const socket = new WebSocket(`${WS_BASE}/ws/police`)
    socket.addEventListener('open', () => setWsOnline(true))
    socket.addEventListener('close', () => setWsOnline(false))
    socket.addEventListener('error', () => setWsOnline(false))
    socket.addEventListener('message', (event) => {
      const payload = JSON.parse(event.data)
      setEventFeed((current) => [payload, ...current].slice(0, 10))
      loadData().catch((err) => setError(err.message))
    })

    return () => socket.close()
  }, [])

  const updateForm = (setter) => (event) => {
    const { name, value } = event.target
    setter((current) => ({ ...current, [name]: value }))
  }

  const submitSos = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')

    try {
      const response = await fetch(`${API_BASE}/api/v1/sos`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...sosForm,
          latitude: Number(sosForm.latitude),
          longitude: Number(sosForm.longitude),
        }),
      })

      if (!response.ok) throw new Error(`SOS failed with status ${response.status}`)
      const incident = await response.json()
      setNotice(`Incident #${incident.id} created and broadcast to police dispatch.`)
      await loadData()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const updateIncident = async (incidentId, status) => {
    const response = await fetch(`${API_BASE}/api/v1/incidents/${incidentId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status }),
    })
    if (!response.ok) {
      setError(`Incident update failed with status ${response.status}`)
      return
    }
    await loadData()
  }

  const simulateTracking = async () => {
    const response = await fetch(`${API_BASE}/api/v1/tracking`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        tourist_id: sosForm.tourist_id,
        latitude: Number(sosForm.latitude) + 0.012,
        longitude: Number(sosForm.longitude) + 0.016,
      }),
    })
    if (!response.ok) setError(`Tracking update failed with status ${response.status}`)
  }

  const createRegistration = async (event) => {
    event.preventDefault()
    const response = await fetch(`${API_BASE}/api/v1/registrations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(registrationForm),
    })
    if (!response.ok) {
      setError(`Registration failed with status ${response.status}`)
      return
    }
    const registration = await response.json()
    setNotice(`Foreign tourist verified with barcode ${registration.barcode}.`)
    await loadData()
  }

  const publishAlert = async () => {
    const response = await fetch(`${API_BASE}/api/v1/alerts`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Demo road closure advisory',
        district: 'Mansehra',
        severity: 'HIGH',
        message: 'Kaghan route temporarily restricted. Recommend alternate itinerary.',
        source: 'Local Administration',
      }),
    })
    if (!response.ok) setError(`Alert failed with status ${response.status}`)
    await loadData()
  }

  const sendChat = async (event) => {
    event.preventDefault()
    const response = await fetch(`${API_BASE}/api/v1/ai/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        tourist_id: sosForm.tourist_id,
        message: chatMessage,
        language: 'en',
      }),
    })
    if (!response.ok) {
      setError(`Chat failed with status ${response.status}`)
      return
    }
    const data = await response.json()
    setChatLog((current) => [{ question: chatMessage, ...data }, ...current].slice(0, 5))
    setChatMessage('')
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-block">
          <span className="eyebrow">KPCTA Smart Tourism</span>
          <h1>STCMS Proof of Concept</h1>
          <p>Command center, tourist services, police response, and analytics in one runnable demo.</p>
        </div>
        <div className={`connection ${wsOnline ? 'online' : 'offline'}`}>
          Police websocket {wsOnline ? 'online' : 'offline'}
        </div>
      </header>

      <nav className="view-tabs" aria-label="POC modules">
        {['command', 'tourist', 'registry', 'catalog', 'analytics'].map((view) => (
          <button
            className={activeView === view ? 'active' : ''}
            key={view}
            onClick={() => setActiveView(view)}
            type="button"
          >
            {view}
          </button>
        ))}
      </nav>

      <section className="status-grid">
        <Metric label="Active incidents" value={analytics?.active_incidents ?? 0} />
        <Metric label="Foreign registrations" value={analytics?.registered_foreign_tourists ?? 0} />
        <Metric label="Tracked tourists" value={analytics?.tracked_tourists ?? 0} />
        <Metric label="POIs and listings" value={(analytics?.poi_count ?? 0) + (analytics?.marketplace_items ?? 0)} />
      </section>

      {(notice || error) && (
        <section className={`system-message ${error ? 'error' : ''}`}>
          {error || notice}
          <button type="button" onClick={() => { setError(''); setNotice('') }}>Clear</button>
        </section>
      )}

      {activeView === 'command' && (
        <section className="content-grid">
          <Panel title="Police Dispatch" subtitle="Incident triage and case tracking">
            <div className="incident-list">
              {incidents.length ? incidents.map((incident) => (
                <article className="record" key={incident.id}>
                  <div>
                    <strong>#{incident.id} {incident.tourist_id}</strong>
                    <p>{incident.description || 'No description'} at {incident.latitude}, {incident.longitude}</p>
                  </div>
                  <div className="record-actions">
                    <span className={`badge ${incident.status.toLowerCase()}`}>{incident.status}</span>
                    <button type="button" onClick={() => updateIncident(incident.id, 'ACKNOWLEDGED')}>Acknowledge</button>
                    <button type="button" onClick={() => updateIncident(incident.id, 'RESOLVED')}>Resolve</button>
                  </div>
                </article>
              )) : <Empty text="No incidents yet. Trigger SOS from the tourist panel." />}
            </div>
          </Panel>

          <Panel title="Realtime Event Feed" subtitle="Websocket events from SOS, tracking, and alerts">
            <div className="feed">
              {eventFeed.length ? eventFeed.map((event, index) => (
                <article className="feed-item" key={`${event.event}-${index}`}>
                  <strong>{event.event}</strong>
                  <pre>{JSON.stringify(event, null, 2)}</pre>
                </article>
              )) : <Empty text="Waiting for realtime events." />}
            </div>
          </Panel>
        </section>
      )}

      {activeView === 'tourist' && (
        <section className="content-grid">
          <Panel title="Tourist SOS and Tracking" subtitle="One-tap emergency and opt-in smart tracking">
            <form className="form-grid" onSubmit={submitSos}>
              <Field label="Tourist ID" name="tourist_id" value={sosForm.tourist_id} onChange={updateForm(setSosForm)} />
              <Field label="Latitude" name="latitude" type="number" value={sosForm.latitude} onChange={updateForm(setSosForm)} />
              <Field label="Longitude" name="longitude" type="number" value={sosForm.longitude} onChange={updateForm(setSosForm)} />
              <label className="field full">
                Description
                <textarea name="description" value={sosForm.description} onChange={updateForm(setSosForm)} />
              </label>
              <div className="actions full">
                <button className="primary" disabled={busy} type="submit">{busy ? 'Sending...' : 'Trigger SOS'}</button>
                <button type="button" onClick={simulateTracking}>Send Tracking Update</button>
              </div>
            </form>
          </Panel>

          <Panel title="AI Multilingual Assistant" subtitle="Demo intent detection for guidance, alerts, and bookings">
            <form onSubmit={sendChat}>
              <label className="field">
                Tourist message
                <textarea value={chatMessage} onChange={(event) => setChatMessage(event.target.value)} />
              </label>
              <div className="actions">
                <button className="primary" type="submit">Ask assistant</button>
              </div>
            </form>
            <div className="feed">
              {chatLog.map((entry, index) => (
                <article className="record" key={`${entry.question}-${index}`}>
                  <div>
                    <strong>{entry.question}</strong>
                    <p>{entry.response}</p>
                  </div>
                  <span className="badge">{entry.intent}</span>
                </article>
              ))}
            </div>
          </Panel>
        </section>
      )}

      {activeView === 'registry' && (
        <section className="content-grid">
          <Panel title="Foreign Tourist Registration" subtitle="E-check-in and barcode verification demo">
            <form className="form-grid" onSubmit={createRegistration}>
              <Field label="Full name" name="full_name" value={registrationForm.full_name} onChange={updateForm(setRegistrationForm)} />
              <Field label="Passport no." name="passport_no" value={registrationForm.passport_no} onChange={updateForm(setRegistrationForm)} />
              <Field label="Nationality" name="nationality" value={registrationForm.nationality} onChange={updateForm(setRegistrationForm)} />
              <Field label="Hotel / guest house" name="hotel_name" value={registrationForm.hotel_name} onChange={updateForm(setRegistrationForm)} />
              <Field label="District" name="district" value={registrationForm.district} onChange={updateForm(setRegistrationForm)} />
              <div className="actions full"><button className="primary" type="submit">Verify and issue barcode</button></div>
            </form>
          </Panel>
          <Panel title="Recent Registrations" subtitle="Hospitality check-in records">
            <ListRecords
              items={registrations}
              empty="No registrations yet."
              render={(item) => (
                <>
                  <strong>{item.full_name}</strong>
                  <p>{item.nationality} · {item.hotel_name} · {item.barcode}</p>
                </>
              )}
            />
          </Panel>
        </section>
      )}

      {activeView === 'catalog' && (
        <section className="content-grid">
          <Panel title="Cultural Heritage and POIs" subtitle="Verified attractions and destination records">
            <ListRecords
              items={pois}
              empty="No POIs found."
              render={(item) => (
                <>
                  <strong>{item.name}</strong>
                  <p>{item.category} · {item.district} · {item.description}</p>
                </>
              )}
            />
          </Panel>
          <Panel title="Tourism Marketplace" subtitle="Hotels, operators, activities, and handicrafts">
            <ListRecords
              items={marketplace}
              empty="No marketplace items found."
              render={(item) => (
                <>
                  <strong>{item.name}</strong>
                  <p>{item.category} · {item.district} · From PKR {item.price_from} · Rating {item.rating}</p>
                </>
              )}
            />
          </Panel>
        </section>
      )}

      {activeView === 'analytics' && (
        <section className="content-grid">
          <Panel title="Safety Alerts" subtitle="Weather, police, and administration advisories">
            <div className="actions tight"><button className="primary" type="button" onClick={publishAlert}>Publish demo alert</button></div>
            <ListRecords
              items={alerts}
              empty="No alerts available."
              render={(item) => (
                <>
                  <strong>{item.title}</strong>
                  <p>{item.severity} · {item.district} · {item.message}</p>
                </>
              )}
            />
          </Panel>
          <Panel title="KP Vista-Watch" subtitle="POC analytics counters for policy planning">
            <div className="analytics-bars">
              {analytics && Object.entries(analytics).map(([key, value]) => (
                <div className="bar-row" key={key}>
                  <span>{key.replaceAll('_', ' ')}</span>
                  <div><i style={{ width: `${Math.min(Number(value) * 18, 100)}%` }} /></div>
                  <strong>{value}</strong>
                </div>
              ))}
            </div>
          </Panel>
        </section>
      )}
    </main>
  )
}

function Metric({ label, value }) {
  return (
    <article className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  )
}

function Panel({ title, subtitle, children }) {
  return (
    <section className="panel">
      <header>
        <h2>{title}</h2>
        <p>{subtitle}</p>
      </header>
      <div className="panel-body">{children}</div>
    </section>
  )
}

function Field({ label, name, type = 'text', value, onChange }) {
  return (
    <label className="field">
      {label}
      <input name={name} step="any" type={type} value={value} onChange={onChange} required />
    </label>
  )
}

function Empty({ text }) {
  return <div className="empty">{text}</div>
}

function ListRecords({ items, empty, render }) {
  if (!items.length) return <Empty text={empty} />
  return (
    <div className="incident-list">
      {items.map((item) => (
        <article className="record" key={item.id}>
          <div>{render(item)}</div>
        </article>
      ))}
    </div>
  )
}

export default App
