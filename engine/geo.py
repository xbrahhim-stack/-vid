"""Real geography for map shots: country borders (Natural Earth 1:50m, public domain, via the `world-atlas` package),
a city list with real latitude/longitude and Arabic + English names, regions, and three projections.

Nothing here draws a frame by itself. engine/shots_geo.py uses it for the `geomap` shot kind.
Borders are the ones in the Natural Earth data set; the engine does not take a position on any dispute, and labels are only
drawn for the countries you ask about (or, if you turn `labels` on, for countries large enough on screen).
"""
import json, math, os, re

_DATA = None
HERE = os.path.dirname(__file__)


def countries():
    global _DATA
    if _DATA is None:
        with open(os.path.join(HERE, "data", "world50.json"), encoding="utf-8") as f: _DATA = json.load(f)
    return _DATA


# ------------------------------------------------------------------ names
COUNTRY_AR = {
    "Saudi Arabia": "السعودية", "United Arab Emirates": "الإمارات", "Qatar": "قطر", "Bahrain": "البحرين", "Kuwait": "الكويت", "Oman": "عُمان", "Yemen": "اليمن",
    "Iraq": "العراق", "Syria": "سوريا", "Jordan": "الأردن", "Lebanon": "لبنان", "Palestine": "فلسطين", "Israel": "إسرائيل", "Iran": "إيران", "Turkey": "تركيا",
    "Egypt": "مصر", "Libya": "ليبيا", "Tunisia": "تونس", "Algeria": "الجزائر", "Morocco": "المغرب", "W. Sahara": "الصحراء الغربية", "Mauritania": "موريتانيا",
    "Sudan": "السودان", "S. Sudan": "جنوب السودان", "Somalia": "الصومال", "Djibouti": "جيبوتي", "Eritrea": "إريتريا", "Ethiopia": "إثيوبيا", "Kenya": "كينيا",
    "Uganda": "أوغندا", "Tanzania": "تنزانيا", "Nigeria": "نيجيريا", "Niger": "النيجر", "Chad": "تشاد", "Mali": "مالي", "Senegal": "السنغال", "Ghana": "غانا",
    "Cameroon": "الكاميرون", "Dem. Rep. Congo": "الكونغو الديمقراطية", "Congo": "الكونغو", "Angola": "أنغولا", "Zambia": "زامبيا", "Mozambique": "موزمبيق",
    "Madagascar": "مدغشقر", "South Africa": "جنوب أفريقيا", "Namibia": "ناميبيا", "Botswana": "بوتسوانا", "Zimbabwe": "زيمبابوي", "Gabon": "الغابون",
    "Central African Rep.": "أفريقيا الوسطى", "Burkina Faso": "بوركينا فاسو", "Guinea": "غينيا", "Côte d'Ivoire": "ساحل العاج", "Liberia": "ليبيريا",
    "Sierra Leone": "سيراليون", "Benin": "بنين", "Togo": "توغو", "Malawi": "مالاوي", "Rwanda": "رواندا", "Burundi": "بوروندي",
    "Russia": "روسيا", "Ukraine": "أوكرانيا", "Belarus": "بيلاروسيا", "Poland": "بولندا", "Germany": "ألمانيا", "France": "فرنسا", "Spain": "إسبانيا",
    "Portugal": "البرتغال", "Italy": "إيطاليا", "United Kingdom": "بريطانيا", "Ireland": "أيرلندا", "Netherlands": "هولندا", "Belgium": "بلجيكا",
    "Switzerland": "سويسرا", "Austria": "النمسا", "Sweden": "السويد", "Norway": "النرويج", "Finland": "فنلندا", "Denmark": "الدنمارك", "Iceland": "آيسلندا",
    "Greece": "اليونان", "Romania": "رومانيا", "Bulgaria": "بلغاريا", "Serbia": "صربيا", "Hungary": "المجر", "Czechia": "التشيك", "Croatia": "كرواتيا",
    "Bosnia and Herz.": "البوسنة والهرسك", "Albania": "ألبانيا", "Cyprus": "قبرص", "Georgia": "جورجيا", "Armenia": "أرمينيا", "Azerbaijan": "أذربيجان",
    "Kazakhstan": "كازاخستان", "Uzbekistan": "أوزبكستان", "Turkmenistan": "تركمانستان", "Kyrgyzstan": "قيرغيزستان", "Tajikistan": "طاجيكستان",
    "Afghanistan": "أفغانستان", "Pakistan": "باكستان", "India": "الهند", "Bangladesh": "بنغلاديش", "Sri Lanka": "سريلانكا", "Nepal": "نيبال",
    "China": "الصين", "Mongolia": "منغوليا", "Japan": "اليابان", "South Korea": "كوريا الجنوبية", "North Korea": "كوريا الشمالية", "Taiwan": "تايوان",
    "Thailand": "تايلاند", "Vietnam": "فيتنام", "Laos": "لاوس", "Cambodia": "كمبوديا", "Myanmar": "ميانمار", "Malaysia": "ماليزيا", "Indonesia": "إندونيسيا",
    "Philippines": "الفلبين", "Singapore": "سنغافورة", "Australia": "أستراليا", "New Zealand": "نيوزيلندا", "Papua New Guinea": "بابوا غينيا الجديدة",
    "United States of America": "الولايات المتحدة", "Canada": "كندا", "Mexico": "المكسيك", "Cuba": "كوبا", "Guatemala": "غواتيمالا", "Panama": "بنما",
    "Colombia": "كولومبيا", "Venezuela": "فنزويلا", "Brazil": "البرازيل", "Peru": "بيرو", "Bolivia": "بوليفيا", "Chile": "تشيلي", "Argentina": "الأرجنتين",
    "Ecuador": "الإكوادور", "Paraguay": "باراغواي", "Uruguay": "الأوروغواي", "Greenland": "غرينلاند",
}
# short names people type -> Natural Earth names
COUNTRY_ALIAS = {"usa": "United States of America", "us": "United States of America", "america": "United States of America", "uk": "United Kingdom", "britain": "United Kingdom",
                 "uae": "United Arab Emirates", "ksa": "Saudi Arabia", "saudi": "Saudi Arabia", "drc": "Dem. Rep. Congo", "south sudan": "S. Sudan", "czech republic": "Czechia",
                 "ivory coast": "Côte d'Ivoire", "holland": "Netherlands", "bosnia": "Bosnia and Herz.", "western sahara": "W. Sahara", "emirates": "United Arab Emirates",
                 "الولايات المتحدة": "United States of America", "أمريكا": "United States of America", "امريكا": "United States of America", "الامارات": "United Arab Emirates",
                 "الإمارات العربية المتحدة": "United Arab Emirates", "بريطانيا": "United Kingdom", "المملكة المتحدة": "United Kingdom", "المملكة العربية السعودية": "Saudi Arabia",
                 "عمان": "Oman", "سلطنة عمان": "Oman", "السعودية": "Saudi Arabia", "مصر": "Egypt"}
