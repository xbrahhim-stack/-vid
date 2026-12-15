"""PRO 3.0 VISUAL INTELLIGENCE ENGINE: text -> directed story.json.

    python3 -m engine ai <project> [--text script.txt] [--aspect 9:16]

Reads the story text (Arabic or English; or <project>/script.txt) and, when <project>/timing.json exists (from the voice-over + SRT), maps the scenes onto the real
sentence timings; otherwise it writes its own timing + a silent voice track so the film can be previewed.
It analyses each sentence: characters, verbs (actions), places, objects, emotion; then chooses set, framing (wide -> medium -> close-up ...), camera move, props,
stage events, effects and sound, and keeps the same character looks across all scenes (continuity.py).

Rule-based by design (a transparent lexicon of ~150 Arabic/English concepts, see LEX_*): predictable, offline, editable - the generated story.json is a normal story file.
Anything the lexicon does not know becomes a calm medium shot of the narrator with the detected object, never a wrong object."""
import json, os, re
from . import continuity as CT

AR_DIAC = re.compile(r"[ً-ْـ]")


def norm(w):
    w = AR_DIAC.sub("", w.strip().lower()); w = re.sub("[أإآٱ]", "ا", w).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub(r"[^\w]", "", w)


def stems(tok):
    t = norm(tok); out = {t}
    for p in ("ال", "و", "ف", "ب", "ل", "ك", "س", "وال", "بال", "لل", "فال", "كال", "ولل"):
        if t.startswith(p) and len(t) > len(p) + 1: out.add(t[len(p):])
    for sfx in ("ها", "هم", "ه", "ك", "ي", "ات", "ون", "ين", "ان", "ا", "ت", "وا"):
        for s in list(out):
            if s.endswith(sfx) and len(s) > len(sfx) + 2: out.add(s[:-len(sfx)])
    return out


