// Menu, cloud save / account, feedback.
import { Game, OfflineReport } from '../core/game';
import { GameState } from '../core/state';
import { Scene } from '../render/scene';
import { Assets } from '../render/assets';
import { UNITS, UNIT, STRUCTS, STRUCT, RESEARCH, RELICS, RELIC, SLOTS, EXPEDITIONS, EXP, SIGILS, SPELLS, PRODUCTS, REGIONS, ENEMIES, BOSSES, ENEMY,
  RARITY_COLOR, Cost, Res, SpellId, Slot, WAVES_PER_REGION, AdPlacement } from '../core/content';
import { lvlCost, summonCost, structCost, canAfford, unitStats, unitCap, usedCap, awayCount, sigilsForSuccession, sigilNodeCost, relicValue, gwOf } from '../core/mods';
import { fmt, fmtTime } from '../core/format';
import { providers, AdMobAds } from '../platform/monetization';
import { audio } from '../platform/audio';
import { native } from '../platform/native';
import { cloud, CLOUD_CONFIG } from '../platform/cloud';
import { SAVE_NS } from '../core/save';
import { track } from '../platform/telemetry';
import { parseGift, giftText, normCode } from '../content';
import type { UI } from './ui';
import { $, RES_ICON, TABS } from './shared';
import type { Tab } from './shared';

export function settings(ui: UI) {
    const s = ui.g.st.settings, st = ui.g.st;
    const T = (k: string, label: string, on: boolean, txt?: string) => `<div class="toggle" data-a="set:${k}"><span>${label}</span><b class="${on ? 'on' : ''}">${txt ?? (on ? 'on' : 'off')}</b></div>`;
    const regions = REGIONS.map((r, i) => `<button class="cta sm ${i <= st.regionUnlocked ? 'ok' : ''}" data-a="${i <= st.regionUnlocked ? 'travel:' + i : 'close'}"><span>${r.name}</span></button>`).join('');
    ui.modalCard(`<h2>menu</h2>
      ${T('autoHide', 'drawer auto-hide', s.autoHide)}${T('hideDelay', 'auto-hide delay', true, s.hideDelay + 's')}
      ${T('sound', 'sound', s.sound)}${native.notify.available() ? T('reminders', 'reminders', s.reminders) : ''}${T('numbers', 'damage numbers', s.numbers)}${T('shake', 'screen shake', s.shake)}${T('reduceMotion', 'reduce motion', s.reduceMotion)}${T('quality', 'effects quality', true, s.quality)}
      ${cloud.enabled ? `<div class="toggle" data-a="cloud"><span>cloud save</span><b class="${cloud.signedIn ? 'on' : ''}">${cloud.signedIn ? 'on' : 'set up'}</b></div>` : ''}
      ${providers.ads instanceof AdMobAds && providers.ads.privacyRequired ? `<div class="toggle" data-a="adprivacy"><span>privacy settings</span><b>open</b></div>` : ''}
      <div class="toggle" data-a="privpolicy"><span>privacy policy</span><b>open</b></div>
      <div class="note">want your data deleted? email <span data-a="privmail" style="text-decoration:underline">privacy@z2six.dev</span> and we'll remove it.</div>
      ${native.hasHub() ? `<div class="toggle" data-a="feedback"><span>feedback / bug report</span><b>send</b></div><div class="toggle" data-a="redeem"><span>redeem a code</span><b>enter</b></div>` : ''}
      <div class="sec"><span>regions</span></div><div class="btns" style="justify-content:flex-start">${regions}</div>
      <div class="note">necro imperium private alpha · ${__BUILD_FLAVOR__} build · ${native.version()}</div>
      <div class="btns"><button class="cta ok" data-a="close"><span class="l">close</span></button></div>`);
}

