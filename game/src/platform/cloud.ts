// Cloud save over Firebase REST (Auth + Firestore). No SDK needed, so it works inside the Android WebView and on PC.
// Fill in CLOUD_CONFIG with the Firebase web config to enable it; with an empty apiKey the feature stays hidden.
//
// Firestore rules to publish in the Firebase console:
//   rules_version = '2';
//   service cloud.firestore { match /databases/{db}/documents {
//     match /{col}/{uid} { allow read, write: if request.auth != null && request.auth.uid == uid
//                                        && (col == 'saves' || col == 'saves_dev'); } } }
import { GameState } from '../core/state';
import { native } from './native';
import { exportSave, importSave, SAVE_NS } from '../core/save';

// set in game/.env (VITE_FB_API_KEY, VITE_FB_PROJECT) or paste here
const ENV: Record<string, any> = import.meta.env ?? {}; // undefined outside Vite (headless tests)
export const CLOUD_CONFIG = { apiKey: (ENV.VITE_FB_API_KEY as string) ?? '', projectId: (ENV.VITE_FB_PROJECT as string) ?? '',
  googleClientId: (ENV.VITE_GOOGLE_WEB_CLIENT_ID as string) ?? '' };

interface Session { uid: string; email: string; refresh: string; id?: string; exp?: number; via?: 'email' | 'google' | 'play' }
/** set after sign-out or account deletion so Play Games doesn't silently sign the player back in */
export const NOAUTO = SAVE_NS + 'noauto';
export interface CloudMeta { savedAt: number; maxGw: number; succession: number; play: number }

const KEY = SAVE_NS + 'cloud';
const COL = __BUILD_FLAVOR__ === 'dev' ? 'saves_dev' : 'saves';

function errText(code: string) {
  const m: Record<string, string> = {
    EMAIL_EXISTS: 'that email already has an account. sign in instead.', EMAIL_NOT_FOUND: 'no account with that email.',
    INVALID_PASSWORD: 'wrong password.', INVALID_LOGIN_CREDENTIALS: 'wrong email or password.', USER_DISABLED: 'this account is disabled.',
    INVALID_EMAIL: 'that email address looks wrong.', TOO_MANY_ATTEMPTS_TRY_LATER: 'too many attempts. try again later.',
  };
  const k = Object.keys(m).find(x => code.startsWith(x)); if (k) return m[k];
  if (code.startsWith('WEAK_PASSWORD')) return 'password must be at least 6 characters.';
  return code.toLowerCase().replace(/_/g, ' ');
}

export class Cloud {
  s: Session | null = null; busy = false; last = '';
  constructor() { try { this.s = JSON.parse(localStorage.getItem(KEY) ?? 'null'); } catch { this.s = null; } if (this.s) native.setUser(this.s.uid); }
  get enabled() { return !!CLOUD_CONFIG.apiKey && !!CLOUD_CONFIG.projectId; }
  get signedIn() { return !!this.s; }
  get canPlayGames() { return this.enabled && !!CLOUD_CONFIG.googleClientId && native.hasPlayGames(); }
  get canGoogle() { return this.enabled && !!CLOUD_CONFIG.googleClientId && native.hasGoogle(); }
  persist() { native.setUser(this.s?.uid ?? ''); if (this.s) { localStorage.setItem(KEY, JSON.stringify({ uid: this.s.uid, email: this.s.email, refresh: this.s.refresh, via: this.s.via })); localStorage.removeItem(NOAUTO); } else localStorage.removeItem(KEY); }

