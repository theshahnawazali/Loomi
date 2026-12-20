// One thread runs through the four stages Loomi automates. It draws itself once on load.
const NODES = [
  { x: 70, y: 360, title: 'Upload', detail: 'your CSV', delay: 0.55 },
  { x: 205, y: 285, title: 'Prepare', detail: 'missing values, encoding', delay: 1.1 },
  { x: 345, y: 205, title: 'Train', detail: 'in the background', delay: 1.7 },
  { x: 490, y: 110, title: 'Explain', detail: 'SHAP', delay: 2.3 },
]

const THREAD =
  'M20 372C50 372 50 360 70 360C140 360 140 285 205 285C275 285 275 205 345 205C415 205 415 110 490 110C520 110 530 110 545 100'

export default function PipelineArt() {
  return (
    <svg
      className="art"
      viewBox="0 0 560 460"
      role="img"
      aria-label="A thread passing through four stages: upload, prepare, train, explain"
    >
      <defs>
        <pattern id="cloth" width="20" height="20" patternUnits="userSpaceOnUse">
          <path d="M20 0H0V20" fill="none" stroke="#26327F" strokeOpacity=".13" strokeWidth="1" />
        </pattern>
      </defs>

      <rect x=".5" y=".5" width="559" height="459" rx="16" fill="#fff" stroke="#D8DBE8" />
      <rect x=".5" y=".5" width="559" height="459" rx="16" fill="url(#cloth)" />

      <path d={THREAD} pathLength="1" className="thread-halo" />
      <path d={THREAD} pathLength="1" className="thread-path" />

      {NODES.map((n) => (
        <g key={n.title} className="node" style={{ animationDelay: `${n.delay}s` }}>
          <circle cx={n.x} cy={n.y} r="10" fill="#fff" stroke="#C4364A" strokeWidth="3.5" />
          <text x={n.x} y={n.y + 36} textAnchor="middle" className="node-title">
            {n.title}
          </text>
          <text x={n.x} y={n.y + 55} textAnchor="middle" className="node-detail">
            {n.detail}
          </text>
        </g>
      ))}
    </svg>
  )
}
