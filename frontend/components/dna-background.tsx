import { type CSSProperties, useId } from "react";
import styles from "./dna-background.module.css";

const pitch = 112;
const pairSpacing = 8;
const radius = 70;
const center = 120;
const viewportHeight = pitch * 3;
const angularFrequency = 2 * Math.PI / pitch;

// The extra turn keeps the SVG covered as the helix travels one full pitch.
const samples = Array.from({ length: (viewportHeight + pitch) / pairSpacing + 1 }, (_, index) => {
  const y = index * pairSpacing;
  const angle = y * angularFrequency;
  return { y, offset: radius * Math.sin(angle), slope: radius * angularFrequency * Math.cos(angle) };
});

function strandPath(side: number) {
  const control = pairSpacing / 3;
  const coordinate = (x: number, y: number) => `${x.toFixed(2)} ${y.toFixed(2)}`;
  const segments = samples.slice(1).map((end, index) => {
    const start = samples[index];
    return `C ${coordinate(center + side * (start.offset + start.slope * control), start.y + control)} ${coordinate(center + side * (end.offset - end.slope * control), end.y - control)} ${coordinate(center + side * end.offset, end.y)}`;
  });
  return `M ${center} 0 ${segments.join(" ")}`;
}

const bluePath = strandPath(-1);
const lavenderPath = strandPath(1);

export function DnaBackground() {
  const id = useId();
  const pairGradient = `${id}-pairs`;

  return (
    <div className={styles.background} data-dna-background aria-hidden="true">
      <svg className={styles.helix} viewBox={`0 0 ${center * 2} ${viewportHeight}`} focusable="false" fill="none">
        <defs>
          <linearGradient id={pairGradient} gradientUnits="userSpaceOnUse" x1={center - radius} x2={center + radius}>
            <stop offset="0" stopColor="#87a5f5" />
            <stop offset="1" stopColor="#bba8f3" />
          </linearGradient>
        </defs>

        <g
          className={styles.twist}
          data-dna-motion
          style={{ "--dna-loop-distance": `-${pitch}px` } as CSSProperties}
          strokeLinecap="round"
        >
          <g stroke={`url(#${pairGradient})`} strokeWidth="0.95" opacity="0.66">
            {samples.map(({ y, offset }) => (
              <path key={y} d={`M ${(center - Math.abs(offset)).toFixed(2)} ${y} H ${(center + Math.abs(offset)).toFixed(2)}`} />
            ))}
          </g>
          <path stroke="#8faafa" strokeWidth="1.6" d={bluePath} />
          <path stroke="#c8b3fb" strokeWidth="1.65" d={lavenderPath} />
        </g>
      </svg>
    </div>
  );
}
