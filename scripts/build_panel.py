"""Builds docs/panel.html from the engine's real registries (fonts, templates, animations, map styles, regions, places)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import typo, geo, geo31
fonts = {k: dict(family=v["family"], lang=v["lang"], weights=v.get("weights") or "variable", lic=v["license"]) for k, v in typo.FONTS.items()}
data = dict(fonts=fonts, templates=list(typo.TEMPLATES), pos=list(typo.POS), styles=geo31.ALL_STYLES(), regions=sorted(geo.REGIONS), cities=sorted({c["en"] for c in geo._CITY_LIST}),
            countries=sorted(geo.COUNTRY_AR and {k for k in geo31.data()["countries"]}), vehicles=["plane", "ship", "car", "train", "camel", "horse", "dot", "arrow", "none"],
            sets=["city_modern", "office", "street", "home", "park", "bank", "alley"], ain=["fade", "slide", "zoom", "typewriter", "words", "none"], aout=["fade", "slide", "zoom", "none"])
html = open(os.path.join(os.path.dirname(__file__), "panel_template.html"), encoding="utf-8").read().replace("/*DATA*/", "const D=" + json.dumps(data, ensure_ascii=False) + ";")
open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "panel.html"), "w", encoding="utf-8").write(html); print("docs/panel.html", len(html))
