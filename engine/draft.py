"""Storyboard draft from the real narration: timing.json (voice-over + SRT) -> a first story.json you then edit.

    python3 -m engine draft <project> [--aspect 9:16] [--force]
    (python3 -m engine ai <project> does the same when timing.json exists; `ai --scenes` keeps the old scene director)

Every shot is built from ITS OWN subtitle units, so the picture lands on what is being said:
  number in the unit            -> counter (the number exactly as spoken, cued on its word)
  country / city                -> real geomap (two cities -> route)                      (engine/suggest.find_geo, real data only)
  first / second / ... marker   -> list card
  "whereas / بينما / مقابل"      -> versus split screen
  people + action (story beat)  -> stage scene (engine/story_ai director)
  money, time, brain ...        -> icon card with the spoken word as its label
  people / millions / everyone  -> crowd
  short question                -> spoken title card (a re-hook)
  anything else                 -> the host on a set (wide / closeup in turn) with the key words popping in on their cue
Pacing: 3-8 s shots, never three of a kind in a row, a reaction closeup after a big claim, the set changes every few world shots,
and the last shot ends on a polaroid. Every `at` cue is a word copied from that shot's own units, so `plan` finds it.
It never invents facts: numbers and places come only from the narration; nothing is added that was not said."""
import json, os, re
from . import story_ai as SA, continuity as CT

# ------------------------------------------------------------------------------------------ text helpers
PUNCT = "،,.!؟?؛;:\"«»()[]…-–—'"
STOP = set("""في من على الى إلى عن مع هذا هذه ذلك تلك هو هي هم هن انا أنا انت أنت نحن كان كانت يكون تكون كانوا لكن لان لأن اللي الي التي الذي الذين
ما ماذا لماذا كيف متى اين أين هل قد لقد لم لن لا ثم او أو أي اي كل بعض عند عندما حتى إذا اذا لو بس يعني كمان وهو وهي فيه فيها منه منها عليه عليها له لها
بين بعد قبل ايضا أيضا جدا جداً كثير شي شيء اشي هنا هناك وش ايش إيش مش مو صار راح يصير احنا إحنا انتم إنتو كذا كده دا دي ده
قدام لقيت لقى هيبقى يبقى بيبقى عشان علشان بتاع برضه اللى دلوقتي بقى ليه ازاي إزاي كمان خلاص طيب يعني اوي أوي حاجة حاجه
the a an and or but of to in on at for with from by is are was were be been this that these those it its as so if then than there here what why how when who which""".split())
LIST_MARK = {"اولا": 1, "أولا": 1, "أولاً": 1, "اولاً": 1, "ثانيا": 2, "ثانياً": 2, "ثالثا": 3, "ثالثاً": 3, "رابعا": 4, "رابعاً": 4, "خامسا": 5, "خامساً": 5,
             "first": 1, "firstly": 1, "second": 2, "secondly": 2, "third": 3, "thirdly": 3, "fourth": 4, "fifth": 5}
ORD_AR = {SA.norm(k): v for k, v in {"أول": 1, "اول": 1, "ثاني": 2, "تاني": 2, "ثالث": 3, "تالت": 3, "رابع": 4, "خامس": 5}.items()}   # "أول خطوة: ..."
STEP_AR = {SA.norm(k) for k in ("خطوة", "خطوه", "نقطة", "نقطه", "سبب", "قاعدة", "قاعده", "حاجة", "حاجه", "نصيحة", "نصيحه", "طريقة", "طريقه")}
VS_MARK = ("بينما", "أما", "اما", "مقابل", "بالمقابل", "whereas", "versus", "vs")
CROWD = ("الناس", "البشر", "الملايين", "ملايين", "الجميع", "الكل", "معظم", "أغلب", "اغلب", "people", "everyone", "millions", "most")
FACT = ("لأول مرة", "لاول مرة", "أكبر", "اكبر", "أخطر", "اخطر", "أسرع", "اسرع", "أضخم", "اضخم", "رقم قياسي", "لم يسبق", "الأغرب", "الاغرب", "الغريب", "الغريب أن", "العجيب", "strange", "weird", "صدمة", "صدمه", "مستحيل",
        "first time", "biggest", "largest", "fastest", "record", "never", "shocking", "impossible")
