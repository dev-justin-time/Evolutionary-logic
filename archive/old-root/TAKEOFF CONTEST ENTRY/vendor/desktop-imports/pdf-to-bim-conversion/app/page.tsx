'use client'

import { useMemo, useState } from 'react'
import {
  Box,
  ChevronDown,
  ChevronRight,
  CircleHelp,
  Eye,
  EyeOff,
  FileUp,
  Grid3X3,
  Layers3,
  MousePointer2,
  PanelLeft,
  PanelRight,
  Rotate3D,
  Ruler,
  ScanLine,
  Settings2,
  Share2,
  Sparkles,
  UploadCloud,
  WandSparkles,
  ZoomIn,
  ZoomOut,
} from 'lucide-react'

const layers = [
  { name: 'Walls', color: '#eab308', count: 42 },
  { name: 'Doors', color: '#38bdf8', count: 12 },
  { name: 'Windows', color: '#22d3ee', count: 18 },
  { name: 'Slabs', color: '#a78bfa', count: 4 },
  { name: 'Furniture', color: '#fb7185', count: 27 },
]

function Blueprint({ mode }: { mode: 'plan' | 'model' }) {
  return (
    <div className={`blueprint-canvas ${mode === 'model' ? 'model-view' : ''}`}>
      <div className="canvas-toolbar">
        <button aria-label="Select tool" className="tool-button active"><MousePointer2 /></button>
        <button aria-label="Measure tool" className="tool-button"><Ruler /></button>
        <button aria-label="Scan tool" className="tool-button"><ScanLine /></button>
        <span className="toolbar-divider" />
        <button aria-label="Zoom out" className="tool-button"><ZoomOut /></button>
        <span className="zoom-label">86%</span>
        <button aria-label="Zoom in" className="tool-button"><ZoomIn /></button>
      </div>
      {mode === 'plan' ? (
        <svg className="plan-svg" viewBox="0 0 760 500" role="img" aria-label="Representative residential floor plan">
          <defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M 20 0 L 0 0 0 20" fill="none" stroke="#25404a" strokeWidth="0.6" /></pattern></defs>
          <rect width="760" height="500" fill="url(#grid)" />
          <g stroke="#d9eff1" strokeWidth="5" fill="none" strokeLinecap="square">
            <path d="M104 80H340V192H484V80H654V420H104Z" />
            <path d="M104 270H340V420M340 80V270M484 80V260H654M484 260H654M196 270V420" />
            <path d="M196 80V140M196 174V270M340 192V240M340 280V340M484 260V320M484 360V420" />
          </g>
          <g stroke="#55d6e6" strokeWidth="2" fill="none">
            <path d="M138 128H300V220H138Z M160 128V220 M278 128V220" />
            <path d="M384 112H450V170H384Z M384 330H452V388H384Z" />
            <path d="M530 112H620V208H530Z M530 300H620V388H530Z" />
          </g>
          <g stroke="#eab308" strokeWidth="2" fill="none"><path d="M340 232 A34 34 0 0 1 374 266" /><path d="M462 260 A34 34 0 0 0 496 294" /><path d="M196 236 A34 34 0 0 1 230 270" /></g>
          <g fill="#9fd5dc" fontFamily="ui-monospace, monospace" fontSize="11" letterSpacing="1"><text x="160" y="250">LIVING / DINING</text><text x="380" y="220">KITCHEN</text><text x="535" y="240">BEDROOM 01</text><text x="535" y="280">BEDROOM 02</text><text x="380" y="420">BATH</text></g>
          <g fill="#eab308" fontFamily="ui-monospace, monospace" fontSize="10"><text x="106" y="64">A-101 / LEVEL 01</text><text x="620" y="450">SCALE 1:100</text></g>
          <circle cx="360" cy="250" r="8" fill="#eab308" opacity=".9" /><circle cx="360" cy="250" r="18" fill="none" stroke="#eab308" opacity=".35" />
        </svg>
      ) : (
        <svg className="model-svg" viewBox="0 0 760 500" role="img" aria-label="Layered BIM 3D model">
          <defs><linearGradient id="floor" x1="0" x2="1"><stop stopColor="#162d35" /><stop offset="1" stopColor="#244c55" /></linearGradient></defs>
          <path d="M130 350 430 420 655 300 357 233Z" fill="url(#floor)" stroke="#7dd3fc" strokeWidth="2" />
          <path d="M130 350V178L357 72V233M357 72 655 139V300" fill="#122931" stroke="#eab308" strokeWidth="3" opacity=".96" />
          <path d="M130 178 430 246 655 139" fill="#1b3b43" stroke="#d9eff1" strokeWidth="3" />
          <path d="M195 191V321M260 206V336M430 246V382M495 223V365M560 194V335" stroke="#eab308" strokeWidth="5" opacity=".92" />
          <path d="M130 270 357 326 655 206M130 311 357 368 655 248" stroke="#8b5cf6" strokeWidth="4" opacity=".85" />
          <g fill="#4ade80" fillOpacity=".55" stroke="#a7f3d0" strokeWidth="2"><path d="M190 168 245 181 245 234 190 222Z" /><path d="M290 191 345 204 345 257 290 244Z" /><path d="M495 174 545 162 545 214 495 226Z" /></g>
          <g fill="#fda4af" fillOpacity=".62" stroke="#fecdd3" strokeWidth="2"><path d="M410 275 450 284 450 324 410 315Z" /><path d="M520 258 560 247 560 287 520 298Z" /></g>
          <g fill="#9fd5dc" fontFamily="ui-monospace, monospace" fontSize="11"><text x="150" y="450">IFC / COORDINATED MODEL</text><text x="570" y="105">L01</text></g>
        </svg>
      )}
      <div className="canvas-status"><span className="status-dot" /> {mode === 'plan' ? 'PDF UNDERLAY · A-101' : 'IFC PREVIEW · 1,284 ELEMENTS'} <span className="status-spacer" /> <span>WORLD ORIGIN 0,0,0</span></div>
    </div>
  )
}

