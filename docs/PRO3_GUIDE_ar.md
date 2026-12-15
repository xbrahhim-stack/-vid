# Trickat StickMan PRO 3.0 — دليل الأنظمة الجديدة

كل شيء أدناه إضافة فوق المحرك القديم؛ القصص القديمة تعمل كما هي (اختُبرت: 3 فيديوهات Shorts + وثائقي).

## الملفات الجديدة (كل ملف وحدة مستقلة)
| الملف | وظيفته |
|---|---|
| `engine/kit_pro.py` | أجسام (14 بنية/عمر)، 16 تسريحة، لحى وشوارب، ملامح وجه، 40 تعبيراً، 18 زياً جديداً، 20 حركة |
| `engine/props_pro.py`, `props_pro2.py` | 126 أيقونة مرسومة جديدة (مركبات، مباني، أغراض، أموال وأدلة، طبيعة وحيوانات، أدوات) |
| `engine/scenes_pro.py` | 12 بيئة جديدة (زقاق، حي، مول، بنك، سجن، مستودع، محطة قطار، ميناء، ثلج، مهجور، طريق سريع، حديقة) |
| `engine/cine.py` | 12 زاوية تصوير، حركات كاميرا، عمق ميداني، 8 أنماط إضاءة |
| `engine/shots_pro.py` | **محرك التفاعل** (نوع اللقطة `stage`) |
| `engine/fx_pro.py` | 14 مؤثراً حركياً/سينمائياً |
| `engine/audio_pro.py` | 11 صوتاً جديداً (محرك سيارة، مرور سيارة، زجاج، صفعة باب، درج، هاتف، كيبورد، صفارة، سقوط، قماش، سحاب) |
| `engine/story_ai.py` | الذكاء البصري: نص ← قصة |
| `engine/continuity.py` | استمرارية الشخصيات |
| `engine/assets.py` | سجل الأصول + المدقّق + المعاينة والتعديل |

## الأوامر الجديدة
```
python3 -m engine ai <مشروع> --text script.txt --aspect 9:16     # نص ← story.json (+timing/voice صامت إن لم يوجدا)
python3 -m engine validate <مشروع>                                # المدقّق
python3 -m engine assets <مشروع> [--json]                         # سجل الأصول: الموجود/المكرر/المعطوب
python3 -m engine edit <مشروع> <رقم_لقطة> x=900 emotion=happy outfit=winter background=park angle=low_angle duration=[2,3]
python3 -m engine edit <مشروع> --undo | --history                 # حفظ واستعادة (edits.json)
python3 -m engine preview <مشروع> <رقم_لقطة> --aspect 9:16        # صور + إعادة رندر لقطة واحدة فقط
```

## الشخصيات (في `cast`)
`build`: slim thin heavy fat muscular tall short stocky kid toddler teen elder senior — `hair`: afro ponytail bob braid mohawk spiky side_part receding wavy pigtails topknot buzz flat_top long_wavy bangs bald_sides + القديمة — `beard`: goatee chinstrap stubble soul full — `moustache`: handlebar pencil walrus — `nose`: round long pointed big button — `face_shape`: round long square narrow oval wide — `lashes freckles blush wrinkles glasses` — `outfit` (+18): sports tracksuit winter summer polo cardigan tuxedo gown kimono poncho sari tartan dashiki redcoat legion raincoat tanktop overcoat swimsuit — `role`: أكثر من 120 مهنة/دور (قديمة + جديدة).
التعبيرات (`emotion`): cry laugh doubt suspicious focus sleepy disgust surprise scared mocking confused love bored proud furious … والقائمة كاملة بـ `catalog`.

## لقطة `stage` (التفاعل مع العالم)
```json
{"kind":"stage","set":"bank","s":[3],"angle":"wide","time":"day",
 "actors":[{"id":"thief","x":300}],
 "props":[{"id":"bag","icon":"cash_case","x":1000,"s":.5,"layer":"front|back"}],
 "decor":[{"icon":"bank","x":1400,"y":900,"s":1.9}],          // عناصر ثابتة في الخلفية
 "moving":[{"icon":"car_sedan","from":-400,"to":2300,"y":905,"s":.8,"at":"+0.5","dur":5}],
 "labels":[{"text":"...","at":"+0.3","y":240}],  "cam":{"move":"follow|tracking|dolly_in|shake","who":"thief"},
 "dof":{"blur":10}, "lighting":"dramatic|rim|spot|golden|moody|neon|noir|day_soft",
 "events":[{"at":"+0.2","do":"walk_to","who":"thief","x":820}, {"at":"+1.4","do":"pick","who":"thief","prop":"bag"}]}
```
**الأحداث (`do`)**: walk_to run_to pose emotion look outfit pick carry drop give open close enter exit sit stand lie get_up drive handshake hug phone type push fx shake flash sfx.
- `pick/carry`: الغرض يبقى في يد الشخصية (موضع اليد محسوب من وضعية الذراع) — `drop`: سقوط بالجاذبية + ارتداد + صوت + غبار.
- `drive`: السيارة تتحرك والسائق ظاهر من النافذة + خطوط سرعة وغبار.
- `outfit`: تغيير الملابس فقط (الهوية ثابتة، ويتجاهل أي مفتاح هوية).
- `fx`: `name` من: dust_puff dust_trail smoke sparks fire explosion impact speed_lines glow light_beam shadow_sweep ripple confetti rain_burst — مع `k` (شدة) و`dur` (مدة) و`x,y`.
- الأحداث تدعم `at` ككلمة من التعليق أو `+ثواني`.

## الزوايا
wide medium close_up extreme_close_up over_the_shoulder low_angle high_angle top_down birds_eye first_person side_view rear_view. في الشاشة العمودية يُخفَّف التقريب تلقائياً، والنصوص (`labels`) مثبتة على الشاشة فلا تخرج من الإطار.

## الاستمرارية
`cast` هو «كتاب الشخصية»: الهوية (بشرة، شعر، لحية، بنية، ملامح…) ثابتة؛ الملابس تتغير فقط عبر حدث `outfit` أو `wardrobe` في اللقطة. `validate` يحذّر عند محاولة تغيير الهوية.

## الذكاء البصري
`story_ai.py` يعتمد قاموساً شفافاً (~250 كلمة عربية/إنجليزية: أشخاص، أفعال، أماكن، أغراض، مشاعر) ويقسّم الجمل عند «ثم» والفواصل و«و+فعل»، ويختار: الخلفية، الزاوية (بلا تكرار متتالٍ)، الأغراض، الأحداث، والمؤثرات. ما لا يعرفه لا يُحوَّل إلى غرض خاطئ. مثال البنك ينتج 6 لقطات (خارجي/داخلي/التقاط/قريب للحقيبة/خروج مسرعاً/ركوب السيارة).

## المدقّق `validate`
يفحص: أصول غير موجودة، معرفات شخصيات خاطئة، وضعيات/تعابير/أزياء غير مدعومة، قيم خارج النطاق، عناصر خارج الإطار، طبقات، أحداث بلا مرجع صحيح، وتوقيت (`s` خارج وحدات التوقيت). يخرج بكود 1 عند وجود أخطاء.
