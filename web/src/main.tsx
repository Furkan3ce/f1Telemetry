import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, ChartNoAxesCombined, CircleDot, Flag, Gauge, Thermometer, Timer, Radio, Check,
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
import { clock, names, tyreColor, type Data } from './types'

const tabs = ['Canlı panel', 'Tur analizi', 'Lastik setleri']
const icons = [Activity, ChartNoAxesCombined, Disc3]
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
    } catch { setError('Komut iletilemedi') }
  }
  const game=d.mode==='game'
  const text = !d.epoch ? 'Bağlanıyor' : game ? d.speed==null ? 'Veri bekleniyor' : 'Canlı' :
    (d.mode==='demo'?'Demo':'Kayıt')+(d.ended?' bitti':d.paused?' durdu':'')
  return <div className="controls">
    <strong className={'status '+(d.ended||d.paused||d.speed==null?'idle':'')}><i/>{error||text}</strong>
    {d.epoch && (game ? <button className={'record '+(d.recording?'active':'')} onClick={()=>send('record')}>
      {d.recording?<Square/>:<Circle/>}{d.recording?'Durdur':'Kaydet'}</button> :
      <><select aria-label="Oynatma hızı" value={d.speedFactor} onChange={e=>send(e.target.value)}>
        {[.5,1,2,4].map(v=><option key={v} value={v}>{v}×</option>)}</select>
        <button title={d.ended?'Tekrar oynat':d.paused?'Devam et':'Duraklat'} onClick={()=>send(d.ended?'restart':'pause')}>
          {d.paused||d.ended?<Play/>:<Pause/>}</button>
        <button title="Başa al" onClick={()=>send('restart')}><RotateCcw/></button></>)}
  </div>
}

function Context({d,show,toggle}:{d:Data;show:boolean;toggle?:()=>void}) {
  const Weather=d.weather===0?Sun:(d.weather??0)>=3?CloudRain:Cloud
  return <div className="context">
    <h1><Flag/>{d.track||(d.demo?'Demo pisti':d.length?'Pist':'F1 25')}{d.length?<small>{(d.length/1000).toFixed(2)} km</small>:null}</h1>
    <div className="tags">{!!d.position && <b>P{d.position}</b>}<span>Tur <strong>{d.lap||'—'}{d.total?' / '+d.total:''}</strong></span>
    {d.pit&&<b>PIT</b>}{d.finished&&<b>Finiş</b>}</div>
    <div className="temps"><span><Weather/> Hava <strong>{d.air??'—'}°C</strong></span><span><Thermometer/> Pist <strong>{d.trackTemp??'—'}°C</strong></span>
      {toggle&&<button className="layers" aria-pressed={show} onClick={toggle}
        title="Grafiklerde sektörleri göster veya gizle"><span aria-hidden="true">{show&&<Check/>}</span>Sektörler</button>}
    </div>
  </div>
}

function Pedal({name,v}:{name:string;v?:number}) {
  return <div className="pedal"><span>{name}</span><div className="meter"><i style={{width:clamp(v??0)}}/></div><b>{v==null?'—':v+'%'}</b></div>
}

function Driving({d}:{d:Data}) {
  const rev=(d.rpm||0)/(d.maxRpm||Infinity)
  return <article className="drive">
    <div className="top"><h2><Gauge/>Araç verileri</h2>
      <span className={'drs '+(d.drs?'on':'')}>DRS {d.drs==null?'—':d.drs?'AÇIK':d.drsAllowed?'HAZIR':'KAPALI'}</span>
    </div>
    <div className="cockpit">
      <div className="speed"><em>{d.speed??'—'}</em><span>km/sa</span></div>
      <div className="gear"><em>{d.gear===-1?'R':d.gear===0?'N':d.gear??'—'}</em><span>Vites</span></div>
      <div className="engine"><div><b>{d.rpm?.toLocaleString('tr')??'—'}</b> dev/dk</div>
        <div className="leds">{Array.from({length:18},(_,i)=><i key={i} style={{background:i<rev*18?(i<11?'var(--lime)':i<15?'var(--red)':'var(--purple)'):''}}/>)}</div>
      </div>
    </div>
    <div className="pedals"><Pedal name="Gaz" v={d.throttle}/><Pedal name="Fren" v={d.brake}/></div>
    <div className="resources"><span><Fuel/>Yakıt <b>{d.fuel?.toFixed(2)??'—'} kg</b></span>
      <span><Zap/>ERS <b>{d.ers?.toFixed(2)??'—'} MJ</b></span>
      <span><CircleDot/>Direksiyon <b>{d.steer==null?'—':(d.steer<0?'← ':d.steer>0?'→ ':'')+Math.abs(d.steer)+'%'}</b></span></div>
  </article>
}

