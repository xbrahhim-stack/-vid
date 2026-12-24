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

def cm(x): return f'{x * 100:.0f} سم' if x < .995 else f'{x:.2f} م'

def lv(f): return round(level(f / FPS), 2)      # the one value (whole centimetres) that every printed height comes from

def where(h, n=0):
    if h < 1.35: return 'الشارع'
    if h < 3: return 'الدور الأرضي'
    if h < ROOF: return f'الدور {int(h // 3) + 1}' + (f'، تحت السطح بـ{cm(ROOF - h)}' if h > 22 else '')
    s = f'فوق السطح بـ{cm(h - ROOF)}، '
    if h < PLAT: return s + f'تحت المنصة بـ{cm(PLAT - h)}'
    if h == PLAT: return s + 'على حافة المنصة'
    if h < AC: return s + f'فوق المنصة بـ{cm(h - PLAT)}'
    s = (f'سقف غرفة الدرج فوق الموية بـ{cm(HUT - h)}' if h < HUT else f'سقف غرفة الدرج تحت الموية بـ{cm(h - HUT)}') + '، ' + (f'وباقي من أرجل الخزان فوق الموية {cm(TANK0 - h)}' if h < TANK0 else f'وقاعدة الخزان تحت الموية بـ{cm(h - TANK0)}')
    return s + (f'، والبطل فوق الموية بـ{cm(TANK1 - h)}' if 109 <= n <= 119 else '')

def check_water(shots):
    v = [(level(s['f0'] / FPS), level(s['f1'] / FPS)) for s in shots]; flat = [x for p in v for x in p]
    assert all(b >= a - 1e-9 for a, b in zip(flat, flat[1:])), 'the water drops'
    at = lambda n: v[n - 1]
    feet = {101: ROOF, 102: ROOF, 104: PLAT, 105: PLAT, 106: PLAT, 109: TANK1, 118: TANK1, 119: TANK1}    # where the hero stands
    for n, f in feet.items(): d = at(n)[1] - f; assert d < .65, (n, 'too deep', d); print(f'shot {n}: water {at(n)[0]:.2f}-{at(n)[1]:.2f} m, feet at {f:.2f}, depth {max(0, d):.2f}')
    assert at(97)[1] < ROOF + .25 and at(108)[1] > AC and at(122)[1] < HUT and at(123)[1] < TANK0, 'set heights'
    print('water never drops:', f'{flat[0]:.2f} -> {flat[-1]:.2f} m over {len(shots)} shots')

# shots where each thing may be named; anything else is a continuity slip
PROPS = {'الكشاف': [13, *range(34, 51), *range(80, 100)], 'الجوال': [2, 4, 8, 10, 11, 57, 58, 59, 79, *range(113, 117)], 'البطانية': range(123, 131), 'بطانية': range(123, 131), 'المشبك': [63, *range(118, 122)]}
OTHERS = {('بطانية', 55)}      # a family on another roof

def check_props(shots):
    for w, ok in PROPS.items():
        seen = [i + 1 for i, s in enumerate(shots) if any(re.search(r'(?<![ء-ي])[وبف]*' + w + r'(?![ء-ي])', v) for v in s['v'])]; bad = [n for n in seen if n not in ok and (w, n) not in OTHERS]; print(w, seen, 'WRONG' if bad else 'ok', bad or '')
    for n in PROPS['الجوال']: assert any('غلاف' in v for v in shots[n - 1]['v']), ('phone without its sleeve', n)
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
def clock(s): return re.sub(r'(?<![\d.:])(\d{2,3}\.\d)(?!\d)(?! م)', lambda m: f'{int(float(m[1]) // 60)}:{float(m[1]) % 60:04.1f}', s)   # seconds inside a shot -> m:ss
def rich(s): return re.sub(r"[A-Za-z][A-Za-z0-9 ,.'%]*[A-Za-z]|\d[\d:.%]*", lambda m: f'<bdi dir="ltr">{m[0]}</bdi>', html.escape(s.translate(AR), quote=False))

def water_txt(n, s):
    a, b = lv(s['f0']), lv(s['f1'])
    return (f'من {a:.2f} إلى {b:.2f} م. بنهاية اللقطة: ' if b > a else f'ثابت على {b:.2f} م. ') + where(b, n) + (f'. قمة الموجة {CREST[n]:.1f} م، تعدي وما ينزل المنسوب بعدها' if n in CREST else '')

PRI = {}
for name, a, b in [('الهروب للسطح', 40, 50), ('انهيار الجسر', 64, 75), ('الهليكوبتر الأولى تروح', 80, 87), ('الموجة تضرب السطح', 93, 104), ('طلوع الخزان', 105, 110), ('الإنقاذ الأخير', 111, 122)]:
    for n in range(a, b + 1): PRI[n] = name

T = lambda s: f'{int((s + 1e-6) // 60)}:{int((s + 1e-6) % 60):02d}'
def rows(r): return ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in t) + '</tr>' for t in r)
def met(x): return f'<span class="n">{x:.2f} م</span>'

