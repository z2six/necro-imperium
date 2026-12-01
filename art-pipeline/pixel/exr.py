"""Read the multilayer EXR Cycles writes (all passes) into numpy arrays with short names."""
import numpy as np
import OpenEXR

NAMES = {
    'Combined': 'combined', 'Depth.Z': 'depth', 'Mist.Z': 'mist', 'Object Index.X': 'obj', 'Material Index.X': 'mat',
    'Diffuse Direct': 'diff_dir', 'Diffuse Indirect': 'diff_ind', 'Diffuse Color': 'diff_col',
    'Glossy Direct': 'gloss_dir', 'Glossy Indirect': 'gloss_ind', 'Glossy Color': 'gloss_col',
    'Emission': 'emit', 'Ambient Occlusion': 'ao', 'Combined_moon': 'lg_moon', 'Combined_sky': 'lg_sky', 'Combined_warm': 'lg_warm',
}

def load(path):
    f = OpenEXR.File(path)
    out = {}
    vec = {}
    for part in f.parts:
        for ch, data in part.channels.items():
            name = ch.split('.', 1)[1] if ch.startswith('ViewLayer.') else ch
            px = np.asarray(data.pixels, np.float32)
            if name in NAMES:
                out[NAMES[name]] = px[..., :3] if (px.ndim == 3 and name != 'Combined') else px
            elif name.startswith('Position.') or name.startswith('Normal.'):
                base, ax = name.split('.')
                vec.setdefault(base.lower(), {})[ax] = px
    for k, d in vec.items():
        out['pos' if k == 'position' else 'normal'] = np.stack([d['X'], d['Y'], d['Z']], -1)
    out['obj'] = np.rint(out['obj']).astype(np.int32)
    out['mat'] = np.rint(out['mat']).astype(np.int32)
    return out
