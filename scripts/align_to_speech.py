"""Align SRT text to the REAL speech in voice.wav (pause detection + proportional word timing).
Writes <project>/timing.json with units = SRT cues. Usage: python3 scripts/align_to_speech.py <project_dir>
Run it before `plan`; do not re-run `srt` afterwards (it would overwrite timing.json)."""
import sys, json, re, difflib, numpy as np
sys.path.insert(0, __file__.rsplit('/scripts/', 1)[0])
from engine import timing as T
P = sys.argv[1]
x = T.load_audio(P + '/voice.wav'); L = len(x) / 16000
on, hop = T.speech_mask(x, 16000, 0.01)

def srt(path):
    out = []
    for b in open(path, encoding='utf-8-sig').read().replace('\r', '').strip().split('\n\n'):
        l = b.split('\n'); a, b2 = l[1].split(' --> '); out.append((tt(a), tt(b2), ' '.join(l[2:]).strip()))
    return out
def tt(s): h, m, r = s.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(r)

new = srt(P + '/subs.srt')
nw = []   # (raw, norm, srt_time_est)
for a, b, t in new:
    ws = t.split(); wt = np.array([T._weight(w) for w in ws]); cum = np.concatenate([[0], np.cumsum(wt)])[:-1] / wt.sum()
    for w, f in zip(ws, cum): nw.append((w, T.norm(w), a + (b - a) * f))
N = len(nw)
# ---- pauses (silent runs inside the voice)
off = ~on; pauses = []; i = 0
while i < len(off):
    if off[i]:
        j = i
        while j < len(off) and off[j]: j += 1
        if j - i >= 8: pauses.append(((i + j) / 2 * hop, (j - i) * hop, i * hop, j * hop))
        i = j
    else: i += 1
print('pauses', len(pauses))
first = np.where(on)[0][0] * hop; last = np.where(on)[0][-1] * hop
# ---- text breaks (after punctuation)
STR = re.compile(r'[.؟?!]$'); MED = re.compile(r'[،,:؛;]$')
breaks = [(k, 2 if STR.search(nw[k][0]) else 1) for k in range(N - 1) if STR.search(nw[k][0]) or MED.search(nw[k][0])]
# cue boundaries that fall right after punctuation-free words are NOT pauses; only punctuation breaks anchor
# speech-active cumulative time and weights
act = np.cumsum(on) * hop; totact = act[-1]
wts = np.array([T._weight(w[0]) for w in nw]); cw = np.concatenate([[0], np.cumsum(wts)]); tot = cw[-1]
def t_of_active(a):  # time at which cumulative active speech equals a
    return np.searchsorted(act, a) * hop
# expectation per break: blend of SRT estimate and global proportional position
def expect(k): 
    g = t_of_active(cw[k + 1] / tot * totact); return .5 * nw[k + 1][2] + .5 * g
# DP monotone matching breaks -> pauses
B = len(breaks); Pn = len(pauses)
INF = 1e9
cost = np.full((B + 1, Pn + 1), INF); back = {}
# state (j, p): processed j breaks, last used pause index p (p=0 none)
cost[0, 0] = 0
SKIP = 1.6
best_prev = None
import math
dp = [dict() for _ in range(B + 1)]; dp[0] = {-1: (0.0, None)}
for j in range(B):
    e = expect(breaks[j][0]); strength = breaks[j][1]
    cur = {}
    # candidate pauses within window
    cand = [p for p in range(Pn) if abs(pauses[p][0] - e) < 3.0 and pauses[p][1] >= (.18 if strength == 2 else .12)]
    for pp, (c, _) in dp[j].items():
        # skip
        v = c + SKIP * (strength == 2 and 1.0 or .35)
        if pp not in cur or v < cur[pp][0]: cur[pp] = (v, (pp, 'skip'))
        for p in cand:
            if p <= pp: continue
            d = abs(pauses[p][0] - e)
            v = c + d * .6 - min(pauses[p][1], .8) * 1.2 * (1 if strength == 2 else .6)
            if p not in cur or v < cur[p][0]: cur[p] = (v, (pp, p))
    dp[j + 1] = cur
    # prune: keep best 60 states
    if len(cur) > 60: dp[j + 1] = dict(sorted(cur.items(), key=lambda kv: kv[1][0])[:60])