export function feedback(ui: UI, keep = false) {
    if (keep) ui.fbKeep();
    const k = ui.fbKind, esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    ui.modalCard(`<h2>feedback / bug report</h2>
      <div class="btns"><button class="cta sm ${k === 'bug' ? 'ok' : ''}" data-a="fbkind:bug"><span>bug</span></button><button class="cta sm ${k === 'feedback' ? 'ok' : ''}" data-a="fbkind:feedback"><span>feedback</span></button></div>
      <textarea id="fbmsg" maxlength="8000" rows="6" placeholder="${k === 'bug' ? 'what happened, and what did you expect?' : 'what would you like to tell us?'}">${esc(ui.fbMsg)}</textarea>
      <div class="mute" id="fbcount" style="text-align:right">${ui.fbMsg.length} / 8000</div>
      <input id="fbmail" type="email" placeholder="email (optional, if you want a reply)" value="${esc(ui.fbMail)}" autocomplete="email">
      <label class="chk"><input id="fbshot" type="checkbox" ${ui.fbShot ? 'checked' : ''}> attach a screenshot of the game</label>
      <div class="note">the app version, your device model, android version and language are included.</div>
      <div class="mute" id="fbnote">${ui.fbNote}</div>
      <div class="btns"><button class="cta" data-a="settings"><span class="l">back</span></button><button class="cta ok" data-a="fbsend"><span class="l">${ui.fbBusy ? 'sending…' : 'send'}</span></button></div>`);
    ui.fbNote = '';
    const ta = document.getElementById('fbmsg') as HTMLTextAreaElement, cnt = document.getElementById('fbcount')!;
    ta.addEventListener('input', () => { cnt.textContent = `${ta.value.length} / 8000`; });
}

export function fbKeep(ui: UI) {
    const ta = document.getElementById('fbmsg') as HTMLTextAreaElement | null; if (ta) ui.fbMsg = ta.value;
    const m = document.getElementById('fbmail') as HTMLInputElement | null; if (m) ui.fbMail = m.value.trim();
    const c = document.getElementById('fbshot') as HTMLInputElement | null; if (c) ui.fbShot = c.checked;
}

export async function feedbackSend(ui: UI) {
    if (ui.fbBusy) return;
    ui.fbKeep();
    const msg = ui.fbMsg.trim();
    if (!msg) { ui.fbNote = 'write a few words first'; return ui.feedback(); }
    if (ui.fbMail && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(ui.fbMail)) { ui.fbNote = 'that email address looks wrong'; return ui.feedback(); }
    ui.fbBusy = true;
    const st = ui.g.st;
    const payload = { kind: ui.fbKind, message: msg, contact_email: ui.fbMail, attach: ui.fbShot,
      extra: { screen: 'settings', flavor: __BUILD_FLAVOR__, built: __BUILD_TIME__, region: st.region, wave: st.wave, best_wave: st.maxGw, reign: st.prestige.count + 1, play_s: Math.round(st.stats.play), webview: navigator.userAgent } };
    // hide the form so the screenshot shows the battlefield, then bring it back
    if (ui.fbShot) { ui.closeModal(); await new Promise(r => setTimeout(r, 250)); }
    const r = await native.hubSend(payload);
    ui.fbBusy = false;
    if (r.ok) { ui.fbMsg = ''; ui.closeModal(); ui.toast(`thanks. report #${r.v} sent`); track('feedback_sent', { kind: ui.fbKind }); return; }
    // offline or busy: the shell keeps the report and sends it on a later start
    if (r.v === 'queued') { ui.fbMsg = ''; ui.closeModal(); ui.toast('no connection right now. your report is saved and will be sent automatically.'); track('feedback_sent', { kind: ui.fbKind, queued: 1 }); return; }
    ui.fbNote = r.v === 'rate_limited' ? 'too many reports right now. please try again in a few minutes.'
      : r.v === 'bad_email' ? 'that email address looks wrong' : r.v === 'network' ? 'could not reach the server. check your connection and try again.'
      : `could not send (${r.v}). your text is kept, try again later.`;
    ui.feedback();
}

