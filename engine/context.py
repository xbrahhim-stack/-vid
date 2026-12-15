"""PRO 3.2 Context-Aware layer (v2): understand the scene BEFORE it is drawn.

  * Library      : description / category / uses / allowed environments for every icon        python3 -m engine library [.] [name] [--json]
  * Text         : main topic vs secondary topics vs passing mentions (weighted, with fine topics: tanker / container ship / warship / port / insurance / route ...)
  * Characters   : whether a scene needs a character at all, which cast member fits, where, why  python3 -m engine context <P> [--fix] [--all]
                   every way a character enters a shot is read: actors[].id, chars[].id, who, left.who, right.who (events/beats are read-only references)
  * Scene logic  : 7 advisory checks, each finding = shot, item, reason, confidence, suggested fix:
                   R1 character<->scene  R2 environment<->character  R3 vehicle/element<->environment (+size, +legacy drawing)  R4 unjustified repetition
                   R5 element unrelated to the narration  R6 picture<->spoken text  R7 an important visual is missing
  * Fix          : conservative.  Only confidence >= .8 AND an unambiguous repair; never touches actors used by events/beats; backup story.pre_context.json first.
Heuristic and advisory: nothing here deletes a correct element; low-confidence findings are listed as NOTES (context --all) and are not shown by `validate`."""
import json, os, re

# ------------------------------------------------------------------------------------------------------------ text
def norm(s):
    s = re.sub(r"[ً-ْـ]", "", str(s or "")).lower()
    return s.translate(str.maketrans("أإآٱىةؤئ", "اااايهوي"))


_V = {  # fine topic -> vocabulary (normalised below).  _PARENT gives the coarse topics a fine topic implies.
    "tanker": "ناقله ناقلات tanker crude", "container": "حاويات حاويه container containers", "naval": "حربيه حربيات بحريه اسطول warship navy naval fleet",
    "port": "ميناء موانئ port harbor harbour dock رصيف", "insurance": "تامين insurance premium premiums اقساط", "route": "مسار مسارات ممر ممرات الالتفاف route routes lane corridor detour",
    "customs": "جمارك customs", "refinery": "مصفاه مصافي refinery تكرير", "rig": "منصه منصات rig offshore حفر", "crane": "رافعه رافعات crane",
    "strait": "مضيق strait", "canal": "قناه canal", "air_cargo": "شحن جوي",
    "military": "حرب عسكري عسكريه عسكر جيش قوات هجوم صاروخ قصف سلاح مقاتل معركه غارات war military army missile strike attack troops",
    "security": "امن امني امنيه حمايه شرطه حدود دوريات توترات security police border patrol", "industrial": "مصنع مصانع صناعه صناعي تصنيع انتاج اسمده نيتروجين factory industrial production plant manufacturing fertilizer",
    "maritime": "سفن سفينه ملاحه بحري البحر بحر ship ships shipping vessel sea", "aviation": "طائره طائرات طيران مطار جوي airplane aviation airport flight aircraft",
    "road": "شاحنه شاحنات سياره سيارات بري truck trucks road car lorry", "energy": "نفط غاز وقود طاقه oil gas fuel energy",
    "finance": "اسعار سعر تكلفه تكاليف اقتصاد اقتصادي تجاره مال ارتفاع ارتفعت price prices cost costs economy trade market", "farm": "زراعه زراعي مزارع مزارعين محاصيل حبوب غذاء farm crop crops food wheat harvest",
    "map": "خريطه منطقه دول الخليج region map country countries", "medical": "جرحى اسعاف مستشفى طبي مسعف wounded medical hospital"
}
_PARENT = dict(tanker=("maritime", "energy"), container=("maritime", "trade"), naval=("maritime", "military"), port=("maritime",), insurance=("finance",), route=("maritime",),
               customs=("security", "trade"), refinery=("energy", "industrial"), rig=("energy",), crane=("industrial",), strait=("maritime",), canal=("maritime",), air_cargo=("aviation", "trade"))
TOPIC_SETS = {k: set(norm(v).split()) for k, v in _V.items()}


def _tokens(text): return re.findall(r"[\w]+", norm(text))


def _stems(w):
    out = {w}
    for x in list(out):
        if len(x) > 3 and x[0] in "وفبلك": out.add(x[1:])
    for x in list(out):
        if x.startswith("ال") and len(x) > 4: out.add(x[2:])
        if x.startswith("لل") and len(x) > 4: out.add(x[2:])
    return out


