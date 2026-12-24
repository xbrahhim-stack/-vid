"""LAST ONE ALIVE - Episode 03 plan. ep03_shots.txt is the source of truth; ep03_words.json holds the heard words with their audio times.
python3 -m loa.ep03_plan [out.html]  -> checks every shot against the recording, then writes the review page"""
import html, json, os, re, sys
D = os.path.dirname(__file__); FPS = 30; AUDIO = 357.46; NF = 10724   # nearest whole frame above the audio end
KEYS = ['المشهد', 'حركة البطل', 'التعبير', 'حركة البيئة', 'الكاميرا', 'الإضاءة واللون', 'المؤثرات', 'الموسيقى', 'الانتقال']
FIX = {'twelve': '12'}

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
def rich(s): return re.sub(r"[A-Za-z][A-Za-z0-9 ,.'%]*[A-Za-z]|\d[\d:.%]*", lambda m: f'<bdi dir="ltr">{m[0]}</bdi>', html.escape(s.translate(AR), quote=False))

def page():
    seqs, shots = load(); o = []; rows = ''
    for k, q in enumerate(seqs):
        S = [(i, s) for i, s in enumerate(shots) if s['seq'] == k]; a, b = S[0][1]['f0'], S[-1][1]['f1']
        rows += f'<tr><td><a href="#q{k + 1}">{k + 1}. {rich(q["title"])}</a></td><td><bdi dir="ltr">{ts(a)} – {ts(b)}</bdi></td><td>{(b - a) / FPS:.2f}</td><td>{len(S)}</td></tr>'
        o.append(f'<section id="q{k + 1}"><h3>{k + 1}. {rich(q["title"])}</h3><p class="env"><b>المكان:</b> {rich(q["place"])}<br><b>العاصفة والموية:</b> {rich(q["storm"])}<br><b>العداد:</b> {rich(q["clock"])}</p>')
        for i, s in S:
            o.append(f'<article><div class="hd"><b>#{i + 1}</b><bdi dir="ltr">{ts(s["f0"])} – {ts(s["f1"])}</bdi><span>{(s["f1"] - s["f0"]) / FPS:.2f} ث</span></div><p class="nar" dir="ltr" lang="en">{html.escape(s["nar"])}</p><dl>'
                     + ''.join(f'<dt>{n}</dt><dd>{rich(v)}</dd>' for n, v in zip(KEYS, s['v'])) + '</dl></article>')
        o.append('</section>')
    rows += f'<tr class="sum"><td>المجموع</td><td><bdi dir="ltr">0:00.00 – {ts(NF)}</bdi></td><td>{NF / FPS:.2f}</td><td>{len(shots)}</td></tr>'
    return open(os.path.join(D, 'ep03_page.html'), encoding='utf-8').read().replace('@@N@@', str(len(shots))).replace('@@SUM@@', rows).replace('@@SHOTS@@', ''.join(o))

if __name__ == '__main__':
    seqs, shots = load(); bad, d = check(shots)
    print(len(seqs), 'sequences', len(shots), 'shots; frames', sum(d), '=', round(sum(d) / FPS, 3), 's; audio', AUDIO, '; min/avg/max', *(round(x / FPS, 2) for x in (min(d), sum(d) / len(d), max(d))), '; >6s', [(i + 1, round(x / FPS, 1)) for i, x in enumerate(d) if x > 180])
    print('mismatches', len(bad), *bad, sep='\n')
    if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8').write(page())