def tables(shots):
    hit = lambda h: next(i for i in range(NF + 1) if level(i / FPS) >= h - 1e-9) / FPS
    ht = [('حافة السطح', ROOF, 'مع الموجة'), ('الجدار القصير', WALL, ''), ('المنصة', PLAT, 'وهو يتركها للسلم'), ('سطح العمارة الثانية', NEXT, 'الجسر بينهم انكسر قبلها 3:07'), ('التكييف', AC, ''), ('سقف غرفة الدرج', HUT, 'مع الموجة الثانية'), ('قاعدة الخزان، وهي أعلى الأرجل', TANK0, 'بعد ما نقذوه')]
    H = rows([(a, met(h), T(hit(h)) + (f'، {x}' if x else '')) for a, h, x in ht] + [('فوق الخزان', met(TANK1), 'ما توصله أبدا'), ('سطوح الناجين وبرج النهاية', 'أعلى من 30 م', 'ما توصلها')])
    rt = [(246.5, 'ورا التكييف، يمينه', ROOF), (248.0, 'متمسك بالماسورة', ROOF), (254.4, 'يزحف للشنطة', ROOF), (256.5, 'واقف على السطح', ROOF), (259.5, 'يخوض للمنصة ويطلعها', ROOF), (267.1, 'على المنصة', PLAT), (273.0, 'يخطي من المنصة للسلم', PLAT), (282.5, 'فوق الخزان', TANK1), (318.0, 'فوق الخزان، قبل الرفع', TANK1)]
    R = []
    for t, a, f in rt:
        h = lv(t * FPS); R.append((T(t), a, met(h), f'على رجوله {cm(h - f)}' if h > f else 'بمستوى رجوله' if h == f else f'تحت رجوله بـ{cm(f - h)}'))
    G = []
    for n in range(111, 131):
        a, b = lv(shots[n - 1]['f0']), lv(shots[n - 1]['f1']); g = lambda top, h: ('فوق الموية ' if top >= h else 'تحت الموية ') + cm(abs(top - h))
        assert round((TANK0 - b) - (HUT - b), 2) == .20 and b >= a; G.append((f'#{n}', met(a), met(b), g(HUT, b), g(TANK0, b)))
    assert lv(shots[121]['f1']) == 26.70 and hit(HUT) < hit(TANK0)
    W = json.load(open(os.path.join(D, 'ep03_words.json'))); k = 0; Z = []
    for n, s in enumerate(shots, 1):
        Z.append(f'<tr class="nx"><td>#{n}</td><td>{ts(s["f0"])}</td><td>{ts(s["f1"])}</td><td>{(s["f1"] - s["f0"]) / FPS:.2f}</td><td>{int(W[k][1] // 60)}:{W[k][1] % 60:05.2f}</td></tr><tr><td colspan="5" dir="ltr" lang="en">{html.escape(s["nar"])}</td></tr>'); k += len(norm(s['nar']))
    assert k == len(W)
    return dict(HT=H, ROUTE=rows(R), GAPS=rows(G), TIMES=''.join(Z))

def check_page(P, shots):
    """the tables on the page say the same as the shots"""
    assert '@@' not in P
    txt = re.sub('<[^>]+>', '', P); raw = [m[0] for m in re.finditer(r'(?<![\d.:,])[1-3]\d\d\.\d(?!\d)', txt)]; assert not raw, ('seconds left unconverted', raw)
    beats = re.findall(r'<tr><td>(\d:\d\d\.\d)</td><td>#(\d+)</td>', P); last = 0
    for t, n in beats:
        x = int(t[0]) * 60 + float(t[2:]); s = shots[int(n) - 1]; assert s['f0'] / FPS - .06 <= x < s['f1'] / FPS and x >= last, (t, n); last = x
        if abs(x - s['f0'] / FPS) > .06: assert any(t in clock(v) for v in s['v']), ('time in the table but not in the shot', t, n)
    print('rescue table:', len(beats), 'beats, all inside their shots and named there')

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
    P = open(os.path.join(D, 'ep03_page.html'), encoding='utf-8').read().replace('@@N@@', str(len(shots))).replace('@@SUM@@', rows).replace('@@SHOTS@@', ''.join(o))
    for a, b in tables(shots).items(): assert f'@@{a}@@' in P, a; P = P.replace(f'@@{a}@@', b)
    check_page(P, shots); return P

if __name__ == '__main__':
    seqs, shots = load(); bad, d = check(shots)
    print(len(seqs), 'sequences', len(shots), 'shots; frames', sum(d), '=', round(sum(d) / FPS, 3), 's; audio', AUDIO, '; min/avg/max', *(round(x / FPS, 2) for x in (min(d), sum(d) / len(d), max(d))), '; >6s', [(i + 1, round(x / FPS, 1)) for i, x in enumerate(d) if x > 180])
    check_water(shots); check_props(shots)
    print('mismatches', len(bad), *bad, sep='\n')
    if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8').write(page())