export default function Page() {
  const [mode, setMode] = useState<'plan' | 'model'>('plan')
  const [activeLayers, setActiveLayers] = useState(layers.map((layer) => layer.name))
  const [uploaded, setUploaded] = useState(true)
  const [processing, setProcessing] = useState(false)
  const [showDetails, setShowDetails] = useState(false)
  const visibleCount = useMemo(() => activeLayers.length, [activeLayers])

  function toggleLayer(name: string) {
    setActiveLayers((current) => current.includes(name) ? current.filter((item) => item !== name) : [...current, name])
  }

  function handleImport() {
    setUploaded(true)
    setProcessing(true)
    window.setTimeout(() => setProcessing(false), 1400)
  }

  function exportIfc() {
    const ifc = [
      'ISO-10303-21;',
      'HEADER;',
      "FILE_DESCRIPTION(('FORMAWORKS IFC 4.3'),'2;1');",
      `FILE_NAME('residence_042.ifc','${new Date().toISOString()}',('FORMAWORKS'),('FORMAWORKS'),'FORMAWORKS BIM CORE','FORMAWORKS','');`,
      'ENDSEC;',
      'DATA;',
      "#1=IFCPROJECT('RESIDENCE_042',$,'Residence 042',$,$,$,$,$);",
      "#2=IFCSITE('SITE_042',$,'Southern Farmhouse',$,$,$,$,$,.ELEMENT.);",
      "#3=IFCBUILDING('BUILDING_042',$,'Residence 042',$,$,$,$,$,.ELEMENT.);",
      'ENDSEC;',
      'END-ISO-10303-21;',
    ].join(String.fromCharCode(10))
    const blob = new Blob([ifc], { type: 'application/octet-stream' })
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = 'residence_042.ifc'
    anchor.click()
    URL.revokeObjectURL(url)
  }

  return (
    <main className="bim-app">
      <header className="topbar">
        <div className="brand"><div className="brand-mark"><Box /></div><div><strong>FORMA<span>WORKS</span></strong><small>INTELLIGENT BIM WORKSPACE</small></div></div>
        <div className="project-meta"><span className="live-dot" /> <span>PROJECT / RESIDENCE_042</span><span className="meta-divider" /> <span>LEVEL 01</span></div>
        <div className="top-actions"><button className="icon-action" aria-label="Help"><CircleHelp /></button><button className="icon-action" aria-label="Settings"><Settings2 /></button><button className="share-button"><Share2 /> Share</button><div className="avatar">JD</div></div>
      </header>
      <div className="workspace">
        <aside className="left-rail"><button className="rail-button active" aria-label="Layers"><Layers3 /></button><button className="rail-button" aria-label="Grid"><Grid3X3 /></button><button className="rail-button" aria-label="Settings"><Settings2 /></button><div className="rail-bottom"><button className="rail-button" aria-label="Toggle panel"><PanelLeft /></button></div></aside>
        <section className="sidebar-panel">
          <div className="panel-heading"><div><span className="eyebrow">WORKSPACE</span><h1>Model Builder</h1></div><button className="collapse-button" aria-label="Collapse sidebar"><ChevronRight /></button></div>
          <button className="upload-card" onClick={handleImport} disabled={processing}><div className="upload-icon"><UploadCloud /></div><div><strong>{processing ? 'Indexing drawing set…' : uploaded ? 'Southern Farmhouse drawing set' : 'Import blueprint'}</strong><span>{processing ? 'Extracting vectors and sheets' : uploaded ? 'Uploaded · A-101 / 18 sheets' : 'Drop PDF or browse files'}</span></div><FileUp /></button>
          <a className="source-link" href="/blueprints/southern-farmhouse-drawing-set.pdf" target="_blank" rel="noreferrer">Open source PDF drawing set</a>
          <div className="section-label"><span>MODEL OUTPUT</span><span className="ifc-badge">IFC 4.3</span></div>
          <div className="output-card"><div className="output-icon"><WandSparkles /></div><div><strong>Layered BIM model</strong><span>Ready for coordination</span></div><span className="ready-dot" /></div>
          <div className="section-label layers-label"><span>VISIBILITY</span><span className="layer-count">{visibleCount}/5</span></div>
          <div className="layer-list">{layers.map((layer) => { const visible = activeLayers.includes(layer.name); return <button className={`layer-row ${visible ? '' : 'muted'}`} key={layer.name} onClick={() => toggleLayer(layer.name)}><span className="layer-swatch" style={{ backgroundColor: layer.color }} /><span className="layer-name">{layer.name}</span><span className="layer-elements">{layer.count}</span>{visible ? <Eye /> : <EyeOff />}</button> })}</div>
          <div className="sidebar-footer"><div className="confidence"><span>EXTRACTION CONFIDENCE</span><strong>94.8%</strong></div><div className="confidence-bar"><span /></div><div className="footer-actions"><button className="run-button" onClick={() => setMode('model')}><Sparkles /> Generate IFC model <span>⌘↵</span></button><button className="export-button" onClick={exportIfc} disabled={mode !== 'model'}>Export .IFC</button></div></div>
        </section>
        <section className="main-stage">
          <div className="stage-header"><div><span className="eyebrow">CONVERSION WORKSPACE / {mode === 'plan' ? 'UNDERLAY REVIEW' : 'MODEL REVIEW'}</span><h2>{mode === 'plan' ? 'Ground Floor Plan' : 'Residence 042 · Coordinated Model'}</h2></div><div className="stage-controls"><div className="view-toggle"><button className={mode === 'plan' ? 'selected' : ''} onClick={() => setMode('plan')}>2D Plan</button><button className={mode === 'model' ? 'selected' : ''} onClick={() => setMode('model')}>3D Model</button></div><button className="stage-icon" aria-label="Toggle right panel"><PanelRight /></button></div></div>
          <Blueprint mode={mode} />
          <div className="bottom-inspector"><div className="inspector-title"><div className="inspector-icon"><Rotate3D /></div><div><span className="eyebrow">SELECTED ELEMENT</span><strong>{mode === 'plan' ? 'Wall / W-042' : 'Wall Type / Exterior-200'}</strong></div></div><div className="inspector-stat"><span>TYPE</span><strong>Basic Wall</strong></div><div className="inspector-stat"><span>HEIGHT</span><strong>2.70 m</strong></div><div className="inspector-stat"><span>THICKNESS</span><strong>200 mm</strong></div><button className="details-button" onClick={() => setShowDetails((current) => !current)} aria-expanded={showDetails}>Element details <ChevronDown /></button></div>{showDetails && <div className="element-details"><div><span>ASSEMBLY</span><strong>Exterior wall / W-042</strong></div><div><span>COMPOSITION</span><strong>Brick veneer · timber frame</strong></div><div><span>FIRE RATING</span><strong>60 min · verified</strong></div><div><span>SOURCE</span><strong>A-101 / Detail 4</strong></div></div>}
        </section>
      </div>
    </main>
  )
}
