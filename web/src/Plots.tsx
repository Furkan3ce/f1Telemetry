import { useEffect, useState, useMemo, useId } from 'react'
import { Activity, ChartNoAxesCombined } from 'lucide-react'
import { type Data, type Lap, clock } from './types'

type Line = {label:string;color:string;col:number;values:number[][];max:number;unit:string}
type GraphProps = {lines:Line[];start:number;end:number;live?:boolean;low?:number;marks?:[number,number][]}
const lime='var(--lime)', purple='var(--purple)'
const signed = (n:number) => (n>0?'+':'')+n.toFixed(3)+' s'
const metersLabel = (n:number) => +n.toFixed(1)

function Graph({lines,start,end,live=false,low=0,marks=[]}:GraphProps) {
  const [cursor,move]=useState<number>()
  const id = useId()
  const at=(p:number[])=>100*(p[0]-start)/(end-start)
  const ticks=[0,1,2,3,4]
  const top=lines[0].max
  const active=cursor!=null && lines[0].values.length>0 && cursor>=at(lines[0].values[0])
  const x = start + (cursor??0)*(end-start)/100
  const readout=active?lines.map(l=>{
    const p=l.values.reduce((a,b)=>Math.abs(a[0]-x)<Math.abs(b[0]-x)?a:b)
    return l.label+' · '+(+p[l.col].toFixed(l.unit==='s'?3:1))+' '+l.unit
  }):[]
  const sector=marks.filter(([pos])=>pos<=x).at(-1)?.[1]
  const position=(sector?'S'+sector+' · ':'')+(live?(x-end).toFixed(2)+' sn':Math.round(x)+' m')
  return <div className="graph">
    <div className="legend">{lines.map(l=><span key={l.label}><i style={{background:l.color}}/>{l.label} <small>{l.unit}</small></span>)}</div>
    <div className={'plot '+(live?'live':'')+(marks.length?' marked':'')}
      {...(!live?{tabIndex:0,role:'slider','aria-label':'Grafik mesafesi',
        'aria-valuemin':Math.round(start),'aria-valuemax':Math.round(end),'aria-valuenow':Math.round(x),
        'aria-valuetext':[position,...readout].join(', ')}:{})}
      onBlur={()=>move(undefined)} onKeyDown={e=>{
        const step=(e.shiftKey?100:10)*100/(end-start)
        const keys:Record<string,number>={ArrowRight:(cursor??0)+step,ArrowLeft:(cursor??0)-step,Home:0,End:100}
        if(e.key==='Escape') move(undefined)
        if(e.key in keys){e.preventDefault();move(Math.min(100,Math.max(0,keys[e.key])))}
      }}
      onPointerLeave={()=>move(undefined)} onPointerMove={e=>{
      const r=e.currentTarget.getBoundingClientRect()
      move(Math.max(0,Math.min(100,(e.clientX-r.left)*100/r.width)))
    }}>
      {ticks.map(t=><div key={t} className="horizontal" style={{top:t*25+'%'}}>
        <span>{+(top-(top-low)*t/4).toFixed(2)}</span>{live&&<span>{100-t*25}%</span>}
      </div>)}
      {ticks.map(t=><div key={t} className="vertical" style={{left:t*25+'%'}}>
        <span>{live?t===4?'Şimdi':Number(((end-start)*(t/4-1)).toFixed(2))+' sn':Math.round(start+(end-start)*t/4)+' m'}</span>
      </div>)}
      {marks.filter(([pos])=>pos>=start&&pos<=end).map(([pos,num])=>{
        const left=at([pos])
        return <div className={'boundary'+(left>90?' nearEnd':'')} key={pos} style={{left:left+'%'}}>
          <span>S{num}</span></div>
      })}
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
      {active&&cursor!=null&&
        <div className="cursor" style={{left:cursor+'%'}}><div className={cursor>50?'tip left':'tip'}>
          {position}
          {readout.map((value,i)=><div key={i} style={{color:lines[i].color}}>{value}</div>)}
        </div></div>}
    </div>
  </div>
}

