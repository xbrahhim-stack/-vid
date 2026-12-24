"""LAST ONE ALIVE - Episode 03 plan. ep03_shots.txt is the source of truth; ep03_words.json holds the heard words with their audio times.
python3 -m loa.ep03_plan [out.html]  -> checks every shot against the recording, then writes the review page"""
import html, json, os, re, sys
D = os.path.dirname(__file__); FPS = 30; AUDIO = 357.46; NF = 10724   # nearest whole frame above the audio end
KEYS = ['المشهد', 'منسوب الموية', 'حركة البطل', 'التعبير', 'حركة البيئة', 'الكاميرا', 'الإضاءة واللون', 'المؤثرات', 'الموسيقى', 'الانتقال']
FIX = {'twelve': '12'}

# height of the flood above the street, metres, at the hero's block. ROOF etc. are fixed heights of the set
ROOF, WALL, PLAT, AC, HUT, TANK0, TANK1, NEXT = 24.0, 24.45, 25.2, 25.5, 26.8, 27.0, 29.5, 25.2
LEVEL = [(0, .8), (12.7, 1.0), (35.7, 1.25), (68.3, 1.4), (74.6, 1.9), (79.2, 2.6), (83.9, 3.4), (90.4, 4.1), (106.7, 4.8), (122.9, 6.6), (153.7, 9.2), (188.5, 10.4), (191.5, 10.4), (193.1, 20.2), (219.3, 22.9), (240.5, 23.5), (247.4, 23.9),
         (247.8, 24.2), (251.9, 24.25), (255.8, 24.5), (259.5, 24.6), (262.7, 24.85), (267.1, 25.0), (273.0, 25.2), (278.0, 25.35), (282.0, 25.7), (289.7, 26.0), (318.1, 26.6), (323.0, 26.7), (344.8, 26.7), (348.2, 27.4), (357.5, 27.6)]
CREST = {98: 26.0}   # the only wave over the roof: its top passes, the water under it stays

def level(t):
    for (a, x), (b, y) in zip(LEVEL, LEVEL[1:]):
        if a <= t <= b: return x + (y - x) * (t - a) / (b - a)
    return LEVEL[-1][1]

def where(h, n=0):
    if h < 1.35: return 'الشارع'
    if h < 3: return 'الدور الأرضي'
    if h < ROOF: return f'الدور {int(h // 3) + 1}' + (f'، تحت السطح بـ{ROOF - h:.1f} م' if h > 22 else '')
    s = f'فوق السطح بـ{h - ROOF:.2f} م، '
    if h < PLAT - .02: return s + f'تحت المنصة بـ{PLAT - h:.2f} م'
    if h < PLAT + .02: return s + 'على حافة المنصة'
    if h < AC: return s + f'فوق المنصة بـ{h - PLAT:.2f} م'
    cm = lambda x: f'{x * 100:.0f} سم' if x < .995 else f'{x:.1f} م'
    s = (f'سقف غرفة الدرج فوق الموية بـ{cm(HUT - h)}' if h < HUT else 'سقف غرفة الدرج تحت الموية') + '، ' + (f'وباقي من أرجل الخزان فوق الموية {cm(TANK0 - h)}' if h < TANK0 else f'وقاعدة الخزان تحت الموية بـ{cm(h - TANK0)}')
    return s + (f'، والبطل فوق الموية بـ{TANK1 - h:.1f} م' if 109 <= n <= 119 else '')

def check_water(shots):
    v = [(level(s['f0'] / FPS), level(s['f1'] / FPS)) for s in shots]; flat = [x for p in v for x in p]
    assert all(b >= a - 1e-9 for a, b in zip(flat, flat[1:])), 'the water drops'
    at = lambda n: v[n - 1]
    feet = {101: ROOF, 102: ROOF, 104: PLAT, 105: PLAT, 106: PLAT, 109: TANK1, 118: TANK1, 119: TANK1}    # where the hero stands
    for n, f in feet.items(): d = at(n)[1] - f; assert d < .65, (n, 'too deep', d); print(f'shot {n}: water {at(n)[0]:.2f}-{at(n)[1]:.2f} m, feet at {f:.2f}, depth {max(0, d):.2f}')
    assert at(97)[1] < ROOF + .25 and at(108)[1] > AC and at(122)[1] < HUT and at(123)[1] < TANK0, 'set heights'
    print('water never drops:', f'{flat[0]:.2f} -> {flat[-1]:.2f} m over {len(shots)} shots')

