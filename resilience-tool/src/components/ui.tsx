import React from 'react';
import { BAND_COLOR, bandOf, type Band } from '../data/hazards';

const P: Record<string, React.ReactNode> = {
  grid: <><rect x="3" y="3" width="7" height="9" rx="1.5" /><rect x="14" y="3" width="7" height="5" rx="1.5" /><rect x="14" y="12" width="7" height="9" rx="1.5" /><rect x="3" y="16" width="7" height="5" rx="1.5" /></>,
  pin: <><path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z" /><circle cx="12" cy="9" r="2.5" /></>,
  alert: <><path d="M12 3 2 20h20z" /><path d="M12 10v4M12 17h0" /></>,
  shield: <><path d="M12 3 4 6v6c0 4.5 3.2 8 8 9 4.8-1 8-4.5 8-9V6z" /><path d="m9 12 2 2 4-4" /></>,
  book: <><path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z" /><path d="M5 17a3 3 0 0 1 3-3h11" /></>,
  check: <><circle cx="12" cy="12" r="9" /><path d="m8 12 3 3 5-6" /></>,
  file: <><path d="M14 3H6v18h12V7z" /><path d="M14 3v4h4M9 13h6M9 17h6" /></>,
  info: <><circle cx="12" cy="12" r="9" /><path d="M12 11v6M12 7.5h0" /></>,
  sun: <><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></>,
  moon: <path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z" />,
  plus: <path d="M12 5v14M5 12h14" />, download: <path d="M12 4v12M7 11l5 5 5-5M4 16v4h16v-4" />,
  upload: <path d="M12 16V4M7 9l5-5 5 5M4 16v4h16v-4" />, print: <><path d="M6 9V3h12v6M6 18H4v-8h16v8h-2" /><rect x="6" y="14" width="12" height="7" /></>,
  link: <><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1" /><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" /></>,
};
export const Icon: React.FC<{ name: keyof typeof P; size?: number }> = ({ name, size = 18 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.75} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{P[name]}</svg>
);

export const Kpi: React.FC<{ icon: keyof typeof P; tone?: 'pri' | 'acc' | 'warn' | 'err' | 'info'; label: string; value: React.ReactNode; unit?: string; sub?: React.ReactNode }> =
  ({ icon, tone = 'pri', label, value, unit, sub }) => (
    <div className={`kpi ${tone}`}>
      <div className="kpi-top"><span className="kpi-ic"><Icon name={icon} size={16} /></span><span className="kpi-lbl">{label}</span></div>
      <div className="kpi-val">{value}{unit && <span className="kpi-unit">{unit}</span>}</div>
      {sub && <div className="kpi-sub">{sub}</div>}
    </div>
  );

export const Ring: React.FC<{ value: number | null; size?: number; stroke?: number; tone?: string; sub?: string }> = ({ value, size = 130, stroke = 11, tone = 'pri', sub }) => {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r, v = value == null ? 0 : Math.min(100, Math.max(0, value));
  return (
    <div className="ring" style={{ width: size, height: size }} role="img" aria-label={value == null ? 'Not assessed' : `${value} percent`}>
      <svg width={size} height={size}><circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--surf-2)" strokeWidth={stroke} />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={`var(--${tone})`} strokeWidth={stroke} strokeLinecap="round" strokeDasharray={`${(c * v) / 100} ${c}`} transform={`rotate(-90 ${size / 2} ${size / 2})`} /></svg>
      <div className="ring-c"><div className="ring-v">{value == null ? '—' : `${value}%`}</div>{sub && <div className="ring-s">{sub}</div>}</div>
    </div>
  );
};

export const Empty: React.FC<{ title: string; body: string; children?: React.ReactNode }> = ({ title, body, children }) => (
  <div className="empty"><h3>{title}</h3><p>{body}</p>{children && <div className="row" style={{ justifyContent: 'center' }}>{children}</div>}</div>
);

export const Score: React.FC<{ score: number; band?: Band }> = ({ score, band }) => (
  <span className="sc" style={{ background: BAND_COLOR[band ?? bandOf(Math.round(score))] }}>{score ? Math.round(score * 10) / 10 : '—'}</span>
);

export interface Dot { id: string; short: string; l: number; c: number; band: Band; title: string }
/** 5×5 likelihood × consequence matrix with hazards plotted. */
export const Matrix: React.FC<{ dots: Dot[] }> = ({ dots }) => (
  <div>
    <div className="rmx" role="img" aria-label="Risk matrix">
      {[5, 4, 3, 2, 1].map((c) => (
        <React.Fragment key={c}>
          <div className="rmx-ax">{c}</div>
          {[1, 2, 3, 4, 5].map((l) => {
            const band = bandOf(l * c);
            return (
              <div key={l} className="rmx-cell" style={{ background: `color-mix(in srgb, ${BAND_COLOR[band]} 16%, var(--surf))` }}>
                {dots.filter((d) => d.l === l && d.c === c).map((d) => <span key={d.id} className="rmx-dot" title={d.title} style={{ background: BAND_COLOR[d.band] }}>{d.short}</span>)}
              </div>
            );
          })}
        </React.Fragment>
      ))}
      <div />{[1, 2, 3, 4, 5].map((l) => <div key={l} className="rmx-ax">{l}</div>)}
    </div>
    <div className="rmx-cap"><span>↑ Impact</span><span>Likelihood →</span></div>
  </div>
);

export const Tip: React.FC<{ active?: boolean; label?: string; payload?: { name: string; value: number; color?: string; fill?: string }[] }> = ({ active, label, payload }) => {
  if (!active || !payload?.length) return null;
  return <div className="chart-tip"><div className="h">{label}</div>{payload.map((p) => <div className="l" key={p.name}><span><span className="dot" style={{ background: p.color || p.fill, marginRight: 6 }} />{p.name}</span><b style={{ color: 'var(--text)' }}>{Math.round(p.value * 10) / 10}</b></div>)}</div>;
};
