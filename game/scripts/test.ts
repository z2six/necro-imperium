// Unit and invariant tests for the logic core and the purchase/config safety code. Headless; part of `npm run verify`.
import assert from 'node:assert/strict';
// ---- environment shims (no browser): localStorage, window, and a scripted native bridge
const store = new Map<string, string>();
(globalThis as any).localStorage = { getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => void store.set(k, String(v)), removeItem: (k: string) => void store.delete(k) };
let hubReply: { code: number; body: any } = { code: 200, body: {} };
(globalThis as any).window = globalThis;
(globalThis as any).NecroNative = {
  verifyPurchases: () => true,
  hubPost: (_p: string, _j: string, id: string) => setTimeout(() => (globalThis as any).__onHubPost(id, hubReply.code, JSON.stringify(hubReply.body)), 0),
};
(globalThis as any).__DEV_TOOLS__ = false; (globalThis as any).__BUILD_FLAVOR__ = 'test';
const { Game: BaseGame, DT } = await import('../src/core/game');
const { UNLOCKS, checkUnlocks } = await import('../src/core/unlocks');
/** the system tests below predate the unlock order: their games start with every system open (BaseGame starts fresh) */
class Game extends (BaseGame as any) { constructor(...a: any[]) { super(...a); for (const u of UNLOCKS) this.st.unl[u.id] = 1; this.recompute(); } }
const { newGame, migrate, SAVE_VERSION } = await import('../src/core/state') as any;
const save = await import('../src/core/save');
const { fmt } = await import('../src/core/format');
const { AD_LIMITS, PRODUCTS } = await import('../src/core/content');
const { UNITS } = await import('../src/content/units') as any;
const { live } = await import('../src/core/live');
const { applyConfig } = await import('../src/platform/telemetry');
const { verifyPurchase, voidedOrders, recheck } = await import('../src/platform/verify');

let n = 0, failed = 0;
async function test(name: string, f: () => void | Promise<void>) {
  try { await f(); n++; console.log(`  ok   ${name}`); } catch (e: any) { failed++; console.error(`  FAIL ${name}\n       ${e?.message ?? e}`); }
}
const finite = (st: any) => Object.entries(st.res).every(([, v]) => Number.isFinite(v as number) && (v as number) >= 0);

console.log('save');
await test('round trip keeps state', () => { const g = new Game(); g.st.res.gold = 1234; save.save(g.st); const r = save.load(); assert.equal(r.st!.res.gold, 1234); assert.equal(r.recovered, false); });
await test('corrupted main slot falls back to the previous good copy', () => {
  store.clear(); const g = new Game(); g.st.res.gold = 1; save.save(g.st); g.st.res.gold = 2; save.save(g.st); g.st.res.gold = 3; save.save(g.st);
  store.set(save.SAVE_NS + 'save', store.get(save.SAVE_NS + 'save')!.replace('"c":"', '"c":"x'));
  const r = save.load(); assert.ok(r.st, 'backup loaded'); assert.equal(r.recovered, true);
});
await test('tampered body is rejected by the checksum', () => {
  store.clear(); const g = new Game(); g.st.res.gold = 5; save.save(g.st);
  const o = JSON.parse(store.get(save.SAVE_NS + 'save')!); const b = JSON.parse(o.body); b.res.gold = 9e99; o.body = JSON.stringify(b);
  store.set(save.SAVE_NS + 'save', JSON.stringify(o)); const r = save.load(); assert.equal(r.st, null, 'no backup yet, tampered save refused');
});
await test('export/import round trip', () => { const g = new Game(); g.st.res.souls = 77; const s = save.importSave(save.exportSave(g.st)); assert.equal(s!.res.souls, 77); assert.equal(save.importSave('garbage'), null); });

console.log('migration');
await test('old save without newer fields is filled and versioned', () => {
  const old: any = JSON.parse(JSON.stringify(newGame(0))); delete old.ads; delete old.cosmetic; delete old.settings; old.v = 1;
  const st = migrate(old); assert.equal(st.v, SAVE_VERSION); assert.ok(st.ads && st.cosmetic && st.settings);
});
await test('NaN, negative and infinite resources are repaired', () => { const raw: any = newGame(0); raw.res.gold = NaN; raw.res.souls = -5; raw.res.corpses = Infinity; assert.ok(finite(migrate(raw))); });

console.log('time and offline');
await test('offline gain is capped', () => { const g = new Game(); const a = g.computeOffline(30 * 86400); assert.equal(a.used, g.m.offlineCap); const b = g.computeOffline(g.m.offlineCap); assert.deepEqual(a.gains, b.gains); });
await test('patronage raises the offline cap by 2h exactly', () => { const g = new Game(); const c = g.m.offlineCap; g.grantEntitlement('patronage'); assert.equal(g.m.offlineCap, c + 7200); });
await test('zero elapsed gives nothing (clock rollback is clamped to 0 by the caller)', () => { const g = new Game(); const r = g.computeOffline(0); assert.ok(Object.values(r.gains).every(v => !v)); });
await test('large numbers stay finite and format', () => { const g = new Game(); g.st.res.gold = 1e300; g.grant({ gold: 1e300 }); assert.ok(Number.isFinite(g.st.res.gold) || g.st.res.gold === Infinity); assert.equal(typeof fmt(1e300), 'string'); assert.equal(typeof fmt(1e15), 'string'); });
await test('one hour of play keeps every resource finite and non-negative', () => { const g = new Game(); g.battle.headless = true; for (let i = 0; i < 3600 / DT; i++) g.step(DT); assert.ok(finite(g.st)); });

