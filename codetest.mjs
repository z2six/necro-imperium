import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = '/home/claude/necro/game/dist-prod';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
const log = []; let window_del = 0; let doc = null;
const cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*', 'content-type': 'application/json' };
await ctx.route('https://identitytoolkit.googleapis.com/**', r => { if (r.request().method() === 'OPTIONS') return r.fulfill({ status: 204, headers: cors });
  const body = JSON.parse(r.request().postData()); log.push('auth ' + new URL(r.request().url()).pathname + ' ' + JSON.stringify({ postBody: body.postBody, idToken: body.idToken }));
  if (r.request().url().includes('accounts:delete')) { window_del = (window_del || 0) + 1; return window_del === 1 ? r.fulfill({ status: 400, headers: cors, body: JSON.stringify({ error: { message: 'CREDENTIAL_TOO_OLD_LOGIN_AGAIN' } }) }) : r.fulfill({ status: 200, headers: cors, body: '{}' }); }
  if (body.postBody?.startsWith('code=')) return r.fulfill({ status: 400, headers: cors, body: JSON.stringify({ error: { message: 'INVALID_IDP_RESPONSE : test' } }) });
  r.fulfill({ status: 200, headers: cors, body: JSON.stringify({ localId: 'pg1', displayName: 'Shin', idToken: 'tok', refreshToken: 'ref', expiresIn: '3600' }) }); });
await ctx.route('https://firestore.googleapis.com/**', r => { const m = r.request().method(); if (m === 'OPTIONS') return r.fulfill({ status: 204, headers: cors });
  log.push('firestore ' + m + ' ' + new URL(r.request().url()).pathname);
  if (m === 'PATCH') { doc = JSON.parse(r.request().postData()); return r.fulfill({ status: 200, headers: cors, body: JSON.stringify(doc) }); }
  if (!doc) return r.fulfill({ status: 404, headers: cors, body: '{}' }); r.fulfill({ status: 200, headers: cors, body: JSON.stringify(doc) }); });
