// The car sits between the tyre readings with its front wing at the top.
export function Car({color}:{color:string}) {
  return <svg className="car" viewBox="0 0 142 288" aria-label="Top view of the car" role="img">
    <defs>
      <linearGradient id="carbon">
        <stop stopColor="#21282e"/><stop offset=".25" stopColor="#464e58"/>
        <stop offset=".48" stopColor="#75808a"/><stop offset=".52" stopColor="#555e65"/>
        <stop offset=".8" stopColor="#353d47"/><stop offset="1" stopColor="#171c21"/>
      </linearGradient>
      <linearGradient id="rubber"><stop stopColor="#444b51"/><stop offset=".18" stopColor="#22282f"/><stop offset=".7" stopColor="#15191e"/><stop offset="1" stopColor="#383f47"/></linearGradient>
      <g id="half">
        <path d="M66 14 9 5 7 28 57 34 64 30 M67 31 16 26 19 34 59 40" fill="#252c32" stroke="#66717a"/>
        <path d="M6 4h4v33H6zM11 13l45 7M10 19l46 7" stroke="#a8b3bd" strokeWidth="1.5"/>
        <path d="M11 6l51 8M9 34l11 1" stroke="#bcf956" strokeWidth="3"/>
        <path d="M57 56 19 72 56 89M19 72 60 72M53 210 19 228 57 239M18 224 66 225" fill="none" stroke="#69727c" strokeWidth="3"/>
        <path d="M39 101 26 126 27 192 37 211 54 218 67 220 65 100Z" fill="#232a30" stroke="#414952"/>
        <path d="M56 100 34 121Q30 154 42 167L55 187 62 226 70 224 71 110Z" fill="url(#carbon)"/>
        <path d="M48 109 34 124 39 134 54 127Z" fill="#080b0f"/>
        <path d="M32 137Q34 163 49 176L58 204" fill="none" stroke="#bef958" strokeWidth="2"/>
        <path d="M24 111h13v6H24z" fill="#79838b"/>
        <path d="M67 247 22 251 19 274 69 271" fill="#2c343d" stroke="#67727c"/>
        <path d="M23 255 65 253 M20 265 65 264" stroke="#808b95" strokeWidth="2"/>
        <rect x="17" y="249" width="4" height="28" fill="#b5ec57"/>
        {[48,201].map(y=><g key={y}>
          <rect x="5" y={y} width="25" height="47" rx="6" fill="url(#rubber)" stroke="#626971"/>
          <path d={'M8 '+(y+5)+'v37M27 '+(y+5)+'v37'} stroke={color} strokeWidth="1.8"/>
          <path d={'M15 '+(y+2)+'v43M20 '+(y+2)+'v43'} stroke="#30383e"/>
        </g>)}
      </g>
    </defs>
    <use href="#half"/><use href="#half" transform="translate(142) scale(-1 1)"/>
    <path d="M66 12H76L83 75 91 103 83 157 79 207 76 252H66L63 207 59 157 51 103 59 75Z" fill="url(#carbon)" stroke="#88929a"/>
    <path d="M71 17V88 M71 173V236" stroke="#cbff54" strokeWidth="4"/>
    <path d="M57 112Q71 95 85 112L80 146Q71 155 62 146Z" fill="#0c1013" stroke="#9facb3" strokeWidth="2"/>
    <circle cx="71" cy="131" r="8" fill="#89949e"/><path d="M62 130H80" stroke="#12181b" strokeWidth="4"/>
    <path d="M56 117Q71 132 86 117M71 123V104" fill="none" stroke="#89929a" strokeWidth="3"/>
    <rect x="65" y="154" width="12" height="9" rx="3" fill="#101315"/>
    <rect x="66" y="251" width="10" height="20" fill="#454f57"/>
    <rect x="68" y="274" width="6" height="5" fill="#fc7369"/>
  </svg>
}
