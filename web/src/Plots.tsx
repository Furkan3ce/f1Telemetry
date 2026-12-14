import { useEffect, useState, useMemo, useId } from 'react'
import { Activity, ChartNoAxesCombined } from 'lucide-react'
import { type Data, type Lap, clock } from './types'

type Line = {label:string;color:string;col:number;values:number[][];max:number;unit:string}
type GraphProps = {lines:Line[];start:number;end:number;live?:boolean;low?:number}
const lime='var(--lime)', purple='var(--purple)'
const signed = (n:number) => (n>0?'+':'')+n.toFixed(3)+' s'

function Graph({lines,start,end,live=false,low=0}:GraphProps) {
  const [cursor,move]=useState<number>()
  const id = useId()
  const at=(p:number[])=>100*(p[0]-start)/(end-start)
  const ticks=[0,1,2,3,4]
  const top=lines[0].max
  return <div className="graph">
    <div className="legend">{lines.map(l=><span key={l.label}><i style={{background:l.color}}/>{l.label} <small>{l.unit}</small></span>)}</div>
    <div className={'plot '+(live?'live':'')} onPointerLeave={()=>move(undefined)} onPointerMove={e=>{
      const r=e.currentTarget.getBoundingClientRect()
      move(Math.max(0,Math.min(100,(e.clientX-r.left)*100/r.width)))
    }}>
      {ticks.map(t=><div key={t} className="horizontal" style={{top:t*25+'%'}}>
        <span>{+(top-(top-low)*t/4).toFixed(2)}</span>{live&&<span>{100-t*25}%</span>}
      </div>)}
      {ticks.map(t=><div key={t} className="vertical" style={{left:t*25+'%'}}>
        <span>{live?t===4?'Şimdi':Number(((end-start)*(t/4-1)).toFixed(2))+' sn':Math.round(end*t/4)+' m'}</span>
      </div>)}
      <svg viewBox="0 0 1000 300" preserveAspectRatio="none" role="img" aria-label={lines.map(l=>l.label).join(', ')}>
        <defs><linearGradient id={id} x2="0" y2="1">
          <stop stopColor={lines[0].color} stopOpacity=".24"/><stop offset="1" stopColor={lines[0].color} stopOpacity=".01"/>
        </linearGradient></defs>
        {lines.map(({values,max,col,color},i)=>{
          const coords=values.map(p=>(at(p)*10).toFixed(2)+','+(300*(max-p[col])/(max-low)).toFixed(2)).join(' ')
          return values.length>1&&<g key={i}>
            {i===0&&low===0&&<polygon points={at(values[0])*10+',300 '+coords+' '+at(values[values.length-1])*10+',300'} fill={'url(#'+id+')'}/>}
            <polyline stroke={color} vectorEffect="non-scaling-stroke" strokeWidth={i===0?2.5:1.9} strokeLinejoin="round" fill="none" points={coords}/>
          </g>
        })}
      </svg>
      {cursor!=null&&lines[0].values.length>0&&cursor>=at(lines[0].values[0])&&
        <div className="cursor" style={{left:cursor+'%'}}><div className={cursor>50?'tip left':'tip'}>
          {Math.round((start+cursor*(end-start)-(live?end:0))*100)/100}{live?' sn':' m'}
          {lines.map(l=>{
            const p=l.values.reduce((a,b)=>Math.abs(at(b)-cursor)<Math.abs(at(a)-cursor)?b:a)
            return <div key={l.label} style={{color:l.color}}>{l.label} · {p[l.col]} {l.unit}</div>
          })}
        </div></div>}
    </div>
  </div>
}

export function LivePlot({d}:{d:Data}) {
  const [seconds,choose]=useState(10)
  const values=d.trace.filter(p=>p[0]>=d.now-seconds-0.1)
  const lines=[
    {label:'Hız',color:lime,col:1,max:400,unit:'km/sa',values},
    {label:'Gaz',color:'var(--teal)',col:2,max:100,unit:'%',values},
    {label:'Fren',color:'var(--red)',col:3,max:100,unit:'%',values}
  ]
  return <article className="telemetry">
    <div className="top"><h2><Activity/>Telemetri</h2>
      <div className="switch">{[5,10,20].map(t=><button key={t} onClick={()=>choose(t)} aria-pressed={seconds===t}>{t} sn</button>)}</div>
    </div>
    <Graph lines={lines} start={d.now-seconds} end={d.now} live/>
  </article>
}

