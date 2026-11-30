import React from 'react';

interface Props { value: number | null; size?: number; stroke?: number; tone?: 'acc' | 'warn' | 'err' | 'pri'; label?: string; sub?: string }

/** Circular score gauge, 0–100. A null value draws an empty track with an em dash. */
const Ring: React.FC<Props> = ({ value, size = 132, stroke = 11, tone = 'pri', label, sub }) => {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r;
  const v = value == null ? 0 : Math.min(100, Math.max(0, value));
  return (
    <div className="ring" style={{ width: size, height: size }} role="img" aria-label={`${label ?? 'Score'}: ${value == null ? 'not assessed' : `${value} out of 100`}`}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--surf-2)" strokeWidth={stroke} />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={`var(--${tone})`} strokeWidth={stroke} strokeLinecap="round"
          strokeDasharray={`${(c * v) / 100} ${c}`} transform={`rotate(-90 ${size / 2} ${size / 2})`} style={{ transition: 'stroke-dasharray .6s cubic-bezier(.2,.7,.2,1)' }} />
      </svg>
      <div className="ring-c">
        <div className="ring-v">{value == null ? '—' : value}</div>
        {(label || sub) && <div className="ring-s">{sub ?? label}</div>}
      </div>
    </div>
  );
};
export default Ring;
