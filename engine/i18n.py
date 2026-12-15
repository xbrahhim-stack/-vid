"""Language support (Arabic / English / both).

story.json:  "lang": "ar" | "en" | "auto"   (default "auto": picked from the script text)
Every on-screen string you write in story.json is drawn as-is, in its own direction (Arabic right-to-left,
English left-to-right, mixed lines handled run by run). This module only supplies the DEFAULT texts the engine
puts on documents, signs and calendars when the story doesn't give its own, in the chosen language.
"""
from .artext import is_rtl

LANG = "ar"

STR = {
    "ar": dict(newspaper_title="الجريدة اليومية", newspaper_head="خبر عاجل", letter_title="خطاب رسمي", contract_title="عقد",
               signature="التوقيع", receipt_title="فاتورة", receipt_item="منتج", receipt_total="الإجمالي", phone_msg="رسالة جديدة",
               shop="كافيه", calendar="مايو 12", discount="خصم", scroll_title="مخطوطة", decree="مرسوم", treasure_map="خريطة الكنز",
               tablet_title="لوح قديم", timeline="الخط الزمني", year="سنة", sources="المصدر", chapter="الفصل", sound_on="🔊"),
    "en": dict(newspaper_title="The Daily News", newspaper_head="BREAKING NEWS", letter_title="Official Letter", contract_title="Contract",
               signature="Signature", receipt_title="Receipt", receipt_item="Item", receipt_total="Total", phone_msg="New message",
               shop="Cafe", calendar="May 12", discount="SALE", scroll_title="Manuscript", decree="Decree", treasure_map="Treasure Map",
               tablet_title="Ancient Tablet", timeline="Timeline", year="Year", sources="Source", chapter="Chapter", sound_on=""),
}


def set_lang(story_or_code, text_hint=""):
    """Pick the default-text language. Called once per process when the project loads."""
    global LANG
    code = story_or_code if isinstance(story_or_code, str) else (story_or_code or {}).get("lang", "auto")
    if code in ("ar", "en"): LANG = code; return LANG
    sample = text_hint or ""
    if not isinstance(story_or_code, str) and story_or_code:
        sample += " " + str(story_or_code.get("title", "")) + " " + " ".join(str(sh.get("text", "")) + str(sh.get("tag", "")) for sh in story_or_code.get("shots", []))
    ar = sum(1 for ch in sample if is_rtl(ch)); la = sum(1 for ch in sample if ch.isalpha() and ch.isascii())
    LANG = "ar" if ar >= la else "en"; return LANG


def T(key, lang=None): return STR[lang or LANG].get(key, STR["en"].get(key, key))
def rtl_default(): return LANG == "ar"
