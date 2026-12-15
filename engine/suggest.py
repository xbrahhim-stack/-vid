"""PRO 3.1 VISUAL SUGGESTIONS: reads the narration (timing.json sentences) and PROPOSES maps and text cards. Nothing is applied until you accept it.

    python3 -m engine suggest  <project>                  -> writes <project>/suggestions.json and prints the list
    python3 -m engine suggest  <project> list
    python3 -m engine suggest  <project> accept 1 3 5     (or: accept all)     -> inserts the suggestion into story.json (a backup story.before_suggest.json is kept)
    python3 -m engine suggest  <project> reject 2
    python3 -m engine suggest  <project> edit 1 style=dark_documentary...  key=value pairs (dotted keys ok:  camera.0.view=world)  -> changes the proposed spec before accepting
    python3 -m engine suggest  <project> undo                                -> restores story.json from the backup

What it looks for (rule based, transparent, offline):
  city mention                -> map that pins the city
  two or more cities          -> animated route between them (great circle)
  country mention             -> world map with that country highlighted and a camera move into it
  date / year                 -> `date` text card
  number / percentage / sum   -> `stat` card (count-up number)
  important fact (first, largest, never, record ...) -> `info_card`
Only places that exist in the geographic data are proposed (no guessing); a word that could also be an ordinary word is only taken when it is long enough / unambiguous."""
import json, os, re, copy
from . import geo, geo31
from .story_ai import norm

MONTHS_AR = "يناير فبراير مارس أبريل ابريل مايو يونيو يوليو أغسطس اغسطس سبتمبر أكتوبر اكتوبر نوفمبر ديسمبر كانون الثاني شباط آذار نيسان أيار حزيران تموز آب أيلول تشرين".split()
MONTHS_EN = "january february march april may june july august september october november december".split()
FACT_AR = ("لأول مرة", "أول ", "الأول", "أكبر", "أكثر من", "الأهم", "حقيقة", "لم يسبق", "رقم قياسي", "الأسرع", "الأضخم", "أخطر", "سر ")
FACT_EN = ("for the first time", "first ", "largest", "biggest", "never before", "record", "the most", "fastest", "key fact", "secret")
MOVE_AR = ("من ", "إلى ", "الى ", "سافر", "انتقل", "رحل", "هاجر", "وصل", "عبر", "رحلة", "طريق", "اتجه")
MOVE_EN = ("from ", " to ", "travel", "flew", "moved", "journey", "route", "reached", "headed", "migrat")
AMBIG = {"عمان": "Amman", "ام": None}                                       # 'عمان' is both Oman and Amman: the country wins unless the sentence says 'الأردن' / 'Jordan'
STOP_SHORT = {"في", "من", "على", "هذا", "هذه", "كل", "ثم", "او", "أو", "لا", "ما", "هو", "هي", "قد", "لم", "لن", "مع", "عن", "كان", "تم"}
NUM = re.compile(r"(?<![\w.])([0-9٠-٩][0-9٠-٩.,٫٬]*)\s*(%|٪|بالمئة|بالمائة|percent|مليار|مليون|ألف|الف|تريليون|billion|million|trillion|thousand|km|كم|ميغاواط|MW|\$|دولار|ريال|سنة|years?)?", re.I)
YEAR = re.compile(r"(?<![\d٠-٩])(1[0-9]{3}|20[0-9]{2}|[١][٠-٩]{3}|[٢][٠-٩]{3})(?![\d٠-٩])")


def _stripal(t):
    return t[2:] if t.startswith("ال") and len(t) > 4 else t


def _spans(words):
    """n-grams (3, 2, 1 words) with their index range; punctuation stripped."""
    clean = [re.sub(r"[^\w]", "", w) for w in words]
    for n in (3, 2, 1):
        for i in range(len(clean) - n + 1):
            seg = clean[i:i + n]
            if not all(seg): continue
            yield i, i + n, " ".join(seg)


def find_geo(text):
    """-> ordered list of ('city'|'country', canonical key, display, word span)."""
    words = text.split(); used = set(); out = []
    for a, b, g in _spans(words):
        if any(i in used for i in range(a, b)): continue
        if b - a == 1 and (g in STOP_SHORT or len(_stripal(g)) < 3): continue
        k = geo.country_key(g) or geo.country_key(_stripal(g)); hit = None
        if k: hit = ("country", k, geo31.country_ar(k))
        else:
            f = geo31.find_place(g) or (geo31.find_place(_stripal(g)) if g.startswith("ال") else None)
            if f and (f.get("curated") or f["capital"] or (f["pop"] or 0) >= 1_500_000):
                if not f["curated"] and b - a == 1 and g.islower() and len(g) < 5: continue
                hit = ("city", f["en"], f["ar"] if re.search("[؀-ۿ]", g) else f["en"])
        if hit: out.append(hit + ((a, b),)); used.update(range(a, b))
    out.sort(key=lambda h: h[3][0]); return out