# ---------------------------------------------------------------------------------- lexicon
LEX_PEOPLE = {  # word -> (id, look)
    "رجل": ("man", dict(skin="tan", outfit="jacket", color="#4A5A7A", hair="short", nose="round")), "man": ("man", None), "guy": ("man", None),
    "امراه": ("woman", dict(skin="fair", outfit="dress", color="#B04A7A", hair="long", lashes=True, nose="button")), "woman": ("woman", None), "سيده": ("woman", None), "فتاه": ("girl", dict(skin="fair", outfit="dress", color="#4FB3A8", hair="pigtails", lashes=True, build="teen", freckles=True)),
    "طفل": ("kid", dict(skin="tan", outfit="tshirt", color="#E8761E", hair="short", build="kid", nose="button")), "ولد": ("kid", None), "child": ("kid", None), "boy": ("kid", None), "بنت": ("girl", None), "طفله": ("girl", None), "girl": ("girl", None),
    "عجوز": ("elder", dict(skin="olive", outfit="cardigan", color="#8A6A4A", build="elder", hair="receding", moustache="walrus", item="cane")), "شيخ": ("elder", None), "جد": ("elder", None), "old": ("elder", None),
    "شرطي": ("police", dict(role="police", build="heavy", moustache="pencil")), "شرطه": ("police", None), "police": ("police", None), "cop": ("police", None),
    "لص": ("thief", dict(skin="olive", outfit="hoodie2", color="#3A3A44", hat="beanie", hat_col="#1E1C24", build="slim", nose="pointed")), "حرامي": ("thief", None), "سارق": ("thief", None), "thief": ("thief", None), "robber": ("thief", None),
    "طبيب": ("doctor", dict(role="doctor", skin="light", nose="round")), "دكتور": ("doctor", None), "doctor": ("doctor", None), "ممرض": ("nurse", dict(role="nurse", skin="fair", lashes=True)), "nurse": ("nurse", None),
    "محقق": ("detective", dict(role="detective", build="tall", nose="long")), "detective": ("detective", None), "قاضي": ("judge", dict(role="judge", build="elder", moustache="walrus")), "judge": ("judge", None),
    "محامي": ("lawyer", dict(role="lawyer", nose="long")), "lawyer": ("lawyer", None), "صحفي": ("reporter", dict(role="journalist")), "مراسل": ("reporter", dict(role="reporter")), "journalist": ("reporter", None),
    "سائق": ("driver", dict(role="driver")), "driver": ("driver", None), "حارس": ("guard", dict(role="guard", build="stocky")), "guard": ("guard", None), "طيار": ("pilot", dict(role="pilot")), "pilot": ("pilot", None),
    "طباخ": ("chef", dict(role="chef", build="heavy")), "chef": ("chef", None), "مهندس": ("engineer", dict(role="engineer")), "engineer": ("engineer", None), "عامل": ("worker", dict(role="worker", build="muscular")), "worker": ("worker", None),
    "عالم": ("scientist", dict(role="scientist")), "scientist": ("scientist", None), "مدير": ("boss", dict(role="ceo", build="stocky")), "boss": ("boss", None), "موظف": ("clerk", dict(outfit="polo", color="#3B8A5A", glasses=True, nose="long")), "clerk": ("clerk", None),
    "صاحب": ("owner", dict(outfit="suit", color="#5A4A3A", hair="slick", moustache="handlebar", build="heavy")), "مدرس": ("teacher", dict(role="teacher")), "teacher": ("teacher", None), "طالب": ("student", dict(outfit="hoodie", color="#2F6ACB", build="teen", backpack="#C8242C")), "student": ("student", None),
}
LEX_VERBS = {  # concept -> stems (normalised); matched against token stems
    "enter": ("دخل", "تدخل", "يدخل", "اقتحم", "enter", "entered", "walked into", "went into"), "exit": ("خرج", "غادر", "exit", "left", "exited"), "pick": ("سحب", "اخذ", "التقط", "حمل", "امسك", "تناول", "grabbed", "took", "picked", "pulled", "withdrew"),
    "drive": ("ركب", "قاد", "سافر", "drove", "boarded", "rode"), "sit": ("جلس", "جلست", "sat", "seated"), "lie": ("استلقي", "نام", "نامت", "lay", "slept"), "run": ("ركض", "جري", "هرب", "فر", "اسرع", "ran", "fled", "rushed", "hurried"),
    "walk": ("مشي", "سار", "تمشي", "walked", "strolled"), "give": ("اعطي", "سلم", "ناول", "gave", "handed"), "open": ("فتح", "opened"), "close": ("اغلق", "اقفل", "closed", "slammed"), "phone": ("اتصل", "كلم", "phoned", "called", "dialed"),
    "type": ("كتب", "طبع", "typed", "wrote"), "handshake": ("صافح", "shook"), "hug": ("عانق", "احتضن", "hugged"), "fall": ("سقط", "وقع", "fell", "tripped"), "jump": ("قفز", "jumped"), "drop": ("اسقط", "رمي", "الق", "dropped", "threw"),
    "push": ("دفع", "pushed"), "explode": ("انفجر", "انفجار", "exploded", "blew"), "cry": ("بكي", "cried", "wept"), "laugh": ("ضحك", "laughed"), "shout": ("صرخ", "shouted", "screamed"), "arrest": ("قبض", "اعتقل", "arrested"),
    "wait": ("انتظر", "waited"), "stand": ("وقف", "stood"), "see": ("شاهد", "راي", "نظر", "saw", "looked", "watched"), "think": ("فكر", "thought"), "count": ("عد", "counted"),
}
LEX_EMO = {"مسرعا": "nervous", "بسرعه": "nervous", "خائفا": "scared", "خايف": "scared", "خوف": "scared", "غاضبا": "angry", "غضب": "angry", "سعيدا": "happy", "فرح": "happy", "حزينا": "sad", "حزن": "sad", "متوترا": "nervous",
           "مندهشا": "surprise", "صدمه": "shock", "قلق": "worried", "ضحك": "laugh", "بكي": "cry", "hurriedly": "nervous", "angrily": "angry", "happily": "happy", "sadly": "sad", "afraid": "scared", "scared": "scared", "nervous": "nervous"}