_AR2EN = {v: k for k, v in COUNTRY_AR.items()}


def _norm(s): return re.sub(r"[\s\-_'’.]+", "", str(s)).lower().replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه").replace("ٱ", "ا")


_C_INDEX = None


def country_key(name):
    """Any English or Arabic country name / alias -> the Natural Earth name, or None."""
    global _C_INDEX
    if _C_INDEX is None:
        _C_INDEX = {}
        for c in countries(): _C_INDEX[_norm(c["n"])] = c["n"]
        for en, ar in COUNTRY_AR.items(): _C_INDEX[_norm(ar)] = en
        for k, v in COUNTRY_ALIAS.items(): _C_INDEX[_norm(k)] = v
    k = _norm(name)
    if k in _C_INDEX: return _C_INDEX[k]
    if k.startswith("ال") and k[2:] in _C_INDEX: return _C_INDEX[k[2:]]
    return None


def country_label(name, lang="ar"):
    return COUNTRY_AR.get(name, name) if lang == "ar" else name


# ------------------------------------------------------------------ cities  (name_en, name_ar, lat, lon)
_CITIES = """
Riyadh|الرياض|24.71|46.68;Jeddah|جدة|21.54|39.17;Mecca|مكة المكرمة|21.42|39.83;Medina|المدينة المنورة|24.47|39.61;Dammam|الدمام|26.43|50.10;Abha|أبها|18.22|42.51
Tabuk|تبوك|28.38|36.57;Taif|الطائف|21.27|40.42;Buraydah|بريدة|26.33|43.97;Hail|حائل|27.52|41.72;Jazan|جازان|16.89|42.55;Najran|نجران|17.49|44.13
AlUla|العلا|26.61|37.92;Yanbu|ينبع|24.09|38.06;Dubai|دبي|25.20|55.27;Abu Dhabi|أبوظبي|24.45|54.38;Sharjah|الشارقة|25.35|55.42;Doha|الدوحة|25.29|51.53
Manama|المنامة|26.23|50.58;Kuwait City|مدينة الكويت|29.38|47.99;Muscat|مسقط|23.59|58.41;Salalah|صلالة|17.02|54.09;Sanaa|صنعاء|15.37|44.19;Aden|عدن|12.78|45.04
Saada|صعدة|16.94|43.76;Amran|عمران|15.66|43.94;Hodeidah|الحديدة|14.80|42.95;Dhamar|ذمار|14.54|44.40;Taiz|تعز|13.58|44.02;Marib|مأرب|15.46|45.32;Ibb|إب|13.97|44.18;Hajjah|حجة|15.69|43.60;Mukalla|المكلا|14.54|49.12;Dammaj|دماج|16.89|43.82;Marran|مران|16.83|43.27;Bayda|البيضاء|13.99|45.57;
Baghdad|بغداد|33.31|44.37;Basra|البصرة|30.51|47.78;Mosul|الموصل|36.34|43.13;Damascus|دمشق|33.51|36.28;Idlib|إدلب|35.93|36.63;Ariha|أريحا|35.81|36.61;Western Aleppo|ريف حلب الغربي|36.18|36.85;Hama|حماة|35.13|36.75;Homs|حمص|34.73|36.71;Daraa|درعا|32.62|36.10;Latakia|اللاذقية|35.52|35.79;Hmeimim|حميميم|35.41|35.95;Saydnaya|صيدنايا|33.70|36.38;Tartus|طرطوس|34.89|35.89;Qardaha|القرداحة|35.46|36.06;Deir ez-Zor|دير الزور|35.34|40.14;Raqqa|الرقة|35.95|39.01;Aleppo|حلب|36.20|37.16;Beirut|بيروت|33.89|35.50
Amman|عمّان|31.95|35.93;Jerusalem|القدس|31.77|35.21;Gaza|غزة|31.50|34.47;Tehran|طهران|35.69|51.39;Isfahan|أصفهان|32.65|51.67;Shiraz|شيراز|29.59|52.58
Mashhad|مشهد|36.30|59.61;Tabriz|تبريز|38.08|46.29;Cairo|القاهرة|30.04|31.24;Alexandria|الإسكندرية|31.20|29.92;Luxor|الأقصر|25.69|32.64;Aswan|أسوان|24.09|32.90
Tripoli|طرابلس|32.89|13.19;Benghazi|بنغازي|32.12|20.07;Tunis|تونس|36.81|10.18;Algiers|الجزائر|36.75|3.06;Rabat|الرباط|34.02|-6.84;Casablanca|الدار البيضاء|33.57|-7.59
Marrakesh|مراكش|31.63|-8.01;Fez|فاس|34.03|-5.00;Khartoum|الخرطوم|15.50|32.56;Nouakchott|نواكشوط|18.09|-15.98;Addis Ababa|أديس أبابا|9.03|38.74;Nairobi|نيروبي|-1.29|36.82
Mogadishu|مقديشو|2.05|45.32;Djibouti|جيبوتي|11.59|43.15;Zanzibar|زنجبار|-6.16|39.19;Cape Town|كيب تاون|-33.92|18.42;Johannesburg|جوهانسبرغ|-26.20|28.05
Lagos|لاغوس|6.52|3.38;Accra|أكرا|5.60|-0.19;Dakar|داكار|14.72|-17.47;Timbuktu|تمبكتو|16.77|-3.01;Kinshasa|كينشاسا|-4.44|15.27
Istanbul|إسطنبول|41.01|28.98;Ankara|أنقرة|39.93|32.86;Konya|قونية|37.87|32.48;London|لندن|51.51|-0.13;Paris|باريس|48.86|2.35;Madrid|مدريد|40.42|-3.70
Cordoba|قرطبة|37.89|-4.78;Granada|غرناطة|37.18|-3.60;Seville|إشبيلية|37.39|-5.98;Rome|روما|41.90|12.50;Venice|البندقية|45.44|12.32;Athens|أثينا|37.98|23.73
Berlin|برلين|52.52|13.40;Vienna|فيينا|48.21|16.37;Moscow|موسكو|55.76|37.62;Kyiv|كييف|50.45|30.52;Warsaw|وارسو|52.23|21.01;Amsterdam|أمستردام|52.37|4.90
Lisbon|لشبونة|38.72|-9.14;Stockholm|ستوكهولم|59.33|18.07;Baku|باكو|40.41|49.87;Tashkent|طشقند|41.30|69.24;Samarkand|سمرقند|39.65|66.96;Bukhara|بخارى|39.77|64.43
Kabul|كابول|34.53|69.17;Karachi|كراتشي|24.86|67.01;Lahore|لاهور|31.55|74.34;Islamabad|إسلام آباد|33.69|73.05;Delhi|دلهي|28.61|77.21;Mumbai|مومباي|19.08|72.88
Kolkata|كلكتا|22.57|88.36;Dhaka|دكا|23.81|90.41;Colombo|كولومبو|6.93|79.86;Kathmandu|كاتماندو|27.72|85.32;Bangkok|بانكوك|13.76|100.50;Singapore|سنغافورة|1.35|103.82
Kuala Lumpur|كوالالمبور|3.14|101.69;Jakarta|جاكرتا|-6.21|106.85;Manila|مانيلا|14.60|120.98;Hanoi|هانوي|21.03|105.85;Beijing|بكين|39.90|116.41;Shanghai|شنغهاي|31.23|121.47
Hong Kong|هونغ كونغ|22.32|114.17;Xi'an|شيآن|34.34|108.94;Tokyo|طوكيو|35.68|139.69;Seoul|سيول|37.57|126.98;Ulaanbaatar|أولان باتور|47.89|106.91;Kashgar|كاشغر|39.47|75.99
Guangzhou|قوانغتشو|23.13|113.26;Almaty|ألماتي|43.24|76.89;Washington|واشنطن|38.91|-77.04;New York|نيويورك|40.71|-74.01;Los Angeles|لوس أنجلوس|34.05|-118.24
Chicago|شيكاغو|41.88|-87.63;San Francisco|سان فرانسيسكو|37.77|-122.42;Alcatraz|ألكاتراز|37.8267|-122.4230;Angel Island|جزيرة إينجل|37.8609|-122.4326;Houston|هيوستن|29.76|-95.37;Miami|ميامي|25.76|-80.19;Toronto|تورنتو|43.65|-79.38
Mexico City|مكسيكو سيتي|19.43|-99.13;Havana|هافانا|23.11|-82.37;Bogota|بوغوتا|4.71|-74.07;Lima|ليما|-12.05|-77.04;Sao Paulo|ساو باولو|-23.55|-46.63
Rio de Janeiro|ريو دي جانيرو|-22.91|-43.17;Buenos Aires|بوينس آيرس|-34.60|-58.38;Santiago|سانتياغو|-33.45|-70.67;Sydney|سيدني|-33.87|151.21
Melbourne|ملبورن|-37.81|144.96;Auckland|أوكلاند|-36.85|174.76;Vancouver|فانكوفر|49.28|-123.12;Mombasa|مومباسا|-4.04|39.67;Kilwa|كلوة|-8.96|39.51
Sofala|سوفالة|-20.17|34.73;Malacca|ملقا|2.19|102.25;Canton|كانتون|23.13|113.26;Surat|سورات|21.17|72.83;Calicut|كاليكوت|11.26|75.78;Hormuz|هرمز|27.06|56.46
Siraf|سيراف|27.67|52.35;Petra|البتراء|30.33|35.44;Palmyra|تدمر|34.55|38.27;Nineveh|نينوى|36.36|43.15;Babylon|بابل|32.54|44.42;Mocha|المخا|13.32|43.25
Tyre|صور|33.27|35.20;Carthage|قرطاج|36.85|10.32;Alexandretta|الإسكندرون|36.59|36.17;Kairouan|القيروان|35.68|10.10;Malaga|مالقة|36.72|-4.42;Almunecar|المنكب|36.73|-3.69;Ceuta|سبتة|35.89|-5.32;Tangier|طنجة|35.76|-5.83;Raqqa|الرقة|35.95|39.01;Tlemcen|تلمسان|34.88|-1.31;Barqa|برقة|32.49|20.83;Tahert|تاهرت|35.37|1.32;Algeciras|الجزيرة الخضراء|36.13|-5.45;Rusafa|الرصافة|35.63|38.75;Nasiriyah|الناصرية|31.04|46.26;Karbala|كربلاء|32.62|44.02;Al Kifl|الكفل|32.23|44.37;Tikrit|تكريت|34.61|43.68;Ad Dawr|الدور|34.46|43.79;Umm Qasr|أم قصر|30.03|47.95;Samarra|سامراء|34.20|43.87;Hillah|الحلة|32.48|44.42;Dujail|الدجيل|33.84|44.24;Firdos Square|ساحة الفردوس|33.31|44.42;
Timna|تمنع|14.67|45.53;Dumat al-Jandal|دومة الجندل|29.81|39.87
""".replace("\n", ";")
_CITY_LIST = []
for rec in _CITIES.split(";"):
    rec = rec.strip()
    if rec:
        en, ar, la, lo = rec.split("|"); _CITY_LIST.append(dict(en=en, ar=ar, lat=float(la), lon=float(lo)))