# shots where each thing may be named; anything else is a continuity slip
PROPS = {'الكشاف': [13, *range(34, 51), *range(80, 100)], 'الجوال': [8, 10, 11, 57, 58, 59, 79, *range(113, 117)], 'البطانية': range(123, 131), 'بطانية': range(123, 131), 'المشبك': [63, *range(118, 122)]}
OTHERS = {('بطانية', 55)}      # a family on another roof

def check_props(shots):
    for w, ok in PROPS.items():
        seen = [i + 1 for i, s in enumerate(shots) if any(re.search(r'(?<![ء-ي])[وبف]*' + w + r'(?![ء-ي])', v) for v in s['v'])]; bad = [n for n in seen if n not in ok and (w, n) not in OTHERS]; print(w, seen, 'WRONG' if bad else 'ok', bad or '')
    for n in range(75, 131):
        for v in shots[n - 1]['v']:
            if 'الجسر' in v: assert 'المكسور' in v or 'مكسور' in v or 'ما يبان من الجسر' in v, (n, v)
    t = [int(m[1]) * 60 + float(m[2]) for v in shots[118]['v'] for m in re.finditer(r'(\d):(\d\d\.\d)', clock(v))]; assert max(t) < shots[118]['f1'] / FPS, t; print('harness beats in 119', sorted(set(t)), 'shot ends', round(shots[118]['f1'] / FPS, 2))

def load():
    seqs = []; shots = []
    for ln in open(os.path.join(D, 'ep03_shots.txt'), encoding='utf-8'):
        p = [x.strip() for x in ln.strip().lstrip('#').split('|')]
        if not ln.strip(): continue
        if ln[0] == '#': assert len(p) == 4, ln; seqs.append(dict(title=p[0], place=p[1], storm=p[2], clock=p[3])); continue
        assert len(p) == 11 and all(p), (len(p), ln); shots.append(dict(f0=round(float(p[0]) * FPS), nar=p[1], v=p[2:], seq=len(seqs) - 1))
    for a, b in zip(shots, shots[1:] + [dict(f0=NF)]): a['f1'] = b['f0']
    return seqs, shots

def norm(s): return [FIX.get(w, w) for w in re.sub(r"[^a-z0-9' ]", ' ', s.lower()).split()]

def check(shots):
    W = json.load(open(os.path.join(D, 'ep03_words.json'))); said = [w[0] for w in W]; plan = [(w, i) for i, s in enumerate(shots) for w in norm(s['nar'])]
    bad = []
    if [w for w, _ in plan] != said:
        import difflib
        for op in difflib.SequenceMatcher(None, [w for w, _ in plan], said, autojunk=False).get_opcodes():
            if op[0] != 'equal': bad.append(('text', [w for w, _ in plan[op[1]:op[2]]], said[op[3]:op[4]], W[min(op[3], len(W) - 1)][1]))
    else:
        for (w, i), (_, a, b) in zip(plan, W):
            if a < shots[i]['f0'] / FPS - .05 or b > shots[i]['f1'] / FPS + .15: bad.append(('time', i + 1, w, round(a, 2), shots[i]['f0'] / FPS, shots[i]['f1'] / FPS))
    d = [s['f1'] - s['f0'] for s in shots]; assert min(d) > 0 and shots[0]['f0'] == 0 and sum(d) == NF
    return bad, d

