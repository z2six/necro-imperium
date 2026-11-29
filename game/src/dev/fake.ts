// DEV ONLY. Simulated store and rewarded ads so every monetization path can be tested without money or an ad network.
// This file is only reachable through the dynamic import guarded by __DEV_TOOLS__ and is absent from production builds.
import { AdPlacement } from '../core/content';
import { BillingProvider, AdProvider } from '../platform/monetization';

function sheet(html: string, buttons: [string, string][]): Promise<string> {
  return new Promise(res => {
    const d = document.createElement('div'); d.className = 'devsheet';
    d.innerHTML = `<div class="devcard"><div class="devtag">DEV · SIMULATED</div>${html}<div class="devbtns">${buttons.map(([k, l]) => `<button data-k="${k}">${l}</button>`).join('')}</div></div>`;
    d.addEventListener('click', e => { const k = (e.target as HTMLElement).dataset.k; if (k) { d.remove(); res(k); } });
    document.body.appendChild(d);
  });
}

export class FakeBilling implements BillingProvider {
  readonly name = 'DEV fake billing';
  owned_: string[] = [];
  available() { return true; }
  price(sku: string) { return sku ? 'test' : null; }
  async purchase(sku: string) {
    const k = await sheet(`<h3>test purchase</h3><p>sku <b>${sku}</b></p><p>no money is charged. this only exists in dev builds.</p>`,
      [['ok', 'simulate success'], ['cancel', 'simulate cancel'], ['unavailable', 'simulate store down']]);
    if (k === 'ok') this.owned_.push(sku);
    return k as 'ok' | 'cancel' | 'unavailable';
  }
  async owned() { return this.owned_; }
}

export class FakeAds implements AdProvider {
  readonly name = 'DEV fake rewarded ads';
  fill = true;
  ready() { return this.fill; }
  async show(p: AdPlacement) {
    const k = await sheet(`<h3>test rewarded video</h3><p>placement <b>${p}</b></p><p>a real ad network would play a video here.</p>`,
      [['done', 'watched to end'], ['skip', 'closed early']]);
    return k === 'done';
  }
}