// A turunun zamanını B turundaki mesafelerde doğrusal olarak ara.
function delta(a:number[][],b:number[][]) {
  const result:number[][]=[]
  let i=1
  for(const [x,t] of b){
    while(i<a.length&&a[i][0]<x) i++
    if(i===a.length) break
    const [x0,t0]=a[i-1], [x1,t1]=a[i]
    if(x>=x0&&x1>x0) result.push([x,+((t-t0-(x-x0)*(t1-t0)/(x1-x0))/1000).toFixed(3)])
  }
  return result
}

export function Analysis({d}:{d:Data}) {
  const [rows,setRows]=useState<Lap[]>([])
  const [a,pickA]=useState(0),[b,pickB]=useState(0)
  const [metric,select]=useState(0)
  const [failed,fail]=useState(false)
  const key=JSON.stringify(d.laps?.map(l=>[l.n,l.ms,l.valid]))
  useEffect(()=>{
    let active=true
    fetch('/api/laps').then(r=>{if(!r.ok) throw Error();return r.json()}).then(laps=>{
      if(active){setRows(laps);fail(false)}
    }).catch(()=>{if(active)fail(true)})
    return ()=>{active=false}
  },[key,d.ended,d.length])
  const ready=rows.filter(l=>l.points?.length)
  const first=ready.find(l=>l.n===a)||[...ready].sort((x,y)=>x.ms-y.ms)[0]
  const rest=ready.filter(l=>l!==first)
  const second=rest.find(l=>l.n===b)||rest[rest.length-1]
  const diff=useMemo(()=>first&&second?delta(first.points!,second.points!):[],[first,second])
  const limit=Math.max(.2,Math.ceil(Math.max(0,...diff.map(p=>Math.abs(p[1])))*5)/5)
  const metrics=['Hız','Gaz','Fren','Zaman farkı']
  const lines:Line[]=metric===3?[{label:'B − A',unit:'s',values:diff,col:1,color:purple,max:limit}]:
    [first,second].filter(Boolean).map((l,i)=>({label:(i?'B':'A')+' · Tur '+l.n,values:l.points!,color:i?purple:lime,
        col:metric+2,max:metric?100:400,unit:metric?'%':'km/sa'}))
  function picker(label:string,laps:Lap[],value:Lap,onChange:(n:number)=>void){
    return <label>{label} <select value={value.n} onChange={e=>onChange(+e.target.value)}>
      {laps.map(l=><option key={l.n} value={l.n}>Tur {l.n} · {clock(l.ms)}</option>)}</select></label>
  }
  return <article className="wide">
    <div className="top"><h2><ChartNoAxesCombined/>Tur analizi</h2><div className="switch">
      {metrics.map((m,i)=><button key={m} disabled={i===3&&!second} onClick={()=>select(i)} aria-pressed={metric===i}>{m}</button>)}
    </div></div>
    {failed?<p>Tur verileri alınamadı. Bağlantıyı kontrol edip sekmeyi yeniden aç.</p>:first?<>
      <div className="pickers">{picker('A',ready,first,pickA)}{second&&picker('B',rest,second,pickB)}
        {second&&<strong className={second.ms>first.ms?'bad':'good'}>B − A &nbsp; {signed((second.ms-first.ms)/1000)}</strong>}</div>
      {(metric!==3||second)&&<Graph lines={lines} start={0} end={d.length||first.points!.at(-1)![0]} low={metric===3?-limit:0}/>}
      <p>{second?'Turlar pist mesafesine göre hizalanır. Pozitif zaman farkı B turunun o noktaya daha geç ulaştığını gösterir.':'İkinci tam tur geldiğinde A ve B turlarını karşılaştırabilirsin.'}</p>
    </>:<p>Geçerli ve tam bir tur bekleniyor. İlk tur süresi kesinleştiğinde grafik açılır.</p>}
    <div className="scroll"><table><thead><tr><th>Tur</th><th>Süre</th><th>Hamur</th><th>Analiz</th></tr></thead>
      <tbody>{rows.map(l=><tr key={l.n}><td>{l.n}</td><td>{clock(l.ms||undefined)}</td><td>{l.tyre}</td><td>{l.issue||'Hazır'}</td></tr>)}</tbody>
    </table></div>
  </article>
}