CONCEPT = {   # stem -> icon of the `icon` card
    "فلوس": "money", "مال": "money", "اموال": "money", "أموال": "money", "دولار": "coins", "ريال": "coins", "راتب": "moneybag", "ثروه": "moneybag", "ثروة": "moneybag", "غني": "moneybag", "money": "money", "cash": "money", "salary": "moneybag", "rich": "moneybag",
    "وقت": "clock", "ساعه": "clock", "ساعة": "clock", "time": "clock", "صبر": "hourglass", "انتظار": "hourglass", "patience": "hourglass", "عقل": "brain", "دماغ": "brain", "مخ": "brain", "تفكير": "brain", "brain": "brain", "mind": "brain",
    "قلب": "heart", "حب": "heart", "love": "heart", "heart": "heart", "بيت": "house", "منزل": "house", "home": "house", "house": "house", "فكره": "bulb", "فكرة": "bulb", "idea": "bulb", "جوال": "phone", "هاتف": "phone", "phone": "phone",
    "خطر": "warning", "تحذير": "warning", "danger": "warning", "warning": "warning", "سر": "lock", "اسرار": "lock", "أسرار": "lock", "secret": "lock", "هدف": "target", "اهداف": "target", "أهداف": "target", "goal": "target",
    "نجاح": "trophy", "فوز": "trophy", "بطوله": "trophy", "success": "trophy", "win": "trophy", "كتاب": "book", "كتب": "book", "book": "book", "سياره": "car", "سيارة": "car", "car": "car", "هديه": "gift", "هدية": "gift", "gift": "gift",
    "ارتفاع": "chart_up", "نمو": "chart_up", "زياده": "chart_up", "growth": "chart_up", "rise": "chart_up", "انخفاض": "chart_down", "خساره": "chart_down", "خسارة": "chart_down", "loss": "chart_down", "انهيار": "chart_down", "crash": "chart_down",
    "تسوق": "shopping", "شراء": "shopping", "shopping": "shopping", "كمبيوتر": "laptop", "انترنت": "laptop", "internet": "laptop", "computer": "laptop", "عالم": "globe", "العالم": "globe", "world": "globe", "سؤال": "question", "question": "question",
    "مفتاح": "key", "key": "key", "نفط": "oil", "بترول": "oil", "oil": "oil", "ذهب": "gem", "كنز": "gem", "gold": "gem", "treasure": "gem", "صاروخ": "rocket", "rocket": "rocket", "حريق": "fire", "نار": "fire", "fire": "fire", "انفجار": "explosion",
    "اتفاق": "handshake", "صفقه": "handshake", "صفقة": "handshake", "deal": "handshake", "تاج": "crown", "ملك": "crown", "king": "crown", "سفينه": "ship", "سفينة": "ship", "ship": "ship", "بحث": "magnifier", "تحقيق": "magnifier", "search": "magnifier",
}
NUMW = re.compile(r"(?<![\w.])([0-9٠-٩][0-9٠-٩,٬.٫]*)(%|٪)?")
UNITW = {"مليون": "مليون", "مليار": "مليار", "الف": "ألف", "ألف": "ألف", "آلاف": "ألف", "تريليون": "تريليون", "million": "million", "billion": "billion", "thousand": "thousand", "trillion": "trillion",
         "دولار": "$", "dollar": "$", "dollars": "$", "usd": "$", "دولارا": "$", "دولاراً": "$", "$": "$", "ريال": "ريال", "جنيه": "جنيه", "درهم": "درهم", "يورو": "€", "بالمئة": "%", "بالمائة": "%", "percent": "%", "سنة": "سنة", "سنه": "سنة", "سنوات": "سنوات", "عام": "عام", "years": "years", "year": "years"}