def analyse(sentences):
    S = []; sid = 0
    def add(**k):
        nonlocal sid; sid += 1; S.append(dict(id=sid, status="pending", **k))
    seen_countries = set(); seen_cities = set(); prev_city = None
    for u in sentences:
        txt = u["text"]; low = txt.lower(); i = u["i"]; hits = find_geo(txt)
        cities = [h for h in hits if h[0] == "city"]; countries = [h for h in hits if h[0] == "country"]
        # a city/country that is the same string (Singapore, Monaco ...) counts once, as a country
        cities = [c for c in cities if not any(c[1] == k[1] for k in countries)]
        # route: >= 2 distinct cities (or the previous mention + this one with a movement word)
        distinct = []
        for c in cities:
            if c[1] not in [d[1] for d in distinct]: distinct.append(c)
        mv = any(m in txt for m in MOVE_AR) or any(m in low for m in MOVE_EN)
        if len(distinct) >= 2:
            seen_cities.update(d[1] for d in distinct)
            add(unit=i, kind="route", why=f"انتقال بين مدينتين: {distinct[0][2]} ← {distinct[-1][2]}" + ("" if mv else " (بدون فعل حركة، راجعها)"), places=[d[1] for d in distinct[:4]],
                spec=dict(kind="geomap", style="documentary_dark", routes=[dict(places=[d[1] for d in distinct[:4]], mode="great_circle", vehicle="plane", at="+0.3", dur=3.0, style="glow")], lang=None))
        elif len(distinct) == 1:
            c = distinct[0]
            if prev_city and prev_city != c[1] and mv and f"route:{prev_city}>{c[1]}" not in seen_cities:
                seen_cities.add(f"route:{prev_city}>{c[1]}")
                add(unit=i, kind="route", why=f"تنقّل من {prev_city} إلى {c[1]} (من الجملة السابقة)", places=[prev_city, c[1]], spec=dict(kind="geomap", style="documentary_dark", routes=[dict(places=[prev_city, c[1]], mode="great_circle", vehicle="plane", at="+0.3", dur=3.0, style="glow")]))
            elif c[1] not in seen_cities:
                add(unit=i, kind="city", why=f"ذُكرت المدينة: {c[2]}", places=[c[1]], spec=dict(kind="geomap", style="realistic", camera=[dict(view="world"), dict(view=dict(city=c[1], span=3.0), at="+0.5", dur=2.2)], places=[dict(city=c[1], at="+2.4")]))
            seen_cities.add(c[1])
        if distinct: prev_city = distinct[-1][1]
        for c in countries:
            if c[1] in seen_countries: continue
            seen_countries.add(c[1])
            if any(d[1] == c[1] for d in distinct): continue
            add(unit=i, kind="country", why=f"ذُكرت الدولة: {c[2]}", places=[c[1]], spec=dict(kind="geomap", style="documentary_dark", camera=[dict(view="world"), dict(view=dict(country=c[1]), at="+1.0", dur=2.2)], highlight=[dict(country=c[1], at="+0.5")]))
        # dates
        dm = None
        for m in re.finditer(r"(\d{1,2}|[٠-٩]{1,2})?\s*(" + "|".join(MONTHS_AR) + r")\s*(\d{4}|[٠-٩]{4})?", txt):
            if m.group(2) and (m.group(1) or m.group(3)): dm = m.group(0).strip(); break
        if dm is None:
            for m in re.finditer(r"(" + "|".join(MONTHS_EN) + r")\s+(\d{1,2},?\s*)?(\d{4})", low):
                dm = m.group(0).title(); break
        ym = YEAR.search(txt)
        if dm or ym:
            val = dm or ym.group(1); add(unit=i, kind="date", why=f"تاريخ: {val}", spec=dict(texts=[dict(template="date", text=val, at="+0.2")]))
        # numbers (skip those that are only the year already used as a date)
        for m in NUM.finditer(txt):
            n, unit_ = m.group(1), m.group(2)
            if ym and n == ym.group(1) and not unit_: continue
            if not unit_ and len(re.sub(r"\D", "", n)) < 3: continue
            add(unit=i, kind="stat", why=f"رقم/إحصائية: {n} {unit_ or ''}".strip(), spec=dict(texts=[dict(template="stat", text=f"{n} {unit_ or ''}".strip(), text2=txt[:70], at="+0.3")])); break
        # important fact
        if any(f in txt for f in FACT_AR) or any(f in low for f in FACT_EN):
            add(unit=i, kind="fact", why="معلومة مهمة (كلمة تفضيل/أولوية)", spec=dict(texts=[dict(template="info_card", text="معلومة" if re.search("[؀-ۿ]", txt) else "Key fact", text2=txt[:140], at="+0.4")]))
    return S


def _paths(P): return os.path.join(P, "suggestions.json"), os.path.join(P, "story.before_suggest.json"), os.path.join(P, "story.json")


