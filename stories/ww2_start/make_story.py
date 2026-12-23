import json, sys
P = sys.argv[1]
G = "#3A3A42"; RED = "#C8302C"; SOV = "#8A2A2A"
def geo(s, view, **k): d = {"kind": "geomap", "style": "documentary_dark", "camera": [{"view": view}], "s": s}; d.update(k); return d
def wide(s, set_, chars=(), **k):
    d = {"kind": "wide", "set": set_, "chars": list(chars), "s": s}; d.update(k)
    if set_ == "office": d.setdefault("era", "old")   # 1930s: an old phone, no computer screen
    return d
def ch(i, x, face=0.0, emo="serious", **k): d = {"id": i, "x": x, "face": face, "emotion": emo}; d.update(k); return d
def L(text, at, color="gold"): return {"text": text, "at": at, "color": color}
EU = {"places": ["Paris", "Warsaw", "Rome"], "pad": 0.35}
DEPL = {"places": ["Berlin", "Warsaw"], "pad": 0.75}
WR = {"name": "Wroclaw", "lat": 51.11, "lon": 17.04, "name_ar": "فروتسواف"}
shots = [
 # ---- opening (no timeline yet)
 {"kind": "title", "text": "١ سبتمبر ١٩٣٩", "font": "bold", "size": 170, "type": 2.0, "s": [0], "timeline": False},
 wide([1], "city_old", time="dusk", shelling={"at": 0.1, "n": 3}, labels=[L("أوروبا تستيقظ", "تستيقظ", "cream")], timeline=False),
 wide([2], "forest", time="day", convoy={"vehicles": ["tank", "tank", "tank"], "color": "#5A5E52"},
      aircraft=[{"type": "jet", "at": 0.02, "dur": 2.4, "y": 220}, {"type": "jet", "at": 0.3, "dur": 2.4, "y": 300}], timeline=False),
 geo([3], DEPL, highlight=[{"country": "Germany", "color": G, "at": "نحو"}, {"country": "Poland", "color": RED, "at": "بولندا"}],
     routes=[{"places": ["Berlin", "Warsaw"], "color": "#FF5A3C", "width": 10, "at": "بولندا"}], labels=[L("خلال ساعات", "ساعات")], timeline=False),
 wide([4, 5], "street", ch_=None, time="night", chars=[ch("civ1", 760, .3, "scared"), ch("civ2", 1120, -.3, "scared")],
      shelling={"at": 0.2, "n": 2}, labels=[L("كابوس", "كابوس", "red")], timeline=False),
 {"kind": "title", "text": "هل بدأت الحرب في ذلك اليوم فعلاً؟", "font": "bold", "size": 170, "type": 2.2, "s": [6, 7, 8], "timeline": False},
 geo([9, 10], EU, labels=[L("نرجع إلى ١٩١٨", "نرجع")], timeline=False),
 wide([11, 12, 13], "office", chars=[ch("hitler", 330, .4, "serious", s=1.35), ch("cham", 1590, -.4, "worried", s=1.35)],
      dof={"blur": 10}, sub_card={"q": "كيف وصل العالم لهنا؟", "line": "اشترك عشان تكمل معنا القصة", "at": "اشتراكك", "press_at": "ودعمك"}, timeline=False),
 # ---- chapter 1: a fragile peace
 geo([14, 15], EU, chapter_card={"n": 1, "title": "سلام هش", "year": "١٩١٨", "sub": "نهاية الحرب الأولى", "dur": 3.4}),
 wide([16, 17], "abandoned", time="dusk", chars=[ch("vet", 900, .2, "sad")], labels=[L("ملايين القتلى والجرحى", "القتلى", "red"), L("اقتصادات منهارة", "اقتصادات", "cream")]),
 geo([18], {"country": "Germany", "pad": 0.5}, highlight=[{"country": "Germany", "color": "#6A6A72", "at": "ألمانيا"}], labels=[L("ألمانيا المهزومة", "هزيمتها", "red")]),
{"kind": "image", "frame": "archive", "file": "versailles.jpg", "s": [19], "timeline": False, "caption": "توقيع معاهدة فرساي في قاعة المرايا – ٢٨ يونيو ١٩١٩", "credit": "المصدر: الأرشيف الوطني الأمريكي", "zoom": 1.12, "pan": [0.3, 0]},
  wide([20, 21], "hall", chars=[ch("dip1", 1180, .3, "smug"), ch("dip2", 1560, -.3, "serious")],
      labels=[dict(L("معاهدة فرساي ١٩١٩", "فرساي"), x=520, y=230, rot=-3, size=104), dict(L("مسؤولية الحرب", "مسؤولية", "red"), x=520, y=400, rot=2, size=92),
              dict(L("تعويضات ضخمة", "تعويضات", "red"), x=480, y=560, rot=-2, size=80), dict(L("جيش مقلّص", "وقلصت", "red"), x=520, y=720, rot=3, size=92),
              dict(L("أراضٍ مسلوبة", "وسلبتها", "red"), x=520, y=880, rot=-2, size=92)]),
 wide([22, 23], "street", time="night", chars=[ch("vet", 760, .3, "angry"), ch("wrk", 1140, -.3, "furious")], labels=[L("غضب يتراكم", "وغضب", "red")]),
 # ---- chapter 2: the man
 geo([24, 25], {"country": "Germany", "pad": 0.6}, chapter_card={"n": 2, "title": "الرجل", "year": "١٩٢٠", "sub": "صعود أدولف هتلر", "dur": 3.4}),
 wide([26, 27], "hall", chars=[ch("hitler_c", 960, 0, "angry", pose="talk", s=1.15)], labels=[L("أدولف هتلر", "أدولف"), L("استعادة المجد", "مجد", "cream")]),
 wide([28, 29], "office", chars=[ch("hitler_c", 960, -.2, "smug", pose="arms_crossed")], labels=[L("١٩٣٣: هتلر في الحكم", "الحكم")]),
 wide([30, 31], "factory", vehicles=[{"type": "tank", "x": 1400}], chars=[ch("ds1", 640, .3, "serious")],
      labels=[L("إعادة بناء الجيش", "الجيش"), L("تحدي القيود", "يتحدى", "red")]),
 # ---- chapter 3: expansion
 geo([32, 33], EU, chapter_card={"n": 3, "title": "التوسع", "year": "١٩٣٦", "sub": "الراين، النمسا، ميونخ", "dur": 3.4},
     highlight=[{"country": "Germany", "color": G, "at": "التوسع"}]),
 geo([34, 35], {"places": ["Cologne DE", "Vienna", "Berlin"], "pad": 0.5}, highlight=[{"country": "Germany", "color": G, "at": "عام"}, {"country": "Austria", "color": G, "at": "النمسا"}],
     places=[{"city": "Cologne DE", "label": "الراين"}], labels=[L("١٩٣٦: الراين", "الراين"), L("١٩٣٨: ضم النمسا", "النمسا", "red")]),
 wide([36, 37], "office", chars=[ch("cham", 760, .3, "worried"), ch("dala", 1160, -.3, "nervous")], flags=[{"design": "uk", "x": 460}, {"design": "france", "x": 1460}],
      labels=[L("تجنب المواجهة", "تجنب", "cream")]),
{"kind": "image", "frame": "archive", "file": "munich.jpg", "s": [38], "timeline": False, "caption": "تشامبرلين ودالادييه وهتلر وموسوليني في مؤتمر ميونخ – سبتمبر ١٩٣٨", "credit": "المصدر: الأرشيف الاتحادي الألماني", "zoom": 1.12, "pan": [0, -0.2]},
  wide([39, 40], "hall", chars=[ch("cham", 1000, .3, "worried"), ch("dala", 1280, .2, "nervous"), ch("hitler_c", 1640, -.3, "smug")],
      labels=[dict(L("ميونخ ١٩٣٨", "ميونخ"), x=440, y=270, rot=-3, size=110), dict(L("السوديت لألمانيا", "السوديت", "red"), x=440, y=470, rot=2, size=96),
              dict(L("آخر مطالبه؟", "مطالب", "cream"), x=440, y=670, rot=-2, size=96)]),
 geo([41, 42], {"places": ["Prague", "Berlin", "Vienna"], "pad": 0.6}, highlight=[{"country": "Germany", "color": G, "at": "لكنها"}, {"country": "Austria", "color": G, "at": "لكنها"},
     {"country": "Czechia", "color": G, "at": "احتلت"}], labels=[L("مارس ١٩٣٩: براغ", "احتلت", "red")]),
 geo([43, 44], DEPL, highlight=[{"country": "Germany", "color": G, "at": "وهنا"}, {"country": "Poland", "color": RED, "at": "بولندا"}], labels=[L("الهدف التالي", "أنظاره", "red")]),
 # ---- chapter 4: the deal
 geo([45, 46, 47], {"places": ["Berlin", "Moscow"], "pad": 0.4}, chapter_card={"n": 4, "title": "الصفقة", "year": "١٩٣٩", "sub": "اتفاق لم يتوقعه أحد", "dur": 3.4},
     highlight=[{"country": "Germany", "color": G, "at": "غزو"}, {"country": "Poland", "color": RED, "at": "غزو"}, {"country": "Russia", "color": SOV, "at": "السوفيتي"}, {"country": "Belarus", "color": SOV, "at": "السوفيتي"}, {"country": "Ukraine", "color": SOV, "at": "السوفيتي"}],
     labels=[L("خطر الحرب على جبهتين", "خطرا", "red")]),
{"kind": "image", "frame": "archive", "file": "pact.jpg", "s": [48], "timeline": False, "caption": "ستالين يصافح ريبنتروب في الكرملين يوم توقيع الاتفاق – ٢٣ أغسطس ١٩٣٩", "credit": "المصدر: الأرشيف الاتحادي الألماني", "zoom": 1.12, "pan": [0, -0.3]},
  wide([49], "hall", chars=[ch("ribb", 700, .3, "smug", pose="explain"), ch("molo", 1220, -.3, "smug")], flags=[{"design": "germany_old", "x": 420}, {"design": "ussr", "x": 1500}],
      labels=[L("أغسطس ١٩٣٩", "أغسطس"), L("اتفاقية عدم اعتداء", "اعتداء")]),
 wide([50, 51], "office", chars=[ch("hitler", 700, .45, "suspicious"), ch("stalin", 1220, -.45, "suspicious")], labels=[L("عدوّان يتفقان", "متناقضين", "cream")]),
 geo([52, 53, 54], {"country": "Poland", "pad": 0.5}, highlight=[{"country": "Poland", "color": RED, "at": "خلف"}],
     places=[{"city": "Warsaw"}, {"city": "Brest Litovsk", "label": "بريست"}], labels=[L("بروتوكول سري", "سري", "red"), L("تقاسم بولندا", "وتقاسم", "red")]),
 # ---- chapter 5: the invasion
 geo([55, 56], DEPL, chapter_card={"n": 5, "title": "الغزو", "year": "١٩٣٩", "sub": "الأول من سبتمبر", "dur": 3.4},
     highlight=[{"country": "Germany", "color": G, "at": "سبتمبر"}, {"country": "Poland", "color": RED, "at": "اجتاحت"}],
     routes=[{"places": ["Berlin", "Warsaw"], "color": "#FF5A3C", "width": 10, "at": "القوات"}, {"places": ["Kaliningrad", "Warsaw"], "color": "#FF5A3C", "width": 10, "at": "الألمانية"},
             {"places": [WR, "Warsaw"], "color": "#FF5A3C", "width": 10, "at": "الهجوم"}]),
{"kind": "image", "frame": "archive", "file": "border.jpg", "s": [57], "timeline": False, "caption": "جنود ألمان يزيلون حاجز الحدود البولندية قرب غدينيا – ١ سبتمبر ١٩٣٩", "credit": "المصدر: الأرشيف الاتحادي الألماني – صورة دعائية مُرتّبة", "zoom": 1.12, "pan": [0.3, -0.1]},
 {"kind": "image", "frame": "archive", "file": "tanks.jpg", "s": [58], "timeline": False, "caption": "دبابات ألمانية على نهر برده في بولندا – سبتمبر ١٩٣٩", "credit": "المصدر: الأرشيف الاتحادي الألماني", "zoom": 1.12, "pan": [-0.3, 0]},
  wide([59], "forest", time="day", convoy={"vehicles": ["tank", "tank", "tank"], "color": "#5A5E52"},
      aircraft=[{"type": "jet", "at": 0.05, "dur": 2.6, "y": 220}, {"type": "jet", "at": 0.5, "dur": 2.6, "y": 300}], labels=[L("الحرب الخاطفة", "الخاطفة", "red")]),
 wide([60, 61], "city_old", time="dusk", shelling={"at": 0.1, "n": 4}, chars=[ch("pl1", 560, .3, "worried")], flags=[{"design": "poland", "x": 300}],
      vehicles=[{"type": "tank", "x": 1500, "fire_every": 1.6}], labels=[L("بولندا تحاول الصمود", "تحاول")]),
 {"kind": "table", "s": [62, 63], "items": [
     {"type": "newspaper", "title": "جريدة لندن", "text": "بريطانيا تعلن الحرب على ألمانيا", "at": "الثالث"},
     {"type": "newspaper", "title": "جريدة باريس", "text": "فرنسا تعلن الحرب على ألمانيا", "at": "وفرنسا",
      "stamp": {"text": "إعلان الحرب", "at": "أعلنتا", "color": "red"}}],
  "labels": [dict(L("٣ سبتمبر ١٩٣٩", "الثالث"), y=235, rot=-3)]},
 {"kind": "title", "text": "بداية الحرب العالمية الثانية", "font": "bold", "size": 170, "type": 1.6, "s": [64, 65], "timeline": False},
 geo([66, 67], {"places": ["Berlin", "Minsk"], "pad": 0.5}, highlight=[{"country": "Germany", "color": G, "at": "المفاجأة"}, {"country": "Poland", "color": RED, "at": "المفاجأة"}, {"country": "Belarus", "color": SOV, "at": "السوفيتي"}],
     routes=[{"places": ["Minsk", "Brest Litovsk"], "color": "#E04848", "width": 10, "at": "دخل"}], labels=[L("١٧ سبتمبر", "السابع", "red")]),
{"kind": "image", "frame": "archive", "file": "brest.jpg", "s": [68], "timeline": False, "caption": "جنرالات ألمان وسوفييت في عرض عسكري مشترك ببريست – ٢٢ سبتمبر ١٩٣٩", "credit": "المصدر: ويكيميديا كومنز", "zoom": 1.12, "pan": [0, -0.3]},
  geo([69], {"country": "Poland", "pad": 0.6}, highlight=[{"country": "Poland", "color": RED, "at": "ووجدت"}],
     routes=[{"places": ["Berlin", "Warsaw"], "color": "#FF5A3C", "width": 9, "at": "قوتين"}, {"places": ["Minsk", "Warsaw"], "color": "#E04848", "width": 9, "at": "جهتين"}],
     labels=[L("سقطت بولندا", "سقطت", "red")]),
 geo([70, 71], DEPL, highlight=[{"country": "Germany", "color": G, "at": "وتقاسمت"}, {"country": "Poland", "color": "#1A1C22", "at": "اختفت"}],
     labels=[L("دولة اختفت من الخريطة", "اختفت", "red")]),
 # ---- chapter 6: a world war
 geo([72, 73], {"places": ["London", "Moscow", "Cairo"], "pad": 0.3}, chapter_card={"n": 6, "title": "حرب عالمية", "year": "١٩٤١", "sub": "من أوروبا إلى العالم", "dur": 3.4},
     highlight=[{"country": "Germany", "color": G, "at": "توسعت"}, {"country": "France", "color": G, "at": "توسعت"}, {"country": "Poland", "color": G, "at": "توسعت"}]),
 wide([74, 75], "snow", snowman=False, time="dusk", convoy={"vehicles": ["tank", "tank", "tank"], "color": "#5A5E52"}, labels=[L("١٩٤١: الهجوم على السوفييت", "هاجمت"), L("جبهة الشرق", "الشرق", "red")]),
{"kind": "image", "frame": "archive", "file": "arizona.jpg", "s": [76], "timeline": False, "caption": "البارجة الأمريكية أريزونا تحترق بعد الهجوم الياباني على بيرل هاربر – ٧ ديسمبر ١٩٤١", "credit": "المصدر: الأرشيف الوطني الأمريكي", "zoom": 1.12, "pan": [0.2, 0.1]},
  wide([77], "sea", time="dawn", aircraft=[{"type": "jet", "at": 0.05, "dur": 2.4, "y": 220}, {"type": "jet", "at": 0.25, "dur": 2.4, "y": 300}, {"type": "jet", "at": 0.45, "dur": 2.4, "y": 260}],
      flags=[{"design": "usa", "x": 1760}], labels=[L("بيرل هاربر ١٩٤١", "قاعدة", "red"), L("أمريكا تدخل الحرب", "فدخلت")]),
 geo([78], {"places": ["New York", "Tokyo", "London"], "pad": 0.15}, highlight=[{"country": "Germany", "color": G, "at": "عالمية"}, {"country": "Japan", "color": G, "at": "عالمية"},
     {"country": "United States of America", "color": "#3A5A8A", "at": "عالمية"}, {"country": "Russia", "color": SOV, "at": "عالمية"}, {"country": "United Kingdom", "color": "#3A5A8A", "at": "عالمية"}],
     labels=[L("حرب عالمية", "عالمية", "red")]),
 # ---- closing
 geo([79, 80, 81], EU, chapter_card={"n": "end", "title": "كيف بدأت فعلاً؟", "sub": "الحرب ما اندلعت فجأة", "dur": 3.0},
     highlight=[{"country": "Germany", "color": G, "at": "معاهدة"}],
     labels=[L("معاهدة خلّفت الغضب", "معاهدة", "red"), L("أزمة صنعت الخوف", "وأزمة", "red"), L("زعيم استغل الناس", "وزعيم", "red"), L("دول ترددت", "ترددت", "cream")]),
 wide([82, 83], "office", chars=[ch("cham", 760, .3, "sad"), ch("dala", 1160, -.3, "worried")], labels=[L("نقطة اللاعودة", "التراجع", "red")]),
 {"kind": "title", "text": "حرب غيّرت شكل العالم", "font": "bold", "size": 170, "type": 1.6, "s": [84, 85], "timeline": False},
 {"kind": "outro", "text": "اكتب رأيك في التعليقات", "lines": ["هل كان ممكن إيقاف هتلر قبل غزو بولندا؟"], "comment": True, "font": "bold", "s": [86, 87, 88], "timeline": False},
]
for s in shots: s.pop("ch_", None)
cast = {"hitler": {"role": "hitler"}, "hitler_c": {"role": "hitler_civil"}, "stalin": {"role": "stalin"}, "cham": {"role": "chamberlain"}, "dala": {"role": "daladier"},
        "ribb": {"role": "ribbentrop"}, "molo": {"role": "molotov"}, "ds1": {"role": "de_soldier"}, "pl1": {"role": "pl_soldier"},
        "vet": {"role": "veteran"}, "wrk": {"role": "worker_30s"},
        "civ1": {"skin": "fair", "hair": "bun", "hair_col": "#5A4030", "outfit": "dress", "color": "#6A4A4A"},
        "civ2": {"skin": "fair", "hair": "short", "hair_col": "#3A2A20", "outfit": "jacket", "color": "#4A4A52", "hat": "cap", "hat_col": "#3A3A40"},
        "dip1": {"skin": "fair", "hair": "short", "hair_col": "#D8D4CC", "moustache": "walrus", "hair_col2": "#D8D4CC", "outfit": "suit", "color": "#2A2A30", "tie": "#202024"},
        "dip2": {"skin": "fair", "hair": "slick", "hair_col": "#6A5A4A", "outfit": "suit", "color": "#3A3A44", "tie": "#5A2A2A"}}
