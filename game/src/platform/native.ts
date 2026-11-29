// Thin bridge to the Android shell (MainActivity exposes `NecroNative`). Everything degrades gracefully in a browser.
interface NativeBridge { vibrate(ms: number): void; flavor(): string; version(): string; keepAwake(on: boolean): void; hasGoogle?(): boolean; googleSignIn?(clientId: string): void;
  hasPlayGames?(): boolean; playGamesCode?(clientId: string, interactive: boolean): void; hasHub?(): boolean; hubSend?(json: string): void;
  hasAds?(): boolean; adsTest?(): boolean; adsInit?(): void; adsShow?(p: string): void; adsPrivacyRequired?(): boolean; adsPrivacy?(): void;
  openUrl?(u: string): void; openStore?(): void;
  telemetry?(): boolean; track?(n: string, p: string): void; jsError?(m: string, s: string): void; setUser?(u: string): void; fetchConfig?(): void; versionCode?(): number;
  notifyAllowed?(): boolean; notifyRequest?(): void; notifySchedule?(j: string): void; notifyCancel?(): void;
  verifyPurchases?(): boolean; hubPost?(path: string, json: string, id: string): void;
  hasBilling?(): boolean; billingConnect?(csv: string): void; billingBuy?(sku: string): void; billingRestore?(): void; billingAck?(token: string): void;
  installId?(): string; crashKeys?(json: string): void }
const N: NativeBridge | undefined = (window as any).NecroNative;
export const native = {
  present: !!N,
  vibrate(ms: number) { try { N ? N.vibrate(ms) : navigator.vibrate?.(ms); } catch { /* ignore */ } },
  version() { try { return N ? N.version() : 'web'; } catch { return 'web'; } },
  keepAwake(on: boolean) { try { N?.keepAwake(on); } catch { /* ignore */ } },
  hasGoogle() { try { return !!N?.hasGoogle?.(); } catch { return false; } },
  /** opens the Android account picker; resolves with a Google ID token */
  googleSignIn(clientId: string): Promise<string> {
    return new Promise((res, rej) => {
      (window as any).__onGoogleToken = (tok: string | null, err: string | null) => { (window as any).__onGoogleToken = null; tok ? res(tok) : rej(new Error(err || 'google sign-in cancelled')); };
      try { N!.googleSignIn!(clientId); } catch (e) { rej(e); }
    });
  },
  hasPlayGames() { try { return !!N?.hasPlayGames?.(); } catch { return false; } },
  /** Play Games sign-in (silent unless interactive); resolves with a one-time server auth code */
  playGamesCode(clientId: string, interactive: boolean): Promise<string> {
    return new Promise((res, rej) => {
      (window as any).__onPlayGamesCode = (code: string, err: string) => { (window as any).__onPlayGamesCode = null; code ? res(code) : rej(new Error(err || 'play games sign-in failed')); };
      try { N!.playGamesCode!(clientId, interactive); } catch (e) { rej(e); }
    });
  },
  /** external link (privacy policy, mail) in the phone's browser / mail app */
  openUrl(u: string) { try { if (N?.openUrl) N.openUrl(u); else window.open(u, '_blank', 'noopener'); } catch { /* ignore */ } },
  openStore() { try { N?.openStore?.(); } catch { /* ignore */ } },
  telemetry() { try { return !!N?.telemetry?.(); } catch { return false; } },
  track(name: string, params: object) { try { N?.track?.(name, JSON.stringify(params)); } catch { /* ignore */ } },
  jsError(msg: string, stack: string) { try { N?.jsError?.(msg, stack); } catch { /* ignore */ } },
  setUser(uid: string) { try { N?.setUser?.(uid); } catch { /* ignore */ } },
  fetchConfig(): Promise<any> {
    return new Promise(res => {
      if (!N?.fetchConfig) return res({});
      const t = setTimeout(() => res({}), 8000);
      (window as any).__onConfig = (j: string) => { clearTimeout(t); try { res(JSON.parse(j)); } catch { res({}); } };
      try { N.fetchConfig(); } catch { res({}); }
    });
  },
  versionCode() { try { return N?.versionCode?.() ?? 0; } catch { return 0; } },
  notify: {
    available() { return !!N?.notifySchedule; },
    allowed() { try { return !!N?.notifyAllowed?.(); } catch { return false; } },
    request() { try { N?.notifyRequest?.(); } catch { /* ignore */ } },
    schedule(list: { id: number; inSec: number; title: string; body: string }[]) { try { N?.notifySchedule?.(JSON.stringify(list)); } catch { /* ignore */ } },
    cancel() { try { N?.notifyCancel?.(); } catch { /* ignore */ } },
  },
  verifyPurchases() { try { return !!N?.verifyPurchases?.(); } catch { return false; } },
  /** POST to api.z2six.dev (native, no CORS). Resolves {code, body}; code 0 = network error */
  hubPost(path: string, body: object): Promise<{ code: number; body: any }> {
    return new Promise(res => {
      const id = Math.random().toString(36).slice(2), W = window as any;
      W.__hubWait = W.__hubWait ?? {}; W.__hubWait[id] = res;
      W.__onHubPost = W.__onHubPost ?? ((rid: string, code: number, txt: string) => { const f = W.__hubWait[rid]; delete W.__hubWait[rid]; let b: any = null; try { b = JSON.parse(txt); } catch { /* not json */ } f?.({ code, body: b }); });
      try { N!.hubPost!(path, JSON.stringify(body), id); } catch { delete W.__hubWait[id]; res({ code: 0, body: null }); }
    });
  },
  hasAds() { try { return !!N?.hasAds?.(); } catch { return false; } },
  ads: {
    init() { try { N?.adsInit?.(); } catch { /* ignore */ } },
    show(p: string) { N!.adsShow!(p); },
    test() { try { return !!N?.adsTest?.(); } catch { return false; } },
    privacyRequired() { try { return !!N?.adsPrivacyRequired?.(); } catch { return false; } },
    privacy() { try { N?.adsPrivacy?.(); } catch { /* ignore */ } },
  },
  hasBilling() { try { return !!N?.hasBilling?.(); } catch { return false; } },
  billing: {
    connect(skus: string[]) { try { N?.billingConnect?.(skus.join(',')); } catch { /* ignore */ } },
    buy(sku: string) { N!.billingBuy!(sku); },
    restore() { try { N?.billingRestore?.(); } catch { /* ignore */ } },
    /** acknowledge after the backend confirmed the purchase (fail closed: unconfirmed purchases are never acknowledged) */
    ack(token: string) { try { if (token) N?.billingAck?.(token); } catch { /* ignore */ } },
  },
  installId() { try { return N?.installId?.() ?? ''; } catch { return ''; } },
  crashKeys(keys: Record<string, string | number>) { try { N?.crashKeys?.(JSON.stringify(keys)); } catch { /* ignore */ } },
  hasHub() { try { return !!N?.hasHub?.(); } catch { return false; } },
  /** feedback / bug report to the studio hub (sent natively: the hub has no CORS) */
  hubSend(payload: object): Promise<{ ok: boolean; v: string }> {
    return new Promise((res) => {
      (window as any).onHubReport = (ok: boolean, v: string) => { (window as any).onHubReport = null; res({ ok, v }); };
      try { N!.hubSend!(JSON.stringify(payload)); } catch { res({ ok: false, v: 'unavailable' }); }
    });
  },
};
