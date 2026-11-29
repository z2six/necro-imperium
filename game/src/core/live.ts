// Values the studio can change remotely (Firebase Remote Config). The game reads them; platform/telemetry.ts fills them.
import { AdPlacement } from './content';

export interface LiveConfig {
  ad_limits?: Partial<Record<AdPlacement, number>>;
  chest_mult?: number; offline_mult?: number; surge_minutes?: number;
  featured_product?: string; banner?: string;
  /** emergency switch: grant purchases when the verify server is unreachable (default false = fail closed) */
  verify_fail_open?: boolean;
}
export interface LiveEvent { id: string; start: string; end: string; kind: string; params?: Record<string, number | string> }
export const live: { config: LiveConfig; events: LiveEvent[]; minVersion: number; loaded: boolean } = { config: {}, events: [], minVersion: 0, loaded: false };

/** events running now (ISO dates, UTC) */
export function activeEvents(now = Date.now()) { return live.events.filter(e => Date.parse(e.start) <= now && now < Date.parse(e.end)); }
