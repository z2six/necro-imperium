// Local reminders, scheduled when the game goes to the background and cleared when it comes back. Opt-in only.
import { Game } from '../core/game';
import { EXP } from '../core/content';
import { native } from './native';

export function scheduleReminders(g: Game) {
  const st = g.st;
  if (!st.settings.reminders || !native.notify.available()) return;
  const list: { id: number; inSec: number; title: string; body: string }[] = [];
  list.push({ id: 1, inSec: Math.round(g.m.offlineCap), title: 'your crypt is full', body: 'the dead have stopped hoarding. come claim your offline haul.' });
  st.exps.slice(0, 3).forEach((e, i) => {
    const left = Math.round(e.end - st.clock);
    if (left > 60) list.push({ id: 2 + i, inSec: left, title: 'an expedition returned', body: `your raiders are back from ${EXP[e.id]?.name ?? 'the wilds'} with spoils.` });
  });
  const now = new Date(), next = new Date(now); next.setDate(now.getDate() + 1); next.setHours(18, 0, 0, 0);
  list.push({ id: 6, inSec: Math.round((next.getTime() - now.getTime()) / 1000), title: 'a dark chest awaits', body: 'your daily chest is ready, and the legion grows restless.' });
  native.notify.schedule(list);
}

export function clearReminders() { if (native.notify.available()) native.notify.cancel(); }
