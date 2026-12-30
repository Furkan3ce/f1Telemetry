import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, ChartNoAxesCombined, CircleDot, Flag, Gauge, Thermometer, Timer, Radio, Check, Library,
  Fuel, Zap, RotateCcw, Pause, Play, Disc3, Circle, Square, Sun, Cloud, CloudRain, ChevronRight } from 'lucide-react'
import '@fontsource/inter/latin-500.css'
import '@fontsource/inter/latin-ext-500.css'
import '@fontsource/inter/latin-700.css'
import '@fontsource/inter/latin-ext-700.css'
import '@fontsource/ibm-plex-mono/latin-500.css'
import '@fontsource/barlow-condensed/latin-700-italic.css'
import './style.css'
import { Car } from './Car'
import { Analysis, LivePlot } from './Plots'
import { Sessions } from './Sessions'
import { clock, names, tyreColor, type Data } from './types'

const tabs = ['Live dashboard', 'Lap analysis', 'Tyre sets', 'Sessions']
const icons = [Activity, ChartNoAxesCombined, Disc3, Library]
const clamp = (v:number) => Math.min(100, Math.max(0,v))+'%'
const empty:Data = { mode:'game',demo:false,paused:false,ended:false,epoch:'',now:0,speedFactor:1,
  recording:false,filename:'',count:0,rejected:0,error:'',trace:[],sets:[],wheels:[],port:20777,reset:false,event:'' }

function useFeed() {
  const [data,set] = useState<Data>()
  useEffect(()=>{
    let closed = false, retry:number, socket:WebSocket
    function connect() {
      socket = new WebSocket('ws://'+location.host+'/ws')
      socket.onmessage = e => set(JSON.parse(e.data))
      socket.onclose = () => {
        if (closed) return
        set(undefined)
        retry = window.setTimeout(connect,1200)
      }
    }
    connect()
    return () => { closed=true; socket.close(); clearTimeout(retry) }
  },[])
  return data
}

function Controls({d}:{d:Data}) {
  const [error,setError] = useState('')
  async function send(action:string) {
    try {
      const r=await fetch('/api/'+action,{method:'POST'})
      if(!r.ok) throw Error()
      setError('')
    } catch { setError('Command failed') }
  }
  const game=d.mode==='game'
  const text = !d.epoch ? 'Connecting' : game ? d.speed==null ? 'Waiting for data' : 'Live' :
    (d.mode==='demo'?'Demo':'Replay')+(d.ended?' ended':d.paused?' paused':'')
  return <div className="controls">
    <strong className={'status '+(d.ended||d.paused||d.speed==null?'idle':'')}><i/>{error||text}</strong>
    {d.epoch && (game ? <button className={'record '+(d.recording?'active':'')} onClick={()=>send('record')}>
      {d.recording?<Square/>:<Circle/>}{d.recording?'Stop':'Record'}</button> :
      <><select aria-label="Playback speed" value={d.speedFactor} onChange={e=>send(e.target.value)}>
        {[.5,1,2,4].map(v=><option key={v} value={v}>{v}×</option>)}</select>
        <button title={d.ended?'Play again':d.paused?'Resume':'Pause'} onClick={()=>send(d.ended?'restart':'pause')}>
          {d.paused||d.ended?<Play/>:<Pause/>}</button>
        <button title="Restart playback" onClick={()=>send('restart')}><RotateCcw/></button></>)}
  </div>
}

function Context({d,show,toggle}:{d:Data;show:boolean;toggle?:()=>void}) {
  const Weather=d.weather===0?Sun:(d.weather??0)>=3?CloudRain:Cloud
  return <div className="context">
    <h1><Flag/>{d.track||(d.demo?'Demo circuit':d.length?'Track':'F1 25')}{d.length?<small>{(d.length/1000).toFixed(2)} km</small>:null}</h1>
    <div className="tags">{!!d.position && <b>P{d.position}</b>}<span>Lap <strong>{d.lap||'—'}{d.total?' / '+d.total:''}</strong></span>
    {d.pit&&<b>PIT</b>}{d.finished&&<b>Finished</b>}</div>
    <div className="temps"><span><Weather/> Air <strong>{d.air??'—'}°C</strong></span><span><Thermometer/> Track <strong>{d.trackTemp??'—'}°C</strong></span>
      {toggle&&<button className="layers" aria-pressed={show} onClick={toggle}
        title="Show or hide sectors on charts"><span aria-hidden="true">{show&&<Check/>}</span>Sectors</button>}
    </div>
  </div>
}