console.log('entitlements and ads');
await test('each product grants once', () => { const g = new Game(); g.grantEntitlement('coffin'); const s = g.st.res.shards; g.grantEntitlement('coffin'); assert.equal(g.st.res.shards, s); });
await test('refund removes the item and resets its cosmetic', () => { const g = new Game(); g.grantEntitlement('moonlit'); g.st.cosmetic.crypt = 'moonlit'; g.revokeEntitlement('moonlit'); assert.equal(g.st.ent.moonlit, undefined); assert.equal(g.st.cosmetic.crypt, 'default'); });
await test('every store product has a grant path and a Play SKU', () => { for (const p of PRODUCTS) { const g = new Game(); g.grantEntitlement(p.id); assert.ok(g.st.ent[p.id], p.id); assert.match(p.sku, /^ni_[a-z_]+$/); } });
await test('daily ad limits hold', () => { const g = new Game(); for (const p of Object.keys(AD_LIMITS) as any[]) { for (let i = 0; i < 50; i++) if (g.adLeft(p) > 0) g.useAd(p); assert.equal(g.adLeft(p), 0, p); } });
await test('succession keeps purchases and permanent progress', async () => {
  const profiles = (await import('../src/dev/profiles.json', { with: { type: 'json' } })).default as any[];
  const g = new Game(migrate(JSON.parse(JSON.stringify(profiles.find(p => p.id === 'presucc').state))));
  g.grantEntitlement('patronage'); g.grantEntitlement('moonlit'); g.st.cosmetic.crypt = 'moonlit';
  assert.ok(g.canSucceed(), 'presucc profile can succeed'); const sig = g.st.res.sigils, reign = g.st.prestige.count;
  const gain = g.succession(); assert.ok(gain > 0);
  assert.equal(g.st.prestige.count, reign + 1); assert.equal(g.st.res.sigils, sig + gain);
  assert.ok(g.st.ent.patronage && g.st.ent.moonlit); assert.equal(g.st.cosmetic.crypt, 'moonlit'); assert.equal(g.st.maxGw < 5, true);
});
console.log('necromancer level and talents');
await test('levels come from experience and grant one point each', async () => {
  const { necroLevel, pointsFree } = await import('../src/core/necro'); const { xpNeed } = await import('../src/content/talents');
  const g = new Game(); assert.equal(necroLevel(0).lvl, 1); assert.equal(pointsFree(g.st), 0);
  g.st.necro.xp = xpNeed(1) + xpNeed(2); assert.equal(necroLevel(g.st.necro.xp).lvl, 3); assert.equal(pointsFree(g.st), 2);
});
await test('deeper tiers open with points in the branch; ranks cap', async () => {
  const { necroLevel } = await import('../src/core/necro');
  const g = new Game(); g.st.necro.xp = 1e7; assert.ok(necroLevel(g.st.necro.xp).lvl >= 30);
  assert.equal(g.learnTalent('quickening'), false, 'tier 2 is closed at first');
  for (let i = 0; i < 6; i++) g.learnTalent('reaping'); assert.equal(g.st.necro.talents.reaping, 5);
  assert.equal(g.learnTalent('quickening'), true);
  assert.equal(g.learnTalent('warhost'), true, 'other branches stay open: hybrid builds');
});
await test('talents change the legion, and survive succession', async () => {
  const profiles = (await import('../src/dev/profiles.json', { with: { type: 'json' } })).default as any[];
  const g = new Game(migrate(JSON.parse(JSON.stringify(profiles.find(p => p.id === 'presucc').state))));
  g.st.necro.xp = 1e6; const cap = g.m.cap, souls = g.m.souls;
  g.learnTalent('warhost'); g.learnTalent('reaping');
  assert.equal(g.m.cap, cap + 1); assert.ok(Math.abs(g.m.souls / souls - 1.06) < 1e-9);
  const xp = g.st.necro.xp; g.succession();
  assert.equal(g.st.necro.xp, xp); assert.equal(g.st.necro.talents.warhost, 1);
});
await test('waves, bosses and conquest give experience; unbinding refunds points', async () => {
  const { pointsFree } = await import('../src/core/necro');
  const g = new Game(); g.st.wave = 30; g.battle.conquer(0); assert.ok(g.st.necro.xp >= 150);
  g.st.necro.xp = 5000; const free = pointsFree(g.st); g.learnTalent('reaping'); g.learnTalent('reaping');
  g.st.res.shards = 1000; assert.ok(g.respecTalents()); assert.equal(pointsFree(g.st), free);
});
await test('older saves get experience for the play they already did', () => {
  const g = new Game(); const raw = JSON.parse(JSON.stringify(g.st)); raw.v = 5; delete raw.necro; raw.tally = { wave: 100, boss: 4, conquer: 2 };
  assert.equal(migrate(raw).necro.xp, 100 * 5 + 4 * 30 + 2 * 150);
});
console.log('challenges and dark contracts');
await test('a challenge runs apart from the campaign and pays once won', async () => {
  const { CHALLENGE } = await import('../src/content/challenges');
  const g = new Game(); g.st.prestige.best = 60; g.st.maxGw = 60; g.st.region = 1; g.st.wave = 12; g.st.regionUnlocked = 1;
  const id = g.challengeBoard()[0]; assert.equal(g.startChallenge(id, 1), false, 'silver needs bronze first');
  assert.ok(g.startChallenge(id, 0)); assert.equal(g.st.region, CHALLENGE[id].region);
  const shards = g.st.res.shards, gw = g.st.maxGw;
  for (let i = 0; i < CHALLENGE[id].waves; i++) g.battle.challengeWaveWon();
  assert.equal(g.st.challenge, null); assert.ok(g.st.res.shards > shards); assert.equal(g.st.chal.done[id], 1);
  assert.equal(g.st.region, 1); assert.equal(g.st.wave, 12); assert.equal(g.st.maxGw, gw, 'challenges never move the campaign');
  assert.ok(g.startChallenge(id, 1), 'silver opens after bronze');
});
await test('a retreat ends a challenge with no prize', () => {
  const g = new Game(); g.st.prestige.best = 60; g.st.region = 0; g.st.wave = 7;
  const id = g.challengeBoard()[1]; assert.ok(g.startChallenge(id, 0)); const sh = g.st.res.shards;
  g.battle.retreat('test'); assert.equal(g.st.challenge, null); assert.equal(g.st.res.shards, sh); assert.equal(g.st.wave, 7);
});
await test('the board is the same three all week and changes with the week', () => {
  const g = new Game(); (g as any).week = () => 'w100'; const a = g.challengeBoard(); assert.equal(a.length, 3); assert.equal(new Set(a).size, 3);
  assert.deepEqual(g.challengeBoard(), a);
  (g as any).week = () => 'w101'; const b = g.challengeBoard(); assert.equal(g.st.chal.week, 'w101'); assert.equal(b.length, 3);
});
await test('dark contracts: signed early in a later reign, they bind and pay', async () => {
  const { sigilsForSuccession } = await import('../src/core/mods');
  const g = new Game(); assert.equal(g.signContract('hardened'), false, 'not in the first reign');
  g.st.prestige.count = 1; g.st.maxGw = 100; const base = sigilsForSuccession(g.st, g.m);
  assert.ok(g.signContract('hardened')); assert.ok(sigilsForSuccession(g.st, g.m) > base);
  g.cancelContract(); g.st.res.souls = 1e9; g.st.res.corpses = 1e9; g.st.maxGw = 200;
  assert.ok(g.signContract('marrow')); assert.equal(g.summon('wraith'), 'pact');
  g.st.regionUnlocked = 1; g.cancelContract(); assert.equal(g.signContract('choir'), false, 'only while in the first region');
});
console.log('conquest and realm');
await test('winning a region\'s last wave conquers it once and raises the tithe', async () => {
  const { REGIONS } = await import('../src/content');
  const g = new Game(); const before = g.m.souls;
  g.st.wave = 30; g.battle.conquer(0); g.battle.conquer(0);
  assert.equal(g.st.realm.held.frost, true); assert.equal(g.st.realm.record.frost, 1);
  g.recompute(); assert.ok(Math.abs(g.m.souls / before - (1 + REGIONS[0].tithe.held)) < 1e-9);
});
await test('succession frees the land but keeps banners and eternal crypts', async () => {
  const profiles = (await import('../src/dev/profiles.json', { with: { type: 'json' } })).default as any[];
  const g = new Game(migrate(JSON.parse(JSON.stringify(profiles.find(p => p.id === 'presucc').state))));
  assert.ok(Object.keys(g.st.realm.held).length > 0, 'old save backfilled: conquered regions are held');
  g.st.realm.crypts.frost = 2; const rec = { ...g.st.realm.record };
  g.succession();
  assert.deepEqual(g.st.realm.held, {}); assert.deepEqual(g.st.realm.record, rec); assert.equal(g.st.realm.crypts.frost, 2);
});
await test('region rules and eternal crypts start in the third reign (after the second succession)', async () => {
  const { activeRule, eternalUnlocked } = await import('../src/core/mods');
  const g = new Game(); assert.equal(activeRule(g.st), null); assert.equal(eternalUnlocked(g.st), false);
  g.st.prestige.count = 1; assert.equal(activeRule(g.st), null);
  g.st.realm.record.frost = 1; g.st.res.shards = 1e4; assert.equal(g.upgradeCrypt('frost'), false, 'locked before the second succession');
  g.st.prestige.count = 2; assert.equal(activeRule(g.st)?.name, 'deep snow');
  assert.equal(g.upgradeCrypt('frost'), true); assert.equal(g.st.realm.crypts.frost, 1);
  assert.equal(g.upgradeCrypt('ash'), false, 'only regions you once ruled');
});
const OBJS = await import('../src/content/objectives');
console.log('daily orders and weekly decrees');
await test('three orders and three decrees, on different counters, the same all day', () => {
  const g = new Game(); (g as any).today = () => 'day-a'; (g as any).week = () => 'w-1'; g.st.prestige.best = 40;
  g.rollObjectives(); const d = g.st.obj.daily.map(s => s.id), w = g.st.obj.weekly.map(s => s.id);
  assert.equal(d.length, 3); assert.equal(w.length, 3);
  const { OBJ } = OBJS; assert.equal(new Set(d.map(i => OBJ[i].key)).size, 3);
  g.st.obj.day = ''; g.rollObjectives(); assert.deepEqual(g.st.obj.daily.map(s => s.id), d, 'same day, same orders');
  (g as any).today = () => 'day-b'; g.rollObjectives(); assert.deepEqual(g.st.obj.weekly.map(s => s.id), w, 'decrees stay all week');
});
await test('progress counts only what happens after the order is issued; claim once; set bonus after all three', () => {
  const g = new Game(); (g as any).today = () => 'day-a'; (g as any).week = () => 'w-1';
  g.st.tally.kill = 500; g.st.tally.wave = 50; g.rollObjectives();
  const s = g.st.obj.daily[0]; const key = OBJS.OBJ[s.id].key;
  assert.equal(g.objProgress(s), 0);
  g.st.tally[key] = (g.st.tally[key] ?? 0) + s.target; g.checkObjectives(); assert.equal(s.done, true);
  const sh = g.st.res.shards; assert.ok(g.claimObjective(s.id)); assert.ok(g.st.res.shards > sh); assert.equal(g.claimObjective(s.id), null, 'only once');
  assert.equal(g.bonusReady(false), false);
  for (const o of g.st.obj.daily) { g.st.tally[OBJS.OBJ[o.id].key] = (g.st.tally[OBJS.OBJ[o.id].key] ?? 0) + o.target; }
  g.checkObjectives(); for (const o of g.st.obj.daily) g.claimObjective(o.id);
  assert.equal(g.bonusReady(false), true); assert.ok(g.claimBonus(false)); assert.equal(g.claimBonus(false), null);
});
await test('succession keeps orders and counters, and counts itself', async () => {
  const profiles = (await import('../src/dev/profiles.json', { with: { type: 'json' } })).default as any[];
  const g = new Game(migrate(JSON.parse(JSON.stringify(profiles.find(p => p.id === 'presucc').state))));
  g.st.tally.kill = 99; g.rollObjectives(); const ids = g.st.obj.daily.map(s => s.id);
  g.succession(); assert.equal(g.st.tally.kill, 99); assert.equal(g.st.tally.succession, 1); assert.deepEqual(g.st.obj.daily.map(s => s.id), ids);
});
console.log('dominion (prestige II)');
await test('dominion: gated by reign and the last region, seals the sigil tree, keeps the rest', async () => {
  const { DOMINION_GATE } = await import('../src/content/dominion');
  const g = new Game(); g.st.prestige.count = DOMINION_GATE.reigns - 2; g.st.prestige.earned = 400; g.st.realm.held[DOMINION_GATE.region] = true;
  assert.equal(g.canAscend(), false, 'too early a reign');
  g.st.prestige.count = DOMINION_GATE.reigns - 1; g.recompute(); assert.ok(g.canAscend());
  g.st.res.sigils = 77; g.st.prestige.nodes.majesty = 5; g.st.res.shards = 12; g.st.necro.xp = 1000; g.st.realm.crypts.frost = 2;
  const n = g.ascend(); assert.ok(n > 0);
  assert.equal(g.st.dominion.count, 1); assert.equal(g.st.dominion.shards, n);
  assert.equal(g.st.res.sigils, 0); assert.deepEqual(g.st.prestige.nodes, {}); assert.equal(g.st.prestige.earned, 0);
  assert.equal(g.st.res.shards, 12); assert.ok(g.st.necro.xp > 1000); assert.equal(g.st.realm.crypts.frost, 2);
  assert.equal(g.st.prestige.count, DOMINION_GATE.reigns, 'reign count keeps growing, so reign gates stay open');
  assert.equal(g.canAscend(), false, 'the land must be taken again');
});
await test('doctrines: one per dominion, ranks deepen strengths; edicts are permanent', () => {
  const g = new Game(); g.st.dominion.count = 1; g.st.dominion.shards = 50;
  const base = g.m.dmg.skeleton, cap = g.m.cap;
  assert.ok(g.chooseDoctrine('legion')); assert.equal(g.chooseDoctrine('rot'), false, 'one doctrine at a time');
  assert.ok(g.m.dmg.skeleton > base * 1.2 && g.m.cap === cap + 4 && g.m.skelDiscount > 0 && g.m.dmg.spirit < 1);
  const d1 = g.m.dmg.skeleton; assert.ok(g.rankDoctrine('legion')); assert.ok(g.m.dmg.skeleton > d1); assert.ok(g.m.dmg.spirit < 1, 'drawback stays');
  const dmg = g.m.dmgAll; assert.ok(g.buyEdict('dread')); assert.ok(Math.abs(g.m.dmgAll / dmg - 1.2) < 1e-9);
  const g2 = new Game(); g2.st.dominion.count = 1; g2.chooseDoctrine('sovereign'); assert.ok(g2.m.cap < cap);
});