  async auth(mode: 'signUp' | 'signInWithPassword', email: string, password: string) {
    const r = await fetch(`https://identitytoolkit.googleapis.com/v1/accounts:${mode}?key=${CLOUD_CONFIG.apiKey}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password, returnSecureToken: true }),
    });
    const j = await r.json();
    if (!r.ok) throw new Error(errText(j?.error?.message ?? 'sign-in failed'));
    this.s = { uid: j.localId, email: j.email, refresh: j.refreshToken, id: j.idToken, exp: Date.now() + (Number(j.expiresIn) - 60) * 1000, via: 'email' };
    this.persist();
  }
  /** exchange a Google ID token (from Credential Manager) for a Firebase session */
  async google(idToken: string) {
    const r = await fetch(`https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key=${CLOUD_CONFIG.apiKey}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ postBody: `id_token=${idToken}&providerId=google.com`, requestUri: 'http://localhost', returnSecureToken: true, returnIdpCredential: true }),
    });
    const j = await r.json();
    if (!r.ok) throw new Error(errText(j?.error?.message ?? 'google sign-in failed'));
    this.s = { uid: j.localId, email: j.email ?? 'google account', refresh: j.refreshToken, id: j.idToken, exp: Date.now() + (Number(j.expiresIn) - 60) * 1000, via: 'google' };
    this.persist();
  }
  /** Play Games server auth code -> Firebase. With link=true the Play Games identity is attached to the signed-in account instead. */
  async playGames(code: string, link = false) {
    const idToken = link ? await this.token() : undefined;
    let last = 'play games sign-in failed';
    for (const pb of [`code=${code}`, `serverAuthCode=${code}`]) {
      const r = await fetch(`https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key=${CLOUD_CONFIG.apiKey}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ postBody: `${pb}&providerId=playgames.google.com`, requestUri: 'http://localhost', returnSecureToken: true, returnIdpCredential: true, ...(idToken ? { idToken } : {}) }),
      });
      const j = await r.json();
      if (r.ok) {
        if (link && this.s) { this.s.id = j.idToken ?? this.s.id; this.s.refresh = j.refreshToken ?? this.s.refresh; this.persist(); return; }
        this.s = { uid: j.localId, email: j.email ?? (j.displayName ? `${j.displayName} (play games)` : 'play games'), refresh: j.refreshToken, id: j.idToken, exp: Date.now() + (Number(j.expiresIn) - 60) * 1000, via: 'play' };
        this.persist(); return;
      }
      last = String(j?.error?.message ?? last);
      if (!/INVALID_IDP_RESPONSE|INVALID_CREDENTIAL_OR_PROVIDER_ID|MISSING_OR_INVALID_NONCE/.test(last)) break; // only retry for a request-format problem
    }
    throw new Error(last.startsWith('FEDERATED_USER_ID_ALREADY_LINKED') ? 'FEDERATED_USER_ID_ALREADY_LINKED' : errText(last));
  }
  async resetPassword(email: string) {
    const r = await fetch(`https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key=${CLOUD_CONFIG.apiKey}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ requestType: 'PASSWORD_RESET', email }),
    });
    if (!r.ok) { const j = await r.json(); throw new Error(errText(j?.error?.message ?? 'failed')); }
  }
  signOut() { this.s = null; this.persist(); localStorage.setItem(NOAUTO, '1'); }

  /**
   * Deletes the cloud save and the Firebase account (Play policy: in-app account deletion).
   * Firebase only deletes accounts that signed in recently; then this throws 'REAUTH' and the UI signs in again first.
   */
  async deleteAccount() {
    if (!this.s) throw new Error('not signed in');
    const tok = await this.token();
    const d = await fetch(this.url(), { method: 'DELETE', headers: { Authorization: `Bearer ${tok}` } });
    if (!d.ok && d.status !== 404) throw new Error(`could not delete the cloud save (${d.status})`);
    const r = await fetch(`https://identitytoolkit.googleapis.com/v1/accounts:delete?key=${CLOUD_CONFIG.apiKey}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ idToken: tok }),
    });
    if (!r.ok) {
      const m = String((await r.json().catch(() => ({})))?.error?.message ?? '');
      if (/CREDENTIAL_TOO_OLD|TOKEN_EXPIRED|INVALID_ID_TOKEN|USER_NOT_FOUND/.test(m) && !m.startsWith('USER_NOT_FOUND')) throw new Error('REAUTH');
      if (!m.startsWith('USER_NOT_FOUND')) throw new Error(errText(m || 'delete failed'));
    }
    localStorage.removeItem(SAVE_NS + 'pglinked');
    this.signOut();
  }
  async token() {
    if (!this.s) throw new Error('not signed in');
    if (this.s.id && (this.s.exp ?? 0) > Date.now()) return this.s.id;
    const r = await fetch(`https://securetoken.googleapis.com/v1/token?key=${CLOUD_CONFIG.apiKey}`, {
      method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: `grant_type=refresh_token&refresh_token=${encodeURIComponent(this.s.refresh)}`,
    });
    const j = await r.json();
    if (!r.ok) { if (String(j?.error?.message).includes('TOKEN')) this.signOut(); throw new Error('session expired. sign in again.'); }
    this.s.id = j.id_token; this.s.refresh = j.refresh_token; this.s.exp = Date.now() + (Number(j.expires_in) - 60) * 1000; this.persist();
    return this.s.id!;
  }
  url() { return `https://firestore.googleapis.com/v1/projects/${CLOUD_CONFIG.projectId}/databases/(default)/documents/${COL}/${this.s!.uid}`; }

  async upload(st: GameState) {
    const tok = await this.token();
    const meta: CloudMeta = { savedAt: Date.now(), maxGw: st.prestige.best, succession: st.prestige.count, play: Math.round(st.stats.play) };
    const body = { fields: {
      data: { stringValue: exportSave(st) }, savedAt: { integerValue: String(meta.savedAt) }, maxGw: { integerValue: String(meta.maxGw) },
      succession: { integerValue: String(meta.succession) }, play: { integerValue: String(meta.play) }, v: { integerValue: String(st.v) },
    } };
    const r = await fetch(this.url(), { method: 'PATCH', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${tok}` }, body: JSON.stringify(body) });
    if (!r.ok) throw new Error(`upload failed (${r.status})`);
    this.last = 'saved ' + new Date(meta.savedAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    return meta;
  }
  /** returns null when there is no cloud save yet */
  async download(): Promise<{ st: GameState; meta: CloudMeta } | null> {
    const tok = await this.token();
    const r = await fetch(this.url(), { headers: { Authorization: `Bearer ${tok}` } });
    if (r.status === 404) return null;
    if (!r.ok) throw new Error(`download failed (${r.status})`);
    const f = (await r.json()).fields ?? {};
    const st = importSave(f.data?.stringValue ?? ''); if (!st) throw new Error('the cloud save is damaged');
    const n = (k: string) => Number(f[k]?.integerValue ?? 0);
    return { st, meta: { savedAt: n('savedAt'), maxGw: n('maxGw'), succession: n('succession'), play: n('play') } };
  }
}
export const cloud = new Cloud();