function Pedal({name,v}:{name:string;v?:number}) {
  return <div className="pedal"><span>{name}</span><div className="meter"><i style={{width:clamp(v??0)}}/></div><b>{v==null?'—':v+'%'}</b></div>
}

function Driving({d}:{d:Data}) {
  const rev=(d.rpm||0)/(d.maxRpm||Infinity)
  return <article className="drive">
    <div className="top"><h2><Gauge/>Car telemetry</h2>
      <span className={'drs '+(d.drs?'on':'')}>DRS {d.drs==null?'—':d.drs?'OPEN':d.drsAllowed?'READY':'CLOSED'}</span>
    </div>
    <div className="cockpit">
      <div className="speed"><em>{d.speed??'—'}</em><span>km/h</span></div>
      <div className="gear"><em>{d.gear===-1?'R':d.gear===0?'N':d.gear??'—'}</em><span>Gear</span></div>
      <div className="engine"><div><b>{d.rpm?.toLocaleString('en-GB')??'—'}</b> rpm</div>
        <div className="leds">{Array.from({length:18},(_,i)=><i key={i} style={{background:i<rev*18?(i<11?'var(--lime)':i<15?'var(--red)':'var(--purple)'):''}}/>)}</div>
      </div>
    </div>
    <div className="pedals"><Pedal name="Throttle" v={d.throttle}/><Pedal name="Brake" v={d.brake}/></div>
    <div className="resources"><span><Fuel/>Fuel <b>{d.fuel?.toFixed(2)??'—'} kg</b></span>
      <span><Zap/>ERS <b>{d.ers?.toFixed(2)??'—'} MJ</b></span>
      <span><CircleDot/>Steering <b>{d.steer==null?'—':(d.steer<0?'← ':d.steer>0?'→ ':'')+Math.abs(d.steer)+'%'}</b></span></div>
  </article>
}

function Timing({d,show}:{d:Data;show:boolean}) {
  const final=d.finished?d.laps?.find(l=>l.n===d.lap):undefined
  const done=final?.ms
  const label=d.rewound?'Rewound':d.invalid?'Invalid':done?'Complete':d.sector?'Sector '+d.sector:''
  const progress=done?100:(d.distance||0)/(d.length||Infinity)*100
  return <article className="times">
    <div className="top"><h2><Timer/>Lap timing</h2><span className={d.invalid||d.rewound?'bad':'caption'}>{label}</span></div>
    <div className="timer">{clock(done||d.lapMs)}</div>
    <div className="meter lapProgress"><i style={{width:clamp(progress)}}/>
      {show&&d.length&&d.boundaries?.map(m=><span key={m} style={{left:clamp(100*m/d.length!)}}/>)}
    </div>
    <div className="pair"><span>Last lap <b>{clock(done||d.last||undefined)}</b></span><span>Best lap <b>{clock(d.best)}</b></span></div>
    <div className="sectors">{[0,1,2].map(i=>{
      const ms=final?.splits?final.splits[i]:d.sectors?.[i]
      const best=d.bestSectors?.[i]
      return <div key={i} className={!done&&i===Number(d.sector)-1?'current':''}>
        <span title={i===2&&final?.derivedS3?'Calculated as lap time minus S1 and S2':undefined}>S{i+1}{i===2&&final?.derivedS3?'*':''}</span>
        <b className={ms&&best&&ms<=best?'purple':''}>{clock(ms||undefined,true)}</b></div>
    })}</div>
  </article>
}

function Compound({tyre,actual}:{tyre?:string;actual?:string}) {
  return <b className="compound"><i style={{color:tyreColor(tyre)}}>{tyre?.[0]||'–'}</i>{tyre||'—'} {actual}</b>
}

