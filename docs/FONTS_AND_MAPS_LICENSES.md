# Fonts and map data: sources and licences (PRO 3.1)

## Fonts (all bundled in `fonts/pro31/`, all SIL Open Font License 1.1)
The licence was checked from each font file's own name table (nameID 13/14) and from the `OFL.txt` of the family in the Google Fonts repository (`github.com/google/fonts`, folder `ofl/<family>`). The OFL permits use, embedding and redistribution (also commercial, also inside videos); the fonts may not be sold on their own. The licence text of each family is in `fonts/pro31/licenses/`.

| Family | Language | Files | Type |
|---|---|---|---|
| Cairo | Arabic + Latin | Cairo-VF | variable weight 200-1000 |
| Tajawal | Arabic + Latin | Regular, Bold, ExtraBold | static |
| IBM Plex Sans Arabic | Arabic | Regular, Bold | static |
| Noto Sans Arabic | Arabic | NotoSansArabic-VF | variable |
| Almarai | Arabic | Regular, Bold, ExtraBold | static |
| Changa | Arabic + Latin | Changa-VF | variable |
| Alexandria | Arabic + Latin | Alexandria-VF | variable |
| Amiri | Arabic (naskh) | Regular, Bold | static |
| Noto Naskh Arabic | Arabic | NotoNaskhArabic-VF | variable |
| Roboto, Montserrat, Oswald, Inter, Open Sans, Merriweather, Playfair Display | Latin | *-VF | variable |
| Poppins | Latin | Regular, SemiBold, Bold | static |
| Bebas Neue | Latin (caps) | Regular | static |
| Lato | Latin | Regular, Bold | static |

Notes: the older hand-lettering fonts (Marhey, Lalezar, Aref Ruqaa, Kalam, Caveat Brush, Permanent Marker) are unchanged (see `fonts/OFL.txt`, `fonts/LICENSE-Apache.txt`). Inter doubles as the symbol fallback (arrows, check marks...) when an Arabic or Latin font lacks a glyph. Lato Black was left out to keep the package small. Static fonts snap a requested weight to the nearest real weight; variable fonts follow any weight.

## Map data
| Data | Source | Licence | Where |
|---|---|---|---|
| Country borders and coastlines (241 countries) | Natural Earth 1:50m, through the `world-atlas` npm package | Public domain | `engine/data/world50.json` (PRO 3.0) |
| 242 country records: Arabic name, continent, sub-region, ISO codes, population | Natural Earth `ne_50m_admin_0_countries` (Arabic names come from Wikidata labels inside the file) | Public domain | `engine/data/geo31.json` |
| 1251 populated places with Arabic and English names, capital flag, population | Natural Earth `ne_50m_populated_places` | Public domain | `engine/data/geo31.json` |
| Lakes, rivers, terrain regions (ranges, deserts, plateaus, plains, basins), first-level admin borders | Natural Earth 1:50m `lakes`, `rivers_lake_centerlines`, `geography_regions_polys`, `admin_1_states_provinces_lines/polys` | Public domain | `engine/data/geo31.json` |
| ~190 curated cities (Arabic/English) | hand-checked list in `engine/geo.py` (coordinates are facts) | n/a | `engine/geo.py` |

Natural Earth needs no attribution; we credit it anyway ("Made with Natural Earth"). The data is rebuilt by `scripts/build_geo31.py` (needs network to raw.githubusercontent.com).

## What the data does NOT contain (nothing is invented)
* **Historical borders**: not shipped. The `historical_paper` style is a look (paper, sepia, compass, frame) drawn over MODERN borders. For a real historical overlay supply your own licensed GeoJSON (`"overlays": [{"geojson": "file.json"}]`); check its licence yourself.
* **Roads / street maps / city plans**: not shipped. A "road" or trade route is a great-circle line or a spline through the real cities you name; the film labels such lines as schematic. City level shows the real position and the neighbouring cities, not streets.
* **Terrain relief**: no elevation data; ranges, deserts and plateaus are the Natural Earth regions drawn as tinted areas with mountain symbols, not a hillshade.
* Borders are 1:50m generalised: fine for a documentary shot, not for cadastral accuracy. Disputed borders follow Natural Earth's "de facto" lines.