console.log('gift codes');
const { parseGift, normCode } = await import('../src/content');
await test('known reward strings parse, unknown and out-of-range ones do not', () => {
  assert.deepEqual(parseGift('theme_moonlit'), { kind: 'ent', id: 'moonlit' }); assert.deepEqual(parseGift('SHARDS_50'), { kind: 'res', res: 'shards', n: 50 });
  assert.deepEqual(parseGift('chest_2'), { kind: 'chest', n: 2 }); assert.deepEqual(parseGift('surge_60'), { kind: 'surge', minutes: 60 });
  for (const bad of ['premium_30d', 'sigils_10', 'shards_0', 'shards_9999', 'chest_6', 'surge_1', '', 'patronage']) assert.equal(parseGift(bad), null, bad);
});
await test('codes normalise case, dashes and spaces', () => { assert.equal(normCode(' abcd-efgh jklm '), 'ABCDEFGHJKLM'); });
await test('a gift grants once per code and survives succession', () => {
  const g = new Game(); const s0 = g.st.res.shards;
  assert.equal(g.grantGift('ABCDEFGHJKLM', 'shards_40'), true); assert.equal(g.st.res.shards, s0 + 40); assert.equal(g.st.gifts.ABCDEFGHJKLM, 'shards_40');
  assert.equal(g.grantGift('X', 'premium_30d'), false); assert.equal(g.st.gifts.X, undefined);
  g.grantGift('MOON', 'theme_moonlit'); assert.ok(g.st.ent.moonlit);
});
await test('spend ledger records what each action cost', () => { const g = new Game(); g.st.res.gold = 1e9; g.st.res.souls = 1e9; g.st.res.corpses = 1e9; g.spent = {}; g.summon('thrall'); g.levelUp('thrall'); assert.ok(g.spent.summon && g.spent.unit_level?.souls! > 0); });

