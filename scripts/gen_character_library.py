"""Generate docs/CHARACTERS_LIBRARY.md + docs/characters_library.json from the live engine (python3 scripts/gen_character_library.py)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.kit import *
import engine.kit_extra as K, engine.kit_roles2 as R
from engine import kit_mil as M, context as CX
AR = {}
for d in (K.ROLE_AR, R.ROLE_AR2):
    for a, e in d.items(): AR.setdefault(e, []).append(a)
FUNC = dict(
    dockworker="يحمّل/يفرّغ الحاويات على الرصيف (سترة عاكسة زرقاء، خوذة بيضاء، خطّاف شحن)", customs_officer="يفحص الشحنات والوثائق عند المنفذ/الميناء (زي رمادي-أخضر، ختم)",
    refinery_worker="يراقب مرافق التكرير والصمامات (بدلة برتقالية، خوذة بيضاء، كمامة، عجلة صمام)", crane_operator="يشغّل رافعات الميناء (سترة صفراء، خوذة، جهاز لاسلكي)",
    warehouse_worker="يجهّز الشحنات في المستودع (سترة خضراء، ماسح باركود)", dispatcher="ينسّق حركة الشحن والنقل (سماعة رأس، جهاز لوحي)", economist="يحلل البيانات الاقتصادية (بدلة، نظارة، لوحة رسم بياني)",
    insurance_agent="موظف تأمين (بدلة خضراء، ملف عقود)", oil_rig_worker="يعمل على منصات النفط (بدلة وخوذة حمراء، مفتاح ربط)", diplomat="دبلوماسي (بدلة رسمية داكنة، ملف)",
    train_driver="سائق قطار (جاكيت أزرق، قبعة، فانوس)", airport_worker="عامل أرضي بالمطار (سترة برتقالية، واقي أذن، عصَوان توجيه)", civilian="مواطن عادي بلا مهنة (جاكيت)", consumer="مستهلك (قميص، حقيبة تسوق)",
    refugee="لاجئ (معطف شتوي مهترئ، قبعة صوف، حقيبة)", armored_soldier="طاقم مدرعات (بدلة طاقم، خوذة مبطنة مع سماعة ونظارات)", tank_commander="قائد دبابة (خوذة طاقم، منظار، شارة)",
    armored_vehicle_operator="مشغّل مدرعة (خوذة طاقم، جهاز لاسلكي)", field_officer="ضابط ميداني (زي ميداني، بيريه بني، خريطة، شارة رتبة)", company_commander="قائد سرية (زي رسمي، بيريه عنابي، لاسلكي، 3 شارات)",
    battalion_commander="قائد كتيبة (قبعة ضابط بحبل ذهبي، خريطة، نجمتان)", artillery_soldier="جندي مدفعية (خوذة، قذيفة، أحزمة)", military_engineer="مهندس عسكري (خوذة هندسة، مخططات، أحزمة)",
    military_police="شرطي عسكري (خوذة بيضاء بشريط، هراوة، شارة صدر)", combat_medic="مسعف عسكري (خوذة، حقيبة إسعاف، شارة صليب أبيض على زيتي - ليست شارة محمية)", military_signal_operator="جندي اتصالات (سماعة، حقيبة لاسلكي بهوائي)",
    military_logistics_soldier="جندي إمداد وتموين (بيريه، صندوق، لوحة)", fighter_pilot="طيار مقاتلة (بدلة طيران رمادية، خوذة بيضاء بقناع داكن)", military_transport_pilot="طيار نقل عسكري (بدلة طيران، سماعة، لوحة)",
    aircraft_technician="فني صيانة طائرات (أفرول رمادي، سماعة واقية، مفتاح)", military_air_traffic_controller="مراقب جوي عسكري (زي، سماعة، منظار)", naval_officer="ضابط بحري (زي أبيض، قبعة بحرية، منظار مقرّب)",
    naval_sailor="بحار عسكري (زي كحلي، قبعة بحّار بيضاء)", warship_captain="قائد سفينة حربية (زي أبيض، قبعة، لحية، منظار، 4 شارات)", military_diver="غواص عسكري (بدلة غوص سوداء، غطاء رأس ونظارة غوص، سكين)",
    military_intelligence_officer="ضابط استخبارات (زي داكن، بيريه أسود، ملف)", intelligence_analyst="محلل استخبارات (جاكيت رمادي، نظارة، حاسوب)", military_guard="حارس عسكري (زي حراسة، خوذة، مصباح)",
    agricultural_worker="عامل زراعي (= قالب farmer + مجرفة)", construction_worker="عامل بناء (= قالب builder)", government_official="مسؤول حكومي (= قالب politician + لوحة)", infantry_soldier="جندي مشاة (= قالب soldier)", military_commander="قائد عسكري كبير (= قالب commander)")
rows = []; old = {**R.ROLES2, **K.ROLES}
new_ids = set(M.CIVIL) | set(M.MIL); alias_ids = set(M.ALIASES)
for rid, t in sorted(old.items()):
    st = "جديد" if rid in new_ids else ("اسم بديل لقالب موجود" if rid in alias_ids else "موجود سابقاً")
    info = M.ROLE_INFO.get(rid); kind = info[0] if info else CX.ROLE_KIND.get(rid, "civilian")
    rows.append(dict(id=rid, ar=AR.get(rid, []) + [a for a, e in M.ROLE_AR3.items() if e == rid], status=st, template_of=(M.ALIASES[rid][0] if rid in alias_ids else None), kind=kind, kind_ar=CX.KIND_AR.get(kind, kind),
                     outfit=t.get("outfit"), hat=t.get("hat"), item=t.get("item"), color=t.get("color"), rank=t.get("rank"), stars=t.get("stars"), natural_sets=list(info[1]) if info and info[1] else None, function=FUNC.get(rid, "")))
os.makedirs("docs", exist_ok=True); json.dump(rows, open("docs/characters_library.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
req_civ = "dockworker customs_officer refinery_worker crane_operator warehouse_worker dispatcher economist insurance_agent oil_rig_worker agricultural_worker judge lawyer diplomat government_official construction_worker train_driver airport_worker firefighter paramedic civilian consumer refugee".split()
req_mil = "infantry_soldier armored_soldier tank_commander armored_vehicle_operator field_officer company_commander battalion_commander artillery_soldier military_engineer military_police combat_medic military_signal_operator military_logistics_soldier fighter_pilot military_transport_pilot aircraft_technician military_air_traffic_controller naval_officer naval_sailor warship_captain military_diver military_commander military_intelligence_officer intelligence_analyst military_guard".split()
by = {r["id"]: r for r in rows}
L = ["# مكتبة الشخصيات — Trickat StickMan PRO 3.2 (الموجة 3)", "", f"إجمالي الأدوار الآن: **{len(rows)}** (قبل التطوير: {len(rows) - len(new_ids) - len(alias_ids)}). جديد مرسوم: {len(new_ids)}؛ أسماء بديلة لقوالب موجودة (دون تكرار رسم): {len(alias_ids)}.", ""]
for title, ids in (("المطلوب: التجارة والنقل والصناعة والقانون والحياة العامة (22)", req_civ), ("المطلوب: الشخصيات العسكرية (25)", req_mil)):
    L += [f"## {title}", "", "| المعرّف | الاسم العربي | الحالة | القالب | التصنيف | الزي / القبعة / الأداة | البيئات الطبيعية | الوظيفة |", "|---|---|---|---|---|---|---|---|"]
    for i in ids:
        r = by[i]; L.append(f"| `{i}` | {'، '.join(r['ar'][:2])} | {r['status']} | {r['template_of'] or ''} | {r['kind_ar']} | {r['outfit']} / {r['hat']} / {r['item']} | {', '.join(r['natural_sets'] or ['أي بيئة'])} | {r['function']} |")
    L.append("")
L += ["## كل الأدوار في المكتبة (معرّف ← حالة)", "", "| المعرّف | الحالة | التصنيف |", "|---|---|---|"] + [f"| `{r['id']}` | {r['status']} | {r['kind_ar']} |" for r in rows]
open("docs/CHARACTERS_LIBRARY.md", "w", encoding="utf-8").write("\n".join(L)); print(len(rows), "roles;", len(new_ids), "new;", len(alias_ids), "aliases;", "missing from library:", [i for i in req_civ + req_mil if i not in by])