def _match(w, vocab): return any(x in vocab for x in _stems(w))


def analyze_text(text):
    """-> dict(primary, secondary:set, scores, all:set).  A topic mentioned once at the end loses to one that carries the sentence."""
    toks = _tokens(text); n = max(len(toks), 1); sc = {}
    for i, w in enumerate(toks):
        pos = 1.25 if i < n / 3 else (1.0 if i < 2 * n / 3 else .8)
        for tp, vocab in TOPIC_SETS.items():
            if _match(w, vocab):
                sc[tp] = sc.get(tp, 0) + pos
                for par in _PARENT.get(tp, ()): sc[par] = sc.get(par, 0) + pos * .5
    if not sc: return dict(primary=None, secondary=set(), scores={}, all=set())
    top = max(sc.values()); order = sorted(sc, key=lambda k: -sc[k])
    fine_first = [k for k in order if sc[k] >= top * .85]; primary = next((k for k in fine_first if k in _PARENT or k not in ("maritime", "finance")), fine_first[0])
    sec = {k for k in sc if k != primary and sc[k] >= top * .45}
    return dict(primary=primary, secondary=sec, scores=sc, all=set(sc))


def topics_of(text): return analyze_text(text)["all"]


# ------------------------------------------------------------------------------------------------------------ environments
INDOOR = {"home", "kitchen", "office", "classroom", "hall", "lab", "hospital", "court", "prison", "police_station", "bank", "newsroom", "board", "table", "mall", "cave", "castle"}
SEA_SETS = {"sea", "port", "geomap", "map", "void", "black", "skyline"}
ROAD_SETS = {"highway", "street", "city_gulf", "city_modern", "city_old", "neighborhood", "desert", "village", "souq", "alley", "construction", "port", "factory", "warehouse", "oasis", "battlefield", "airport",
             "void", "black", "mountains", "park", "forest", "snow", "abandoned", "skyline", "ancient"}
SET_TOPIC = {"port": {"maritime", "port"}, "sea": {"maritime"}, "factory": {"industrial"}, "warehouse": {"industrial", "road", "trade"}, "construction": {"industrial"}, "battlefield": {"military"},
             "airport": {"aviation"}, "highway": {"road"}, "geomap": {"map"}, "map": {"map"}, "bank": {"finance"}, "village": {"farm"}, "newsroom": {"finance"}, "office": {"finance"}}
NO_PEOPLE_KINDS = {"geomap", "map", "icon", "chart", "counter", "skyline", "title", "chapter", "timeline", "table", "image", "outro", "list", "techcard"}
PEOPLE_KINDS = {"closeup", "portrait", "dialogue", "crowd", "walk", "quote", "versus"}

# ------------------------------------------------------------------------------------------------------------ characters
_OLD = dict(  # roles that existed before wave 3 -> fine kind
    military_land="soldier commander general commando swat sniper warrior officer", security="police guard border_guard bodyguard traffic_police sheriff agent fbi prison_guard jailer plainclothes",
    industrial="worker builder engineer miner mechanic hazmat firefighter cleaner", maritime="sailor captain fisherman pearl_diver pirate viking", aviation="pilot astronaut", logistics="driver delivery trader merchant",
    farm="farmer gardener bedouin", office="accountant ceo secretary programmer lawyer politician president professor scholar teacher judge", media="anchor reporter journalist cameraman photographer",
    medical="doctor nurse surgeon paramedic pharmacist vet dentist", science="scientist mad_scientist")
ROLE_KIND = {r: k for k, v in _OLD.items() for r in v.split()}
HAT_KIND = {"hardhat": "industrial", "peaked_cap": "maritime", "captain": "maritime", "helmet": "military_land", "beret": "military_land", "kepi": "military_land", "army_cap": "military_land", "police_cap": "security",
            "tanker_helmet": "military_land", "flight_helmet": "military_air", "naval_cap": "military_naval", "sailor_cap": "military_naval", "mp_helmet": "military_land", "dive_hood": "military_naval"}