def _load_story(P): return json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))


def generate(P):
    T = json.load(open(os.path.join(P, "timing.json"), encoding="utf-8")); S = analyse(T["sentences"])
    json.dump(dict(suggestions=S), open(_paths(P)[0], "w", encoding="utf-8"), ensure_ascii=False, indent=1); return S


def show(S):
    if not S: print("no suggestions: nothing in the narration that needs a map or a card"); return
    icon = dict(city="📍 خريطة", route="✈ مسار", country="🌍 دولة", date="📅 تاريخ", stat="🔢 رقم", fact="💡 معلومة")
    for s in S: print(f"[{s['id']:>2}] {s['status']:8} وحدة {s['unit']:>2} {icon.get(s['kind'], s['kind'])}: {s['why']}")


def _set(d, key, val):
    ks = key.split("."); cur = d
    for k, nxt in zip(ks, ks[1:] + [None]):
        idx = int(k) if isinstance(cur, list) else k
        if nxt is None: cur[idx] = val; return
        cur = cur[idx]


def _coerce(v):
    try: return json.loads(v)
    except Exception: return v


def accept(P, ids):
    sp, bp, stp = _paths(P); D = json.load(open(sp, encoding="utf-8")); S = D["suggestions"]; st = _load_story(P)
    if not os.path.exists(bp): json.dump(st, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sel = [s for s in S if (s["status"] == "pending" if ids == "all" else (s["id"] in ids and s["status"] != "accepted"))]; done = 0   # "all" never resurrects a rejected suggestion
    for s in sel:
        spec = copy.deepcopy(s["spec"]); spec = {k: v for k, v in spec.items() if v is not None}; u = s["unit"]; shots = st["shots"]
        j = next((q for q, sh in enumerate(shots) if u in sh.get("s", [])), None)
        if j is None: print(f"[{s['id']}] unit {u} is not used by any shot: skipped"); continue
        if "texts" in spec: shots[j].setdefault("texts", []).extend(spec["texts"])       # text cards are added to the shot already showing that sentence
        else:
            sh = shots[j]; units = sh["s"]
            new = dict(spec); new["s"] = [u]; new["_suggest"] = s["id"]
            if len(units) == 1: s["replaced"] = copy.deepcopy(sh); shots[j] = new
            else:
                k = units.index(u); before, after = units[:k], units[k + 1:]; pieces = []
                if before: a = copy.deepcopy(sh); a["s"] = before; pieces.append(a)
                pieces.append(new)
                if after: b = copy.deepcopy(sh); b["s"] = after; pieces.append(b)
                s["replaced"] = copy.deepcopy(sh); shots[j:j + 1] = pieces
        s["status"] = "accepted"; done += 1
    json.dump(st, open(stp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); json.dump(D, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"accepted {done} suggestion(s); backup: story.before_suggest.json (python3 -m engine suggest {P} undo)")


def reject(P, ids):
    sp = _paths(P)[0]; D = json.load(open(sp, encoding="utf-8"))
    for s in D["suggestions"]:
        if ids == "all" or s["id"] in ids:
            if s["status"] == "pending": s["status"] = "rejected"
    json.dump(D, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rejected:", ids)


def edit(P, i, kv):
    sp = _paths(P)[0]; D = json.load(open(sp, encoding="utf-8")); s = next((x for x in D["suggestions"] if x["id"] == i), None)
    if s is None: raise SystemExit(f"no suggestion {i}")
    if s["status"] == "accepted": raise SystemExit("already accepted: change the shot in story.json (or undo first)")
    for a in kv:
        k, v = a.split("=", 1)
        _set(s["spec"], k, _coerce(v))
    json.dump(D, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("spec now:", json.dumps(s["spec"], ensure_ascii=False))


def undo(P):
    sp, bp, stp = _paths(P)
    if not os.path.exists(bp): raise SystemExit("nothing to undo")
    os.replace(bp, stp)
    if os.path.exists(sp):
        D = json.load(open(sp, encoding="utf-8"))
        for s in D["suggestions"]:
            if s["status"] == "accepted": s["status"] = "pending"; s.pop("replaced", None)
        json.dump(D, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("story.json restored")


def cli(P, args):
    act = args[0] if args else "make"
    if act in ("make", "new") or not os.path.exists(_paths(P)[0]) and act not in ("undo",):
        S = generate(P); show(S); return
    if act == "list": show(json.load(open(_paths(P)[0], encoding="utf-8"))["suggestions"]); return
    ids = "all" if len(args) > 1 and args[1] == "all" else [int(x) for x in args[1:] if x.isdigit()]
    if act == "accept": return accept(P, ids)
    if act == "reject": return reject(P, ids)
    if act == "edit": return edit(P, int(args[1]), args[2:])
    if act == "undo": return undo(P)
    raise SystemExit("suggest: make | list | accept IDS|all | reject IDS|all | edit ID k=v ... | undo")
