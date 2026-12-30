export type Wheel = { surface:number; inner:number; wear:number|null; psi:number|null; brake:number }
export type Tyre = { id:number; tyre:string; actual?:string; wear:number; left:number; delta:number; fitted:boolean; ready:boolean }
export type Lap = { n:number; ms:number; tyre:string; issue:string|null; valid:boolean; points?:number[][];
  splits?:(number|null)[]; derivedS3?:boolean }
export type RaceLap = { driver:string; n:number; ms:number; tyre:string|null; points:number[][];
  splits:number[]; derivedS3?:never }
export type Reference = { trackId:number; length:number; lap?:RaceLap; reason?:string }
export type SavedLap = Lap & {id:number}
export type Session = {
  id:number; uid:string; file:string; sample:boolean; demo:boolean; modified:number; kind:string
  title:string; notes:string; favourite:number|null; track:string; trackId:number; length:number
  boundaries:[number,number]|null; rejected:number; laps:SavedLap[]
}
export type LibraryData = {
  sessions:Session[]; problems:{file:string;sample:boolean;reason:string}[]
}
export type Data = {
  mode:'game'|'demo'|'replay'|'library'; demo:boolean; paused:boolean; ended:boolean; epoch:string; now:number;
  speedFactor:number; recording:boolean; filename:string; count:number; rejected:number; error:string;
  trackId?:number; track?:string; air?:number; trackTemp?:number; length?:number; session?:number; total?:number; weather?:number;
  boundaries?:[number,number]|null; crossings?:[number,number][];
  lap?:number; lapMs?:number; last?:number; best?:number; sector?:number; position?:number; invalid?:boolean;
  rewound?:boolean; distance?:number; pit?:boolean; sectors?:(number|null)[]; bestSectors?:(number|null)[];
  fuel?:number; ers?:number; tyre?:string; age?:number; actual?:string; maxRpm?:number;
  speed?:number; gear?:number; rpm?:number; drs?:boolean; drsAllowed?:boolean; throttle?:number; brake?:number;
  steer?:number; trace:number[][]; sets:Tyre[]; wheels:Wheel[]; laps?:Lap[]; finished?:boolean;
  port:number; reset:boolean; event:string
}

export function clock(ms?:number, short=false) {
  if (ms == null) return '—'
  const seconds = ((ms%60000)/1000).toFixed(3).padStart(6,'0')
  return short && ms<60000 ? seconds : Math.floor(ms/60000)+':'+seconds
}
export const names = ['Front left','Front right','Rear left','Rear right']
export const tyreColor = (tyre?:string) => ({Soft:'#ff5d63',Medium:'#ffd34e',Hard:'#edf1f3',Inter:'#58df91',Wet:'#5eb7ff'}[tyre||''] || '#9fa9b7')