AR_DIG = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")
WEAK_VERBS = {"count"}   # "the clock" reads as counting: not an action to stage
SETS_ROT = ["office", "home", "street", "city_modern", "park", "classroom", "kitchen", "neighborhood"]
HOST = dict(skin="tan", outfit="suit", color="#2F5A8A", tie="#C8242C", hair="short", hair_col="#2A1E16", nose="round")
GUEST = dict(skin="fair", outfit="dress", color="#C8504A", hair="bun", hair_col="#5A3A22", lashes=True, nose="button")


# PRO 4.12: the narration says someone works at something -> a work recipe (the character does it at a table)
WORK_GENERIC = ("يصنع", "صنع", "يصنعون", "صنعوا", "يسوي", "سوى", "سووا", "يسوون", "يجمعون", "يحضر", "حضر", "يجرب", "جرب", "يعمل", "يشتغل", "اشتغل", "make", "makes", "made", "making", "prepare", "prepared", "working", "worked")
WORK_VERBS = dict(mix_chem=("يخلط", "خلط", "mix", "mixed", "mixing"), cook=("يطبخ", "طبخ", "cook", "cooks", "cooked", "cooking", "bake", "baked", "baking"),
                  fix=("يصلح", "صلح", "يركب", "يخترع", "اخترع", "fix", "fixed", "fixing", "repair", "repaired", "invent", "invented", "build", "built"),
                  write=("يكتب", "كتب", "write", "writes", "wrote", "writing"),
                  dig=("يحفر", "حفر", "يحفرون", "حفروا", "dig", "digs", "digging", "dug"),
                  paddle=("يجدف", "جدف", "يجدفون", "جدفوا", "paddle", "paddled", "paddling", "rowed", "rowing"))
WORK_NOUNS = dict(mix_chem=("كيميائ", "كيماوي", "كيمياء", "كيميا", "مختبر", "معمل", "تجربة", "تجارب", "تركيبة", "chemical", "chemicals", "chemistry", "lab", "laboratory", "experiment", "experiments", "potion", "formula"),
                  cook=("طبخة", "وصفة", "مطبخ", "recipe", "kitchen", "meal", "dish", "soup"),
                  fix=("آلة", "الة", "ماكينة", "مكينة", "محرك", "جهاز", "اختراع", "machine", "engine", "device", "invention", "gadget"),
                  write=("رسالة", "مذكرات", "رواية", "قصيدة", "letter", "novel", "poem", "diary"),
                  fake_head=("رؤوس", "رووس", "راس", "رأس", "dummy", "dummies"),
                  make_raft=("طوف", "raft"))
WORK_FAIL = ("انفجر", "انفجرت", "انفجار", "فشل", "فشلت", "احترق", "احترقت", "تعطل", "خرب", "خربت", "boom", "exploded", "explode", "failed", "burned", "burnt", "blew")
WORK_RESULT = ("اكتشف", "اشتغلت", "اكتشاف", "فجأة", "فجأه", "نجح", "نجحت", "النتيجة", "ظهر", "ظهرت", "لمع", "واخيرا", "وأخيرا", "suddenly", "discovered", "success", "succeeded", "result", "finally") + WORK_FAIL


WORK_SHOT = dict(   # the prison-break recipes: night, and where the camera looks
    dig=dict(time="night", vent="none", char=dict(x=1242, face=.6), cam=dict(zoom=[1.3, 1.6], focus=[[1150, 700], [1180, 790]])),
    fake_head=dict(time="night"), make_raft=dict(time="night"),
    paddle=dict(time="night", ship=False, char=dict(x=960, face=.2), cam=dict(zoom=[1.2, 1.4], focus=[[960, 700], [960, 760]])))


def _wtok(w):
    w = SA.norm(strip_wa(clean(w).lower()))
    return w[2:] if w.startswith("ال") and len(w) > 4 else w


def _whit(tok, keys):
    for k in keys:
        k = SA.norm(k.lower())
        if tok == k or (len(k) >= 4 and tok.startswith(k)): return True
    return False


