import { AdPlacement } from '../core/content';
import type { PurchaseItem, Verdict } from './verify';

export type PurchaseResult = 'ok' | 'cancel' | 'unavailable' | 'pending' | 'taken' | 'refused';
/** Store abstraction. Production wires Google Play Billing here once the Play Console products exist. */
export interface BillingProvider {
  readonly name: string;
  available(): boolean;
  price(sku: string): string | null;
  purchase(sku: string): Promise<PurchaseResult>;
  owned(): Promise<string[]>;
}
/** Rewarded video abstraction. Ads are always optional and never interstitial. */
export interface AdProvider {
  readonly name: string;
  ready(p: AdPlacement): boolean;
  show(p: AdPlacement): Promise<boolean>;
}

/** Production default until Play Billing is configured: honest "not available yet". Never fakes a purchase. */
export class PendingPlayBilling implements BillingProvider {
  readonly name = 'google play billing (not connected)';
  available() { return false; }
  price() { return null; }
  async purchase() { return 'unavailable' as const; }
  async owned() { return []; }
}
/** Production default until an ad network is configured: no ads at all. */
export class NoAds implements AdProvider {
  readonly name = 'none';
  ready() { return false; }
  async show() { return false; }
}

/**
 * Google Play Billing through the Android shell (store build only). All products are one-time and non-consumable;
 * the shell acknowledges them. Owned products are reported on every start and on "restore purchases",
 * and onOwned grants anything the save is missing (new device, reinstall, pending payment that cleared).
 */
export class PlayBilling implements BillingProvider {
  readonly name = 'google play billing';
  private prices = new Map<string, string>(); private ready = false; private waiting: ((r: PurchaseResult) => void) | null = null;
  private ownedSet = new Set<string>(); private ownedWaiters: ((s: string[]) => void)[] = [];
  constructor(private bridge: { connect(s: string[]): void; buy(s: string): void; restore(): void }, skus: string[], private onOwned: (items: PurchaseItem[]) => void | Promise<void>, private onEvent: (msg: string) => void, private check: (it: PurchaseItem) => Promise<Verdict> = async () => 'ok') {
    (window as any).__onBilling = (e: any) => this.event(e);
    bridge.connect(skus);
  }
  private event(e: any) {
    if (e.t === 'ready') { this.ready = true; for (const p of e.products ?? []) if (p.price) this.prices.set(p.sku, p.price); this.onEvent('ready'); }
    else if (e.t === 'unavailable') { this.ready = false; this.onEvent('unavailable'); this.ownedWaiters.splice(0).forEach(f => f([...this.ownedSet])); }
    else if (e.t === 'owned') {
      const items: PurchaseItem[] = e.items ?? (e.skus ?? []).map((sku: string) => ({ sku, token: '', orderId: '' }));
      for (const it of items) this.ownedSet.add(it.sku);
      Promise.resolve(this.onOwned(items)).finally(() => this.ownedWaiters.splice(0).forEach(f => f(items.map(i => i.sku))));
    }
    else if (e.t === 'purchased') {
      const it: PurchaseItem = e.item ?? { sku: e.sku, token: '', orderId: '' };
      this.check(it).then(v => {
        if (v === 'ok') { this.ownedSet.add(it.sku); Promise.resolve(this.onOwned([it])).finally(() => this.done('ok')); }
        else this.done(v === 'pending' || v === 'retry' ? 'pending' : v === 'taken' ? 'taken' : 'refused');
      });
    }
    else if (e.t === 'pending') this.done('pending');
    else if (e.t === 'result') this.done(e.code === 'cancel' ? 'cancel' : 'unavailable');
  }
  private done(r: PurchaseResult) { const w = this.waiting; this.waiting = null; w?.(r); }
  available() { return this.ready; }
  price(sku: string) { return this.prices.get(sku) ?? null; }
  purchase(sku: string): Promise<any> {
    if (!this.ready || !this.prices.has(sku)) return Promise.resolve('unavailable');
    this.done('cancel');
    return new Promise(res => { this.waiting = res; this.bridge.buy(sku); });
  }
  owned() { return new Promise<string[]>(res => { this.ownedWaiters.push(res); this.bridge.restore(); setTimeout(() => res([...this.ownedSet]), 8000); }); }
}

/** AdMob rewarded videos through the Android shell; consent (UMP) is handled natively before anything loads. */
export class AdMobAds implements AdProvider {
  readonly name: string;
  private readySet = new Set<string>(); private waiting = new Map<string, (ok: boolean) => void>();
  privacyRequired = false;
  constructor(private bridge: { init(): void; show(p: string): void }, test: boolean, private onChange: () => void) {
    this.name = test ? 'admob (test ads)' : 'admob';
    (window as any).__onAds = (e: any) => this.event(e);
    bridge.init();
  }
  private event(e: any) {
    if (e.t === 'ready') { if (e.ok) this.readySet.add(e.p); else this.readySet.delete(e.p); this.onChange(); }
    else if (e.t === 'done') { const w = this.waiting.get(e.p); this.waiting.delete(e.p); w?.(!!e.earned); }
    else if (e.t === 'privacy') { this.privacyRequired = !!e.required; this.onChange(); }
  }
  ready(p: AdPlacement) { return this.readySet.has(p); }
  show(p: AdPlacement) {
    if (!this.readySet.has(p)) return Promise.resolve(false);
    this.waiting.get(p)?.(false);
    return new Promise<boolean>(res => { this.waiting.set(p, res); this.bridge.show(p); });
  }
}

export const providers: { billing: BillingProvider; ads: AdProvider } = { billing: new PendingPlayBilling(), ads: new NoAds() };