function Timing({d,show}:{d:Data;show:boolean}) {
  const final=d.finished?d.laps?.find(l=>l.n===d.lap):undefined
  const done=final?.ms
  const label=d.rewound?'Geri sarıldı':d.invalid?'Geçersiz':done?'Tamamlandı':d.sector?'Sektör '+d.sector:''
  const progress=done?100:(d.distance||0)/(d.length||Infinity)*100
  return <article className="times">
    <div className="top"><h2><Timer/>Tur zamanları</h2><span className={d.invalid||d.rewound?'bad':'caption'}>{label}</span></div>
    <div className="timer">{clock(done||d.lapMs)}</div>
    <div className="meter lapProgress"><i style={{width:clamp(progress)}}/>
      {show&&d.length&&d.boundaries?.map(m=><span key={m} style={{left:clamp(100*m/d.length!)}}/>)}
    </div>
    <div className="pair"><span>Son tur <b>{clock(done||d.last||undefined)}</b></span><span>En iyi <b>{clock(d.best)}</b></span></div>
    <div className="sectors">{[0,1,2].map(i=>{
      const ms=final?.splits?final.splits[i]:d.sectors?.[i]
      const best=d.bestSectors?.[i]
      return <div key={i} className={!done&&i===Number(d.sector)-1?'current':''}>
        <span title={i===2&&final?.derivedS3?'Tur süresinden S1 ve S2 çıkarılarak hesaplandı':undefined}>S{i+1}{i===2&&final?.derivedS3?'*':''}</span>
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
    <div className="top"><h2><Disc3/>Lastik durumu</h2><div className="switch">
      {['İç','Yüzey'].map((s,i)=><button key={i} aria-pressed={inside===!i} onClick={()=>set(!i)}>{s}</button>)}
    </div></div>
    <div className="wheels">
      <Car color={tyreColor(d.tyre)}/>
      {names.map((name,i)=>{
        const w=d.wheels[i], heat=inside?w?.inner:w?.surface
        return <div className="wheel" key={name}>
          <div>{name}</div><strong>{heat??'—'}<small>°C</small></strong>
          <div className="meter"><i style={{width:clamp(w?.wear??0)}}/></div>
          <span title="Aşınma ve lastik basıncı">{w?.wear==null?'—':w.wear.toFixed(1)+'%'} <small>•</small> {w?.psi?.toFixed(1)??'—'} psi</span></div>
      })}
    </div>
    <button className="setLink" onClick={open}><Compound tyre={d.tyre} actual={d.actual}/>
      <span>{d.age??'—'} tur</span><span>Setler <ChevronRight/></span></button>
  </article>
}

function Inventory({d}:{d:Data}) {
  return <article className="wide"><div className="top"><h2><Disc3/>Lastik setleri</h2>
    <span className="caption">{d.sets.filter(s=>s.ready&&!s.fitted).length} yedek set hazır</span></div>
    {!d.sets.length?<p>Oyuncunun set bilgisi bekleniyor. Bazı oyun modlarında bu bilgi gönderilmeyebilir.</p>:
    <div className="scroll"><table><thead><tr>{['Set','Hamur','Aşınma','Kalan ömür','Tur farkı','Durum'].map(s=><th key={s}>{s}</th>)}</tr></thead>
    <tbody>{d.sets.map(s=><tr key={s.id} className={s.fitted?'fitted':''}>
      <td>#{s.id}</td><td><Compound tyre={s.tyre} actual={s.actual}/></td>
      <td>{s.wear}%</td><td>{s.left} tur</td><td>{s.delta>0?'+':''}{s.delta} ms</td><td>{s.fitted?'Takılı':s.ready?'Hazır':'Kullanılamaz'}</td>
    </tr>)}</tbody></table></div>}
    <p>Tur farkı, oyunun takılı sete göre verdiği tahmindir. Negatif değer daha hızlı bir seti gösterir.</p>
  </article>
}

function App() {
  const [tab,setTab]=useState(0)
  const [show,setShow]=useState(()=>{
    try {return localStorage.getItem('pitwall.sectors')!=='off'} catch {return true}
  })
  function toggle() {
    setShow(!show)
    try {localStorage.setItem('pitwall.sectors',show?'off':'on')} catch { /* Bu sekmede geçerli. */ }
  }
  const d=useFeed()||empty
  const note = d.error||(!d.epoch?'Yerel sunucuya bağlanılıyor…':d.reset?d.event:d.rewound?
    'Tur ortasına geri sarıldı. Bu tur karşılaştırmaya alınmayacak.':d.mode==='game'&&d.speed==null?
    'F1 25 verisi bekleniyor. UDP hedefi 127.0.0.1 · Port '+d.port+' · Format 2025':'')
  return <>
    <header><div className="bar">
      <div className="logo"><i/><i/><i/><b>PITWALL</b></div>
      <nav>{tabs.map((name,i)=>{const Icon=icons[i];return <button key={i} aria-current={tab===i?'page':undefined} onClick={()=>setTab(i)}><Icon/>{name}</button>})}</nav>
      <Controls d={d}/>
    </div></header>
    <main>
      <Context d={d} show={show} toggle={tab===2?undefined:toggle}/>
      {note&&<div className="note" role="status">{note}</div>}
      {tab===0?<div className="dashboard"><Driving d={d}/><Timing d={d} show={show}/><LivePlot d={d} show={show}/><Tyres d={d} open={()=>setTab(2)}/></div>:
        tab===1?<Analysis key={d.epoch} d={d} show={show}/>:<Inventory d={d}/>}
      <footer><span><Radio/>{d.mode==='game'?'UDP · '+d.port:d.mode==='demo'?'Simülasyon · 2 tur':'PWL · '+(d.demo?'Demo':'Kayıt')}</span>
        <span>{d.filename&&(d.recording?'● ':'')+d.filename}</span>
        <span>{d.count.toLocaleString('tr')} paket · {d.rejected} reddedildi</span></footer>
    </main>
  </>
}
createRoot(document.getElementById('root')!).render(<App/>)
