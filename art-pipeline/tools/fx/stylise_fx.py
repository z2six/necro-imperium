"""stylise2.stylise with palette lock, for restyling a strip of a stage after a lighting change.
The source of pixel/stylise2.py is loaded and patched in memory (the converter file itself is not changed):
- cfg['pal_lock'] = {group: palette}: use the stage's own palettes instead of fitting new ones, so the restyled pixels
  take colours the backdrop already has; cfg['_pals'] collects the palettes of a run (to make the lock)
- cfg['col_off']: column offset of the strip (keeps the ordered dither and stars aligned with the full frame)"""
import os, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
src = open(os.path.join(ROOT, 'pixel', 'stylise2.py')).read()
old = "        pal = build_palette(px.reshape(-1, 1, 3), k, seed, c['lweight'])\n"
assert old in src
new = ("        if c.get('pal_lock') is not None and gname in c['pal_lock']: pal = c['pal_lock'][gname]\n"
       "        else: pal = build_palette(px.reshape(-1, 1, 3), k, seed, c['lweight'])\n"
       "        if '_pals' in c: c['_pals'][gname] = pal\n")
src = src.replace(old, new)
old3 = "    for gname, sel in groups.items():\n"
assert old3 in src
src = src.replace(old3, "    if c.get('pal_lock') is not None:\n"
                        "        groups = {g: groups.get(g, np.zeros_like(sky)) for g in c['pal_lock']}\n" + old3)
old2 = "    c = dict(CFG); c.update(cfg or {})\n"
assert old2 in src
src = src.replace(old2, "    c = dict(CFG); c.update(cfg or {})\n    if cfg is not None and '_pals' in cfg: c['_pals'] = cfg['_pals']\n")
old4 = "    Aq = posterize_albedo(A, mat, c['albedo_k'], seed) if c['albedo_k'] else A\n"
assert old4 in src
src = src.replace(old4, old4 + "    if c.get('aq_lock') is not None: Aq = c['aq_lock']\n    if cfg is not None and '_aq' in cfg: cfg['_aq'] = Aq\n")
M = types.ModuleType('stylise_fx_impl'); M.__file__ = os.path.join(ROOT, 'pixel', 'stylise2.py')
exec(compile(src, 'stylise2_patched', 'exec'), M.__dict__)
stylise = M.stylise; PRESETS = M.PRESETS


def crop(D, x0, x1):
    return {k: (v[:, x0:x1] if (hasattr(v, 'ndim') and v.ndim >= 2 and v.shape[1] == D['key'].shape[1]) else v) for k, v in D.items()}