export function cloudMenu(ui: UI) {
    if (!cloud.signedIn) {
      ui.modalCard(`<h2>cloud save</h2><div class="mute">keep your reign safe and move it between devices. sign in with email and password.</div>
        <input id="cmail" type="email" placeholder="email" autocomplete="email"><input id="cpass" type="password" placeholder="password (6+ characters)" autocomplete="current-password">
        <div class="mute" id="cmsg">${ui.cloudMsg}</div>
        <div class="btns"><button class="cta" data-a="creset"><span>forgot password</span></button><button class="cta" data-a="csignup"><span class="l">create account</span></button><button class="cta ok" data-a="csignin"><span class="l">sign in</span></button></div>
        ${cloud.canPlayGames || cloud.canGoogle ? `<div class="btns">${cloud.canPlayGames ? '<button class="cta ok" data-a="cplay"><span class="l">play games</span></button>' : ''}${cloud.canGoogle ? '<button class="cta ok" data-a="cgoogle"><span class="l">sign in with google</span></button>' : ''}</div>` : ''}
        <div class="btns"><button class="cta" data-a="settings"><span class="l">back</span></button></div>`);
    } else {
      ui.modalCard(`<h2>cloud save</h2><div class="kv"><span>account</span><span>${cloud.s!.email}</span></div><div class="kv"><span>status</span><span>${cloud.last || 'synced automatically every few minutes'}</span></div>
        <div class="mute" id="cmsg">${ui.cloudMsg}</div>
        <div class="btns"><button class="cta ok" data-a="cup"><span class="l">upload now</span></button><button class="cta" data-a="cdown"><span class="l">load from cloud</span></button></div>
        <div class="btns"><button class="cta" data-a="cout"><span>sign out</span></button><button class="cta" data-a="settings"><span class="l">back</span></button></div>
        <div class="btns"><button class="cta sm" data-a="cdel"><span class="red">delete account</span></button></div>`);
    }
    ui.cloudMsg = '';
}

export async function cloudDo(ui: UI, fn: () => Promise<string>, reopen = true) {
    const m = document.getElementById('cmsg'); if (m) m.textContent = 'working…';
    try { const r = await fn(); ui.cloudMsg = r; if (r) ui.toast(r); } catch (e: any) { ui.cloudMsg = String(e?.message ?? e); }
    if (reopen && ui.modal.classList.contains('show') && !ui.pendingCloud) ui.cloudMenu();
}

export async function deleteAccount(ui: UI, password?: string, via?: 'google' | 'play') {
    const m = () => document.getElementById('cmsg'); const say = (t: string) => { const e = m(); if (e) e.textContent = t; };
    say('deleting…');
    try {
      const s = cloud.s!; const uid = s.uid;
      if (password !== undefined) { await cloud.auth('signInWithPassword', s.email, password); }
      if (via === 'google') await cloud.google(await native.googleSignIn(CLOUD_CONFIG.googleClientId));
      if (via === 'play') await cloud.playGames(await native.playGamesCode(CLOUD_CONFIG.googleClientId, true));
      if (cloud.s?.uid !== uid) throw new Error('that is a different account. nothing was deleted.');
      try { await cloud.deleteAccount(); }
      catch (e: any) {
        if (e?.message !== 'REAUTH') throw e;
        if (s.via === 'google' && cloud.canGoogle) await cloud.google(await native.googleSignIn(CLOUD_CONFIG.googleClientId));
        else if (s.via === 'play' && cloud.canPlayGames) await cloud.playGames(await native.playGamesCode(CLOUD_CONFIG.googleClientId, true));
        else {
          ui.modalCard(`<h2>confirm it's you</h2><div class="mute">for safety, sign in again to delete ${s.email}.</div><input id="cpass" type="password" placeholder="password" autocomplete="current-password">
            ${cloud.canPlayGames || cloud.canGoogle ? `<div class="btns">${cloud.canPlayGames ? '<button class="cta" data-a="cdelp"><span class="l">use play games</span></button>' : ''}${cloud.canGoogle ? '<button class="cta" data-a="cdelg"><span class="l">use google</span></button>' : ''}</div>` : ''}
            <div class="mute" id="cmsg"></div><div class="btns"><button class="cta" data-a="cloud"><span class="l">cancel</span></button><button class="cta ok" data-a="cdelpw"><span class="l red">delete with password</span></button></div>`);
          return;
        }
        if (cloud.s?.uid !== uid) throw new Error('that is a different account. nothing was deleted.');
        await cloud.deleteAccount();
      }
      track('account_deleted');
      ui.closeModal(); ui.toast('account and cloud save deleted');
    } catch (e: any) { say(String(e?.message ?? e)); }
}