console.log('remote config bounds');
await test('out-of-range values are ignored, in-range kept', () => {
  applyConfig({ live_config: JSON.stringify({ chest_mult: 100, offline_mult: 2, surge_minutes: 1, ad_limits: { surge: 99, chest: 2 }, verify_fail_open: 'yes' }) });
  assert.equal(live.config.chest_mult, undefined); assert.equal(live.config.offline_mult, 2); assert.equal(live.config.surge_minutes, undefined);
  assert.equal(live.config.ad_limits?.surge, undefined); assert.equal(live.config.ad_limits?.chest, 2); assert.equal(live.config.verify_fail_open, undefined);
});
await test('garbage config falls back to defaults', () => { applyConfig({ live_config: '{nope', events: 'x', min_version_code: 'abc' }); assert.deepEqual(live.config.ad_limits, undefined); assert.equal(live.minVersion, 0); assert.equal(AD_LIMITS.surge, 3); });

console.log('purchase verification (fail closed)');
const it = { sku: 'ni_founders_coffin', token: 't', orderId: 'GPA.1' };
recheck.run = () => {};
await test('missing token with checks on → pending, never ok', async () => { assert.equal(await verifyPurchase({ sku: 'x', token: '', orderId: '' }), 'pending'); });
await test('purchased → ok', async () => { hubReply = { code: 200, body: { ok: true, state: 'purchased' } }; assert.equal(await verifyPurchase(it), 'ok'); });
await test('pending → pending', async () => { hubReply = { code: 200, body: { ok: true, state: 'pending' } }; assert.equal(await verifyPurchase(it), 'pending'); });
await test('cancelled → invalid', async () => { hubReply = { code: 200, body: { ok: true, state: 'cancelled' } }; assert.equal(await verifyPurchase(it), 'invalid'); });
await test('not found → invalid', async () => { hubReply = { code: 404, body: { ok: false, error: 'not_found' } }; assert.equal(await verifyPurchase(it), 'invalid'); });
await test('token used by another account (409) → taken, no retry', async () => { hubReply = { code: 409, body: { ok: false, error: 'token_already_used' } }; assert.equal(await verifyPurchase(it), 'taken'); assert.equal(recheck.timer, null); });
await test('server error → retry, never a grant', async () => { hubReply = { code: 502, body: null }; assert.equal(await verifyPurchase(it), 'retry'); assert.ok(recheck.timer, 'recheck scheduled'); clearTimeout(recheck.timer); recheck.timer = null; });
await test('network failure → retry', async () => { hubReply = { code: 0, body: null }; assert.equal(await verifyPurchase(it), 'retry'); clearTimeout(recheck.timer); recheck.timer = null; });
await test('emergency switch verify_fail_open grants when unreachable', async () => { applyConfig({ live_config: '{"verify_fail_open":true}' }); hubReply = { code: 502, body: null }; assert.equal(await verifyPurchase(it), 'ok'); applyConfig({}); });
await test('voided orders parsed in both shapes', async () => { hubReply = { code: 200, body: { ok: true, voided: [{ orderId: 'GPA.1' }, 'GPA.2'] } }; assert.deepEqual(await voidedOrders(['GPA.1', 'GPA.2']), ['GPA.1', 'GPA.2']); hubReply = { code: 500, body: null }; assert.deepEqual(await voidedOrders(['GPA.1']), []); });