LEX_PLACE = {  # word -> (interior set, building icon, exterior set)
    "بنك": ("bank", "bank", "street"), "مصرف": ("bank", "bank", "street"), "bank": ("bank", "bank", "street"), "مستشفي": ("hospital", "hospital", "street"), "hospital": ("hospital", "hospital", "street"),
    "مدرسه": ("classroom", "school", "neighborhood"), "school": ("classroom", "school", "neighborhood"), "جامعه": ("classroom", "university", "street"), "محكمه": ("court", "courthouse", "street"), "court": ("court", "courthouse", "street"),
    "سجن": ("prison", "prison", "street"), "prison": ("prison", "prison", "street"), "jail": ("prison", "prison", "street"), "مطار": ("airport", "airport", "highway"), "airport": ("airport", "airport", "highway"),
    "محطه": ("train_station", None, None), "station": ("train_station", None, None), "ميناء": ("port", None, None), "port": ("port", None, None), "مصنع": ("factory", "warehouse", "street"), "factory": ("factory", "warehouse", "street"),
    "مستودع": ("warehouse", "warehouse", "street"), "warehouse": ("warehouse", "warehouse", "street"), "مكتب": ("office", "office_tower", "street"), "office": ("office", "office_tower", "street"),
    "منزل": ("home", "house_pro", "neighborhood"), "بيت": ("home", "house_pro", "neighborhood"), "home": ("home", "house_pro", "neighborhood"), "house": ("home", "house_pro", "neighborhood"), "مطعم": ("kitchen", "restaurant", "street"), "restaurant": ("kitchen", "restaurant", "street"),
    "متجر": ("mall", "shop", "street"), "محل": ("mall", "shop", "street"), "مول": ("mall", "shop", "street"), "shop": ("mall", "shop", "street"), "mall": ("mall", "shop", "street"), "مختبر": ("lab", None, None), "lab": ("lab", None, None),
    "قصر": ("hall", "mansion", "neighborhood"), "فندق": ("office", "hotel", "street"), "hotel": ("office", "hotel", "street"), "مركز": ("police_station", "police_station", "street"), "قسم": ("police_station", "police_station", "street"),
}
LEX_OUTDOOR = {"شارع": "street", "street": "street", "غابه": "forest", "forest": "forest", "صحراء": "desert", "desert": "desert", "حديقه": "park", "park": "park", "جبل": "mountains", "ثلج": "snow", "snow": "snow", "زقاق": "alley", "alley": "alley",
               "سريع": "highway", "highway": "highway", "حي": "neighborhood", "neighborhood": "neighborhood", "مهجور": "abandoned", "abandoned": "abandoned", "سوق": "souq", "market": "souq", "مدينه": "city_modern", "city": "city_modern", "بحر": "sea", "sea": "sea", "قريه": "village"}
LEX_OBJ = {  # word -> icon
    "حقيبه": "suitcase", "bag": "suitcase", "case": "suitcase", "suitcase": "suitcase", "اموال": "banknote", "نقود": "banknote", "فلوس": "banknote", "money": "banknote", "cash": "cash_stack", "سياره": "car_sedan", "car": "car_sedan",
    "هاتف": "smartphone", "جوال": "smartphone", "phone": "smartphone", "حاسوب": "computer", "كمبيوتر": "computer", "computer": "computer", "كتاب": "book_stack", "book": "book_stack", "مفتاح": "key_gold", "key": "key_gold", "وثيقه": "contract", "عقد": "contract",
    "contract": "contract", "document": "contract", "صوره": "photo", "photo": "photo", "خريطه": "map_sheet", "map": "map_sheet", "كاميرا": "camera_tripod", "camera": "film_camera", "باب": "door", "door": "door", "كرسي": "chair", "chair": "chair", "سرير": "bed",
    "bed": "bed", "اريكه": "sofa", "sofa": "sofa", "مصباح": "lamp", "مظله": "umbrella", "ساعه": "wristwatch", "خزنه": "safe", "safe": "safe", "بصمه": "fingerprint", "كاميرات": "cctv", "طاوله": "table", "table": "table", "ملف": "folder", "file": "folder",
    "هديه": "gift_box", "gift": "gift_box", "محفظه": "wallet", "wallet": "wallet", "كوب": "cup", "قهوه": "cup", "coffee": "cup", "دراجه": "bicycle", "bike": "bicycle", "شاحنه": "truck_box", "truck": "truck_box", "حافله": "bus", "bus": "bus", "طائره": "airliner", "plane": "airliner",
    "قطار": "train", "train": "train", "سفينه": "boat", "boat": "boat", "اسعاف": "ambulance", "ambulance": "ambulance", "مكبر": "magnifier", "ميكروفون": "microphone", "مطرقه": "hammer",
}
PRECIOUS = ("banknote", "cash_stack", "contract", "key_gold", "photo", "safe", "wallet", "fingerprint", "map_sheet", "suitcase")
VEHICLES = ("car_sedan", "taxi", "car_police", "truck_box", "bus", "ambulance", "bicycle", "motorcycle")
SPLIT = re.compile(r"[،,;؛]|\bثم\b|\bوبعدها\b|\bوبعد ذلك\b|\bthen\b|\band then\b|\bafter that\b|\bbefore\b")
SENT = re.compile(r"(?<=[\.\!\?؟])\s+|\n+")