def find_work(text):
    """-> dict(recipe, fail, result_word) when the sentence has someone working at something, else None."""
    toks = [(_wtok(w), w) for w in words_of(text)]; toks = [(t, w) for t, w in toks if t]
    recipe = next((r for r, ks in WORK_VERBS.items() if any(_whit(t, ks) for t, _ in toks)), None)
    if recipe is None and any(_whit(t, WORK_GENERIC) for t, _ in toks):
        recipe = next((r for r, ks in WORK_NOUNS.items() if any(_whit(t, ks) for t, _ in toks)), None)
    if recipe is None: return None
    if recipe == "write" and not any(_whit(t, WORK_NOUNS["write"]) for t, _ in toks) and len(toks) > 10: return None   # a passing "wrote" in a long sentence
    fail = any(_whit(t, WORK_FAIL) for t, _ in toks)
    res = next((w for t, w in toks if _whit(t, WORK_RESULT)), None)
    return dict(recipe=recipe, fail=fail, result_word=res)


def clean(tok): return tok.strip(PUNCT)


def words_of(text): return [w for w in (clean(t) for t in text.split()) if w]


def strip_wa(w): return w[1:] if w.startswith(("و", "ف")) and len(w) > 3 else w


def key_words(text, n=2, avoid=()):
    """The most telling words of a unit (longest content words, original spelling, in spoken order)."""
    ws = words_of(text); cand = []
    for i, w in enumerate(ws):
        b = SA.norm(w); b2 = SA.norm(strip_wa(w))
        if len(b) < 4 or b in STOP or b2 in STOP or b.isdigit() or b in avoid or b2 in avoid: continue
        cand.append((len(b2) + (1 if b2.startswith("ال") else 0), i, w))   # "ال" words are nouns: they read best on screen
    best = sorted(cand, key=lambda c: -c[0])[:n]
    return [w for _, i, w in sorted(best, key=lambda c: c[1])]


def find_number(text):
    """-> dict(to, prefix, suffix, at) for the first number that is not a bare year, else None."""
    ws = text.split()
    for i, raw in enumerate(ws):
        tok = clean(raw).translate(AR_DIG); m = NUMW.match(tok)
        if not m: continue
        s = m.group(1).replace(",", ""); pct = bool(m.group(2))
        try: v = float(s)
        except ValueError: continue
        nxt = [SA.norm(clean(w)) for w in ws[i + 1:i + 3]]
        us = [UNITW[w] for w in nxt if w in UNITW]; unit = next((u for u in us if u != "$"), "$" if "$" in us else None)
        prev = SA.norm(clean(ws[i - 1])) if i else ""
        if unit is None and 1000 <= v <= 2099 and float(v).is_integer() and not pct: continue    # a year, not a quantity
        if v == 0: continue
        prefix = "$" if ("$" in us or "$" in raw or prev == "$") else ""
        suffix = "%" if (pct or unit == "%") else ("" if unit in (None, "$") else " " + unit)
        return dict(to=int(v) if float(v).is_integer() else v, prefix=prefix, suffix=suffix, at=clean(raw))
    return None


def find_year(text):
    m = re.search(r"(?<![\d٠-٩])((?:1[0-9]|20)[0-9]{2})(?![\d٠-٩])", text.translate(AR_DIG)); return m.group(1) if m else None


def is_question(text): return text.strip().endswith(("؟", "?"))


def has_fact(text): t = text.lower(); return any(f in t for f in FACT) or text.strip().endswith("!")