function Tyres({d,open}:{d:Data;open:()=>void}) {
  const [inside,set]=useState(true)
  return <article className="tyres">
    <div className="top"><h2><Disc3/>Tyre status</h2><div className="switch">
      {['Inner','Surface'].map((s,i)=><button key={i} aria-pressed={inside===!i} onClick={()=>set(!i)}>{s}</button>)}
    </div></div>
    <div className="wheels">
      <Car color={tyreColor(d.tyre)}/>
      {names.map((name,i)=>{
        const w=d.wheels[i], heat=inside?w?.inner:w?.surface
        return <div className="wheel" key={name}>
          <div>{name}</div><strong>{heat??'—'}<small>°C</small></strong>
          <div className="meter"><i style={{width:clamp(w?.wear??0)}}/></div>
          <span title="Tyre wear and pressure">{w?.wear==null?'—':w.wear.toFixed(1)+'%'} <small>•</small> {w?.psi?.toFixed(1)??'—'} psi</span></div>
      })}
    </div>
    <button className="setLink" onClick={open}><Compound tyre={d.tyre} actual={d.actual}/>
      <span>{d.age??'—'} {d.age===1?'lap':'laps'}</span><span>Sets <ChevronRight/></span></button>
  </article>
}

function Inventory({d}:{d:Data}) {
  const spares=d.sets.filter(s=>s.ready&&!s.fitted).length
  return <article className="wide"><div className="top"><h2><Disc3/>Tyre sets</h2>
    <span className="caption">{spares} spare {spares===1?'set':'sets'} ready</span></div>
    {!d.sets.length?<p>Waiting for tyre set data. Some game modes do not send it.</p>:
    <div className="scroll"><table><thead><tr>{['Set','Compound','Wear','Remaining life','Lap delta','Status'].map(s=><th key={s}>{s}</th>)}</tr></thead>
    <tbody>{d.sets.map(s=><tr key={s.id} className={s.fitted?'fitted':''}>
      <td>#{s.id}</td><td><Compound tyre={s.tyre} actual={s.actual}/></td>
      <td>{s.wear}%</td><td>{s.left} {s.left===1?'lap':'laps'}</td><td>{s.delta>0?'+':''}{s.delta} ms</td><td>{s.fitted?'Fitted':s.ready?'Ready':'Unavailable'}</td>
    </tr>)}</tbody></table></div>}
    <p>The game estimates lap delta against the fitted set. A negative value means the set is faster.</p>
  </article>
}

function App() {
  const [selected,setTab]=useState(0)
  const [show,setShow]=useState(()=>{
    try {return localStorage.getItem('pitwall.sectors')!=='off'} catch {return true}
  })
  function toggle() {
    setShow(!show)
    try {localStorage.setItem('pitwall.sectors',show?'off':'on')} catch { /* The preference lasts for this tab only. */ }
  }
  const d=useFeed()||empty
  const standalone=d.mode==='library'
  const tab=standalone?3:selected
  const note = d.error||(!d.epoch?'Connecting to the local server…':d.reset?d.event:d.rewound?
    'Mid-lap rewind detected. This lap is excluded from comparisons.':d.mode==='game'&&d.speed==null?
    'Waiting for F1 25 data. UDP target 127.0.0.1 · Port '+d.port+' · Format 2025':'')
  return <>
    <header><div className="bar">
      <div className="logo"><i/><i/><i/><b>PITWALL</b></div>
      {standalone?<span>Offline mode</span>:<>
        <nav>{tabs.map((name,i)=>{const Icon=icons[i];return <button key={i} aria-current={tab===i?'page':undefined} onClick={()=>setTab(i)}><Icon/>{name}</button>})}</nav>
        <Controls d={d}/>
      </>}
    </div></header>
    <main>
      {tab!==3&&<Context d={d} show={show} toggle={tab===2?undefined:toggle}/>}
      {note&&(tab!==3||d.error)&&<div className="note" role="status">{note}</div>}
      {tab===3?<Sessions recording={d.recording} show={show} toggle={toggle}/>:tab===0?<div className="dashboard"><Driving d={d}/><Timing d={d} show={show}/><LivePlot d={d} show={show}/><Tyres d={d} open={()=>setTab(2)}/></div>:
        tab===1?<Analysis key={[d.epoch,d.trackId,d.length].join('/')} d={d} show={show}/>:<Inventory d={d}/>}
      {!standalone&&<footer><span><Radio/>{d.mode==='game'?'UDP · '+d.port:d.mode==='demo'?'Simulation · 2 laps':'PWL · '+(d.demo?'Demo':'Replay')}</span>
        <span>{d.filename&&(d.recording?'● ':'')+d.filename}</span>
        <span>{d.count.toLocaleString('en-GB')} {d.count===1?'packet':'packets'} · {d.rejected} rejected</span></footer>}
    </main>
  </>
}
createRoot(document.getElementById('root')!).render(<App/>)