def tokens(text): return [t for t in re.split(r"\s+", text) if t]


def find_verbs(toks):
    out = []
    for i, tk in enumerate(toks):
        st = stems(tk); st |= {s2 for s in list(st) for s2 in (s[1:] if s.startswith("ي") or s.startswith("ت") else s,)}
        for concept, words in LEX_VERBS.items():
            if any(w in st for w in words if " " not in w) or (" ".join(toks[i:i + 2]).lower() in words): out.append((concept, i)); break
    return out


def find_all(toks, table):
    out = []
    for i, tk in enumerate(toks):
        for s in stems(tk) | {tk.lower()}:
            if s in table: out.append((s, i)); break
    return out


# ---------------------------------------------------------------------------------- beats
def analyse(text, ctx):
    """One clause -> a beat dict {kind, who, verbs, objs, place, emo, text}. ctx remembers the last subject / place / carried object."""
    toks = tokens(text); verbs = find_verbs(toks); people = find_all(toks, LEX_PEOPLE); objs = [LEX_OBJ[s] for s, _ in find_all(toks, LEX_OBJ)]
    places = find_all(toks, LEX_PLACE); outd = find_all(toks, LEX_OUTDOOR); emo = next((LEX_EMO[s] for s, _ in find_all(toks, LEX_EMO)), None)
    who = []
    for s, _ in people:
        pid, look = LEX_PEOPLE[s]
        if look is None: pid2 = pid; look = next(v[1] for k, v in LEX_PEOPLE.items() if v[0] == pid2 and v[1])
        if pid not in who: who.append(pid)
        ctx["cast"].setdefault(pid, look)
    if not who and ctx.get("last"): who = [ctx["last"]]
    if not who and verbs: ctx["cast"].setdefault("man", LEX_PEOPLE["رجل"][1]); who = ["man"]
    if who: ctx["last"] = who[0]
    money = any(o in ("banknote", "cash_stack") for o in objs)
    objs = [o for o in objs if not (o == "suitcase" and money)] if False else objs
    place = LEX_PLACE[places[0][0]] if places else None; outdoor = LEX_OUTDOOR[outd[0][0]] if outd else None
    return dict(text=text, who=who, verbs=[v for v, _ in verbs], objs=objs, place=place, outdoor=outdoor, emo=emo, money=money, words=len(toks))


# ---------------------------------------------------------------------------------- directing
ANGLE_CYCLE = {"establish": ["wide", "high_angle", "wide"], "action": ["medium", "side_view", "medium", "low_angle"], "react": ["close_up", "medium", "over_the_shoulder"], "object": ["close_up", "extreme_close_up"], "escape": ["low_angle", "side_view", "rear_view", "medium"]}


