import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { MapContainer, TileLayer, GeoJSON, CircleMarker, Popup, useMap } from 'react-leaflet'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import 'leaflet/dist/leaflet.css'
import './styles.css'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function MapLayers({year, showMangrove}) {
  const [geo, setGeo] = useState(null)
  const [points, setPoints] = useState([])

  useEffect(() => {
    fetch(`${API}/api/layers/${year}`).then(r=>r.json()).then(setGeo)
    fetch(`${API}/api/validation-points`).then(r=>r.json()).then(x=>setPoints(x.points))
  }, [year])

  return <>
    {showMangrove && geo && <GeoJSON data={geo} style={{fillOpacity:.38, weight:2}} />}
    {points.map(p => (
      <CircleMarker key={p.id} center={[p.lat,p.lon]} radius={8}>
        <Popup>
          <b>Validation point #{p.id}</b><br/>
          Confidence: {(p.confidence*100).toFixed(0)}%<br/>
          {p.reason}
        </Popup>
      </CircleMarker>
    ))}
  </>
}

function App() {
  const [year,setYear] = useState(2025)
  const [carbon,setCarbon] = useState(null)
  const [health,setHealth] = useState(null)
  const [tab,setTab] = useState('dashboard')

  useEffect(()=>{
    fetch(`${API}/api/health`).then(r=>r.json()).then(setHealth).catch(()=>setHealth({backend:'offline'}))
    fetch(`${API}/api/carbon`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({changed_area_ha:32})
    }).then(r=>r.json()).then(setCarbon)
  },[])

  const runAI = async () => {
    const r = await fetch(`${API}/api/model/train-demo`, {method:'POST'})
    const x = await r.json()
    alert(`AI model ready: ${x.model} using ${x.samples} demo samples.`)
  }

  return (
    <div className="app">
      <header className="top">
        <div className="brand"><span>◆</span> BlueCarbon <small>MRV</small></div>
        <div className="status">● {health?.backend === 'ok' ? 'Backend live' : 'Backend offline'}</div>
      </header>

      <nav className="nav">
        {['dashboard','ai','validation','evidence'].map(x=>
          <button className={tab===x?'active':''} onClick={()=>setTab(x)} key={x}>{x}</button>
        )}
      </nav>

      {tab === 'dashboard' && <>
        <section className="hero">
          <div>
            <p className="eyebrow">AI-ASSISTED BLUE CARBON MRV</p>
            <h1>Monitor mangroves.<br/><em>Measure change.</em> Explain uncertainty.</h1>
            <p>Satellite-driven habitat mapping, change detection, carbon estimation and field validation in one auditable workflow.</p>
          </div>
          <div className="hero-card">
            <b>Configured study design</b>
            <div className="mini-grid">
              <span>Baseline<strong>2021</strong></span>
              <span>Monitoring<strong>2025</strong></span>
              <span>Model<strong>Random Forest</strong></span>
              <span>Resolution<strong>30 m</strong></span>
            </div>
          </div>
        </section>

        <section className="metrics">
          <Metric title="Mangrove extent" value="—" unit="ha" />
          <Metric title="Potential loss" value="32" unit="ha" />
          <Metric title="Potential gain" value="11" unit="ha" />
          <Metric title="Carbon impact" value={carbon?.central_tco2e?.toLocaleString() || '—'} unit="tCO₂e" />
        </section>

        <section className="map-panel">
          <div className="panel-head">
            <div><h2>Live geospatial view</h2><p>Interactive map connected to the FastAPI layer service.</p></div>
            <select value={year} onChange={e=>setYear(+e.target.value)}>
              <option value="2025">2025</option><option value="2024">2024</option><option value="2023">2023</option>
            </select>
          </div>
          <MapContainer center={[13.02,74.77]} zoom={11} scrollWheelZoom={true}>
            <TileLayer
              attribution='&copy; OpenStreetMap contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <MapLayers year={year} showMangrove={true}/>
          </MapContainer>
        </section>

        <section className="two">
          <div className="card">
            <h2>Annual change</h2>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={[{year:2021,area:428},{year:2022,area:421},{year:2023,area:416},{year:2024,area:401},{year:2025,area:396}]}>
                <XAxis dataKey="year"/><YAxis/><Tooltip/><Line type="monotone" dataKey="area" strokeWidth={3}/>
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="card">
            <h2>Uncertainty</h2>
            <div className="confidence high"><span>High</span><b>62%</b></div>
            <div className="confidence med"><span>Medium</span><b>27%</b></div>
            <div className="confidence low"><span>Low</span><b>11%</b></div>
            <p className="note">Low-confidence areas are candidates for field validation.</p>
          </div>
        </section>
      </>}

      {tab === 'ai' && <section className="page">
        <p className="eyebrow">AI ENGINE</p>
        <h1>Random Forest classifier</h1>
        <p>The production pipeline is designed to use Sentinel-1/Sentinel-2 engineered features. This page currently provides a runnable demo model.</p>
        <button className="primary" onClick={runAI}>Train demo AI model</button>
        <div className="feature-grid">
          {['B2','B3','B4','B8','NDVI','VV','VH'].map(x=><div className="feature" key={x}><b>{x}</b><span>satellite feature</span></div>)}
        </div>
      </section>}

      {tab === 'validation' && <section className="page">
        <p className="eyebrow">FIELD VALIDATION</p><h1>Priority sampling points</h1>
        <p>Points are ranked using uncertainty and change-related criteria.</p>
        <ValidationTable/>
      </section>}

      {tab === 'evidence' && <section className="page">
        <p className="eyebrow">AUDITABILITY</p><h1>Evidence ledger</h1>
        <p>Preserve the source, processing, model, formula and assumptions behind every result.</p>
        <Evidence/>
      </section>}
    </div>
  )
}

function Metric({title,value,unit}) {
  return <div className="metric"><span>{title}</span><strong>{value}</strong><small>{unit}</small></div>
}

function ValidationTable(){
  const [data,setData]=useState([])
  useEffect(()=>{fetch(`${API}/api/validation-points`).then(r=>r.json()).then(x=>setData(x.points))},[])
  return <div className="table">{data.map(p=><div className="row" key={p.id}>
    <b>#{p.id}</b><span>{p.lat.toFixed(4)}, {p.lon.toFixed(4)}</span><span>{p.predicted_class}</span><span>{(p.confidence*100).toFixed(0)}%</span><span>{p.reason}</span>
  </div>)}</div>
}

function Evidence(){
  const [data,setData]=useState([])
  useEffect(()=>{fetch(`${API}/api/evidence`).then(r=>r.json()).then(x=>setData(x.ledger))},[])
  return <div className="table">{data.map((p,i)=><div className="row" key={i}><b>{p.item}</b><span>{p.value}</span><span>{p.status}</span></div>)}</div>
}

createRoot(document.getElementById('root')).render(<App />)
