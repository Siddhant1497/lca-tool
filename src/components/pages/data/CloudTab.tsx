import React, { useState } from 'react';
import { useCloud } from '../../../context/CloudContext';
import { SETUP_SQL, validConfig, normaliseUrl } from '../../../utils/cloud';
import Icon from '../../ui/Icon';
import { useToast } from '../../ui/Toast';
import { Section, Field } from './fields';
import { ask } from '../../../utils/platform';

const when = (iso?: string) => (iso ? new Date(iso).toLocaleString('en-IN', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'never');
const STATUS: Record<string, { label: string; cls: string }> = {
  off: { label: 'Not set up', cls: 'b-na' }, signedOut: { label: 'Signed out', cls: 'b-warn' }, idle: { label: 'Synced', cls: 'b-pass' },
  syncing: { label: 'Syncing…', cls: 'b-info' }, offline: { label: 'Offline: will sync when back online', cls: 'b-warn' }, error: { label: 'Sync problem', cls: 'b-fail' },
};

const CloudTab: React.FC = () => {
  const c = useCloud();
  const toast = useToast();
  const [url, setUrl] = useState(c.cfg?.url ?? '');
  const [key, setKey] = useState(c.cfg?.key ?? '');
  const [pass, setPass] = useState(c.cfg?.passphrase ?? '');
  const [email, setEmail] = useState('');
  const [pw, setPw] = useState('');
  const [mode, setMode] = useState<'in' | 'up'>('in');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string>();
  const ok = validConfig({ url, key });

  const act = async (fn: () => Promise<unknown>) => { setBusy(true); setErr(undefined); try { await fn(); } catch (e) { setErr((e as Error).message); } setBusy(false); };
  const copySql = async () => { try { await navigator.clipboard.writeText(SETUP_SQL); toast('Setup SQL copied'); } catch { toast('Copy blocked: select the text and copy it', 'err'); } };
  const st = STATUS[c.status];

  return (
    <div>
      <Section title="Cloud sync" sub="Keeps every client workspace, the LCA project, report branding and share settings in your own Supabase project, so they follow you to any computer or phone and are backed up off this browser."
        actions={<span className={`badge ${st.cls}`}>{st.label}</span>}>
        {c.status === 'off' && (
          <ol className="cloud-list cloud-steps">
            <li>Create a free account at <b>supabase.com</b> and click <b>New project</b>. Pick the <b>Mumbai (ap-south-1)</b> region to keep client data in India. Save the database password somewhere safe; SustainHub does not need it.</li>
            <li>Open <b>SQL Editor → New query</b>, paste the setup SQL below and click <b>Run</b>. It creates one table that only the signed-in owner can read or write.
              <div className="row" style={{ gap: 8, margin: '8px 0' }}><button className="btn btn-out btn-sm" onClick={copySql}><Icon name="copy" size={14} />Copy setup SQL</button></div>
              <pre className="sql">{SETUP_SQL}</pre></li>
            <li>Open <b>Project Settings → API</b> (or <b>Connect</b>). Copy the <b>Project URL</b> and the <b>anon / publishable</b> key into the boxes below. This key is designed to sit in web apps; never paste the <b>service_role</b> or <b>secret</b> key here.</li>
            <li>Optional: in <b>Authentication → Sign In / Providers → Email</b>, turn off <b>Confirm email</b> if you want to sign in straight away without a confirmation email.</li>
          </ol>
        )}
        <div className="form-grid">
          <Field label="Project URL" hint="Like https://abcdefgh.supabase.co"><input aria-label="Project URL" value={url} placeholder="https://xxxx.supabase.co" onChange={(e) => setUrl(e.target.value)} disabled={!!c.cfg} /></Field>
          <Field label="Anon / publishable key"><input aria-label="Anon or publishable key" value={key} type={c.cfg ? 'password' : 'text'} placeholder="eyJ… or sb_publishable_…" onChange={(e) => setKey(e.target.value)} disabled={!!c.cfg} /></Field>
        </div>
        <div className="row" style={{ gap: 8, marginTop: 12, flexWrap: 'wrap' }}>
          {!c.cfg ? <button className="btn btn-pri" disabled={!ok} onClick={() => { c.configure({ url: normaliseUrl(url), key: key.trim(), passphrase: pass || undefined }); toast('Project connected. Now sign in or create your account.'); }}><Icon name="link" size={16} />Connect project</button>
            : <button className="btn btn-out" onClick={async () => { if (await ask('Disconnect this browser from the cloud project? Your data stays in the browser and in the cloud.')) { await c.signOut(); c.configure(null); } }}>Disconnect project</button>}
          {!ok && !c.cfg && (url || key) && <span className="hint">Enter an https project URL and the full key.</span>}
        </div>
      </Section>

      {c.cfg && !c.user && (
        <Section title={mode === 'in' ? 'Sign in' : 'Create your account'} sub="Use the same email and password on every device. Each account sees only its own data.">
          <form onSubmit={(e) => { e.preventDefault(); act(async () => { if (mode === 'in') { await c.signIn(email, pw); toast('Signed in. Syncing…'); } else { const r = await c.signUp(email, pw); toast(r === 'in' ? 'Account created. Syncing…' : 'Check your email to confirm the account, then sign in here.', r === 'in' ? 'ok' : 'info'); if (r === 'confirm') setMode('in'); } }); }}>
            <div className="form-grid">
              <Field label="Email"><input aria-label="Email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} required /></Field>
              <Field label="Password" hint={mode === 'up' ? 'At least 8 characters' : undefined}><input aria-label="Password" type="password" autoComplete={mode === 'in' ? 'current-password' : 'new-password'} minLength={mode === 'up' ? 8 : undefined} value={pw} onChange={(e) => setPw(e.target.value)} required /></Field>
            </div>
            {(err || c.error) && <div className="notice err-n" style={{ marginTop: 12 }}><Icon name="alert" size={16} /><span>{err || c.error}</span></div>}
            <div className="row" style={{ gap: 8, marginTop: 12, flexWrap: 'wrap' }}>
              <button className="btn btn-pri" type="submit" disabled={busy}>{busy ? 'Please wait…' : mode === 'in' ? 'Sign in' : 'Create account'}</button>
              <button className="btn btn-out" type="button" onClick={() => { setMode(mode === 'in' ? 'up' : 'in'); setErr(undefined); }}>{mode === 'in' ? 'New here? Create an account' : 'Have an account? Sign in'}</button>
              {mode === 'in' && <button className="btn-link" type="button" disabled={!email} onClick={() => act(async () => { await c.resetPassword(email); toast('Password reset email sent', 'info'); })}>Forgot password</button>}
            </div>
          </form>
        </Section>
      )}

      {c.cfg && c.user && (
        <Section title="Sync status" sub={`Signed in as ${c.user.email}`} actions={<>
          <button className="btn btn-pri btn-sm" disabled={c.status === 'syncing'} onClick={() => c.syncNow()}><Icon name="save" size={14} />Sync now</button>
          <button className="btn btn-out btn-sm" onClick={() => c.signOut()}>Sign out</button></>}>
          <ul className="cloud-list">
            <li>Last synced: <b>{when(c.lastSync)}</b>{c.pending && ' · changes waiting to upload'}</li>
            <li>Syncs on its own when you open SustainHub, when you return to the tab, every 90 seconds, and shortly after you change something. With no internet, keep working: changes upload when you are back online.</li>
            <li>If two devices change the same record before syncing, the cloud copy is kept and this device's copy is saved as a backup you can restore below.</li>
          </ul>
          {c.error && <div className="notice err-n" style={{ marginTop: 12 }}><Icon name="alert" size={16} /><span>{c.error}</span></div>}
          {c.backup && (
            <div className="notice" style={{ marginTop: 12 }}><Icon name="info" size={16} /><span className="grow">Backup from {when(c.backup.at)}: this device's version of {c.backup.keys.length} record(s) replaced by a newer cloud copy.</span>
              <button className="btn btn-out btn-sm" onClick={async () => { if (await ask('Put this device’s backed-up version back? It will then sync to your other devices.')) c.restoreBackup(); }}>Restore my version</button></div>
          )}
        </Section>
      )}

      {c.cfg && (
        <Section title="End-to-end encryption (optional)" sub="Encrypts every record in this browser before upload, so nobody with access to the Supabase project can read client figures. Use the same passphrase on every device. If you lose it, the cloud copy cannot be recovered (data in your browsers is unaffected).">
          <div className="form-grid">
            <Field label="Encryption passphrase" hint={c.cfg.passphrase ? 'Encryption is on for this device.' : 'Leave empty for no encryption.'}><input aria-label="Encryption passphrase" type="password" autoComplete="off" value={pass} onChange={(e) => setPass(e.target.value)} /></Field>
          </div>
          <div className="row" style={{ gap: 8, marginTop: 12 }}>
            <button className="btn btn-out" disabled={(pass || '') === (c.cfg.passphrase || '') || (!!pass && pass.length < 10)} onClick={async () => {
              if (!(await ask(pass ? 'Turn on encryption with this passphrase? Everything is re-uploaded encrypted now. Enter the same passphrase on your other devices.' : 'Turn off encryption? Everything is re-uploaded unencrypted now.'))) return;
              c.configure({ ...c.cfg!, passphrase: pass || undefined }); toast(pass ? 'Encryption on' : 'Encryption off');
            }}>{pass ? 'Save passphrase' : 'Turn off encryption'}</button>
            {!!pass && pass.length < 10 && <span className="hint">Use at least 10 characters.</span>}
          </div>
        </Section>
      )}
    </div>
  );
};
export default CloudTab;
