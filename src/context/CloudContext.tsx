import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { Cloud, CloudError, loadConfig, saveConfig, BACKUP_KEY, type CloudConfig, type CloudUser } from '../utils/cloud';
import { storageGuard } from '../utils/storageGuard';

export type CloudStatus = 'off' | 'signedOut' | 'idle' | 'syncing' | 'offline' | 'error';
interface CloudCtx {
  cfg: CloudConfig | null; user: CloudUser | null; status: CloudStatus; error?: string; lastSync?: string; pending: boolean;
  backup: { at: string; keys: string[] } | null;
  configure: (c: CloudConfig | null) => void;
  signIn: (email: string, pw: string) => Promise<void>;
  signUp: (email: string, pw: string) => Promise<'in' | 'confirm'>;
  resetPassword: (email: string) => Promise<void>;
  signOut: () => Promise<void>;
  syncNow: () => Promise<void>;
  restoreBackup: () => void;
}
const Ctx = createContext<CloudCtx | null>(null);
const NOTE = 'sustainhub.cloud.note';
const device = () => { const ua = navigator.userAgent; return /iPhone|Android/i.test(ua) ? 'phone' : /iPad|Tablet/i.test(ua) ? 'tablet' : 'computer'; };

/** Which pulled keys mean the open app must reload to show them. */
const affectsApp = (keys: string[]) => keys.length > 0;

/** Background sync: on sign-in, when this tab regains focus or comes back online, every 90 s, and 15 s after a local change. */
export const CloudProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [cfg, setCfg] = useState<CloudConfig | null>(() => loadConfig(localStorage));
  const cloud = useMemo(() => (cfg ? new Cloud(cfg, localStorage, undefined, device()) : null), [cfg]);
  const [user, setUser] = useState<CloudUser | null>(() => cloud?.session?.user ?? null);
  const [status, setStatus] = useState<CloudStatus>(() => (!cfg ? 'off' : cloud?.session ? 'idle' : 'signedOut'));
  const [error, setError] = useState<string>();
  const [lastSync, setLastSync] = useState<string | undefined>(() => cloud?.lastSync());
  const [pending, setPending] = useState(false);
  const [backup, setBackup] = useState<CloudCtx['backup']>(null);
  const busy = useRef(false);

  const readBackup = () => { try { const b = JSON.parse(localStorage.getItem(BACKUP_KEY) ?? 'null'); setBackup(b ? { at: b.at, keys: Object.keys(b.values ?? {}) } : null); } catch { setBackup(null); } };
  useEffect(readBackup, []);

  const run = useCallback(async (quiet = true) => {
    if (!cloud?.session || busy.current) return;
    if (!navigator.onLine) { setStatus('offline'); return; }
    busy.current = true; setStatus('syncing');
    try {
      const r = await cloud.sync();
      setLastSync(cloud.lastSync()); setError(undefined); setStatus('idle'); setPending(false); readBackup();
      const changed = [...r.pulled, ...r.deletedHere];
      if (affectsApp(changed)) {
        // Fresh data arrived: reload so every screen reads it. Freeze writes first so the old in-memory state
        // cannot overwrite it on the way out.
        storageGuard.frozen = true;
        sessionStorage.setItem(NOTE, r.conflicts.length ? `Updated from your other device. Your edits to ${r.conflicts.length} record(s) made at the same time are saved as a backup in Data Manager → Cloud sync.` : 'Updated with changes from your other device.');
        location.reload();
      } else if (!quiet) setStatus('idle');
    } catch (e) {
      const err = e as CloudError;
      if (err.status === 401) { setUser(null); setStatus('signedOut'); } else setStatus(navigator.onLine ? 'error' : 'offline');
      setError(err.message);
    } finally { busy.current = false; }
  }, [cloud]);

  // background triggers
  useEffect(() => {
    if (!cloud?.session) return;
    run();
    const onFocus = () => { if (document.visibilityState === 'visible') run(); };
    const poll = setInterval(() => run(), 90_000);
    const watch = setInterval(() => { const d = cloud.dirty(); setPending(d); if (d) run(); }, 15_000);
    window.addEventListener('focus', onFocus); document.addEventListener('visibilitychange', onFocus); window.addEventListener('online', onFocus);
    return () => { clearInterval(poll); clearInterval(watch); window.removeEventListener('focus', onFocus); document.removeEventListener('visibilitychange', onFocus); window.removeEventListener('online', onFocus); };
  }, [cloud, user, run]);

  const configure = useCallback((c: CloudConfig | null) => {
    const prev = loadConfig(localStorage);
    saveConfig(localStorage, c);
    if (c && prev && (prev.passphrase || '') !== (c.passphrase || '')) new Cloud(c, localStorage).markAllDirty();
    const next = c ? loadConfig(localStorage) : null;
    setCfg(next);
    const s = next ? new Cloud(next, localStorage).session : null;
    setUser(s?.user ?? null); setStatus(!next ? 'off' : s ? 'idle' : 'signedOut'); setError(undefined);
  }, []);
  const signedIn = useCallback((u: CloudUser) => {
    const prev = localStorage.getItem('sustainhub.cloud.lastUser');
    if (prev && prev !== u.id) cloud?.resetMeta();   // a different account: compare afresh, never delete by mistake
    localStorage.setItem('sustainhub.cloud.lastUser', u.id);
    setUser(u); setStatus('idle'); setError(undefined);
  }, [cloud]);
  const signIn = useCallback(async (email: string, pw: string) => { if (!cloud) return; signedIn(await cloud.signIn(email, pw)); }, [cloud, signedIn]);
  const signUp = useCallback(async (email: string, pw: string) => { if (!cloud) return 'confirm' as const; const u = await cloud.signUp(email, pw); if (u) { signedIn(u); return 'in' as const; } return 'confirm' as const; }, [cloud, signedIn]);
  const resetPassword = useCallback(async (email: string) => { await cloud?.resetPassword(email); }, [cloud]);
  const signOut = useCallback(async () => { await cloud?.signOut(); setUser(null); setStatus(cfg ? 'signedOut' : 'off'); }, [cloud, cfg]);
  const restoreBackup = useCallback(() => {
    try {
      const b = JSON.parse(localStorage.getItem(BACKUP_KEY) ?? 'null'); if (!b?.values) return;
      storageGuard.frozen = true;
      for (const [k, v] of Object.entries(b.values as Record<string, string>)) localStorage.setItem(k, v);
      localStorage.removeItem(BACKUP_KEY);
      sessionStorage.setItem(NOTE, 'Your backed-up edits are restored on this device and will sync to the cloud.');
      location.reload();
    } catch { /* ignore */ }
  }, []);

  return <Ctx.Provider value={{ cfg, user, status, error, lastSync, pending, backup, configure, signIn, signUp, resetPassword, signOut, syncNow: () => run(false), restoreBackup }}>{children}</Ctx.Provider>;
};

export const useCloud = () => { const c = useContext(Ctx); if (!c) throw new Error('useCloud outside CloudProvider'); return c; };
/** One-off message left by a sync-triggered reload. */
export const takeCloudNote = () => { const n = sessionStorage.getItem(NOTE); if (n) sessionStorage.removeItem(NOTE); return n; };