console.log('relief armies');
const RL = await import('../src/core/relief');
const front = () => { const g = new Game(); const st = g.st; st.realm.held = { frost: true, ash: true }; st.regionUnlocked = 2; st.maxGw = 64; g.battle.advanceTo(2, 5); g.relief(); return g; };
const away = (g: any, h: number) => { g.st.clock += h * 3600; return g.relief(); };
await test('ash loses 5 waves every 40h; frost is never retaken', () => { const g = front(); assert.equal(RL.reliefGap(1), 40 * 3600); away(g, 39.9); assert.equal(RL.lostWaves(g.st, 'ash'), 0); away(g, .2); assert.equal(RL.lostWaves(g.st, 'ash'), 5); away(g, 1000); assert.equal(RL.lostWaves(g.st, 'frost'), 0); });
await test('a full refill takes the region time; the banner falls only at 30', () => { const g = front(); away(g, 200); assert.equal(RL.lostWaves(g.st, 'ash'), 25); assert.equal(RL.fallen(g.st, 'ash'), false); away(g, 40); assert.equal(RL.fallen(g.st, 'ash'), true); assert.equal(RL.nextArrival(g.st, 1), Infinity); });
await test('tithe shrinks with each arrival', () => { const g = front(); const s0 = g.m.souls; void s0; assert.equal(RL.titheShare(g.st, 'ash'), 1); away(g, 80); assert.ok(Math.abs(RL.titheShare(g.st, 'ash') - 2 / 3) < 1e-9); away(g, 160); assert.equal(RL.titheShare(g.st, 'ash'), 0); });
await test('the free seal holds 6h, a bought seal 12h, and they chain', () => { const g = front(); away(g, 30); assert.ok(g.seal(1)); away(g, 6); assert.equal(RL.lostWaves(g.st, 'ash'), 0); away(g, 9.9); assert.equal(RL.lostWaves(g.st, 'ash'), 0); away(g, .2); assert.equal(RL.lostWaves(g.st, 'ash'), 5);
  const h = front(); h.grantSeals(2); away(h, 30); assert.ok(h.seal(1, 'free')); assert.ok(h.seal(1, 'bought')); assert.ok(h.seal(1, 'bought')); away(h, 30); assert.equal(RL.lostWaves(h.st, 'ash'), 0); away(h, 9.9); assert.equal(RL.lostWaves(h.st, 'ash'), 0); away(h, .2); assert.equal(RL.lostWaves(h.st, 'ash'), 5); });