# backtrack
st = min(dp[B], key=lambda s: dp[B][s][0]); anchors = {}
for j in range(B, 0, -1):
    c, bk = dp[j][st]; pp, p = bk
    if p != 'skip': anchors[breaks[j - 1][0]] = p
    st = pp
print('anchored', len(anchors), 'of', B)
# ---- pass 2: extra anchors from long pauses (snap to nearest phrase-ish word boundary)
def seg_times(anc):
    ssw = [0] + [k + 1 for k, _ in anc]
    sst = [first] + [pauses[p][3] for _, p in anc]
    set_ = [pauses[p][2] for _, p in anc] + [last]
    tw = np.zeros(N)
    for s in range(len(ssw)):
        a = ssw[s]; b = ssw[s + 1] if s + 1 < len(ssw) else N
        t0, t1 = sst[s], set_[s]
        if t1 <= t0: t1 = t0 + .3 * (b - a)
        i0, i1 = int(t0 / hop), int(t1 / hop); ac = np.where(on[i0:i1])[0]
        w = wts[a:b]; cum = np.concatenate([[0], np.cumsum(w)])[:-1] / w.sum()
        for k in range(a, b):
            f = cum[k - a]
            tw[k] = (i0 + ac[min(len(ac) - 1, int(f * len(ac)))]) * hop if len(ac) > 5 else t0 + f * (t1 - t0)
    return tw
cue_end_words = set()
c = 0
for a_, b_, t_ in new:
    c += len(t_.split()); cue_end_words.add(c - 1)
anc = sorted(anchors.items()); used = {p for _, p in anc}
for it in range(2):
    tw = seg_times(anc); usedw = {k for k, _ in anc}; add = []
    for p, (pc, pl, ps, pe) in enumerate(pauses):
        if p in {q for _, q in anc} or pl < .4: continue
        # word whose start is nearest the pause end
        k0 = int(np.argmin(np.abs(tw - pe)))   # word starting right after the pause
        if k0 == 0 or abs(tw[k0] - pe) > 1.5: continue
        cands = [k0 + d for d in range(-4, 5) if 1 <= k0 + d < N]
        def sc(k): 
            br = k - 1  # break after word k-1
            bonus = (0 if br in cue_end_words else .35) + (0 if (STR.search(nw[br][0]) or MED.search(nw[br][0])) else .15)
            return abs(tw[k] - pe) + bonus
        kb = min(cands, key=sc)
        if abs(tw[kb] - pe) <= 1.2: add.append((kb - 1, p))
    allanc = sorted(set(anc) | set(add), key=lambda z: z[0])
    # keep monotone in both word and pause
    clean = []; lastp = -1
    for k, p in allanc:
        if p > lastp and (not clean or k > clean[-1][0]): clean.append((k, p)); lastp = p
    anc = clean
print('anchors after pass2', len(anc))
tw = seg_times(anc)
sents = []; k0 = 0
for u, (ca, cb, ct) in enumerate(new):
    n_ = len(ct.split()); a = k0; b = k0 + n_; k0 = b
    ws = nw[a:b]; st_ = float(tw[a]); en = float(tw[b]) - .03 if b < N else last
    words = [dict(w=w[0], n=w[1], t=round(float(tw[a + k]), 3)) for k, w in enumerate(ws)]
    sents.append(dict(i=u, text=' '.join(w[0] for w in ws), start=round(st_, 3), end=round(max(en, st_ + .15), 3), words=words))
js = dict(duration=round(L, 3), method='srt', matched=1.0, offset=0.0, speech_cover=None, cues=len(new), sentences=sents)
json.dump(js, open(P + '/timing.json', 'w'), ensure_ascii=False, indent=1)
# diagnostics
d = [abs(tw[k] - nw[k][2]) for k in range(N)]
print('words', N, 'units', len(sents), 'median |new-srt est|', np.median(d), 'max', max(d))
at_pause = sum(1 for k, p in anc)
print('unit starts:', [round(s['start'], 1) for s in sents[:6]], 'last end', sents[-1]['end'])