class Director:
    def __init__(self, ctx, aspect):
        self.ctx = ctx; self.shots = []; self.set = "street"; self.inside = None; self.hist = []; self.carry = None; self.narrow = aspect != "16:9"; self.car_made = False

    def pick_angle(self, kind):
        for a in ANGLE_CYCLE[kind] + ["medium"]:
            if a != (self.hist[-1] if self.hist else None) and self.hist[-2:].count(a) < 1: self.hist.append(a); return a
        self.hist.append("medium"); return "medium"

    def add(self, kind="stage", frac=1.0, **kw): self.shots.append(dict(kind=kind, w=frac, **kw))

    # --- reusable layouts (design coordinates: 16:9; the engine re-lays them out for 9:16)
    def exterior(self, bld_icon, bld_s=1.9):
        floor = 1000; return dict(set="street" if bld_icon != "house_pro" else "neighborhood", time="day", decor=[{"icon": bld_icon, "x": 1400, "y": floor - 60 * bld_s, "s": bld_s}])

    def beat(self, b):
        ctx = self.ctx; who = b["who"][0] if b["who"] else None; V = b["verbs"]; objs = b["objs"]; emo = b["emo"]
        if b["place"] and ("enter" in V or "exit" not in V and not V):
            interior, bld, ext = b["place"]
            if bld and "enter" in V:
                self.add(**self.exterior(bld), angle=self.pick_angle("establish"), actors=[dict(id=who, x=300)], props=[{"id": "gate", "icon": "door", "x": 1400, "y": 1000 - 80 * .9, "s": .9, "layer": "back"}],
                         events=[dict(at=.06, do="walk_to", who=who, x=1400, dur=.45), dict(at=.52, do="enter", who=who, prop="gate")], label=None)
                self.set = interior; self.inside = interior
                self.add(set=interior, actors=[dict(id=who, x=360)], events=[dict(at=.05, do="exit", who=who, prop="__door__", x=860)], angle=self.pick_angle("action"), cam={"move": "dolly_in"}, props=[{"id": "__door__", "icon": "door", "x": 320, "s": .8, "layer": "back"}], doorfix=True)
                return
            self.set = interior; self.inside = interior
        if b["outdoor"]: self.set = b["outdoor"]; self.inside = None
        if "arrest" in V:
            cop = "police" if "police" in ctx["cast"] else None
            if not cop: ctx["cast"].setdefault("police", LEX_PEOPLE["شرطي"][1]); cop = "police"
            self.add(set=self.set, actors=[dict(id=who, x=1300, face=-.7, emotion="scared"), dict(id=cop, x=300)], props=[{"id": "cuffs", "icon": "handcuffs", "x": 960, "s": .35, "y": 700}], events=[dict(at=.1, do="walk_to", who=cop, x=1000, dur=.4), dict(at=.55, do="fx", name="impact", x=1150, y=700, k=.8)], angle=self.pick_angle("react"))
            return
        if "pick" in V and objs:
            obj = next((o for o in objs if o not in VEHICLES), objs[0]); icon = "cash_case" if (b["money"] or obj in ("banknote", "cash_stack", "suitcase")) else obj; self.carry = icon
            self.add(set=self.set, actors=[dict(id=who, x=420)], props=[{"id": "obj", "icon": icon, "x": 1000, "s": .55}], events=[dict(at=.08, do="walk_to", who=who, x=860, dur=.4), dict(at=.5, do="pick", who=who, prop="obj"), dict(at=.62, do="emotion", who=who, emotion=emo or "greedy")], angle=self.pick_angle("action"), cam={"move": "follow", "who": who})
            if icon in ("cash_case",) or obj in PRECIOUS:
                self.add(set=self.set, actors=[], props=[{"id": "obj", "icon": icon, "x": 960, "y": 600, "s": 1.35, "shadow": False}, {"id": "m1", "icon": "banknote", "x": 760, "y": 880, "s": .5, "rot": -12, "shadow": False}, {"id": "m2", "icon": "cash_stack", "x": 1180, "y": 880, "s": .5, "shadow": False}],
                         angle=None, dof={"blur": 10}, cam={"zoom": [1.02, 1.18], "focus": [[960, 540], [960, 540]]}, events=[dict(at=.2, do="fx", name="glow", x=960, y=640, k=1.1, dur=1.4)], closeup_obj=True)
            return
        veh = next((o for o in objs if o in VEHICLES), None)
        if veh or "drive" in V:
            veh = veh or "car_sedan"; self.set = "street" if self.set not in ("street", "highway", "neighborhood") else self.set; self.inside = None
            self.add(set=self.set, time="day", actors=[dict(id=who, x=300)], props=[{"id": "car", "icon": veh, "x": 1250, "s": 1.35, "y": 1000 - 70 * 1.35}], events=[dict(at=.05, do="run_to", who=who, x=1230, dur=.7), dict(at=.4, do="drive", who=who, prop="car", to=2300, dur=1.8)], angle=self.pick_angle("escape") if "run" in V or emo == "nervous" else "wide", cam={"move": "tracking"}, fxhint="speed")
            return
        if "exit" in V:
            interior, bld, ext = (b["place"] or (self.inside, None, "street")); bld = bld or {"bank": "bank", "hospital": "hospital", "court": "courthouse", "police_station": "police_station", "prison": "prison", "office": "office_tower", "home": "house_pro", "classroom": "school"}.get(self.inside or "", "office_tower")
            hurry = emo == "nervous" or "run" in V; ex = self.exterior(bld); self.set = ex["set"]; self.inside = None
            self.add(set=ex["set"], time="day", decor=ex["decor"], actors=[dict(id=who, x=1400, alpha=0)], props=[{"id": "gate", "icon": "door", "x": 1400, "y": 1000 - 80 * .9, "s": .9, "layer": "back"}] + ([{"id": "obj", "icon": self.carry, "x": 1400, "s": .5}] if self.carry else []),
                     events=([dict(at=.04, do="exit", who=who, prop="gate", x=300 if not hurry else 200)] if True else []) + ([dict(at=.06, do="carry", who=who, prop="obj")] if self.carry else []) + ([dict(at=.4, do="run_to", who=who, x=120, dur=.8)] if hurry else []) + [dict(at=.1, do="emotion", who=who, emotion=emo or "nervous")],
                     angle=self.pick_angle("escape"), cam={"move": "tracking"})
            return
        acts = {"sit": "sit", "type": "type", "phone": "phone", "handshake": "handshake", "hug": "hug", "give": "give", "open": "open", "close": "close", "fall": "fall", "jump": "jump", "run": "run", "walk": "walk", "explode": "explode", "lie": "lie", "push": "push", "drop": "drop", "wait": "wait", "stand": "wait"}
        main = next((acts[v] for v in V if v in acts), None)
        if main and who:
            return self.action(b, main, who)
        if emo and who:   # a feeling -> reaction close-up
            self.add(set=self.set, actors=[dict(id=who, x=960, emotion=emo)], angle=self.pick_angle("react"), cam=None); return
        if objs and not who: self.add(kind="icon", icon=objs[0]); return
        self.add(set=self.set, actors=[dict(id=who or "man", x=960, emotion=emo or "neutral", pose="explain")], angle=self.pick_angle("action"), cam=None, talk=True)

    def action(self, b, a, who):
        ctx = self.ctx; emo = b["emo"]; ev = []; props = []; actors = [dict(id=who, x=520)]; extra = {}
        if a == "sit": props = [{"id": "chair", "icon": "chair", "x": 1000, "s": .8, "layer": "back"}]; ev = [dict(at=.1, do="sit", who=who, prop="chair")]
        elif a == "type": props = [{"id": "pc", "icon": "computer", "x": 1060, "y": 800, "s": .6}, {"id": "chair", "icon": "chair", "x": 1000, "s": .8, "layer": "back"}]; ev = [dict(at=.1, do="type", who=who, prop="chair"), dict(at=.2, do="sfx", name="keyboard")]
        elif a == "phone": ev = [dict(at=.1, do="phone", who=who, dur=3.0), dict(at=.1, do="sfx", name="phone_ring")]; actors = [dict(id=who, x=900)]
        elif a in ("handshake", "hug", "give"):
            other = next((p for p in ctx["cast"] if p != who), None) or ctx["cast"].setdefault("man2", LEX_PEOPLE["رجل"][1]) and "man2"
            if other == "man2": ctx["cast"]["man2"] = dict(LEX_PEOPLE["رجل"][1], color="#7A4A4A", hair="bald", beard="stubble")
            actors = [dict(id=who, x=300), dict(id=other, x=1500, face=-.7)]
            if a == "give": props = [{"id": "obj", "icon": self.carry or "folder", "x": 300, "s": .5}]; ev = [dict(at=.05, do="carry", who=who, prop="obj"), dict(at=.1, do="walk_to", who=who, x=700, dur=.3), dict(at=.4, do="walk_to", who=other, x=1100, dur=.3), dict(at=.6, do="give", who=who, to=other, prop="obj")]
            else: ev = [dict(at=.1, do=a, who=who, **{"with": other})]
        elif a == "open": props = [{"id": "d", "icon": "door", "x": 1100, "y": 1000 - 80 * .9, "s": .9, "layer": "back"}]; ev = [dict(at=.1, do="walk_to", who=who, x=900, dur=.3), dict(at=.4, do="open", who=who, prop="d")]
        elif a == "close": props = [{"id": "d", "icon": "door", "x": 1100, "y": 1000 - 80 * .9, "s": .9, "layer": "back"}]; ev = [dict(at=.05, do="open", prop="d", dur=.1), dict(at=.4, do="close", who=who, prop="d"), dict(at=.4, do="sfx", name="door_slam")]
        elif a == "fall": ev = [dict(at=.3, do="pose", who=who, pose="fall", emotion="shocked"), dict(at=.3, do="sfx", name="fall_thud"), dict(at=.3, do="fx", name="dust_puff", x=520, k=1.0, dur=.8)]; actors = [dict(id=who, x=700)]
        elif a == "jump": ev = [dict(at=.1, do="pose", who=who, pose="jump", emotion=emo or "excited")]; actors = [dict(id=who, x=960)]
        elif a == "run": ev = [dict(at=.05, do="run_to", who=who, x=1600, dur=1.2)]; extra = dict(cam={"move": "tracking"})
        elif a == "walk": ev = [dict(at=.05, do="walk_to", who=who, x=1500, dur=2.0)]; extra = dict(cam={"move": "tracking"})
        elif a == "lie": props = [{"id": "bed", "icon": "bed", "x": 1000, "s": 1.0, "layer": "back"}]; ev = [dict(at=.1, do="lie", who=who, prop="bed")]
        elif a == "push": props = [{"id": "box", "icon": "table", "x": 800, "s": .6}]; ev = [dict(at=.1, do="push", who=who, prop="box", dx=500, dur=1.6)]; actors = [dict(id=who, x=600)]
        elif a == "drop": props = [{"id": "obj", "icon": self.carry or "suitcase", "x": 700, "s": .5}]; ev = [dict(at=.05, do="carry", who=who, prop="obj"), dict(at=.4, do="drop", prop="obj")]
        elif a == "explode": props = [{"id": "car", "icon": "car_old", "x": 1200, "s": 1.0, "y": 930}]; ev = [dict(at=.35, do="fx", name="explosion", x=1200, y=900, k=1.3, dur=1.4), dict(at=.35, do="fx", name="smoke", x=1200, y=860, k=1.2, dur=2.5)]; actors = [dict(id=who, x=400, emotion="shocked")]
        else: ev = [dict(at=.1, do="emotion", who=who, emotion=emo or "thinking")]; actors = [dict(id=who, x=960, pose="explain")]
        self.add(set=self.set, actors=actors, props=props, events=ev, angle=self.pick_angle("action") if not extra else None, **extra)


