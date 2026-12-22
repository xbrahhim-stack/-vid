# PRO 3.1 QA: 87/87 checks passed

| group | check | result | detail |
|---|---|---|---|
| typo | font cairo (Cairo) renders with no missing glyphs | PASS | missing=0 width=1273 |
| typo | font tajawal (Tajawal) renders with no missing glyphs | PASS | missing=0 width=1265 |
| typo | font plex_arabic (IBM Plex Sans Arabic) renders with no missing glyphs | PASS | missing=0 width=1216 |
| typo | font noto_sans_arabic (Noto Sans Arabic) renders with no missing glyphs | PASS | missing=0 width=1274 |
| typo | font almarai (Almarai) renders with no missing glyphs | PASS | missing=0 width=1233 |
| typo | font changa (Changa) renders with no missing glyphs | PASS | missing=0 width=1342 |
| typo | font alexandria (Alexandria) renders with no missing glyphs | PASS | missing=0 width=1438 |
| typo | font amiri (Amiri) renders with no missing glyphs | PASS | missing=0 width=1042 |
| typo | font noto_naskh (Noto Naskh Arabic) renders with no missing glyphs | PASS | missing=0 width=1099 |
| typo | font roboto (Roboto) renders with no missing glyphs | PASS | missing=0 width=1037 |
| typo | font montserrat (Montserrat) renders with no missing glyphs | PASS | missing=0 width=1140 |
| typo | font poppins (Poppins) renders with no missing glyphs | PASS | missing=0 width=1122 |
| typo | font oswald (Oswald) renders with no missing glyphs | PASS | missing=0 width=959 |
| typo | font bebas (Bebas Neue) renders with no missing glyphs | PASS | missing=0 width=767 |
| typo | font inter (Inter) renders with no missing glyphs | PASS | missing=0 width=1113 |
| typo | font open_sans (Open Sans) renders with no missing glyphs | PASS | missing=0 width=1114 |
| typo | font lato (Lato) renders with no missing glyphs | PASS | missing=0 width=1046 |
| typo | font merriweather (Merriweather) renders with no missing glyphs | PASS | missing=0 width=1122 |
| typo | font playfair (Playfair Display) renders with no missing glyphs | PASS | missing=0 width=1042 |
| typo | font marhey (Marhey) renders with no missing glyphs | PASS | missing=0 width=1031 |
| typo | font lalezar (Lalezar) renders with no missing glyphs | PASS | missing=0 width=1038 |
| typo | font aref (Aref) renders with no missing glyphs | PASS | missing=0 width=899 |
| typo | font kalam (Kalam) renders with no missing glyphs | PASS | missing=0 width=1081 |
| typo | font caveat (Caveat) renders with no missing glyphs | PASS | missing=0 width=836 |
| typo | font marker (Marker) renders with no missing glyphs | PASS | missing=0 width=1112 |
| typo | variable weight changes the real width (Cairo+Montserrat 200 vs 900) | PASS | 326->382 |
| typo | static font (Tajawal 400/700/800) snaps to the nearest REAL weight: 500==400, 700!=400, 800!=700 | PASS | 325.6 325.6 348.3 354.4 |
| bidi | number inside Arabic stays one LTR run | PASS | [[' ريال', 'R'], ['100', 'L'], ['القيمة ', 'R']] |
| bidi | brackets around Latin words in Arabic text | PASS | [[') هنا', 'R'], ['English words', 'L'], ['نص (', 'R']] |
| bidi | brackets around a number: exact visual run order [') ريال' R, '100' L, 'القيمة (' R] | PASS | [[') ريال', 'R'], ['100', 'L'], ['القيمة (', 'R']] |
| bidi | a ')' placed in an RTL run is drawn with the MIRRORED glyph (the glyph of '(') | PASS | [712] vs [712] |
| bidi | bracket pair with symbol+percent inside Arabic keeps the number run intact | PASS | [['2026', 'L'], [') عام ', 'R'], ['12%', 'L'], ['تم (≈ ', 'R']] |
| bidi | pure English = one LTR run | PASS | [['Hello world', 'L']] |
| bidi | date with slashes stays together | PASS | [[' الجمعة', 'R'], ['2026/12/12', 'L']] |
| bidi | arrow between Arabic words stays inside ONE RTL run with both words | PASS | [['الرياض ← لندن', 'R']] |
| typo | arrow is drawn by the fallback font (width grows, Arabic stays joined) | PASS | 320->392 |
| typo | tashkeel (diacritics) do not add advance width | PASS |  |
| typo | long title wraps in <= 4 lines and fits the width | PASS | lines=4 w=843 size=42.494522695790124 |
| typo | templates registered (14, 4.28 adds note) | PASS | ['plain', 'title', 'heading', 'subheading', 'person', 'place', 'date', 'quote', 'stat', 'subtitle', 'lower_thi |
| geo | data counts | PASS | {'source': 70, 'countries': 242, 'places': 1251, 'lakes': 411, 'rivers': 895, 'regions': 283, 'admin1': 777} |
| geo | every country has an Arabic name | PASS |  |
| geo | every place has Arabic + English name and valid lat/lon | PASS |  |
| geo | 20 known cities resolve (Arabic and English) | PASS | [] |
| geo | unknown city is refused (no guessing) | PASS |  |
| geo | Riyadh-London distance ~4,950 km | PASS | 4940 km |
| geo | great circle starts/ends on the cities | PASS |  |
| geo | Tokyo-New York great circle is continuous across the date line | PASS | max step 4.7 deg |
| geo | spline passes through its waypoints | PASS |  |
| geo | Saudi Arabia bbox contains Riyadh and Mecca | PASS | [32.1, 14.5, 58.2, 34.0] |
| geo | groups: gcc=6, Asia>40, Africa>50 | PASS |  |
| geo | all 9 styles (+ Arabic alias) resolve | PASS |  |
| geo | old PRO 3.0 geo API intact | PASS |  |
| geo | old maps stay on the old path (no 3.1 key -> not dynamic) | PASS |  |
| suggest | detects route, date, stat, country, fact | PASS | ['country', 'date', 'fact', 'route', 'stat'] |
| suggest | plain sentence gets no suggestion | PASS |  |
| suggest | generating suggestions leaves story.json byte-identical (nothing applied before accept) | PASS |  |
| suggest | accept inserts maps/cards, rejected one is skipped | PASS |  |
| suggest | story after accept passes the validator | PASS | [] |
| suggest | undo restores the original story.json exactly | PASS |  |
| panel | panel.json -> real preview render | PASS |  |
| panel | panel.html lists all engine fonts | PASS |  |
| typo | every font x weight 400/700/900 x size 24/60/120 scales linearly with size (no hinting breakage) | PASS | [] |
| typo | explicit line breaks are kept (3 lines) and each line fits the width | PASS | [3, 645] |
| typo | very long Arabic text wraps, shrinks and fits 6 lines at 700 px | PASS | [6, 699, 19] |
| geo | all 3101 place/country names (AR+EN) render with no missing glyph in the 4 map font pairs | PASS | missing=0 |
| geo | 87 names with brackets/punctuation keep their symbols in the shaped text | PASS |  |
| layout | demo 9:16: text inside frame, off faces, no text overlap; map camera smooth, routes/markers exact (84/84 passed) | PASS |  |
| layout | typography templates 9:16: text inside frame, off faces, no text overlap; map camera smooth, routes/markers exact (50/50 passed) | PASS |  |
| layout | maps 9:16: text inside frame, off faces, no text overlap; map camera smooth, routes/markers exact (25/25 passed) | PASS |  |
| layout | manual text position kept + warning, off-frame text pulled back (9:16) | PASS | PASS [9:16] manual text on a face is NOT moved / PASS [9:16] ...and a clear warning is printed / PASS [9:16] t |
| layout | demo 16:9: text inside frame, off faces, no text overlap; map camera smooth, routes/markers exact (84/84 passed) | PASS |  |
| layout | typography templates 16:9: text inside frame, off faces, no text overlap; map camera smooth, routes/markers exact (50/50 passed) | PASS |  |
| layout | maps 16:9: text inside frame, off faces, no text overlap; map camera smooth, routes/markers exact (25/25 passed) | PASS |  |
| layout | manual text position kept + warning, off-frame text pulled back (16:9) | PASS | PASS [16:9] manual text on a face is NOT moved / PASS [16:9] ...and a clear warning is printed / PASS [16:9] t |
| panel | apply (texts only) replaces the texts and keeps characters, props, set and the other shot untouched | PASS |  |
| panel | a numbered backup of the original story exists and equals it byte for byte | PASS |  |
| panel | applying a map background onto a stage shot with characters is REFUSED and changes nothing | PASS | y removing 'background' from the JSON, or add --replace-background to convert the shot on purpose. Nothing was |
| panel | same-kind background keys are merged (set changed, actors/props kept) | PASS |  |
| panel | two undos restore the original story.json byte for byte | PASS |  |
| panel | undo with no backup left says so and changes nothing | PASS |  |
| panel | the real preview changes when the font in panel.json changes | PASS |  |
| stability | killed render resumes, truncated cached segment is detected and re-rendered, final video decodes cleanly | PASS | PASS killed render left at least one finished segment / PASS resumed render finishes / PASS final video length |
| stability | validate on the PRO 3.1 demo story: 0 errors | PASS |  دور طبيعي في بيئة 'bank'  → استبدال بـ 'lawyer'
validate: 12 shots, 0 errors, 2 warnings
 |
| stability | asset registry report runs | PASS |  |
| stability | edit one shot changes the story, --undo restores it byte for byte | PASS | : unknown element "reset-dirs"
Fontconfig warning: "/usr/share/fontconfig/conf.avail/05-reset-dirs-sample.conf |
| stability | preview of ONE map shot renders stills + clip without touching the other shots | PASS | : unknown element "reset-dirs"
Fontconfig warning: "/usr/share/fontconfig/conf.avail/05-reset-dirs-sample.conf |
| stability | the PRO 3.0 demo story still validates | PASS | [] |