export async function cloudAuth(ui: UI, create: boolean, via: '' | 'google' | 'play' = '') {
    const email = ui.inp('cmail'), pass = ui.inp('cpass');
    if (!via && (!email || !pass)) { ui.cloudMsg = 'enter your email and password'; return ui.cloudMenu(); }
    await ui.cloudDo(async () => {
      if (via === 'google') await cloud.google(await native.googleSignIn(CLOUD_CONFIG.googleClientId));
      else if (via === 'play') { await cloud.playGames(await native.playGamesCode(CLOUD_CONFIG.googleClientId, true)); localStorage.setItem(SAVE_NS + 'pglinked', '1'); }
      else await cloud.auth(create ? 'signUp' : 'signInWithPassword', email, pass);
      const r = create ? null : await cloud.download();
      if (r && r.meta.play > ui.g.st.stats.play + 30) { ui.cloudOffer(r.st, r.meta, false); return ''; }
      await cloud.upload(ui.g.st); return create ? 'account created. your save is in the cloud.' : 'signed in. save uploaded.';
    });
}

export function cloudOffer(ui: UI, st: GameState, meta: { savedAt: number; maxGw: number; play: number; succession: number }, manual: boolean) {
    ui.pendingCloud = st; const l = ui.g.st;
    const row = (t: string, gw: number, play: number, succ: number) => `<div class="kv"><span>${t}</span><span>wave ${gw} · ${fmtTime(play)} played${succ ? ` · reign ${succ + 1}` : ''}</span></div>`;
    ui.modalCard(`<h2>${manual ? 'load cloud save?' : 'a cloud save was found'}</h2>
      ${row('cloud', meta.maxGw, meta.play, meta.succession)}<div class="mute">saved ${new Date(meta.savedAt).toLocaleString()}</div>
      ${row('ui device', l.prestige.best, l.stats.play, l.prestige.count)}
      <div class="mute">the save you don't pick is replaced.</div>
      <div class="btns"><button class="cta" data-a="ckeep"><span class="l">keep ui device</span></button><button class="cta ok" data-a="cuse"><span class="l">use cloud</span></button></div>`);
}

// ------------------------------------------------------------------ gift codes (studio console → POST /v1/codes/redeem)
export function redeem(ui: UI, note = '') {
    ui.modalCard(`<h2>redeem a code</h2>
      <input id="giftcode" type="text" placeholder="ABCD-EFGH-JKLM" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="40">
      <div class="mute" id="giftnote">${note}</div>
      <div class="btns"><button class="cta" data-a="settings"><span class="l">back</span></button><button class="cta ok" data-a="redeemsend"><span class="l">redeem</span></button></div>`);
}

export async function redeemSend(ui: UI) {
    const raw = (document.getElementById('giftcode') as HTMLInputElement | null)?.value ?? '';
    const n = normCode(raw);
    if (n.length < 4) return redeem(ui, 'type the code first');
    const code = n.length === 12 ? `${n.slice(0, 4)}-${n.slice(4, 8)}-${n.slice(8)}` : n;
    const st = ui.g.st;
    const r = await native.hubPost('/v1/codes/redeem', { app: 'necro-imperium', code, install_id: native.installId() });
    if (r.code === 200 && r.body?.ok) {
      const reward = String(r.body.reward ?? '');
      const gift = parseGift(reward);
      if (!gift) return redeem(ui, "this code isn't valid for this version of the game. try again after updating.");
      // same install redeeming again: make sure the reward exists (save lost), never stack it
      if (st.gifts[n]) return redeem(ui, `already redeemed: ${giftText(gift)}.`);
      ui.g.grantGift(n, reward); ui.onSave?.();
      track('code_redeemed', { reward });
      ui.closeModal(); ui.toast(`code redeemed: ${giftText(gift)}`); audio.play('victory'); ui.renderPane(true);
      return;
    }
    const e = r.body?.error;
    const msg = r.code === 0 ? 'no connection. check your internet and try again.'
      : e === 'invalid_code' ? "that code doesn't exist. check for typos."
      : e === 'expired' ? 'that code has expired.' : e === 'revoked' ? 'that code is no longer active.'
      : e === 'used_up' ? 'that code has been used up.' : r.code === 429 ? 'too many tries. wait a few minutes and try again.'
      : 'could not redeem the code right now. please try again later.';
    redeem(ui, msg);
}