OUTFIT_KIND = {"hivis": "industrial", "overalls": "industrial", "camo": "military_land", "military": "military_land", "uniform": "security", "suit": "office", "labcoat": "science", "scrubs": "medical"}
KIND_AR = {"military_land": "عسكري (بري)", "military_air": "عسكري (جوي)", "military_naval": "عسكري (بحري)", "military_intel": "استخبارات", "military_medical": "طبي عسكري", "security": "أمني", "industrial": "عامل صناعي",
           "maritime": "بحّار", "aviation": "طيّار", "logistics": "نقل/لوجستي", "farm": "مزارع", "office": "مكتبي", "media": "إعلامي", "medical": "طبي", "science": "علمي", "civilian": "مدني", "port": "ميناء",
           "customs": "جمارك", "oil": "نفط", "state": "حكومي/دبلوماسي", "transport": "نقل سككي", "aviation_ground": "مطار (أرضي)"}
SET_KINDS = {"port": {"maritime", "port", "customs", "logistics", "industrial", "security"}, "sea": {"maritime", "oil"}, "factory": {"industrial", "oil"}, "warehouse": {"industrial", "logistics", "port"},
             "construction": {"industrial"}, "battlefield": {"military_land", "military_air", "military_naval", "military_medical", "security"}, "airport": {"aviation", "aviation_ground", "security", "customs", "civilian", "military_air"},
             "highway": {"logistics", "security", "customs", "civilian"}, "village": {"farm", "civilian", "industrial"}, "police_station": {"security"}, "prison": {"security"}, "court": {"office", "security", "state"},
             "bank": {"office", "security"}, "office": {"office", "state", "logistics", "military_intel"}, "newsroom": {"office", "media", "military_intel"}, "hospital": {"medical", "military_medical"}, "lab": {"science"},
             "classroom": {"civilian", "office"}, "train_station": {"transport", "logistics", "security", "civilian"}, "hall": {"office", "state", "media", "military_intel"}}


def _info(role):
    try:
        from .kit_mil import ROLE_INFO; return ROLE_INFO.get(role)
    except Exception: return None


def _role_key(r):
    try:
        from .kit_extra import ROLE_AR2_ as _AR, ROLE_AR as _A1; r = _A1.get(r, _AR.get(r, r))
    except Exception: pass
    return str(r).lower().replace(" ", "_")


def kind_of(entry):
    if not isinstance(entry, dict): return "civilian"
    r = entry.get("role")
    if r:
        r = _role_key(r); i = _info(r)
        if i: return i[0]
        if r in ROLE_KIND: return ROLE_KIND[r]
    for key, tab in (("hat", HAT_KIND), ("outfit", OUTFIT_KIND)):
        if entry.get(key) in tab: return tab[entry[key]]
    return "civilian"


def role_sets(entry):
    r = entry.get("role") if isinstance(entry, dict) else None; i = _info(_role_key(r)) if r else None
    return set(i[1]) if i and i[1] else None


def is_military(kind): return str(kind).startswith("military")


KIND_TOPICS = dict(maritime={"maritime", "tanker", "container", "naval", "port", "route", "strait", "canal"}, industrial={"industrial", "energy", "refinery", "crane"}, farm={"farm"}, aviation={"aviation", "air_cargo"},
                   logistics={"trade", "road", "port", "container"}, office={"finance", "insurance"}, media={"finance"}, security={"security", "customs"}, medical={"medical"}, oil={"energy", "refinery", "rig", "tanker"},
                   port={"port", "container", "crane", "maritime"}, customs={"customs", "trade"}, military_naval={"naval"}, aviation_ground={"aviation"}, transport={"road"})


def fits(entry, st, ta):
    """(ok, confidence, reason) - may this cast member appear in set `st` given the narration analysis `ta`?"""
    kd = kind_of(entry); tp = ta["all"]
    if kd == "civilian" or st is None: return True, 1.0, ""
    if is_military(kd) and not (tp & {"military", "security", "naval"}) and st not in ("battlefield", "airport", "sea", "void", "black", "hall", "office", "newsroom", "board", "hospital", "desert", "mountains"):
        return False, .9, f"{KIND_AR.get(kd, kd)} بلا سبب سردي عسكري/أمني في بيئة مدنية '{st}'"
    if KIND_TOPICS.get(kd, set()) & tp: return True, 1.0, ""        # narrative reason: the narration is about this character's own field
    rs = role_sets(entry)
    if rs is not None and st in rs: return True, 1.0, ""
    if kd in SET_KINDS.get(st, set()): return True, 1.0, ""
    if st in SET_KINDS and not (is_military(kd) and tp & {"military"}): return False, (.8 if st in ("factory", "port", "battlefield", "airport", "sea", "village") else .6), f"{KIND_AR.get(kd, kd)} ليس له دور طبيعي في بيئة '{st}'"
    return True, .5, ""