await ctx.addInitScript(() => {
  window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => '0.6.0-test', keepAwake() {}, hasGoogle: () => true, googleSignIn() {},
    hasPlayGames: () => true, playGamesCode: (id, inter) => { window.__pgcalls = (window.__pgcalls || 0) + 1; setTimeout(() => window.__onPlayGamesCode('4/abc', ''), 50); },
    hasAds: () => true, adsTest: () => true, adsInit: () => setTimeout(() => { for (const p of ['offline2x','surge','hasten','chest']) window.__onAds({ t: 'ready', p, ok: true }); window.__onAds({ t: 'privacy', required: true }); }, 200), adsShow: (p) => { window.__shown = p; setTimeout(() => window.__onAds({ t: 'done', p, earned: true }), 100); }, adsPrivacyRequired: () => true, adsPrivacy: () => { window.__priv = 1; },
    hasBilling: () => true, billingConnect: (csv) => { window.__skus = csv; setTimeout(() => { window.__onBilling({ t: 'ready', products: csv.split(',').map(s => ({ sku: s, price: '€ 4,99' })) }); window.__onBilling({ t: 'owned', skus: ['ni_theme_moonlit'] }); }, 100); }, billingBuy: (sku) => setTimeout(() => window.__onBilling({ t: 'purchased', sku, item: { sku, token: 'tok-' + sku, orderId: 'GPA.1' } }), 100), billingRestore: () => setTimeout(() => window.__onBilling({ t: 'owned', skus: ['ni_theme_moonlit'] }), 50),
    hasHub: () => true, telemetry: () => true, track: (n, p) => { (window.__ev = window.__ev || []).push(n); }, jsError: () => {}, setUser: (u) => { window.__uid = u; }, fetchConfig: () => setTimeout(() => window.__onConfig(JSON.stringify({ live_config: '{"ad_limits":{"surge":5},"banner":"blood moon weekend"}', events: '[]', min_version_code: '0' })), 50), versionCode: () => 11, notifySchedule: (j) => { window.__notif = JSON.parse(j); }, notifyCancel: () => {}, notifyAllowed: () => true, notifyRequest: () => {}, verifyPurchases: () => true, hubPost: (path, json, id) => { (window.__posts = window.__posts || []).push(path); setTimeout(() => window.__onHubPost(id, 200, path.includes('voided') ? JSON.stringify({ ok: true, voided: [] }) : JSON.stringify({ ok: true, state: 'purchased' })), 30); }, hubSend: (j) => { window.__hub = JSON.parse(j); setTimeout(() => window.onHubReport(true, '42'), 50); } };
});
await ctx.addInitScript(() => {
  const N = window.NecroNative; N.installId = () => 'inst-1'; N.crashKeys = (j) => { window.__keys = j; }; N.billingAck = (t) => { (window.__acks = window.__acks || []).push(t); };
  N.hubPost = (path, json, id) => { const b = JSON.parse(json); (window.__posts = window.__posts || []).push(path + ' ' + (b.code ?? '') + ' ' + (b.install_id ?? ''));
    let code = 200, body;
    if (path.includes('codes')) { const k = b.code; body = k === 'ABCD-EFGH-JKLM' ? { ok: true, reward: 'shards_40', already_redeemed: !!window.__red } : k === 'WXYZ-WXYZ-WXYZ' ? { ok: true, reward: 'premium_30d' } : (code = 404, { ok: false, error: 'invalid_code' }); if (k === 'ABCD-EFGH-JKLM') window.__red = 1; }
    else if (path.includes('voided')) body = { ok: true, voided: [] }; else body = { ok: true, state: 'purchased' };
    setTimeout(() => window.__onHubPost(id, code, JSON.stringify(body)), 30); };
  const conn = N.billingConnect; N.billingConnect = (csv) => { conn(csv); setTimeout(() => window.__onBilling({ t: 'owned', skus: ['ni_theme_moonlit'], items: [{ sku: 'ni_theme_moonlit', token: 'tokM', orderId: 'GPA.9', acked: false }] }), 600); };
});
const p = await ctx.newPage(); p.on('pageerror', e => log.push('PAGEERROR ' + e.message));
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(4000);
const shards0 = await p.evaluate(() => JSON.parse(JSON.parse(localStorage.getItem('necro.prod.save') || '{"body":"{}"}').body).res?.shards ?? -1);
const redeem = async (code) => { await p.evaluate(() => window.__ui?.settings?.()); await p.evaluate(() => document.querySelector('[data-a="settings"]')); };
// open menu → redeem
await p.evaluate(() => { const b = document.querySelector('[data-a="menu"], #menu, button.menu'); b?.click(); });
await p.waitForTimeout(500);
for (const code of ['abcd efgh-jklm', 'ABCDEFGHJKLM', 'wxyz-wxyz-wxyz', 'nope-nope-nope']) {
  await p.evaluate(() => document.querySelector('[data-a="settings"]')?.click()); await p.waitForTimeout(300);
  await p.evaluate(() => document.querySelector('[data-a="redeem"]')?.click()); await p.waitForTimeout(300);
  await p.fill('#giftcode', code); await p.evaluate(() => document.querySelector('[data-a="redeemsend"]')?.click()); await p.waitForTimeout(600);
  const note = await p.evaluate(() => document.getElementById('giftnote')?.textContent ?? '(closed) ' + ([...document.querySelectorAll('.toast, #toast, .toasts *')].map(x => x.textContent).join(' | ')));
  log.push(`redeem "${code}" → ${note}`);
  await p.evaluate(() => document.querySelector('[data-a="close"]')?.click()); await p.waitForTimeout(300);
}
await p.waitForTimeout(800);
log.push('posts ' + JSON.stringify(await p.evaluate(() => window.__posts)));
log.push('acks ' + JSON.stringify(await p.evaluate(() => window.__acks)) + ' keys ' + await p.evaluate(() => window.__keys));
log.push('events ' + JSON.stringify(await p.evaluate(() => window.__ev)));
console.log(log.filter(l => !l.startsWith('auth') && !l.startsWith('firestore')).join('\n')); await b.close();