export function LivePlot({d,show}:{d:Data;show:boolean}) {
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
    <Graph lines={lines} start={d.now-seconds} end={d.now} live marks={show?d.crossings:[]}/>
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

// Sınır iki örneğin arasındaysa yalnızca grafik için ara değer üret.
function within(points:number[][],start:number,end:number) {
  const result:number[][]=[]
  for(let i=0;i<points.length;i++){
    const p=points[i],prev=points[i-1]
    for(const edge of [start,end]){
      if(prev && prev[0]<edge && edge<p[0]){
        const ratio=(edge-prev[0])/(p[0]-prev[0])
        result.push(p.map((v,j)=>j?prev[j]+ratio*(v-prev[j]):edge))
      }
    }
    if(p[0]>=start&&p[0]<=end) result.push(p)
    if(p[0]>=end) break
  }
  return result
}

function SplitCards({first,second,edges,active,pick}:{
  first:Lap;second?:Lap;edges:number[];active:number;pick:(n:number)=>void
}) {
  const duration=(l:Lap,n:number)=>n?l.splits?.[n-1]:l.ms
  return <div className="splitCards" role="group" aria-label="Grafikte gösterilecek bölüm">
    {['Tüm tur','S1','S2','S3'].map((name,n)=>{
      const a=duration(first,n),b=second&&duration(second,n)
      const gap=a&&b?(b-a)/1000:undefined
      const meters=!n?[0,edges.at(-1)!]:edges.slice(n-1,n+1)
      const derived=n===3&&(first.derivedS3||second?.derivedS3)
      return <button key={name} aria-pressed={active===n} disabled={n>0&&edges.length<4}
        onClick={()=>pick(n)}>
        <span className="range"><b>{name}{derived?'*':''}</b>
          <small>{meters.length===2&&edges.length===4?meters.map(metersLabel).join('–')+' m':''}</small></span>
        <strong className={gap==null||!gap?'':gap>0?'bad':'good'}>
          {second?gap==null?'—':signed(gap):clock(a??undefined,!!n)}</strong>
        {second&&<span className="pairTimes"><span>A {clock(a??undefined,!!n)}</span>
          <span>B {clock(b??undefined,!!n)}</span></span>}
      </button>
    })}
  </div>
}

export function Analysis({d,show}:{d:Data;show:boolean}) {
  const [rows,setRows]=useState<Lap[]>([])
  const [a,pickA]=useState(0),[b,pickB]=useState(0)
  const [metric,select]=useState(0)
  const [failed,fail]=useState(false)
  const [focus,pick]=useState(0)
  const key=JSON.stringify(d.laps?.map(l=>[l.n,l.ms,l.valid,l.splits,l.derivedS3]))
  useEffect(()=>{if(!show||!d.boundaries) pick(0)},[show,!!d.boundaries])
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
  const length=d.length||first?.points?.at(-1)?.[0]||1
  const edges=d.boundaries?[0,...d.boundaries,length]:[0,length]
  const selected=show&&d.boundaries?focus:0
  const start=selected?edges[selected-1]:0, end=selected?edges[selected]:length
  const marks:[number,number][]=show&&d.boundaries?edges.slice(0,3).map((v,i)=>[v,i+1]):[]
  const samples=useMemo(()=>[first,second].filter(Boolean).map(l=>
    selected?within(l.points!,start,end):l.points!),[first,second,selected,start,end])
  const diff=useMemo(()=>{
    if(samples.length<2 || samples.some(s=>s.length<2)) return []
    const values=delta(samples[0],samples[1])
    // Sektör görünümünde önceki sektörlerin birikmiş farkını çıkar.
    const base=start>0&&values.length?values[0][1]:0
    return values.map(([x,v])=>[x,+(v-base).toFixed(3)])
  },[samples,start])
  const limit=Math.max(.2,Math.ceil(Math.max(0,...diff.map(p=>Math.abs(p[1])))*5)/5)
  const metrics=['Hız','Gaz','Fren','Zaman farkı']
  const lines:Line[]=metric===3?[{label:selected?'S'+selected+' · B − A':'B − A',unit:'s',values:diff,col:1,color:purple,max:limit}]:
    [first,second].filter(Boolean).map((l,i)=>({label:(i?'B':'A')+' · Tur '+l.n,color:i?purple:lime,
        col:metric+2,max:metric?100:400,unit:metric?'%':'km/sa',values:samples[i]}))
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
        {show?<span className="caption">{second?'B − A · Pozitif fark B’nin daha yavaş olduğunu gösterir.':'Grafiği yakınlaştırmak için bir sektör seç.'}</span>:
          second&&<strong className={second.ms>first.ms?'bad':'good'}>B − A &nbsp; {signed((second.ms-first.ms)/1000)}</strong>}</div>
      {show&&<SplitCards first={first} second={second} edges={edges} active={selected} pick={pick}/>}
      {show&&!d.boundaries&&<p>Sektör mesafeleri eksik veya geçersiz. Yalnızca tam tur çizilebilir.</p>}
      {show&&(first.derivedS3||second?.derivedS3)&&<p>* S3, geçmiş paketi gelmediği için tur süresinden S1 ve S2 çıkarılarak hesaplandı.</p>}
      {lines.every(l=>l.values.length>1)?<Graph key={selected} lines={lines} start={start} end={end}
        marks={marks.filter(([p])=>p<end)} low={metric===3?-limit:0}/>:<p>Bu bölümde yeterli ortak ölçüm yok.</p>}
      <p aria-live="polite">{!second?'İkinci tam tur geldiğinde A ve B turlarını karşılaştırabilirsin.':selected?
        'S'+selected+' · '+metersLabel(start)+'–'+metersLabel(end)+' m. '+(metric===3?'Eğri sektör girişinde sıfırlanır. Karttaki süreler oyunun zamanlamasına dayanır.':'Diğer grafikleri de aynı aralıkta inceleyebilirsin.'):
        show?'Bir sektöre tıklayarak o bölümü büyüt. Tüm tur ile tam mesafeye dön.':'Turlar pist mesafesine göre hizalanır. Pozitif fark B turunun daha yavaş olduğunu gösterir.'}</p>
    </>:<p>Geçerli ve tam bir tur bekleniyor. İlk tur süresi kesinleştiğinde grafik açılır.</p>}
    <div className="scroll"><table><thead><tr><th>Tur</th><th>Süre</th><th>Hamur</th><th>Analiz</th></tr></thead>
      <tbody>{rows.map(l=><tr key={l.n}><td>{l.n}</td><td>{clock(l.ms||undefined)}</td><td>{l.tyre}</td><td>{l.issue||'Hazır'}</td></tr>)}</tbody>
    </table></div>
  </article>
}