_CITY_INDEX = {}
for _c in _CITY_LIST:
    _CITY_INDEX[_norm(_c["en"])] = _c; _CITY_INDEX[_norm(_c["ar"])] = _c
for _k, _v in (("mekka", "Mecca"), ("makkah", "Mecca"), ("madinah", "Medina"), ("alula", "AlUla"), ("al-ula", "AlUla"), ("jedda", "Jeddah"), ("kuwait", "Kuwait City"),
               ("newyork", "New York"), ("nyc", "New York"), ("la", "Los Angeles"), ("istanbul", "Istanbul"), ("constantinople", "Istanbul"), ("القسطنطينية", "Istanbul"),
               ("hongkong", "Hong Kong"), ("rio", "Rio de Janeiro"), ("saopaulo", "Sao Paulo"), ("xian", "Xi'an"), ("mexico", "Mexico City"), ("كوالا لمبور", "Kuala Lumpur"),
               ("مكه", "Mecca"), ("مكة", "Mecca"), ("المدينة", "Medina"), ("القاهره", "Cairo"), ("السعودية", None)):
    if _v and _norm(_v) in _CITY_INDEX: _CITY_INDEX[_norm(_k)] = _CITY_INDEX[_norm(_v)]


def city(name):
    k = _norm(name)
    c = _CITY_INDEX.get(k)
    if c is None and k.startswith("ال"): c = _CITY_INDEX.get(k[2:])
    return c