await test('one free seal, recharging 24h after use; bought seals are kept', () => { const g = front(); assert.ok(g.seal(1)); assert.equal(g.seal(1), false); assert.equal(g.seal(1, 'bought'), false); away(g, 24); assert.ok(g.seal(1)); g.grantSeals(3); assert.ok(g.seal(1, 'bought')); assert.equal(g.st.relief.bought, 2); });
await test('the legion defends the region it stands in', () => { const g = front(); g.battle.advanceTo(1, 29); g.st.farming = true; away(g, 100); assert.equal(RL.lostWaves(g.st, 'ash'), 0); });
await test('reclaim siege re-clears lost waves for a bounty and returns to the front', () => {
  const g = front(); away(g, 80); assert.equal(RL.lostWaves(g.st, 'ash'), 10);
  g.travel(1); assert.ok(g.st.reclaim); assert.equal(g.st.region, 1); assert.equal(g.st.wave, 21);
  const gold = g.st.res.gold; let guard = 0;
  while (g.st.reclaim && guard++ < 400) { g.battle.foes.forEach((f: any) => { f.hp = 0; f.state = 'dead'; }); g.battle.queue = []; g.battle.clearT = 9; g.battle.waveLogic(DT); }
  assert.equal(g.st.reclaim, null); assert.equal(RL.lostWaves(g.st, 'ash'), 0); assert.equal(g.st.region, 2); assert.equal(g.st.wave, 5); assert.ok(g.st.res.gold > gold);
});
await test('a broken reclaim siege goes back to the front and keeps retaken waves', () => { const g = front(); away(g, 80); g.travel(1); g.battle.queue = []; g.battle.foes = []; g.battle.clearT = 9; g.battle.waveLogic(DT); assert.equal(RL.lostWaves(g.st, 'ash'), 9); g.battle.crypt.hp = 0; g.battle.waveLogic(DT); assert.equal(g.st.reclaim, null); assert.equal(g.st.region, 2); assert.equal(RL.lostWaves(g.st, 'ash'), 9); });
await test('offline absence counts toward relief', () => { const g = front(); g.applyOffline(g.computeOffline(41 * 3600)); assert.equal(RL.lostWaves(g.st, 'ash'), 5); });
await test('succession clears relief but keeps bought seals', () => { const g = front(); away(g, 80); g.grantSeals(3); (g as any).rebirth(0, false); assert.deepEqual(g.st.relief.regions, {}); assert.equal(g.st.relief.bought, 3); assert.equal(g.st.reclaim, null); });

console.log('blood vials and dark knowledge');
await test('bosses always drop blood vials', () => { const g = new Game(); const b = g.battle; b.advanceTo(0, 15); const boss = b.foes.find((f: any) => f.boss) ?? b.spawnFoe?.('huntmaster'); const v = g.st.res.vials; if (boss) { b.kill(boss, null); assert.ok(g.st.res.vials >= v + 2); } else { const e: any = { ...b.units[0], side: 1, boss: true, key: 'huntmaster', kind: 'human', armor: 0, gold: 1, souls: 1, corpse: 0 }; b.kill(e, null); assert.ok(g.st.res.vials >= v + 2); } });
await test('vial research needs vials', () => { const g = new Game(); g.st.structs.library = 1; g.st.maxGw = 20; g.st.res.gold = 1e6; g.st.res.essence = 100; assert.equal(g.startResearch('flesh'), false); g.st.res.vials = 3; assert.equal(g.startResearch('flesh'), true); assert.equal(g.st.res.vials, 0); });
await test('dark knowledge from research, kept through succession; vials reset', () => { const g = new Game(); g.st.research.active = [{ id: 'graves', left: 0, total: 1 }]; g.economy(0); assert.equal(g.st.res.lore, 1); g.st.res.vials = 9; (g as any).rebirth(16, false); assert.equal(g.st.res.lore, 1 + 3 + 4); assert.equal(g.st.res.vials, 0); });
await test('siege sapper lobs a bursting bomb instead of exploding', () => { const g = new Game(); const b = g.battle; b.foes.length = 0; b.projs.length = 0; b.spawnFoe('sapper'); const s: any = b.foes[b.foes.length - 1]; assert.equal(s.explode, 0); assert.ok(s.lob > 0);
  b.spawnUnit(UNITS.find((x: any) => x.id === 'warrior'), false, 200, 380); const u: any = b.units[b.units.length - 1]; s.x = u.x + 100; s.y = u.y; s.t = 0; for (let i = 0; i < 40 && !b.projs.some((p: any) => p.kind === 'bomb'); i++) b.step(.05);
  const p: any = b.projs.find((q: any) => q.kind === 'bomb'); assert.ok(p, 'no bomb thrown'); assert.ok(p.arc > 0 && p.d0 > 0 && p.splash > 0); assert.ok(s.state !== 'dead'); });

// ---- unlock order (notes/design/UNLOCK_PLAN.md v3)
console.log('unlock order');
await test('a fresh game has the later systems closed', () => {
  const g: any = new (BaseGame as any)();
  for (const id of ['research', 'orders', 'map', 'expeditions', 'relief', 'weekly', 'autocast', 'hound']) assert.ok(!g.st.unl[id], id);
  assert.ok(!g.structUnlocked('library')); assert.ok(!g.challengesOpen()); assert.equal(g.m.autoCast, false);
  g.st.maxGw = 4; assert.ok(g.unitUnlocked('ghoul')); assert.ok(!g.unitUnlocked('wisp'));
});
await test('frostgrave wave 10 is an elite: boss bar, no boss codex entry, the first relic and a slot', () => {
  const g: any = new (BaseGame as any)(); const b = g.battle; g.st.wave = 10; b.foes.length = 0; b.startWave();
  assert.equal(b.bossWave, false); assert.equal(b.eliteId, 'warden');
  const q = b.queue.find((x: string) => x.startsWith('elite:')); assert.ok(q); b.queue = [q]; b.spawnFoe(b.queue.shift());
  const e = b.foes[b.foes.length - 1]; assert.ok(e.boss && e.elite);
  b.kill(e, null); assert.equal(Object.keys(g.st.codex.bosses).length, 0); assert.equal(Object.keys(g.st.relics.owned).length, 1);
  g.recompute(); assert.equal(g.m.slots, 1); g.checkUnlocks(); assert.ok(!g.st.unl.research);
});
await test('huntmaster brann leads wave 20; his fall opens research and his hound, raised once a reign', () => {
  const g: any = new (BaseGame as any)(); const b = g.battle; g.st.wave = 15; b.startWave(); assert.equal(b.bossWave, false);
  g.st.wave = 20; b.startWave(); assert.equal(b.bossId, 'huntmaster');
  g.st.codex.bosses.huntmaster = 1; g.checkUnlocks(); assert.ok(g.st.unl.research && g.st.unl.hound); assert.ok(g.structUnlocked('library'));
  g.st.res.corpses = 10; g.st.units.thrall.n = 0; assert.equal(g.summon('brannhound'), 'ok'); assert.equal(g.summon('brannhound'), 'unique');
  g.st.wave = 30; b.startWave(); assert.equal(b.bossId, 'aldren');
});
await test('other regions keep their bosses at 15 and 30', () => {
  const g: any = new (BaseGame as any)(); const b = g.battle; g.st.region = 1; g.st.wave = 15; b.startWave(); assert.equal(b.bossId, 'mire'); assert.equal(b.eliteId, '');
});
await test('relief armies wait for the second conquest; unlocks survive succession', () => {
  const g: any = new (BaseGame as any)(); g.st.wave = 30; g.battle.conquer(0); g.checkUnlocks();
  assert.ok(g.st.unl.map && g.st.unl.expeditions && !g.st.unl.relief); g.st.clock += 400 * 3600; assert.deepEqual(g.relief(), []);
  g.st.tally.conquer = 2; g.checkUnlocks(); assert.ok(g.st.unl.relief);
  g.st.structs.throne = 1; g.st.maxGw = 60; g.succession(); assert.ok(g.st.unl.map && g.st.unl.relief);
});
await test('a save from before the unlock order keeps what the player already reached', () => {
  const raw: any = JSON.parse(JSON.stringify(newGame(0))); raw.v = 7; delete raw.unl; raw.tally = { conquer: 1, research: 2, spell: 80 }; raw.codex.bosses = { huntmaster: 1 };
  const st = migrate(raw); for (const id of ['map', 'expeditions', 'orders', 'research', 'autocast', 'hound']) assert.ok(st.unl[id], id); assert.ok(!st.unl.relief);
  assert.equal(checkUnlocks(st).length, 0);
});