def shot_chars(sh):
    """every way a character enters a shot -> [(slot, id)]  slot: ('actors', i) | ('chars', i) | ('who',) | ('left',) | ('right',)"""
    out = []
    for i, a in enumerate(sh.get("actors") or []):
        if isinstance(a, dict) and a.get("id"): out.append((("actors", i), a["id"]))
    for i, a in enumerate(sh.get("chars") or []):
        if isinstance(a, dict) and a.get("id"): out.append((("chars", i), a["id"]))
    if isinstance(sh.get("who"), str): out.append((("who",), sh["who"]))
    for s in ("left", "right"):
        if isinstance(sh.get(s), dict) and isinstance(sh[s].get("who"), str): out.append(((s,), sh[s]["who"]))
    return out


def _set_char(sh, slot, cid):
    if slot[0] in ("actors", "chars"): sh[slot[0]][slot[1]]["id"] = cid
    elif slot[0] == "who": sh["who"] = cid
    else: sh[slot[0]]["who"] = cid


def used_by_events(sh, cid):
    for e in sh.get("events") or []:
        if isinstance(e, dict) and cid in (e.get("who"), e.get("with"), e.get("to")): return True
    for b in sh.get("beats") or []:
        if isinstance(b, dict) and b.get("who") == cid: return True
    return False


def choose_character(sh, cast, text=""):
    """-> (cast id | None, where, reason, confidence).  None = the scene needs no character."""
    k = sh.get("kind", "scene"); ta = analyze_text(text); tp = ta["all"]; st = sh.get("set")
    if k in NO_PEOPLE_KINDS: return None, None, f"مشهد '{k}' (خريطة/أيقونة/رسم بياني) لا يحتاج شخصية", .95
    vehicles = [p for lst in ("props", "moving") for p in (sh.get(lst) or []) if isinstance(p, dict) and p.get("icon") in VEHICLE_ICONS]
    person_words = re.search(r"(عمال|عامل|مزارع|مستهلك|الناس|اشخاص|بحار|ملاح|طيار|جند|عسكري|حارس|سائق|مهندس|محلل|موظف|ضابط|worker|people|farmer|consumer|pilot|sailor|soldier)", norm(text))
    if (vehicles or ta["primary"] in ("maritime", "tanker", "container", "naval", "aviation", "road", "route", "strait", "canal", "air_cargo")) and not person_words and st in (None, "sea", "port", "highway", "airport", "void", "black"):
        return None, None, "الموضوع مركبات/ممرات: الرسم نفسه يشرح ولا حاجة لشخصية", .75
    cands = []; present = [c for _, c in shot_chars(sh)]
    for cid, e in cast.items():
        ok, cf, why = fits(e, st, ta)
        if not ok: continue
        kd = kind_of(e); info = _info(_role_key(e.get("role"))) if isinstance(e, dict) and e.get("role") else None
        topics = set(info[2]) if info else ({"military"} if is_military(kd) else set())
        score = 1.0 + 1.5 * len(topics & tp) + (1.0 if kd in SET_KINDS.get(st, ()) else 0) + (.6 if cid in present else 0) - (1.5 if is_military(kd) and not tp & {"military", "security"} and st != "battlefield" else 0)
        cands.append((score, cid, kd))
    if not cands: return None, None, f"لا توجد شخصية في الطاقم مناسبة لبيئة '{st}'", .6
    cands.sort(key=lambda x: -x[0]); sc, cid, kd = cands[0]
    return cid, ("center" if k in PEOPLE_KINDS else "left"), f"{KIND_AR.get(kd, kd)} ← بيئة '{st}' وموضوع {ta['primary'] or 'عام'}", min(.9, .5 + .1 * sc)


# ------------------------------------------------------------------------------------------------------------ library
VEHICLE_ICONS = set("car_hd truck_hd tanker_truck_hd pickup_hd car truck truck_box tanker_truck pickup car_sedan car_old car_police taxi ambulance fire_truck bus tractor motorcycle scooter bicycle train "
                    "container_ship container_ship_hd tanker tanker_hd cargo_ship cargo_ship_hd warship warship_hd ship boat sailboat airliner airliner_hd cargo_plane cargo_plane_hd fighter fighter_hd jet biplane helicopter".split())
