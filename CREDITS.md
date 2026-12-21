# Credits

- **Trickat StickMan**, made by Trickat: the Arabic edition: SRT-based sync (`engine/timing.py`), Arabic text shaping and right-to-left layout (`engine/artext.py`), Arabic defaults and fonts, and the Trickat workflow.
- Based on **ReachMora 2D Long-Form** by ReachMora: the original story.json engine, shot library, sets, props, alignment, music and mix.
- The puppet character, night-lighting and grade code in `engine/kit.py` is adapted from the "Claude 2D Animation Long Form" skill by aivxer.
- Latin fonts: Caveat Brush and Kalam (SIL Open Font License, `fonts/OFL.txt`), Permanent Marker (Apache License 2.0, `fonts/LICENSE-Apache.txt`), from Google Fonts.
- Arabic fonts: Marhey (Bold instance), Lalezar and Aref Ruqaa Bold, all SIL Open Font License 1.1 (`fonts/OFL.txt`), from Google Fonts.
- Text shaping: HarfBuzz via uharfbuzz (Apache 2.0 / Old MIT).
- Optional English speech alignment: sherpa-onnx (Apache 2.0) with the NVIDIA Parakeet TDT 0.6B v2 model (CC-BY-4.0), downloaded only with `setup.sh --with-asr`.
- skia-python (BSD), NumPy, SciPy, soundfile, FFmpeg.

- **Extended edition** (Arabic + English): bilingual layout and default texts, 13 scenery sets, historical outfits/hats/items, 40+ icons and documents, new shot kinds (caravan, battle, timeline, quote, portrait, image, outro), weather, grades, transitions, camera moves, burned-in and bilingual captions, music moods (including a Hijaz-scale Arabian mood), ambience beds and 40+ synthesized sound effects. All new art and sound is original and code-generated (no samples, no stock).

- **PRO 3.1**: 19 SIL-OFL-1.1 font families (Cairo, Tajawal, IBM Plex Sans Arabic, Noto Sans Arabic, Almarai, Changa, Alexandria, Amiri, Noto Naskh Arabic, Roboto, Montserrat, Poppins, Oswald, Bebas Neue, Inter, Open Sans, Lato, Merriweather, Playfair Display) in `fonts/pro31/` with their licence texts in `fonts/pro31/licenses/`; geographic data from **Natural Earth** (public domain) via the `world-atlas` package; Arabic place names from Wikidata labels shipped inside Natural Earth. See `docs/FONTS_AND_MAPS_LICENSES.md`.

- **Anime toolkit** (`anime/`): original characters, story, locations and score, all code-drawn/synthesised. Japanese fonts Klee One, Yomogi, Shippori Mincho, Zen Old Mincho and Zen Kaku Gothic New (SIL OFL 1.1, licences in `fonts/anime/`), from Google Fonts.