# ------------------------------------------------------------------------------------------ unit classification
def classify(u, ctx):
    """-> (kind, data) for one subtitle unit."""
    text = u["text"]; ws = words_of(text); nw = [SA.norm(w) for w in ws]
    if ws and (SA.norm(ws[0]) in {SA.norm(k) for k in LIST_MARK} or (ws[0].lower() in LIST_MARK)):
        n = LIST_MARK.get(ws[0], LIST_MARK.get(ws[0].lower(), next((v for k, v in LIST_MARK.items() if SA.norm(k) == SA.norm(ws[0])), 1)))
        return "list", dict(number=n, text=" ".join(ws[1:6]) or ws[0])
    if len(nw) > 1 and nw[0] in ORD_AR and nw[1] in STEP_AR: return "list", dict(number=ORD_AR[nw[0]], text=" ".join(ws[2:7]) or ws[0])
    num = find_number(text)
    if num: return "counter", num
    try:
        from .suggest import find_geo
        geo = find_geo(text)
    except Exception: geo = []
    if geo: return "geomap", geo
    for mk in VS_MARK:
        if mk in ws[1:-1]:
            k = ws.index(mk); a, b = ws[:k], ws[k + 1:]
            if len(a) >= 2 and len(b) >= 2: return "versus", ([w for w in a if SA.norm(w) not in STOP] or a, [w for w in b if SA.norm(w) not in STOP] or b)
    wk = find_work(text)
    if wk: return "work", wk
    b = SA.analyse(text, ctx["sa"])
    verbs = [v for v in b["verbs"] if v not in WEAK_VERBS]
    named = [p for p, _ in SA.find_all(SA.tokens(text), SA.LEX_PEOPLE)]
    if named: ctx["story_on"] = True     # once a person is named, later actions belong to the story
    if verbs and ctx.get("story_on"): return "story", b
    if any(c in nw or SA.norm(strip_wa(w)) in [SA.norm(x) for x in CROWD] for c in [SA.norm(x) for x in CROWD] for w in ws): return "crowd", None
    icons = []
    for w in ws:
        for s in SA.stems(w) | {w.lower()}:
            if s in CONCEPT and CONCEPT[s] not in [i[0] for i in icons]: icons.append((CONCEPT[s], w)); break
    if icons: return "icon", icons[:2]
    if is_question(text) and len(ws) <= 7: return "question", None
    return "plain", None


# ------------------------------------------------------------------------------------------ grouping units into shots
def group_units(units, kinds, lo=3.0, hi=8.0, target=5.0):
    groups = []; cur = []
    dur = lambda g: units[g[-1]]["end"] - units[g[0]]["start"]
    for i in range(len(units)):
        if not cur: cur = [i]; continue
        d_now, d_with = dur(cur), units[i]["end"] - units[cur[0]]["start"]
        lead_plain = kinds[cur[0]][0] == "plain"; this_plain = kinds[i][0] == "plain"
        join = (this_plain and d_with <= hi and (d_now < lo or (lead_plain and d_now < target))) or (not this_plain and lead_plain and d_now < 1.6 and d_with <= hi)
        if join and not this_plain: kinds[cur[0]] = kinds[i]   # a short plain lead-in joins the graphic that follows
        if join: cur.append(i)
        else: groups.append(cur); cur = [i]
    if cur: groups.append(cur)
    return groups