CATS = dict(
    ships="container_ship container_ship_hd tanker tanker_hd cargo_ship cargo_ship_hd warship warship_hd ship boat sailboat",
    road_vehicles="car car_hd truck truck_hd truck_box tanker_truck tanker_truck_hd pickup pickup_hd car_sedan car_old car_police taxi ambulance fire_truck bus tractor motorcycle scooter bicycle train",
    aircraft="airliner airliner_hd cargo_plane cargo_plane_hd fighter fighter_hd jet biplane helicopter rocket satellite",
    industrial_equipment="gear crane drill pickaxe shovel hammer saw wrench toolbox ladder wheelbarrow watering_can container oil fire_extinguisher",
    factories_facilities="factory warehouse gas_station lighthouse airport towers server",
    ports_buildings="apartment bank hospital school university hotel restaurant shop mansion house house_pro mosque castle courthouse prison police_station office_tower train_station bus_stop dome pyramid tent",
    maps_navigation="compass globe map_sheet flag flag_us flag_cn sign_post streetlamp traffic_light traffic_cone",
    machines_devices="computer laptop monitor smartphone phone tv chip robot camera microscope xray cctv", military_equipment="sword shield target explosion")
ICON_CAT = {}
for _c, _v in CATS.items():
    for _n in _v.split(): ICON_CAT.setdefault(_n, _c)
ICON_TOPICS = dict(
    oil={"energy"}, fire={"energy"}, dollar={"finance"}, money={"finance"}, coins={"finance"}, chart_up={"finance"}, chart_down={"finance"}, wheat={"farm"}, tractor={"farm", "road"},
    crane={"crane", "port", "industrial"}, container={"container", "maritime", "trade"}, gear={"industrial"}, factory={"industrial"}, warehouse={"industrial", "road", "trade"}, globe={"map"}, flag={"map"},
    tanker={"tanker", "energy", "maritime"}, tanker_hd={"tanker", "energy", "maritime"}, container_ship={"container", "trade", "maritime"}, container_ship_hd={"container", "trade", "maritime"},
    cargo_ship={"maritime", "trade", "container"}, cargo_ship_hd={"maritime", "trade", "container"}, warship={"naval", "military", "maritime"}, warship_hd={"naval", "military", "maritime"},
    truck={"road", "trade"}, truck_hd={"road", "trade"}, truck_box={"road", "trade"}, tanker_truck={"road", "energy", "tanker"}, tanker_truck_hd={"road", "energy", "tanker"}, car={"road"}, car_hd={"road"},
    airliner={"aviation"}, airliner_hd={"aviation"}, cargo_plane={"aviation", "trade", "air_cargo"}, cargo_plane_hd={"aviation", "trade", "air_cargo"}, fighter={"military", "aviation"}, fighter_hd={"military", "aviation"}, jet={"military", "aviation"},
    ship={"maritime"}, boat={"maritime"}, sailboat={"maritime"}, contract={"insurance", "finance"}, scales={"finance"}, shield={"security", "insurance"})
ENV = dict(ships=SEA_SETS | {"geomap"}, road_vehicles=ROAD_SETS, aircraft=set())
SIZE = dict(ships=(.25, 1.6), road_vehicles=(.25, 1.3), aircraft=(.25, 1.6), factories_facilities=(.3, 1.8), ports_buildings=(.3, 1.8))
USES = dict(ships="stage moving {from,to} / geomap vehicle / prop in port, sea", road_vehicles="stage moving / prop on road, port, factory yard", aircraft="moving (fly across) / prop at airport / geomap vehicle",
            industrial_equipment="prop in factory, port, construction", factories_facilities="background prop / decor", ports_buildings="decor / prop", maps_navigation="icon / prop",
            machines_devices="icon / prop", military_equipment="prop in battlefield / sea")
HD_NAMES = {"container_ship", "warship", "truck", "truck_box", "car", "jet", "airliner", "tanker", "cargo_ship", "tanker_truck", "pickup", "cargo_plane", "fighter"}
_LIB = None


