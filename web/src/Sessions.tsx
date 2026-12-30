import { useEffect, useState } from 'react'
import { ArrowLeft, ArrowLeftRight, ChartNoAxesCombined, Check, ChevronDown, Download,
  Flag, Library, RefreshCw, Star, Trophy } from 'lucide-react'
import { LapCharts, MetricSwitch } from './Plots'
import { clock, type LibraryData, type RaceLap, type SavedLap, type Session } from './types'
import './sessions.css'

type Selection = {session:Session; lap:SavedLap}
type View = {show:boolean; toggle:()=>void}
type Pair = {first:SavedLap|RaceLap; second:SavedLap; length:number; boundaries:[number,number]|null}
const ready=(s:Session)=>s.laps.filter(l=>l.valid)
const fastest=(laps:SavedLap[])=>laps.reduce<SavedLap|undefined>((best,l)=>!best||l.ms<best.ms?l:best,undefined)
const preferred=(s:Session)=>ready(s).find(l=>l.n===s.favourite)||fastest(ready(s))
const layout=(s:Session)=>[s.trackId,s.length,s.demo].join('/')
const when=(s:Session)=>new Date(s.modified).toLocaleString('en-GB',{day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'})
const day=(s:Session)=>{
  const d=new Date(s.modified)
  return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')
}
const name=(s:Session)=>s.title||(s.sample?'Monza · '+s.kind:s.kind+' · '+when(s))
const identifier=(s:Session)=>name(s)+' · #'+s.id
const lapName=(s:Session,l:SavedLap)=>(s.favourite===l.n?'★ ':'')+'Lap '+l.n+' · '+clock(l.ms)+' · '+l.tyre
const formatError=(err:unknown)=>err instanceof Error?err.message:'Could not open the library.'
async function request(url:string,options:RequestInit={}) {
  const r=await fetch(url,{cache:'no-store',...options})
  if(!r.ok){
    const detail=(await r.json().catch(()=>({}))).detail
    throw Error(typeof detail==='string'?detail:'Cannot read the library. Try Refresh.')
  }
  return r
}

function Details({s,saved}:{s:Session;saved:()=>void}) {
  const [title,setTitle]=useState(s.title), [notes,setNotes]=useState(s.notes)
  const [fav,setFav]=useState(s.favourite||0)
  const [busy,setBusy]=useState(false), [error,setError]=useState('')
  async function save(){
    setBusy(true)
    try{
      await request('/api/library/'+s.id,{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({title,notes,favourite:fav||null})})
      saved()
    }catch(e){setError(formatError(e))}finally{setBusy(false)}
  }
  return <div className="sessionDetails">
    <p>{s.file} · UID {s.uid} · {s.rejected} rejected</p>
    {!s.sample&&<form onSubmit={e=>{e.preventDefault();save()}}>
      <label>Session name<input maxLength={80} value={title} onChange={e=>setTitle(e.target.value)} placeholder={name(s)}/></label>
      <label>Favourite lap<select value={fav} onChange={e=>setFav(+e.target.value)}>
        <option value={0}>Use fastest lap</option>
        {ready(s).map(l=><option key={l.id} value={l.n}>{lapName(s,l)}</option>)}
      </select></label>
      <label>Notes<textarea maxLength={1000} rows={2} placeholder="Setup, weather or driving notes" value={notes} onChange={e=>setNotes(e.target.value)}/></label>
      <button className="layers" disabled={busy}><Check/>Save details</button>
    </form>}
    {error&&<p role="alert">{error}</p>}
    <div className="scroll"><table><thead><tr>{['Lap','Time','Compound','S1','S2','S3','Analysis'].map(x=><th key={x}>{x}</th>)}</tr></thead>
      <tbody>{s.laps.map(l=><tr key={l.id}><td>{l.n}{l.n===s.favourite?' ★':''}</td>
        <td>{clock(l.ms||undefined)}</td><td>{l.tyre}</td>
        {[0,1,2].map(i=><td key={i}>{clock(l.splits?.[i]||undefined,true)}{i===2&&l.derivedS3?'*':''}</td>)}
        <td>{l.issue||'Ready'}</td></tr>)}</tbody></table></div>
  </div>
}

function Archive({sessions,choose,reload,selected}:{
  sessions:Session[];choose:(slot:number,value:Selection)=>void;reload:()=>void;selected:(number|undefined)[]
}) {
  const [date,setDate]=useState(''), [kind,setKind]=useState(''), [tyre,setTyre]=useState('')
  const [expanded,expand]=useState(0)
  const options=(values:string[])=>[...new Set(values)].sort().map(v=><option key={v}>{v}</option>)
  const filtered=sessions.filter(s=>(!date||day(s)===date)&&(!kind||s.kind===kind)&&(!tyre||s.laps.some(l=>l.tyre===tyre)))
  return <article className="wide archive">
    <div className="top"><h2>Session list <small>{filtered.length} / {sessions.length}</small></h2>
      <div className="filterRow">
        {!sessions[0].sample&&<input type="date" aria-label="Recording date" value={date} onChange={e=>setDate(e.target.value)}/>}
        <select aria-label="Session type" value={kind} onChange={e=>setKind(e.target.value)}>
          <option value="">All types</option>{options(sessions.map(s=>s.kind))}</select>
        <select aria-label="Compound" value={tyre} onChange={e=>setTyre(e.target.value)}>
          <option value="">All compounds</option>{options(sessions.flatMap(s=>s.laps.map(l=>l.tyre)))}</select>
        {(date||kind||tyre)&&<button className="layers" onClick={()=>{setDate('');setKind('');setTyre('')}}>Clear filters</button>}
      </div>
    </div>
    <div>
      {filtered.length===0&&<p>No sessions match these filters.</p>}
      {filtered.map(s=>{
        const laps=ready(s), best=fastest(laps)
        const lap=tyre?fastest(laps.filter(l=>l.tyre===tyre)):preferred(s)
        return <div className="libraryItem" key={s.id}>
          <div className="sessionRow">
            <button aria-expanded={expanded===s.id} onClick={()=>expand(expanded===s.id?0:s.id)}>
              <ChevronDown/><span><b>{s.favourite&&<Star aria-label="Favourite lap"/>}{identifier(s)}</b>
              <small>{s.sample?'Synthetic sample':(s.demo?'Demo · ':'')+s.file}{s.title?' · '+s.kind+' · '+when(s):''} · {laps.length}/{s.laps.length} ready</small></span>
            </button>
            <div className="rowBest"><small>Best lap</small><b>{clock(best?.ms)}</b></div>
            <div className="assign">{['A','B'].map((letter,i)=><button key={i}
              aria-pressed={selected[i]===s.id} disabled={!lap||s.track==='Unknown track'}
              aria-label={'Set '+letter+' to '+identifier(s)} onClick={()=>lap&&choose(i,{session:s,lap})}>{letter}</button>)}</div>
          </div>
          {expanded===s.id&&<Details s={s} saved={()=>{expand(0);reload()}}/>}
        </div>
      })}
    </div>
  </article>
}

function Comparison({a,b,show,toggle,back}:View&{a?:Selection;b:Selection;back:()=>void}) {
  const [metric,select]=useState(3)
  const [pair,setPair]=useState<Pair>()
  const [error,setError]=useState(''), [busy,setBusy]=useState(false)
  const url='/api/library/compare?b='+b.lap.id+(a?'&a='+a.lap.id:'')
  useEffect(()=>{
    let active=true
    request(url).then(r=>r.json()).then(data=>{if(active)setPair(data)})
      .catch(e=>{if(active)setError(formatError(e))})
    return ()=>{active=false}
  },[url])
  async function download(){
    setBusy(true);setError('')
    try{
      const response=await request(url+'&report=true')
      const link=document.createElement('a')
      link.href=URL.createObjectURL(await response.blob())
      link.download='Pitwall-'+(a?.lap.id||'F1-2025')+'-vs-'+b.lap.id+'.html'
      link.click()
      window.setTimeout(()=>URL.revokeObjectURL(link.href),30000)
    }catch(e){setError(formatError(e))}finally{setBusy(false)}
  }
  const describe=({session,lap}:Selection)=>identifier(session)+' · Lap '+lap.n+' · '+lap.tyre
  return <div className="library">
    <div className="libraryHead">
      <button className="layers" onClick={back}><ArrowLeft/>Back to library</button>
      <button className="layers" aria-pressed={show} onClick={toggle}><span>{show&&<Check/>}</span>Sectors</button>
      <button className="libraryAction" disabled={!pair||busy} onClick={download}><Download/>{busy?'Preparing…':'Export HTML'}</button>
    </div>
    <article className="wide">
      <div className="top"><h2><ChartNoAxesCombined/>{b.session.track} · {b.session.length} m</h2>
        <MetricSwitch metric={metric} select={select} paired/></div>
      {error&&<p role="alert">{error}</p>}
      {pair?<>
        <div className="libraryKey">
          <span><b>A</b>{a?describe(a):'F1 2025 fastest · '+(pair.first as RaceLap).driver+' · Lap '+pair.first.n}</span>
          <span><b>B</b>{describe(b)}</span>
        </div>
        <p>B − A · Positive means B is slower.{!a?' Race telemetry is aligned by estimated distance.':''}
          {!show&&' Finish gap '+(pair.second.ms>pair.first.ms?'+':'')+((pair.second.ms-pair.first.ms)/1000).toFixed(3)+' s'}</p>
        <LapCharts {...pair} show={show} metric={metric}/>
      </>:!error&&<p role="status">Loading both laps…</p>}
    </article>
  </div>
}

function TrackLibrary({sessions,reload,show,toggle}:View&{sessions:Session[];reload:()=>void}) {
  const [ids,setIds]=useState<number[]>([])
  const [comparing,compare]=useState(false)
  const usable=sessions.filter(s=>s.track!=='Unknown track'&&preferred(s))
  const track=sessions[0]
  const hasRace=track.trackId>=0&&track.trackId<39&&track.track!=='Unknown track'
  function find(id:number|undefined) {
    for(const session of usable){
      const lap=session.laps.find(l=>l.id===id&&l.valid)
      if(lap) return {session,lap}
    }
  }
  const pick=(s?:Session)=>s?{session:s,lap:preferred(s)!}:undefined
  const fav=usable.find(s=>s.favourite)
  const baseline=usable.find(s=>s.sample&&s.file==='monza.pwl')
  const reference=baseline||fav||usable[1]||usable[0]
  const race=hasRace&&(ids[0]===0||(!ids.length&&usable.length===1))
  const a=race?undefined:find(ids[0])||pick(reference)
  const other=find(ids[1])
  const b=other&&other.session!==a?.session?other:pick(usable.find(s=>s!==a?.session))
  const all=usable.flatMap(s=>ready(s))
  const bests=[fastest(all)?.ms,...[0,1,2].map(i=>all.reduce<number|undefined>((best,lap)=>{
    const ms=lap.splits?.[i]
    return ms&&(!best||ms<best)?ms:best
  },undefined))]
  function choose(slot:number,value:Selection){
    const current=[a,b]
    const other=1-slot
    if(current[other]?.session===value.session) current[other]=current[slot]
    current[slot]=value
    setIds(current.map(c=>c?.lap.id||0))
  }
  function slot(i:number,current?:Selection){
    const letter=i?'B':'A'
    return <div className={'lapSlot slot'+letter}>
      <strong>{letter}</strong>
      <div><label><span><span className="mobileLetter">{letter} · </span>{i?'Comparison':'Reference'}</span>
        <select aria-label={letter+' session'} value={current?.session.id||0} onChange={e=>{
          const next=usable.find(s=>s.id===+e.target.value)
          if(next)choose(i,pick(next)!)
          else setIds([0,b?.lap.id||a?.lap.id||0])
        }}>
          {!i&&hasRace&&<option value={0}>F1 2025 fastest</option>}
          {!current&&(i||!hasRace)&&<option disabled value={0}>Another session needed</option>}
          {usable.map(s=><option key={s.id} value={s.id}>{identifier(s)}</option>)}
        </select></label>
        {current?<select aria-label={letter+' lap'} value={current.lap.id} onChange={e=>choose(i,find(+e.target.value)!)}>
          {ready(current.session).map(l=><option value={l.id} key={l.id}>{lapName(current.session,l)}</option>)}
        </select>:<small>{race&&!i?'Fastest Grand Prix race lap':'Choose a different session with a ready lap.'}</small>}
      </div>
    </div>
  }
  if(comparing&&b&&(race||a))return <Comparison key={[a?.lap.id,b.lap.id].join('/')} a={a} b={b} show={show} toggle={toggle} back={()=>compare(false)}/>
  return <>
    <article className="wide sessionSelector">
      <div className="bestStrip"><h2><Trophy/>{track.demo?'Sample bests':'Personal bests'}</h2>
        {['Lap','S1','S2','S3'].map((label,i)=><span key={label}>{label}<b>{clock(bests[i],!!i)}</b></span>)}
      </div>
      {usable.length?<div className="slotGrid">
        {slot(0,a)}
        <button className="swap" disabled={!a||!b} aria-label="Swap laps" title="Swap laps" onClick={()=>a&&b&&setIds([b.lap.id,a.lap.id])}><ArrowLeftRight/></button>
        {slot(1,b)}
        <button className="libraryAction" disabled={!b||(!a&&!race)} onClick={()=>compare(true)}><ChartNoAxesCombined/>Compare laps</button>
      </div>:<p>No comparable laps yet. Open a session below to check each lap’s status.</p>}
    </article>
    <Archive sessions={sessions} choose={choose} selected={[a?.session.id,b?.session.id]} reload={reload}/>
  </>
}

export function Sessions({recording,show,toggle}:View&{recording:boolean}) {
  const [data,setData]=useState<LibraryData>()
  const [busy,setBusy]=useState(true), [error,setError]=useState('')
  const [sample,samples]=useState(false), [track,select]=useState('')
  const [revision,update]=useState(0)
  const reload=()=>update(v=>v+1)
  useEffect(()=>{
    let active=true
    setBusy(true); setError('')
    request('/api/library').then(r=>r.json()).then(result=>{if(active)setData(result)})
      .catch(e=>{if(active)setError(formatError(e))}).finally(()=>{if(active)setBusy(false)})
    return ()=>{active=false}
  },[revision,recording])
  const list=data?.sessions.filter(s=>s.sample===sample)||[]
  const tracks=new Map(list.map(s=>[layout(s),s.track+' · '+s.length+' m'+(s.demo?' · Demo':'')]))
  const key=tracks.has(track)?track:list.length?layout(list[0]):''
  const sessions=list.filter(s=>layout(s)===key)
  return <section className="library">
    <div className="libraryHead">
      <h1><Library/>Session library</h1>
      <div className="switch" role="group" aria-label="Library source">
        <button aria-pressed={!sample} onClick={()=>samples(false)}>Recordings</button>
        <button aria-pressed={sample} onClick={()=>samples(true)}>Samples</button>
      </div>
      <button className="layers" disabled={busy} onClick={reload}><RefreshCw/>Refresh</button>
    </div>
    {recording&&<p className="note">Recording in progress. Stop recording to add the new session.</p>}
    {busy&&<p role="status">Checking recordings for new sessions…</p>}
    {error&&<p role="alert">{error}</p>}
    {data?.problems.filter(p=>p.sample===sample).map(p=><p className="libraryWarning" key={p.file}>{p.file} · {p.reason}</p>)}
    {sessions.length?<>
      <div className="libraryTrack"><Flag/><select aria-label="Track" value={key} onChange={e=>select(e.target.value)}>
        {[...tracks].map(([value,label])=><option key={value} value={value}>{label}</option>)}
      </select><small>{sample?'Synthetic laps · excluded from personal bests':'Only sessions on this layout are shown.'}</small></div>
      <TrackLibrary key={sample+'-'+key} sessions={sessions} reload={reload} show={show} toggle={toggle}/>
    </>:!busy&&!error&&<article className="wide emptyLibrary">
      <Library/><h2>{sample?'No samples found':'No saved sessions yet'}</h2>
      <p>{sample?'Check the two Monza files in ornekler.':'Record a drive in Live game or copy closed .pwl files into recordings and select Refresh.'}</p>
      {!sample&&<button className="libraryAction" onClick={()=>samples(true)}>Try sample laps</button>}
    </article>}
  </section>
}