def resolve_place(p):
    """A place spec: a string, or a dict with `city` / `name` and/or `lat`,`lon`. Returns a dict with lat, lon, name (English), name_ar."""
    if isinstance(p, str): p = {"city": p}
    p = dict(p)
    ref = p.get("city") or (p.get("name") if "lat" not in p else None)
    if ref:
        c = city(ref)
        if c is None and "lat" not in p: raise ValueError(f"unknown city '{ref}'. Give lat/lon, or use one of: python3 -m engine catalog .")
        if c:
            p.setdefault("lat", c["lat"]); p.setdefault("lon", c["lon"]); p.setdefault("name_en", c["en"]); p.setdefault("name_ar", c["ar"])
    p.setdefault("name_en", p.get("name", "")); p.setdefault("name_ar", p.get("name", ""))
    return p


# ------------------------------------------------------------------ regions: lon_w, lat_s, lon_e, lat_n
REGIONS = {
    "world": (-170, -56, 190, 80), "arabia": (32, 11, 62, 35), "gulf": (46, 22, 60.5, 31), "middle_east": (24, 10, 66, 42), "mena": (-20, 8, 66, 42),
    "levant": (32, 28, 43, 38), "egypt": (24, 21, 37, 32), "north_africa": (-18, 17, 36, 38), "africa": (-20, -36, 55, 38), "east_africa": (28, -12, 54, 20),
    "europe": (-12, 34, 40, 62), "mediterranean": (-10, 28, 40, 47), "iberia": (-11, 35, 4, 44), "turkey": (25, 35, 45, 43), "central_asia": (46, 33, 90, 50),
    "asia": (25, -10, 150, 55), "silk_road": (5, 15, 125, 50), "east_asia": (95, 18, 150, 55), "india": (66, 5, 98, 38), "southeast_asia": (92, -11, 142, 24),
    "indian_ocean": (30, -30, 110, 32), "north_america": (-170, 5, -50, 72), "usa": (-126, 23, -65, 50), "south_america": (-85, -57, -32, 14), "oceania": (110, -48, 180, 0),
}
REGION_ALIAS = {"الجزيرة العربية": "arabia", "الخليج": "gulf", "الشرق الأوسط": "middle_east", "العالم": "world", "اوروبا": "europe", "أوروبا": "europe", "افريقيا": "africa",
                "أفريقيا": "africa", "اسيا": "asia", "آسيا": "asia", "طريق الحرير": "silk_road", "المتوسط": "mediterranean", "البحر المتوسط": "mediterranean",
                "الشام": "levant", "مصر": "egypt", "شمال افريقيا": "north_africa", "امريكا الشمالية": "north_america", "أمريكا الشمالية": "north_america",
                "امريكا الجنوبية": "south_america", "أمريكا الجنوبية": "south_america", "الهند": "india", "شرق اسيا": "east_asia", "شرق آسيا": "east_asia", "المحيط الهندي": "indian_ocean",
                "gcc": "gulf", "persian gulf": "gulf", "arabian gulf": "gulf", "mideast": "middle_east", "arabian peninsula": "arabia", "the world": "world"}