def library():
    """{name: {category, description, uses, environments, topics, size_range, quality}} for every icon."""
    global _LIB
    if _LIB: return _LIB
    from .props import ICONS
    L = {}
    for n, fn in ICONS.items():
        cat = ICON_CAT.get(n, "objects_misc"); doc = (getattr(fn, "__doc__", None) or "").strip().split("\n")[0]
        envs = "any" if cat in ("objects_misc", "machines_devices", "maps_navigation", "industrial_equipment") else ("outdoors" if cat == "aircraft" else sorted(ENV.get(cat, ROAD_SETS)))
        if ("warship" in n or n in ("fighter", "fighter_hd", "jet")) and isinstance(envs, list): envs = sorted(set(envs) | {"battlefield"})
        top = set(ICON_TOPICS.get(n.replace("_legacy", ""), ())) | {{"ships": "maritime", "road_vehicles": "road", "aircraft": "aviation", "industrial_equipment": "industrial", "factories_facilities": "industrial"}.get(cat, "x")} - {"x"}
        L[n] = dict(name=n, category=cat, description=doc or n.replace("_", " "), uses=USES.get(cat, "decor / prop / moving"), environments=envs, topics=sorted(top), size_range=SIZE.get(cat, (.2, 2.5)),
                    quality="legacy" if n.endswith("_legacy") else ("detailed" if n.endswith("_hd") or n in HD_NAMES else "standard"))
    _LIB = L; return L


def env_ok(name, st):
    e = library().get(name, {}).get("environments", "any")
    if e == "any" or st is None: return True
    if e == "outdoors": return st not in INDOOR or st == "airport"
    return st in e


# ------------------------------------------------------------------------------------------------------------ scene logic
def _nm(q): return q.get("name") if isinstance(q, dict) else q
def unit_text(sh, timing):
    try: return " ".join(timing["sentences"][i]["text"] for i in range(min(sh["s"]), max(sh["s"]) + 1)) if timing and sh.get("s") else ""
    except Exception: return ""


def elements(sh):
    out = [(lst, p) for lst in ("props", "decor", "moving") for p in (sh.get(lst) or []) if isinstance(p, dict)]
    if sh.get("icon"): out.append(("icon", dict(icon=sh["icon"])))
    out += [("icons", dict(icon=_nm(q))) for q in (sh.get("icons") or [])]
    return out


def scene_topics(sh, cast):
    lib = library(); T = set(SET_TOPIC.get(sh.get("set"), ()))
    for _, p in elements(sh): T |= set(lib.get(p.get("icon"), {}).get("topics", ()))
    for L in list(sh.get("labels") or []) + list(sh.get("texts") or []): T |= analyze_text(L.get("text", "") if isinstance(L, dict) else L)["all"]
    if sh.get("kind") == "geomap":
        T.add("map")
        if sh.get("routes"): T.add("maritime" if any(isinstance(r, dict) and r.get("vehicle", "ship") in ("ship", "tanker", "cargo_ship", "warship") for r in sh["routes"]) else "road")
        for pl in sh.get("places") or []: T |= analyze_text(pl.get("name", "") if isinstance(pl, dict) else pl)["all"]
    for _, cid in shot_chars(sh): T.add(kind_of(cast.get(cid)))
    return T


RULES = {1: "الشخصية↔المشهد", 2: "البيئة↔الشخصية", 3: "العنصر↔البيئة", 4: "تكرار غير مبرر", 5: "عنصر غير مرتبط بالسرد", 6: "الصورة↔النص", 7: "عنصر بصري ناقص"}
_EXPECT = {"tanker": {"tanker_hd", "tanker", "oil", "tanker_truck", "tanker_truck_hd"}, "container": {"container_ship", "container_ship_hd", "container", "crane", "cargo_ship", "cargo_ship_hd"},
           "naval": {"warship", "warship_hd"}, "aviation": {"airliner", "airliner_hd", "cargo_plane", "cargo_plane_hd", "fighter", "fighter_hd", "jet", "helicopter", "biplane", "airport"},
           "road": {"truck", "truck_hd", "car", "car_hd", "pickup", "pickup_hd", "tanker_truck", "tanker_truck_hd", "truck_box", "bus"}}


def F(shot, rule, item, reason, conf, fix=None, auto=False): return dict(shot=shot, rule=rule, rule_name=RULES[rule], item=item, reason=reason, confidence=round(conf, 2), fix=fix, auto=auto)


