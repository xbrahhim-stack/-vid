# Trickat StickMan PRO 3.1: دليل الاستخدام

ترقية مباشرة فوق PRO 3.0: **محرك خطوط ونصوص** + **محرك خرائط سينمائي** + **اقتراحات بصرية** + **لوحة تحكم**. لا شيء من PRO 3.0 انحذف، والقصص القديمة تشتغل كما هي.

## 1) الخطوط والنصوص (`engine/typo.py`)
**كل مشهد** (أي نوع) يقبل المفتاح `texts`:
```json
{"kind":"stage","set":"office","s":[1],"texts":[
  {"template":"title","text":"رحلة حول العالم","text2":"AROUND THE WORLD","font_ar":"alexandria","font_en":"bebas","at":"+0.2"},
  {"template":"person","text":"د. سارة المنصور","text2":"خبيرة خرائط","pos":"bottom_left","at":"+1"}]}
```
* **القوالب**: `title, heading, subheading, person, place, date, quote, stat, subtitle, lower_third, info_card, alert, plain`.
* **التحكم الكامل**: `font_ar, font_en, weight (200-900), size, color, alpha, shadow, stroke, bg, tracking (تباعد الحروف), line_height, align, dir (auto|rtl|ltr), digits (auto|arabic|latin), pos | x,y | fx,fy, w`.
* **التوقيت**: `at` / `until` / `dur` (كلمة من الجملة، `+1.5` ثانية، أو كسر 0-1).
* **الحركة**: `anim: {in: fade|slide|zoom|typewriter|words|none, out: fade|slide|zoom|none, dur, out_dur, dir, dist, speed}`.
* **تظليل الكلمة مع الصوت**: `highlight: {"color":"#FFD54A"}`: الكلمة المنطوقة تضيء حسب توقيت الكلمات الحقيقي للمشهد.
* **ثيم عام للفيلم** في `story.json`: `"fonts": {"ar":"cairo","en":"montserrat","weight":700,"roles":{"label":{...}}}` يغيّر خطوط التسميات والترجمة القديمة أيضًا.
* **ثنائية اللغة**: ترتيب RTL/LTR حسب خوارزمية Unicode المبسّطة، أرقام وتواريخ ورموز، أقواس مزدوجة تنعكس صح، ولو غاب رمز (مثل ←) في الخط يُرسم من خط احتياطي بدل ما تتحول الجملة لمربعات.
* **الخطوط المتوفرة**: عربي (9): `cairo tajawal plex_arabic noto_sans_arabic almarai changa alexandria amiri noto_naskh`، إنجليزي (10): `roboto montserrat poppins oswald bebas inter open_sans lato merriweather playfair`، والقديمة `marhey lalezar aref kalam caveat marker`.

**قواعد توزيع النصوص (ثبات 3.1):** كل نص يُقاس بحجمه الحقيقي ويبقى داخل الشاشة (هامش 28 بكسل). النص الموضوع بـ`pos` يتحرك تلقائيًا لأقرب مكان فاضي إذا غطّى وجه شخصية أو جسمها أو نصًا ثانيًا أو الترجمة المحروقة؛ النص الموضوع بـ`x,y` أو `fx,fy` **لا يتحرك أبدًا** بسبب الوجوه (فقط يُسحب داخل الإطار لو خرج عنه)، ويطلع تحذير `TEXT-LAYOUT warning` في الطرفية يقول لك وين المشكلة. النص الأعرض من الشاشة يُلفّ على سطور أقصر. ما يتجنبه المحرك: وجوه وأجساد الشخصيات والنصوص والترجمة؛ **لا** يتجنب عناصر الديكور ولا تسميات الخرائط.