def ts(f): t = f / FPS; return f'{int(t // 60)}:{t % 60:05.2f}'
AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
def clock(s): return re.sub(r'\b(\d{2,3}\.\d)\b(?! م)', lambda m: f'{int(float(m[1]) // 60)}:{float(m[1]) % 60:04.1f}', s)   # seconds inside a shot -> m:ss
def rich(s): return re.sub(r"[A-Za-z][A-Za-z0-9 ,.'%]*[A-Za-z]|\d[\d:.%]*", lambda m: f'<bdi dir="ltr">{m[0]}</bdi>', html.escape(s.translate(AR), quote=False))

def water_txt(n, s):
    a, b = level(s['f0'] / FPS), level(s['f1'] / FPS)
    return (f'{a:.1f} إلى {b:.1f} م. ' if b - a > .04 else f'{b:.1f} م. ') + where(b, n) + (f'. قمة الموجة {CREST[n]:.1f} م، تعدي وما ينزل المنسوب بعدها' if n in CREST else '')

PRI = {}
for name, a, b in [('الهروب للسطح', 40, 50), ('انهيار الجسر', 64, 75), ('الهليكوبتر الأولى تروح', 80, 87), ('الموجة تضرب السطح', 93, 104), ('طلوع الخزان', 105, 110), ('الإنقاذ الأخير', 111, 122)]:
    for n in range(a, b + 1): PRI[n] = name

def page():
    seqs, shots = load(); o = []; rows = ''
    for k, q in enumerate(seqs):
        S = [(i, s) for i, s in enumerate(shots) if s['seq'] == k]; a, b = S[0][1]['f0'], S[-1][1]['f1']
        rows += f'<tr><td><a href="#q{k + 1}">{k + 1}. {rich(q["title"])}</a></td><td><bdi dir="ltr">{ts(a)} – {ts(b)}</bdi></td><td>{(b - a) / FPS:.2f}</td><td>{len(S)}</td></tr>'
        o.append(f'<section id="q{k + 1}"><h3>{k + 1}. {rich(q["title"])}</h3><p class="env"><b>المكان:</b> {rich(q["place"])}<br><b>العاصفة والموية:</b> {rich(q["storm"])}<br><b>العداد:</b> {rich(q["clock"])}</p>')
        for i, s in S:
            o.append(f'<article><div class="hd"><b>#{i + 1}</b><bdi dir="ltr">{ts(s["f0"])} – {ts(s["f1"])}</bdi><span>{(s["f1"] - s["f0"]) / FPS:.2f} ث</span>' + (f'<em>أولوية: {PRI[i + 1]}</em>' if i + 1 in PRI else '') + f'</div><p class="nar" dir="ltr" lang="en">{html.escape(s["nar"])}</p><dl>'
                     + ''.join(f'<dt>{n}</dt><dd>{rich(v)}</dd>' for n, v in zip(KEYS, [clock(s['v'][0]), water_txt(i + 1, s)] + [clock(x) for x in s['v'][1:]])) + '</dl></article>')
        o.append('</section>')
    rows += f'<tr class="sum"><td>المجموع</td><td><bdi dir="ltr">0:00.00 – {ts(NF)}</bdi></td><td>{NF / FPS:.2f}</td><td>{len(shots)}</td></tr>'
    return open(os.path.join(D, 'ep03_page.html'), encoding='utf-8').read().replace('@@N@@', str(len(shots))).replace('@@SUM@@', rows).replace('@@SHOTS@@', ''.join(o))

if __name__ == '__main__':
    seqs, shots = load(); bad, d = check(shots)
    print(len(seqs), 'sequences', len(shots), 'shots; frames', sum(d), '=', round(sum(d) / FPS, 3), 's; audio', AUDIO, '; min/avg/max', *(round(x / FPS, 2) for x in (min(d), sum(d) / len(d), max(d))), '; >6s', [(i + 1, round(x / FPS, 1)) for i, x in enumerate(d) if x > 180])
    check_water(shots); check_props(shots)
    print('mismatches', len(bad), *bad, sep='\n')
    if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8').write(page())