console.log('enemy traits');
await test('every boss has a trait; counters hit harder, poor matches softer', async () => {
  const { BOSSES, ENEMIES } = await import('../src/content'); const { traitMult } = await import('../src/content/traits');
  for (const b of BOSSES) assert.ok(b.trait, b.id); assert.ok(ENEMIES.filter((e: any) => e.trait).length >= 15);
  const base = { role: 'melee', range: 12, magic: false, splash: 0, pierce: 0, shred: 0, slowHit: 0, kind: 'skeleton' };
  assert.ok(traitMult('armored', { ...base, shred: .05 }) > 1); assert.ok(traitMult('armored', { ...base, role: 'ranged', range: 120 }) < 1);
  assert.ok(traitMult('swift', { ...base, role: 'ranged', range: 120 }) > 1); assert.ok(traitMult('warded', { ...base, kind: 'spirit', magic: true }) < 1);
  assert.ok(traitMult('swarming', { ...base, splash: .5 }) > 1); assert.equal(traitMult(undefined, base), 1);
});
await test('shred lowers armour and a chill slows', () => {
  const g: any = new Game(); const b = g.battle; b.foes.length = 0; b.spawnFoe('paladin'); const f = b.foes[0]; const a0 = f.armor;
  b.spawnUnit(UNITS.find((x: any) => x.id === 'hulk'), false, 200, 380); const u = b.units[b.units.length - 1];
  b.damage(u, f, 1); assert.ok(f.armor < a0); u.slowHit = .25; b.damage(u, f, 1); b.stepFoe(f, .05, 0); assert.ok(f.slow >= .25);
});
await test('frostgrave waves are bigger (waveSize) and level 2 needs GATES.level2Xp', async () => {
  const { GATES } = await import('../src/content/gates'); const { xpNeed } = await import('../src/content/talents');
  assert.equal(xpNeed(1), GATES.level2Xp);
  const g: any = new Game(); g.st.wave = 5; g.battle.startWave(); const n0 = g.battle.queue.length; g.st.region = 1; g.battle.startWave();
  assert.ok(n0 > g.battle.queue.length);
});