def region_box(name):
    k = REGION_ALIAS.get(str(name).strip().lower(), REGION_ALIAS.get(str(name).strip(), str(name).strip().lower().replace(" ", "_")))
    if k not in REGIONS: raise ValueError(f"unknown region '{name}'. Known: {', '.join(REGIONS)}  (or give bbox: [west, south, east, north])")
    return REGIONS[k]


# ------------------------------------------------------------------ projections
def _mercator(lon, lat):
    lat = max(-82, min(82, lat)); return math.radians(lon), math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def _equirect(lon, lat): return math.radians(lon), math.radians(lat)


def _equal_earth(lon, lat):
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    th = math.asin(math.sqrt(3) / 2 * math.sin(math.radians(lat))); t2 = th * th; t6 = t2 ** 3
    x = math.radians(lon) * math.cos(th) / (math.sqrt(3) / 2 * (a1 + 3 * a2 * t2 + t6 * (7 * a3 + 9 * a4 * t2)))
    y = th * (a1 + a2 * t2 + t6 * (a3 + a4 * t2)); return x, y


PROJ = {"mercator": _mercator, "equirect": _equirect, "equal_earth": _equal_earth}


class View:
    """Maps (lon, lat) to design-space pixels. Fit a bbox into the box (x0,y0,x1,y1) keeping the true shape."""

    def __init__(self, bbox, box=(70, 100, 1850, 880), projection=None, center_on=None):
        w, s, e, n = bbox; self.bbox = bbox
        world = (e - w) > 200
        self.proj = projection or ("equal_earth" if world else "mercator"); f = PROJ[self.proj]; self.f = f
        pts = [f(w + (e - w) * i / 24, s) for i in range(25)] + [f(w + (e - w) * i / 24, n) for i in range(25)] + [f(w, s + (n - s) * i / 24) for i in range(25)] + [f(e, s + (n - s) * i / 24) for i in range(25)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; self.px0, self.px1, self.py0, self.py1 = min(xs), max(xs), min(ys), max(ys)
        bx0, by0, bx1, by1 = box; k = min((bx1 - bx0) / (self.px1 - self.px0), (by1 - by0) / (self.py1 - self.py0)); self.k = k
        self.ox = (bx0 + bx1) / 2 - k * (self.px0 + self.px1) / 2; self.oy = (by0 + by1) / 2 + k * (self.py0 + self.py1) / 2

    def xy(self, lon, lat):
        x, y = self.f(lon, lat); return self.ox + self.k * x, self.oy - self.k * y

    def scale_km(self):  # pixels per degree at the middle of the view (rough, for font sizing)
        a = self.xy(self.bbox[0], (self.bbox[1] + self.bbox[3]) / 2); b = self.xy(self.bbox[2], (self.bbox[1] + self.bbox[3]) / 2)
        return abs(b[0] - a[0]) / max(1e-6, self.bbox[2] - self.bbox[0])


def bbox_for_places(places, pad=.25, min_span=(8, 5), ar=None):
    lons = [p["lon"] for p in places]; lats = [p["lat"] for p in places]
    w, e, s, n = min(lons), max(lons), min(lats), max(lats)
    dw = max(e - w, min_span[0]); dh = max(n - s, min_span[1]); cx, cy = (w + e) / 2, (s + n) / 2
    # 16:9-ish frame, then pad
    ar = ar or 1780 / 780   # 4.24: a 9:16 map frame passes its own (tall) aspect
    if dw / dh < ar: dw = dh * ar
    else: dh = dw / ar
    dw *= 1 + pad * 2; dh *= 1 + pad * 2
    return (max(-180, cx - dw / 2), max(-85, cy - dh / 2), min(190, cx + dw / 2), min(85, cy + dh / 2))


STYLES = {
    # ocean, land palette, border, graticule, ink text, label colour
    "modern": dict(ocean="#7EC0E8", land=("#F3EBD4", "#EFE2C0", "#E6EDCB", "#F6E4CC", "#DCEBD2"), border="#8A7F66", grid="#6FAEDC", hi="#E8503A", dark=False),
    "paper": dict(ocean="#E9D9AE", land=("#F6ECCC", "#F2E3BC", "#EEDDB0", "#F4E8C8"), border="#9A8456", grid="#D8C48C", hi="#B03A2E", dark=False),
    "dark": dict(ocean="#0E1840", land=("#2A3A80", "#2F4090", "#26358A", "#303F96"), border="#5A6CC8", grid="#1A2658", hi="#FFB347", dark=True),
    "night": dict(ocean="#0A1230", land=("#1E2C66", "#233272", "#1A275C", "#27367A"), border="#4A5CB0", grid="#16224C", hi="#FFB347", dark=True),
}