# ------------------------------------------------------------------------------------------ the draft
class Draft:
    def __init__(self, units, aspect):
        self.units = units; self.aspect = aspect; self.ctx = dict(sa=dict(cast={}, last=None)); self.shots = []; self.kinds_hist = []
        self.set_i = 0; self.world_since_set = 0; self.time_i = 0; self.want_react = False; self.notes = []; self.used_labels = set(); self.last_title = -99.0

    # --- helpers
    def word_time(self, ui, word):
        for w in self.units[ui]["words"]:
            if SA.norm(clean(w.get("w") or w.get("text") or "")) == SA.norm(clean(word)): return w.get("start", w.get("t"))
        return None

    def text(self, g): return " ".join(self.units[i]["text"] for i in g)
    def s(self, g): return [g[0], g[-1]] if len(g) > 1 else [g[0]]
    def t0(self, g): return self.units[g[0]]["start"]

    def place(self, g):
        b = SA.analyse(self.text(g), dict(cast={}, last=None))
        if b["place"]: self.cur_place = b["place"][0]; return self.cur_place
        if b["outdoor"]: self.cur_place = b["outdoor"]; return self.cur_place
        if getattr(self, "cur_place", None) and self.world_since_set < 4: return self.cur_place     # the story stays where it last said it was, for a while
        self.cur_place = None
        if self.world_since_set >= 3: self.set_i = (self.set_i + 1) % len(SETS_ROT); self.time_i += 1; self.world_since_set = 0
        return SETS_ROT[self.set_i]

    def labels(self, g, n=2, avoid=()):
        out = []; text = self.text(g)
        for k, w in enumerate(key_words(text, n, avoid)):
            lab = strip_wa(w)
            if SA.norm(lab) in self.used_labels and k: continue
            self.used_labels.add(SA.norm(lab)); out.append(dict(text=lab, at=w, color=("lime", "cream", "gold")[k % 3]))
        return out

    def push(self, sh, kind_tag):
        self.shots.append(sh); self.kinds_hist.append(kind_tag)

    def two_in_row(self, tag): return self.kinds_hist[-2:] == [tag, tag]

    # --- shot builders
    def world(self, g, prefer=None, emotion=None):
        text = self.text(g); st = self.place(g); time = ("night", "day")[self.time_i % 2]; self.world_since_set += 1
        kind = prefer or ("closeup" if (self.kinds_hist and self.kinds_hist[-1] == "wide") else "wide")
        if self.two_in_row(kind): kind = "wide" if kind == "closeup" else "closeup"
        emo = emotion or ("thinking" if is_question(text) else "shocked" if has_fact(text) else "calm")
        if kind == "closeup":
            sh = dict(kind="closeup", s=self.s(g), who="host", set=st, time=time, emotion=emo, pose="explain" if emo == "calm" else "think" if emo == "thinking" else "idle")
        else:
            chars = [dict(id="host", x=760, emotion=emo, pose="explain", face=.4)]
            if len(g) > 1 and (len(self.shots) % 3 == 1): chars.append(dict(id="guest", x=1240, emotion="thinking", face=-.5))
            sh = dict(kind="wide", s=self.s(g), set=st, time=time, chars=chars)
        labs = self.labels(g); yr = find_year(text)
        if labs: sh["labels"] = labs
        if yr and not any(yr in l["text"] for l in labs): sh["tag"] = yr
        if has_fact(text):
            fw = next((w for w in words_of(text) if any(SA.norm(f) in SA.norm(w) for f in FACT if " " not in f)), None)
            if fw and (not self.shots or "stamp" not in self.shots[-1]):
                sh["stamp"] = dict(text=strip_wa(fw), at=fw, color="red")
                if sh.get("labels"): sh["labels"] = sh["labels"][:1]           # the stamp takes the second label's place
            self.want_react = True
        self.push(sh, kind)

    def build(self):
        U = self.units; kinds = [classify(u, self.ctx) for u in U]; groups = group_units(U, kinds)
        for gi, g in enumerate(groups):
            k, data = kinds[g[0]]; text = self.text(g)
            b0 = SA.analyse(text, dict(cast={}, last=None))
            if b0["place"] or b0["outdoor"]:
                np_ = b0["place"][0] if b0["place"] else b0["outdoor"]
                if np_ != getattr(self, "cur_place", None): self.world_since_set = 0
                self.cur_place = np_
            if self.want_react and k == "plain":
                self.want_react = False; self.world(g, prefer="closeup", emotion="shocked"); continue
            if k == "counter":
                if self.two_in_row("counter"): self.world(g); continue
                v = dict(data); v["from"] = 0; at = v.pop("at"); v["at"] = at
                ws0 = words_of(self.units[g[0]]["text"]); wt = self.word_time(g[0], at)
                if ws0 and wt is not None and wt - self.units[g[0]]["start"] > .8 and SA.norm(ws0[0]) != SA.norm(at):
                    v["at"] = ws0[0]; v["dur"] = round(max(1.3, wt - self.units[g[0]]["start"] + .3), 2)   # counts up while it is said, lands on the number word
                num_ws = {SA.norm(data["at"])} | set(UNITW)
                cap = " ".join([w for w in words_of(text) if SA.norm(w) not in num_ws and w.lower() not in num_ws][:5])   # the number is already big on screen
                sh = dict(kind="counter", s=self.s(g), value=v); sh.update(caption=cap) if cap else None
                ic = next((CONCEPT[s] for w in words_of(text) for s in SA.stems(w) if s in CONCEPT), None)
                if ic: sh["icon"] = ic
                self.push(sh, "counter"); continue
            if k == "geomap":
                cities = [h for h in data if h[0] == "city"]; countries = [h for h in data if h[0] == "country"]
                if len(cities) >= 2:
                    spec = dict(style="documentary_dark", routes=[dict(places=[c[1] for c in cities[:4]], mode="great_circle", vehicle="plane", at="+0.3", dur=3.0, style="glow")])
                elif cities:
                    spec = dict(style="realistic", camera=[dict(view="world"), dict(view=dict(city=cities[0][1], span=3.0), at="+0.5", dur=2.2)], places=[dict(city=cities[0][1], at="+2.4")])
                else:
                    c = countries[0]; spec = dict(style="documentary_dark", camera=[dict(view="world"), dict(view=dict(country=c[1]), at="+1.0", dur=2.2)], highlight=[dict(country=c[1], at="+0.5")])
                self.push(dict(kind="geomap", s=self.s(g), **spec), "geomap"); continue
            if k == "list":
                self.push(dict(kind="list", s=self.s(g), number=data["number"], text=data["text"], who="host", emotion="confident"), "list"); continue
            if k == "versus":
                a, b = data; sh = dict(kind="versus", s=self.s(g), left=dict(who="host", title=" ".join(strip_wa(w) for w in a[:3]), emotion="smug", at=a[0]), right=dict(who="guest", title=" ".join(strip_wa(w) for w in b[:3]), emotion="worried", at=b[0]))
                self.push(sh, "versus"); self.notes.append(f"shot {len(self.shots) - 1}: versus titles were cut from the sentence, shorten them by hand"); continue
            if k == "work":
                self.push(self.work(g, data), "work"); continue
            if k == "story":
                sh = self.story(g, data)
                if sh: self.push(sh, "stage"); continue
            if k == "crowd" and not self.two_in_row("crowd"):
                cw = next((w for w in words_of(text) if SA.norm(strip_wa(w)) in [SA.norm(x) for x in CROWD] or SA.norm(w) in [SA.norm(x) for x in CROWD]), None)
                sh = dict(kind="crowd", s=self.s(g), count=18, emotion="neutral", highlight="host")
                if cw: sh["at"] = cw
                self.push(sh, "crowd"); continue
            if k == "icon" and not self.two_in_row("icon"):
                icons = [dict(name=ic, label=strip_wa(w), at=w) for ic, w in data]
                wt = self.word_time(g[0], data[0][1]); ws0 = words_of(self.units[g[0]]["text"])
                if wt is not None and wt - self.units[g[0]]["start"] > 1.2 and ws0: icons[0]["at"] = ws0[0]   # never a blank card while the sentence starts
                self.push(dict(kind="icon", s=self.s(g), icons=icons), "icon"); continue
            if k == "question" and self.t0(g) - self.last_title > 45:
                self.last_title = self.t0(g); self.push(dict(kind="title", s=self.s(g), text=text.strip()), "title"); continue
            self.world(g)
        self.finish()
        return self.shots

    def work(self, g, data):
        """The host does the job at a table; the camera pushes in on the hands; the result lands on its word."""
        from .work import SETS_FOR
        ch = dict(id="host", x=900, face=.3, pose=data["recipe"])
        rw = data.get("result_word")
        if rw:
            for ui in g:
                wt = self.word_time(ui, rw)
                if wt is not None and wt - self.t0(g) > 1.2: ch["result_at"] = rw; break
        if data.get("fail"): ch["result"] = "fail"
        self.world_since_set += 1
        sh = dict(kind="wide", s=self.s(g), set=SETS_FOR[data["recipe"]], time="day", chars=[ch], cam=dict(zoom=[1.3, 1.65], focus=[[900, 700], [900, 790]]))
        ex = WORK_SHOT.get(data["recipe"], {})
        ch.update(ex.get("char", {})); sh.update({k: v for k, v in ex.items() if k != "char"})
        return sh

    def story(self, g, b):
        D = SA.Director(self.ctx["sa"], self.aspect); D.set = self.place(g); D.beat(b)
        if not D.shots: return None
        sh = SA._merge(D.shots) if len(D.shots) > 1 else dict(D.shots[0])
        dur = self.units[g[-1]]["end"] - self.units[g[0]]["start"]
        sh["events"] = [dict(e, at="+%.2f" % (e["at"] * dur) if isinstance(e["at"], (int, float)) else e["at"]) for e in sh.get("events", [])]
        for k in ("w", "doorfix", "closeup_obj", "fxhint", "label", "talk"): sh.pop(k, None)
        for p in sh.get("props", []):
            if p["id"] == "__door__": p["id"] = "door0"
            if p.get("icon") == "door": p["s"] = max(p.get("s", 1), 2.8)   # a door people walk through, not a door icon
        for e in sh.get("events", []):
            if e.get("prop") == "__door__": e["prop"] = "door0"
        if not sh.get("cam"): sh.pop("cam", None)
        sh = {k: v for k, v in sh.items() if v is not None}; sh["kind"] = "stage"; sh["s"] = self.s(g)
        if not sh.get("actors") and not sh.get("angle"): sh.pop("angle", None)
        self.world_since_set += 1
        return sh

    def finish(self):
        if not self.shots: return
        last = self.shots[-1]
        if last["kind"] not in ("wide", "closeup"):   # the ending needs a world shot
            g = list(range(last["s"][0], last["s"][-1] + 1)); self.shots.pop(); self.kinds_hist.pop(); self.world(g, prefer="wide")
            last = self.shots[-1]
        g = list(range(last["s"][0], last["s"][-1] + 1)); ws = words_of(self.text(g))
        cue = ws[max(0, len(ws) // 2)] if ws else 0.6
        if self.kinds_hist and self.kinds_hist[-1] == "work" and ws: cue = ws[-1]   # let the work reach its result before the photo
        last["polaroid"] = dict(at=cue, who="host", caption=" ".join(ws[-6:]))
        last.pop("stamp", None)


def build(timing, aspect="16:9", title=None):
    units = [dict(i=s.get("i", k), text=s["text"], start=s["start"], end=s["end"], words=s.get("words") or []) for k, s in enumerate(timing["sentences"])]
    D = Draft(units, aspect); shots = D.build()
    cast = dict(host=HOST, guest=GUEST); cast.update(CT.cast_from_looks(D.ctx["sa"]["cast"]) if D.ctx["sa"]["cast"] else {})
    lang = "ar" if re.search("[؀-ۿ]", " ".join(u["text"] for u in units)) else "en"
    story = dict(title=title or (" ".join(words_of(units[0]["text"])[:5]) if units else "draft"), lang=lang, aspect=aspect, mood="mystery", music=True, captions=False, cast=cast, shots=shots,
                 look=dict(font_ar="cairo", font_en="montserrat", strict=True), auto_faces=True)   # 4.28: one font pair for the whole video
    return story, D.notes


def run(P, aspect=None, force=False):
    tp = os.path.join(P, "timing.json"); sp = os.path.join(P, "story.json")
    if not os.path.exists(tp): raise SystemExit("draft: no timing.json yet. Run: python3 -m engine srt " + P)
    if os.path.exists(sp) and not force:
        bk = os.path.join(P, "story.before_draft.json"); os.replace(sp, bk); print("kept the old story as", bk)
    timing = json.load(open(tp, encoding="utf-8")); story, notes = build(timing, aspect or "16:9")
    json.dump(story, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    cnt = Counter(s["kind"] for s in story["shots"])
    print(f"story.json drafted: {len(story['shots'])} shots for {len(timing['sentences'])} units ({timing.get('duration', 0):.0f} s)")
    print("  " + "  ".join(f"{k} {v}" for k, v in cnt.most_common()))
    for n in notes: print("  note:", n)
    print("next: python3 -m engine plan " + P + "   then stills, then edit what you want to change")
    return story