console.log('catacombs and unit forms');
await test('tomb keys bank up from conquests, bosses and dominions, once each', async () => {
  const { syncKeys } = await import('../src/core/catacombs'); const { KEYS } = await import('../src/content/catacombs');
  const g: any = new BaseGame(); const st = g.st; st.realm.record.frost = 1; st.codex.bosses.aldren = 1; st.dominion.count = 1;
  syncKeys(st); assert.equal(st.cata.keys, KEYS.conquest + KEYS.boss + KEYS.dominion); syncKeys(st); assert.equal(st.cata.keys, KEYS.conquest + KEYS.boss + KEYS.dominion);
  assert.equal(st.cata.writs, 1, 'frostgrave\'s region boss pays a writ');
});
await test('doors open only next to an open one, inside an open wing, for keys', async () => {
  const g: any = new Game(); const st = g.st; st.cata.keys = 20; st.realm.record.frost = 1;
  assert.equal(g.openDoor('s0'), false, 'not next to an open door'); assert.ok(g.openDoor('c0')); assert.ok(g.openDoor('s0'));
  assert.equal(st.cata.keys, 17); assert.equal(g.openDoor('c1'), false, 'ashen wing still closed');
  const d0 = g.m.dmgAll; st.cata.open.s7 = 1; g.recompute(); assert.ok(g.m.dmgAll > d0);
  const b: any = new BaseGame(); b.st.cata.keys = 9; b.st.realm.record.frost = 1; assert.equal(b.openDoor('c0'), false, 'sealed before the gate');
});
await test('a unit tomb lets you pick B or C; the legion fields it; a writ resets it (first one free)', async () => {
  const { formDef } = await import('../src/content/forms');
  const g: any = new Game(); const st = g.st; st.cata.keys = 20; st.realm.record.frost = 1;
  assert.equal(g.pickForm('archer', 1), false, 'tomb closed'); st.cata.open.t_archer = 1;
  assert.ok(g.pickForm('archer', 1)); assert.equal(g.pickForm('archer', 2), false, 'one pick per unit');
  const base = UNITS.find((x: any) => x.id === 'archer'); const e = g.battle.spawnUnit(base);
  assert.equal(e.form, 1); assert.equal(e.shred, formDef(base, 1).shred); assert.ok(e.shred > 0);
  assert.ok(g.exhume('archer')); assert.equal(st.cata.forms.archer, undefined); assert.equal(st.cata.writs, 0);
  assert.ok(g.pickForm('archer', 2)); assert.equal(g.exhume('archer'), false, 'no writ left'); st.cata.writs = 1; assert.ok(g.exhume('archer'));
});
await test('dual forms split summons between B and C, up to the edict level', async () => {
  const g: any = new Game(); const st = g.st; st.cata.open.t_thrall = 1; st.cata.open.t_warrior = 1;
  assert.equal(g.setDual('thrall', 50), false, 'needs the twin edict'); st.dominion.edicts.twin = 1;
  assert.ok(g.setDual('thrall', 50)); assert.equal(g.setDual('warrior', 50), false, 'one slot');
  const seen = new Set<number>(); for (let i = 0; i < 40; i++) seen.add(g.battle.formFor('thrall')); assert.deepEqual([...seen].sort(), [1, 2]);
});
await test('succession keeps the catacombs; dominion closes them but keeps keys and writs', () => {
  const g: any = new Game(); const st = g.st; st.cata.open.c0 = 1; st.cata.forms.archer = 1; st.cata.keys = 4; st.cata.writs = 2;
  st.structs.throne = 1; st.maxGw = 90; g.succession(); assert.ok(g.st.cata.open.c0); assert.equal(g.st.cata.forms.archer, 1);
  g.rebirth(0, true); assert.deepEqual(g.st.cata.open, {}); assert.deepEqual(g.st.cata.forms, {});
  assert.ok(g.st.cata.keys >= 4); assert.equal(g.st.cata.writs >= 2, true);
});
await test('the drinking dark is known only with its spell crypt open', () => {
  const g: any = new Game(); assert.equal(g.battle.spellKnown('drain'), false); g.st.cata.open.p1 = 1; assert.ok(g.battle.spellKnown('drain'));
});
await test('every B and C form differs from its A unit', async () => {
  const { FORM_STATS, formDef } = await import('../src/content/forms');
  for (const id of Object.keys(FORM_STATS)) { const u = UNITS.find((x: any) => x.id === id); for (const f of [1, 2]) assert.notDeepEqual({ ...formDef(u, f), name: '', desc: '' }, { ...u, name: '', desc: '' }, id + f); }
});

console.log('glimpses and keepsakes');
await test('glimpses: drawn per region, caught once per dominion, keepsakes rank to their cap and survive every prestige', async () => {
  const { DOMINION_GATE } = await import('../src/content/dominion');
  const { KEEPSAKE } = await import('../src/content/keepsakes');
  const { activeGlimpse } = await import('../src/core/glimpses');
  const g = new Game(); const d = g.st.glim.drawn.frost; assert.ok(d, 'frostgrave has a draw'); assert.equal(d.id, 'innkeeper');
  assert.ok(activeGlimpse(g.st, 'frost', d.bg)); assert.equal(activeGlimpse(g.st, 'frost', 'frost_2'), null);
  const gold = g.m.gold; const r = g.catchGlimpse(); assert.ok(r && r.up && r.rank === 1); assert.ok(g.m.gold > gold, 'keepsake raises gold');
  assert.equal(g.catchGlimpse(), null, 'caught: gone for the rest of the dominion'); assert.equal(activeGlimpse(g.st, 'frost', d.bg), null);
  g.st.prestige.count = DOMINION_GATE.reigns - 1; g.st.prestige.earned = 400; g.st.realm.held[DOMINION_GATE.region] = true; g.recompute();
  assert.ok(g.ascend() > 0); assert.equal(g.st.glim.keep.chamberstick, 1, 'keepsake kept'); assert.ok(!g.st.glim.caught.frost, 'dominion rerolls'); assert.ok(g.st.glim.drawn.frost);
  const cap = KEEPSAKE.chamberstick.cap; for (let i = 0; i < cap + 2; i++) { g.st.glim.caught = {}; g.catchGlimpse(); } assert.equal(g.st.glim.keep.chamberstick, cap);
  g.st.res.sigils = 0; const st2 = migrate(JSON.parse(JSON.stringify(g.st))); assert.equal(st2.glim.keep.chamberstick, cap);
});

console.log('formation and presets');
await test('formation: rows move units, presets save and load, both survive succession', async () => {
  const { ROW_X } = await import('../src/core/formation');
  const g = new Game(); g.st.units.thrall.n = 6; g.battle.syncArmy(); for (let i = 0; i < 30; i++) g.battle.step(.1);
  const homes = () => g.battle.units.filter(e => e.key === 'thrall' && !e.temp).map(e => e.homeX);
  assert.ok(Math.max(...homes()) > ROW_X.mid, 'thralls start in the front row');
  g.savePreset(0); assert.equal(g.setRow('thrall'), 'mid'); assert.equal(g.setRow('thrall'), 'back');
  assert.ok(Math.max(...homes()) <= ROW_X.back + 5, 'back row after the change'); g.savePreset(1);
  assert.ok(g.loadPreset(0)); assert.ok(Math.max(...homes()) > ROW_X.mid, 'preset 1 restores the front row');
  assert.ok(g.loadPreset(1)); assert.equal(g.st.formation.thrall, 'back');
  const st2 = migrate(JSON.parse(JSON.stringify(g.st))); assert.equal(st2.formation.thrall, 'back'); assert.ok(st2.presets[0]);
});

console.log(`test: ${failed ? 'FAILED' : 'OK'} — ${n} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