## 2) الخرائط (`geo.py` + `geo31.py` + `shots_geo.py` + `shots_geo31.py`)
مشهد `geomap` القديم كما هو. أي مفتاح جديد من القائمة تحت يشغّل المحرك الديناميكي (رسم كل إطار بالمتجهات، يقدر يكبّر من العالم لحد المدينة).
```json
{"kind":"geomap","s":[3],"style":"realistic",
 "camera":[{"view":"world"},
           {"view":{"country":"Saudi Arabia"},"at":"+1","dur":2},
           {"view":{"city":"Riyadh","span":2.2},"at":"+3.3","dur":1.6}],
 "highlight":[{"country":"Saudi Arabia","at":"+0.6"}], "places":[{"city":"Riyadh","at":"+4.8"}]}
```
* **الأنماط** `style`: `modern paper dark night` (القديمة) + `realistic documentary_dark political historical_paper stickman`.
* **الكاميرا** `camera`: قائمة مفاتيح. `view` = `"world"` أو إقليم (`arabia, europe...`) أو `{"country"}` أو `{"countries":[..]}` أو `{"city","span"}` أو `{"places":[..]}` أو `{"bbox"}` أو `{"route":0}` أو `{"follow":0,"span":8}` (الكاميرا تتبع المركبة). `fly:true` = ترجع للخلف ثم تقترب بين مكانين بعيدين.
* **المسارات** `routes`: `places, mode (great_circle|straight|spline), color, width, style (solid|dash|dots|glow), vehicle (plane|ship|car|train|camel|horse|dot|arrow|none), at, dur, label`. الخط الجوي هو دائرة عظمى حقيقية بين إحداثيات حقيقية؛ مسارات القوافل/الطرق `spline` **تخطيطية** (تمر بالمدن التي تسميها، وليست مسحًا فعليًا للطريق).
* **التلوين** `fill`: `{"Asia":"#FFD54A","gcc":{"color":"#E8503A"},"Saudi Arabia":"#2E7DD7"}` (دولة أو قارة أو مجموعة: `gcc, levant, g7, eu, brics, arab league`). `focus:true` يخفّت الباقي.
* **الطبقات** `layers`: `borders, labels, cities, rivers, lakes, terrain, admin1, graticule, country_names` (كل منها true/false/"auto"). `lang`: `ar|en|both`. `scalebar`, `compass`, `map_title`.
* **طبقاتك الخاصة** `overlays:[{"geojson":"my.json","color":"#8E2B1E","alpha":.35}]`: مثلًا حدود تاريخية **ترخيصها عليك**.
* أسماء المدن: 1251 مدينة بالعربي والإنجليزي + 190 مدينة منسّقة. للبحث: `python3 -m engine find قرطبة`. اسم غير موجود = خطأ واضح (لا تخمين).

## 3) الاقتراحات البصرية (`engine/suggest.py`)
```
python3 -m engine suggest  <مشروع>              # يقرأ التعليق الصوتي ويقترح (لا يغيّر شيئًا)
python3 -m engine suggest  <مشروع> accept 1 3   # أو accept all
python3 -m engine suggest  <مشروع> reject 2
python3 -m engine suggest  <مشروع> edit 1 routes.0.vehicle=ship
python3 -m engine suggest  <مشروع> undo         # يرجّع story.json
```
مدينة → خريطة بدبوس، مدينتان → مسار متحرك، دولة → إبراز على العالم مع تكبير، تاريخ → بطاقة تاريخ، رقم → بطاقة إحصائية، معلومة مهمة (أول، أكبر، رقم قياسي...) → بطاقة معلومة. الاقتراح **اختياري دائمًا**.

## 4) لوحة التحكم
* `docs/panel.html`: افتحها بالجوال. كل خياراتها حقيقية من المحرك (تتولّد من قوائم الخطوط والقوالب والأنماط). تعطيك JSON + معاينة تقريبية.
* **المعاينة الحقيقية**: `python3 -m engine panel panel.json [--video]` (صور من 3 لحظات بنفس الخطوط والمحرك). والتطبيق على مشهد: `python3 -m engine panel panel.json --apply <مشروع> --shot N` (يستبدل نصوص المشهد ويدمج مفاتيح الخلفية من نفس النوع ويبقي بقية بيانات المشهد؛ يرفض تحويل مشهد ستيكمان لخريطة إلا بـ`--replace-background`). كل تطبيق يحفظ نسخة مرقّمة `story.before_panel.001.json`، والتراجع: `python3 -m engine panel x --undo <مشروع>`.

## 5) الاختبارات
`tests/run_qa31.py` (يشغّل كل الباقي ويكتب `docs/QA31_RESULTS.md`)، `tests/test_layout.py` (توزيع النصوص وهندسة الخرائط على مشاهد حقيقية)، `tests/test_manual.py`، `tests/test_resume.py` (رندر متقطع)، `tests/test_res_invariance.py` (ثبات المواقع بين الدقات)، `tests/test_typo.py`، `tests/test_maps.py`، `tests/build_demo31.py`.
