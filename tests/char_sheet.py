"""Character test sheets: python3 tests/char_sheet.py <outdir>  ->  builds / emotions / outfits / actions contact sheets."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine import kit
from engine.kit import *

out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cs'; os.makedirs(out, exist_ok=True)


def sheet(name, items, cols=6, cw=300, ch=420, s=.36):
    rows = (len(items) + cols - 1) // cols; surf = skia.Surface(cw * cols, ch * rows); c = surf.getCanvas(); c.clear(skia.Color(236, 232, 222))
    for i, (lab, look, kw) in enumerate(items):
        x = (i % cols) * cw + cw / 2; y = (i // cols) * ch + ch - 70
        spec = make_look(look); kw = dict(kw); kw.setdefault('clock', 1.3)
        em = kw.pop('emotion', 'neutral'); e = EMOTIONS[em]; kw.setdefault('eyes', e[0]); kw.setdefault('mouth', e[1]); kw.setdefault('brow', e[2]); kw.setdefault('brow_tilt', e[3]); kw.setdefault('extras', e[4])
        if e[4].get('sweat'): kw['sweat'] = .3
        draw_char(c, x, y, kw.pop('s', s), spec, **kw)
        label(c, lab, x, y + 44, 26, '#222222', font=KALAM, align='center', stroke=0, skew=0)
    surf.makeImageSnapshot().save(f'{out}/{name}.png'); print(name)


base = dict(color='#3B4660', skin='tan')
B = [(b, dict(base, build=b, hair='short'), {}) for b in ('slim', 'average', 'heavy', 'muscular', 'tall', 'short', 'kid', 'toddler', 'teen', 'elder')]
B += [('woman', dict(color='#B04A7A', outfit='dress', hair='long', lashes=True, skin='fair'), {}), ('old woman', dict(color='#6A7A8A', outfit='cardigan', hair='bun', hair_col='#D8D8DE', wrinkles=True, build='elder'), {})]
sheet('01_builds', B, cols=6)
H = [(h, dict(base, hair=h, hair_col='#3A2A1E' if h != 'mohawk' else '#C8242C', skin='olive'), {}) for h in ('afro', 'ponytail', 'bob', 'braid', 'mohawk', 'spiky', 'side_part', 'receding', 'wavy', 'pigtails', 'topknot', 'buzz', 'flat_top', 'long_wavy', 'bangs', 'bald_sides', 'slick', 'curly')]
sheet('02_hair', H, cols=6)
F = [('goatee', dict(base, beard='goatee'), {}), ('full beard', dict(base, beard='full'), {}), ('stubble', dict(base, beard='stubble'), {}), ('chinstrap', dict(base, beard='chinstrap'), {}),
     ('handlebar', dict(base, moustache='handlebar'), {}), ('pencil', dict(base, moustache='pencil'), {}), ('walrus', dict(base, moustache='walrus', hair_col='#8A8A92'), {}),
     ('nose long', dict(base, nose='long'), {}), ('nose round', dict(base, nose='round'), {}), ('nose big', dict(base, nose='big'), {}), ('nose pointed', dict(base, nose='pointed'), {}), ('nose button', dict(base, nose='button'), {}),
     ('freckles', dict(base, freckles=True, nose='button', hair='pigtails', hair_col='#C8602A', skin='fair'), {}), ('blush', dict(base, blush=True), {}), ('wrinkles', dict(base, wrinkles=True, hair_col='#D8D8DE'), {}),
     ('face long', dict(base, face_shape='long'), {}), ('face round', dict(base, face_shape='round'), {}), ('face square', dict(base, face_shape='square'), {})]
sheet('03_face', F, cols=6)
E_ = [(e, dict(base, nose='button'), dict(emotion=e, s=.4)) for e in ('happy', 'sad', 'cry', 'fear', 'shock', 'angry', 'doubt', 'confused', 'nervous', 'mocking', 'laugh', 'thinking', 'focus', 'sleepy', 'disgust', 'surprise', 'love', 'furious')]
sheet('04_emotions', E_, cols=6)
O = [(o, dict(base, outfit=o, color=c_, shirt='#F4EFE2'), {}) for o, c_ in (('sports', '#C8242C'), ('tracksuit', '#2F5A9A'), ('winter', '#2F6A5A'), ('summer', '#4FB3A8'), ('polo', '#3B8A5A'), ('cardigan', '#8A6A4A'), ('tuxedo', '#1A1A22'), ('gown', '#7A2A7A'), ('kimono', '#C8602A'), ('poncho', '#8A4A3A'), ('sari', '#B04A7A'), ('tartan', '#2F5A3A'), ('dashiki', '#2A7A8A'), ('redcoat', '#B8242C'), ('legion', '#A8242C'), ('raincoat', '#E8B84A'), ('overcoat', '#4A4A52'), ('swimsuit', '#F4EFE2'))]
sheet('05_outfits', O, cols=6)
A = [(a, dict(base, glasses=a == 'type'), dict(pose=a)) for a in ()]
acts = ['walk_in_place', 'run', 'jump', 'sit', 'lie', 'fall', 'get_up', 'pick_up', 'carry', 'phone_call', 'type', 'drive', 'hug', 'handshake', 'give', 'receive', 'open_door', 'cheer']
items = []
for a in acts:
    r = dict(PRO.ACTIONS[a](0.55, 1.0)); arms = r.pop('arms', ('down', 'down')); legs = r.pop('legs', None) if 'legs' in r else None; bob = r.pop('bob', 0); sq = r.pop('squash', 0)
    look = dict(base, item='phone' if a == 'phone_call' else 'briefcase' if a == 'carry' else None)
    items.append((a, look, dict(arms=arms, legs=legs, bob=bob, squash=sq, face=.5, **r)))
sheet('06_actions', items, cols=6)