def check_story(story, timing=None):
    """-> list of findings (dicts).  Never raises on odd input."""
    out = []; cast = story.get("cast") or {}; shots = story.get("shots") or []; lib = library(); run = {}; prev = []; same = 0; prev_sig = None
    for i, sh in enumerate(shots):
        if not isinstance(sh, dict): continue
        k = sh.get("kind", "scene"); st = sh.get("set"); txt = unit_text(sh, timing); ta = analyze_text(txt); tp = ta["all"]; prim = ta["primary"]
        chars = shot_chars(sh); ids = [c for _, c in chars]; els = elements(sh); st_t = scene_topics(sh, cast)
        if k in NO_PEOPLE_KINDS and chars: out.append(F(i, 1, ",".join(ids), f"شخصيات في مشهد '{k}' لا يحتاجها", .95, "حذف الشخصيات", True))
        cid, where, why, cf = choose_character(sh, cast, txt)
        for slot, cid_ in chars:
            e = cast.get(cid_)
            if e is None: continue
            ok, c2, reason = fits(e, st, ta)
            if not ok:
                better = cid if (cid and cid != cid_ and fits(cast[cid], st, ta)[0]) else None
                out.append(F(i, 2 if "بيئة" in reason else 1, cid_, reason, c2, f"استبدال بـ '{better}'" if better else "إزالة الشخصية أو تغيير البيئة", bool(better and c2 >= .8 and not used_by_events(sh, cid_))))
            run[cid_] = run.get(cid_, 0) + 1 if cid_ in prev else 1
            if run[cid_] == 5: out.append(F(i, 4, cid_, f"'{cid_}' ظهرت في 5 مشاهد متتالية", .6, "نوّع الشخصيات أو اجعل المشهد بلا شخصية"))
        if chars and cid is None and k not in NO_PEOPLE_KINDS and cf >= .7 and not used_by_events(sh, ids[0]): out.append(F(i, 1, ",".join(ids), why, .45, "الشخصية اختيارية: يمكن حذفها"))
        prev = ids
        names = []
        for lst, p in els:
            n = p.get("icon"); m = lib.get(n)
            if not m: continue
            names.append(n)
            if m["quality"] == "legacy": out.append(F(i, 3, n, "الرسم القديم (رمز بسيط) بدل النسخة المفصلة", .9, f"استخدم '{n.replace('_legacy', '')}'", True))
            if lst not in ("icon", "icons") and not env_ok(n, st): out.append(F(i, 3, n, f"'{n}' ({m['category']}) لا يناسب بيئة '{st}'", .85 if m["category"] in ("ships", "road_vehicles", "aircraft") else .5, "غيّر البيئة أو العنصر"))
            lo, hi = m["size_range"]; s = p.get("s")
            if isinstance(s, (int, float)) and lst in ("props", "moving") and not (lo <= s <= hi): out.append(F(i, 3, n, f"حجم '{n}' = {s} خارج المدى {lo}-{hi}", .7, f"s بين {lo} و{hi}"))
            if tp and m["topics"] and lst in ("props", "moving", "icon") and m["category"] in ("ships", "aircraft", "road_vehicles", "military_equipment"):
                mt = set(m["topics"]); main = {prim} | ta["secondary"]
                if not (mt & (main | tp)): out.append(F(i, 5, n, f"'{n}' لا علاقة له بما يُقال ({prim})", .7 if prim not in ("finance", "insurance", "route", "map") else .4, "احذف العنصر أو استبدله"))
                elif prim in ("tanker", "container", "naval") and m["category"] == "ships" and prim not in mt: out.append(F(i, 5, n, f"النص عن {prim} لكن المعروض '{n}' (نوع سفينة مختلف)", .75 if prim == "naval" or "naval" in mt else .55, f"استخدم أيقونة {prim}"))
        if len(names) != len(set(names)) and k != "icon": out.append(F(i, 4, ",".join(sorted({x for x in names if names.count(x) > 1})), "عنصر مكرر في نفس المشهد", .7, "احذف التكرار"))
        sig = (k, st, tuple(sorted(ids)), tuple(sorted(names)))
        same = same + 1 if sig == prev_sig and (ids or names) else 1; prev_sig = sig
        if same == 4: out.append(F(i, 4, f"{st}/{','.join(names) or ','.join(ids)}", "4 مشاهد متتالية بنفس التكوين البصري", .5, "غيّر الزاوية أو العنصر"))
        if txt and prim and k not in ("title", "chapter", "outro"):
            relevant = st_t | {x for t_ in st_t for x in _PARENT.get(t_, ())}
            if not (({prim} | ta["secondary"]) & relevant) and st_t - {"map"} and k not in NO_PEOPLE_KINDS | {"closeup"}: out.append(F(i, 6, str(sorted(st_t))[:60], f"المشهد لا يوضّح النص المنطوق (الموضوع: {prim})" + ("" if els else " - مشهد شخصيات فقط (قد يكون مقدّماً)"), .55 if els else .35, "أضف عنصراً من موضوع النص"))
            exp = _EXPECT.get(prim)
            if exp and k in ("stage", "scene", "wide", "icon") and not ({n.replace('_legacy', '') for n in names} & exp) and not (SET_TOPIC.get(st, set()) & {prim}) and not any(prim in analyze_text(L.get("text", ""))["all"] for L in (sh.get("labels") or []) if isinstance(L, dict)):
                out.append(F(i, 7, prim, f"النص عن «{prim}» لكن لا يوجد عنصر يمثله في المشهد", .5, f"أضف أحد: {sorted(exp)[:3]}"))
    return out