story = {"title": "كيف بدأت الحرب العالمية الثانية", "lang": "ar", "aspect": "16:9", "captions": False, "cast": cast,
         "grade": "vintage", "grade_bg": True, "chapter_style": "map", "mood": "tense",
         "look": {"font_ar": "aref", "font_en": "montserrat", "strict": True, "all": True},
         "chapters": [{"from": 0, "n": 0, "title": "المقدمة"}, {"from": 14, "n": 1, "title": "سلام هش"}, {"from": 24, "n": 2, "title": "الرجل"}, {"from": 32, "n": 3, "title": "التوسع"},
                      {"from": 45, "n": 4, "title": "الصفقة"}, {"from": 55, "n": 5, "title": "الغزو"}, {"from": 72, "n": 6, "title": "حرب عالمية"}, {"from": 79, "n": "end", "title": "الخاتمة"}],
         "timeline": {"pos": "bottom", "always": True, "marks": [{"at": 14, "year": "١٩١٨", "label": "نهاية الحرب الأولى"}, {"at": 19, "year": "١٩١٩", "label": "فرساي"},
                      {"at": 29, "year": "١٩٣٣", "label": "هتلر في الحكم"}, {"at": 34, "year": "١٩٣٦", "label": "الراين"}, {"at": 35, "year": "١٩٣٨", "label": "النمسا وميونخ"},
                      {"at": 41, "year": "١٩٣٩", "label": "براغ ثم بولندا"}, {"at": 74, "year": "١٩٤١", "label": "حرب عالمية"}]},
         "shots": shots}
json.dump(story, open(P + "/story.json", "w"), ensure_ascii=False, indent=1)
cov = sorted(u for s in shots for u in s["s"]); print(len(shots), "shots; units", cov == list(range(89)))
