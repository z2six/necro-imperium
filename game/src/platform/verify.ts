// Server-side purchase checks through the studio backend (api.z2six.dev). Switched on per build (VERIFY_PURCHASES).
// Policy (fail closed, DECISIONS 2026-11-29): grant only on a definitive "purchased"; refuse on "not found" / "cancelled";
// 409 token_already_used = the purchase belongs to another account → 'taken' (no grant, no retry);
// when the server can't be reached or answers ambiguously, grant nothing now and recheck later with backoff. Play keeps
// the purchase (the shell acknowledges it), so the item unlocks on the next successful check or the next app start.
// Remote Config live_config.verify_fail_open = true is the studio's emergency switch back to "grant when unreachable".
import { native } from './native';
import { cloud } from './cloud';
import { live } from '../core/live';

export interface PurchaseItem { sku: string; token: string; orderId: string; acked?: boolean }
export type Verdict = 'ok' | 'pending' | 'invalid' | 'retry' | 'taken';
const PKG = 'com.necroimperium.game';

export const verifyOn = () => native.verifyPurchases();

export async function verifyPurchase(it: PurchaseItem): Promise<Verdict> {
  if (!verifyOn()) return 'ok';
  if (!it?.token) return 'pending'; // e.g. ITEM_ALREADY_OWNED without a token: the restore that follows carries it
  const r = await native.hubPost('/v1/purchases/verify', { app: 'necro-imperium', packageName: PKG, productId: it.sku, purchaseToken: it.token, firebase_uid: cloud.s?.uid ?? null });
  if (r.code === 200 && r.body?.ok) { recheckSucceeded(); return r.body.state === 'purchased' ? 'ok' : r.body.state === 'pending' ? 'pending' : 'invalid'; }
  if (r.code === 404 && r.body?.error === 'not_found') return 'invalid';
  // the token already belongs to another signed-in account (or this player is signed out and it is bound): never grant, never retry
  if (r.code === 409 && r.body?.error === 'token_already_used') { recheckSucceeded(); return 'taken'; }
  if (live.config.verify_fail_open) return 'ok';
  scheduleRecheck();
  return 'retry';
}

/** called when a purchase could not be confirmed; main.ts points it at "restore purchases" so owned items are rechecked */
export const recheck: { run: (() => void) | null; tries: number; timer: any } = { run: null, tries: 0, timer: null };
const BACKOFF_S = [30, 120, 600, 1800, 3600];
function scheduleRecheck() {
  if (recheck.timer || !recheck.run) return;
  const s = BACKOFF_S[Math.min(recheck.tries++, BACKOFF_S.length - 1)];
  recheck.timer = setTimeout(() => { recheck.timer = null; recheck.run?.(); }, s * 1000);
}
/** a check went through: reset the backoff */
export function recheckSucceeded() { recheck.tries = 0; }

/** order IDs Google reports as refunded or charged back */
export async function voidedOrders(orderIds: string[]): Promise<string[]> {
  const ids = orderIds.filter(Boolean);
  if (!verifyOn() || !ids.length) return [];
  const r = await native.hubPost('/v1/purchases/voided', { app: 'necro-imperium', orderIds: ids });
  if (r.code !== 200 || !r.body?.ok) return [];
  const v = r.body.voided ?? r.body.orderIds ?? [];
  return Array.isArray(v) ? v.map((x: any) => typeof x === 'string' ? x : x?.orderId).filter(Boolean) : [];
}