def fix_story(story, timing=None, min_conf=.8):
    """conservative auto-fix -> (new story, [log]).  Applies only findings marked auto with confidence >= min_conf."""
    import copy
    S = copy.deepcopy(story); log = []
    for f in check_story(S, timing):
        if not f["auto"] or f["confidence"] < min_conf: continue
        sh = S["shots"][f["shot"]]
        if f["rule"] == 1 and f["fix"] == "حذف الشخصيات":
            if any(used_by_events(sh, c) for _, c in shot_chars(sh)): continue
            for key in ("actors", "chars"):
                if sh.get(key): sh[key] = []
            sh.pop("who", None)
            for s_ in ("left", "right"):
                if isinstance(sh.get(s_), dict) and set(sh[s_]) <= {"who"}: sh.pop(s_)
            log.append(f"shot {f['shot']}: removed character(s) {f['item']} ({f['reason']}) [conf {f['confidence']}]")
        elif f["rule"] in (1, 2) and f["fix"] and f["fix"].startswith("استبدال بـ"):
            new = re.search(r"'([^']+)'", f["fix"]).group(1)
            for slot, cid_ in shot_chars(sh):
                if cid_ == f["item"] and new not in [c for _, c in shot_chars(sh)]: _set_char(sh, slot, new); log.append(f"shot {f['shot']}: character '{cid_}' -> '{new}' ({f['reason']}) [conf {f['confidence']}]")
        elif f["rule"] == 3 and f["item"].endswith("_legacy"):
            for lst in ("props", "decor", "moving"):
                for p in sh.get(lst) or []:
                    if isinstance(p, dict) and p.get("icon") == f["item"]: p["icon"] = f["item"].replace("_legacy", ""); log.append(f"shot {f['shot']}: icon '{f['item']}' -> '{p['icon']}' [conf {f['confidence']}]")
            if sh.get("icon") == f["item"]: sh["icon"] = f["item"].replace("_legacy", ""); log.append(f"shot {f['shot']}: icon '{f['item']}' -> '{sh['icon']}' [conf {f['confidence']}]")
    return S, log


def fmt(f): return f"shot {f['shot']} [R{f['rule']} {f['rule_name']} | ثقة {f['confidence']:.2f}] {f['item']}: {f['reason']}" + (f"  → {f['fix']}" + (" (إصلاح تلقائي)" if f["auto"] else "") if f["fix"] else "")


def report(P, show_all=False):
    story = json.load(open(os.path.join(P, "story.json"), encoding="utf-8")); tp = os.path.join(P, "timing.json")
    timing = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else None; cast = story.get("cast", {}); res = check_story(story, timing)
    print(f"CONTEXT REPORT  ({len(story.get('shots', []))} shots; cast: " + ", ".join(f"{c}={KIND_AR.get(kind_of(e), kind_of(e))}" for c, e in cast.items()) + ")")
    for i, sh in enumerate(story.get("shots", [])):
        txt = unit_text(sh, timing); ta = analyze_text(txt); cid, where, why, cf = choose_character(sh, cast, txt); now = [c for _, c in shot_chars(sh)]
        print(f"#{i:<3} {sh.get('kind', 'scene'):8} {str(sh.get('set') or ''):9} main={ta['primary'] or '-':10} now={now or '-'} suggested={cid or '-'}{('@' + where) if where else ''} (ثقة {cf:.2f}) | {why}")
    hi = [f for f in res if f["confidence"] >= .5]; lo = [f for f in res if f["confidence"] < .5]
    for f in hi: print("WARN ", fmt(f))
    if show_all:
        for f in lo: print("NOTE ", fmt(f))
    print(f"{len(hi)} warning(s) (ثقة >= .5), {len(lo)} low-confidence note(s)" + ("" if show_all else " (--all to list)")); return res