# ---------------------------------------------------------------------------------- timing
def split_beats(text):
    sents = [s.strip() for s in SENT.split(text) if s.strip()]; out = []
    for s in sents:
        parts = [p.strip(" ،,.؛;:!؟?\"«»") for p in SPLIT.split(s)]; parts = [p for p in parts if p]
        # a clause that only has "و + verb" stays a clause; short leftovers join the previous clause
        parts2 = []
        for p in parts:   # "خرج مسرعا وركب سيارته": a second verb introduced by و / and starts a new clause
            tk = tokens(p); cut = [0]
            for i in range(1, len(tk)):
                if (tk[i].startswith("و") or tk[i].lower() == "and") and find_verbs([tk[i] if tk[i].lower() != "and" else (tk[i + 1] if i + 1 < len(tk) else "")]) and find_verbs(tk[cut[-1]:i]): cut.append(i)
            cut.append(len(tk)); parts2 += [" ".join(tk[cut[k]:cut[k + 1]]) for k in range(len(cut) - 1)]
        for p in parts2:
            if out and len(tokens(p)) < 2 and out[-1][1] == s: out[-1] = (out[-1][0] + " " + p, s)
            else: out.append((p, s))
    return out


def build(text, timing=None, aspect="9:16", cast_hint=None, sec_per_word=.42):
    """-> (story dict, timing dict). timing = existing timing.json dict (units are reused) or None (synthetic)."""
    ctx = dict(cast=dict(cast_hint or {}), last=None); D = Director(ctx, aspect); beats = split_beats(text)
    for clause, _ in beats: D.beat(analyse(clause, ctx))
    shots = D.shots
    if timing is None:
        units = []; t = 0.0
        for i, sh in enumerate(shots):
            w = max(2.6, 1.0 + sec_per_word * max(4, int(5 + 4 * sh.get("w", 1)))); units.append((t, t + w)); t += w
        timing = dict(duration=round(t, 3), method="srt", matched=1.0, offset=0.0, sentences=[dict(i=i, text=(beats[min(i, len(beats) - 1)][0]), start=round(a, 3), end=round(b, 3), words=[dict(w=x, n=k, t=round(a + (b - a) * (k + .1) / max(1, len(beats[min(i, len(beats) - 1)][0].split())), 3), e=round(a + (b - a) * (k + .9) / max(1, len(beats[min(i, len(beats) - 1)][0].split())), 3)) for k, x in enumerate(beats[min(i, len(beats) - 1)][0].split())], type="narration") for i, (a, b) in enumerate(units)])
        spans = [[i, i] for i in range(len(shots))]
    else:
        n = len(timing["sentences"]); m = len(shots)
        if n >= m:  # spread the units over the shots (proportional), each unit used exactly once
            cuts = [round(k * n / m) for k in range(m + 1)]; spans = [[cuts[k], max(cuts[k], cuts[k + 1] - 1)] for k in range(m)]
            for k in range(1, m): spans[k][0] = max(spans[k][0], spans[k - 1][1] + 1); spans[k][1] = max(spans[k][1], spans[k][0])
            spans[-1][1] = n - 1
        else:   # fewer units than shots: merge consecutive shots of the same set into one stage shot (events chained)
            groups = [list(range(m))[k * m // n:(k + 1) * m // n] for k in range(n)]; groups = [g for g in groups if g]
            shots = [_merge([shots[i] for i in g]) if len(g) > 1 else shots[g[0]] for g in groups]; spans = [[k, k] for k in range(len(shots))]
    sents = timing["sentences"]; out = []
    for sh, (a, b) in zip(shots, spans):
        dur = sents[b]["end"] - sents[a]["start"]; sh = dict(sh); sh["s"] = [a, b] if a != b else [a]
        if "events" in sh:   # event times were given as fractions of the shot -> seconds
            sh["events"] = [dict(e, at="+%.2f" % (e["at"] * dur) if isinstance(e["at"], (int, float)) else e["at"]) for e in sh["events"]]
        sh.pop("w", None); sh.pop("doorfix", None); sh.pop("closeup_obj", None); sh.pop("fxhint", None); sh.pop("label", None)
        if sh.get("props"):
            for p in sh["props"]:
                if p["id"] == "__door__": p["id"] = "door0"
            for e in sh.get("events", []):
                if e.get("prop") == "__door__": e["prop"] = "door0"
        if sh.get("talk"): sh.pop("talk"); sh["who"] = sh["actors"][0]["id"]; sh["talk"] = True
        if not sh.get("cam"): sh.pop("cam", None)
        if sh["kind"] == "stage" and not sh.get("actors") and not sh.get("angle"): sh.pop("angle", None)
        out.append({k: v for k, v in sh.items() if v is not None})
    cast = CT.cast_from_looks(ctx["cast"])
    story = dict(title="AI directed story", lang="ar" if re.search("[؀-ۿ]", text) else "en", aspect=aspect, music=False, captions=False, mood="mystery", cast=cast, shots=out)
    return story, timing


def _merge(group):
    base = dict(group[0]); base["events"] = []; seen = set(); n = len(group)
    for k, g in enumerate(group):
        for e in g.get("events", []): base["events"].append(dict(e, at=(k + e["at"]) / n if isinstance(e["at"], (int, float)) else e["at"]))
        for a in g.get("actors", []):
            if a["id"] not in seen: base.setdefault("actors", []); (base["actors"].append(a) if a not in base.get("actors", []) else None); seen.add(a["id"])
        for p in g.get("props", []):
            if p["id"] not in [q["id"] for q in base.get("props", [])]: base.setdefault("props", []).append(p)
    return base


def run(P, text=None, aspect="9:16"):
    text = text or open(os.path.join(P, "script.txt"), encoding="utf-8").read(); tp = os.path.join(P, "timing.json")
    timing = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else None
    story, timing = build(text, timing, aspect)
    json.dump(story, open(os.path.join(P, "story.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not os.path.exists(tp):
        import subprocess; json.dump(timing, open(tp, "w", encoding="utf-8"), ensure_ascii=False)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{timing['duration'] + .5:.2f}", os.path.join(P, "voice.wav")], check=True)
    return story
