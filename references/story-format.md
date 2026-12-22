# story.json reference

`story.json` is the whole video. The engine turns it into frames, timed to the voiceover through the SRT. You never write drawing code for a normal video: you pick shot kinds and fill in their fields.

**On-screen text is in the language of the video** (`"lang": "ar" | "en" | "auto"`; titles, labels, stamps, tags, names, documents, chart text, captions). Arabic is laid out right-to-left, English left-to-right, and mixed lines run by run. Numbers stay as digits. The Arabic examples below are samples: write your own text in the video's language.

```json
{
  "title": "الراجل اللي باع برج إيفل",
  "mood": "mystery",
  "cast": { "victor": {"skin": "tan", "outfit": "suit", "color": "#3B4660", "hair": "slick", "moustache": true, "hat": "fedora"} },
  "shots": [ {"kind": "skyline", "s": [0, 1], "time": "night", "tag": "باريس · 1925"}, ... ]
}
```

- `title` names the output file (Arabic is fine). `mood` picks the music: `mystery` (sneaky, swing, money and crime stories), `upbeat` (pop, self-improvement and business wins), `dramatic` (slow and heavy, rise and fall, disasters), `calm` (soft, life lessons and psychology), `tense` (pulsing, scams, survival, countdowns).
- `s` is the unit range a shot covers, using the numbers printed by `python3 -m engine srt <P>` / `sentences <P>` (a unit = one SRT cue, or a piece of a long cue): `[4]` is one unit, `[4, 6]` covers 4, 5 and 6. Shots must cover every unit once, in order. The shot starts just before its first unit and ends just before the next shot's. With short SRT cues (2-5 words each), one shot usually covers 2-4 units.
- A shot **without** `s` is silent. It inserts a pause of `hold` seconds (default 1.6) into the timeline. Use this only for chapter cards (`title`), at most one every 2-3 minutes. The voice is shifted, never cut.

## Cues: `at`

Anything that happens mid-shot has an `at`:
- a **word or short phrase** copied from the shot's own units (the SRT text): `"at": "ثروة"` fires when that word is spoken. Matching goes: exact (ignoring tashkeel and أ/إ/آ/ا, ة/ه, ى/ي), then without a leading و/ف/ب/ل/ال (`"فلوس"` finds `والفلوس`), then a prefix match. Pick a distinctive word, not a common one like `في` or `اللي`.
- a **fraction** of the shot: `"at": 0.5`.
- **seconds** after the shot start: `"at": "+1.2"`.

Use words wherever you can: that is what makes the picture land on the voice. `plan` warns when a word is not found. Inside a cue, word times are estimated from the voiced part of the cue, so they land close to the word (word-by-word SRTs are exact).

## Cast

Every character is an original round-head puppet. Real public figures use their ready role (`"role": "assad"`, `"saddam"`, `"saleh"`...: clothing and the features the role gives them) plus a name tag (`lower_third`).

| key | values |
|---|---|
| `skin` | `light`, `fair`, `tan`, `olive`, `brown`, `dark` or a hex colour |
| `outfit` | `suit`, `hoodie`, `tshirt`, `sweater`, `dress` |
| `color` | main clothing colour (hex) |
| `shirt`, `tie` | suit shirt and tie colours; `"tie": "none"` for an open collar; `bowtie: true` |
| `hair` | `short`, `slick`, `bun`, `long`, `curly`, `bald`, `none` |
| `hair_col` | hex |
| `glasses`, `moustache`, `beard` | true/false |
| `hat` | `fedora`, `cap` (with `hat_col`) |

Give every main character a distinct silhouette and colour (hair shape plus outfit colour), so they read at a glance in wide shots. 2-4 recurring characters is the sweet spot. Kids use `"s": 0.75-0.85` in `chars`.

## Characters inside a shot (`chars`, `who`)

```json
{"id": "victor", "x": 1000, "s": 1.0, "face": -0.7, "emotion": "smug", "pose": "present",
 "talk": true, "enter": "left", "beats": [{"at": "باعه", "pose": "celebrate", "emotion": "excited"}]}
```
- `x` is the feet position (0-1920), `s` the scale (1 = wide shot), `face` runs from -1 (looking left) to 1 (looking right).
- **emotion**: `neutral calm happy smile smug shocked nervous sad angry thinking excited tired confident worried embarrassed greedy`. Sweat drops and sparkles come with the emotion.
- **pose**: `idle present present_left explain think pockets celebrate shrug point hips hold tiphat wave arms_crossed facepalm stressed push`.
- **beats** change pose, emotion or face on a cue, with a snap-and-overshoot plus squash. Two or three beats per shot keep characters alive. Beats can also sit at shot level with `"who"`.
- **talk**: `true` makes the mouth follow the voiceover during the shot's units; a list of unit numbers limits it to those. Use it for dialogue lines and for a character "telling" the story to camera. Narration over a character usually looks better without it.
- `enter` / `exit`: `left` or `right` walks the character in or out. `walk: [x0, x1]` walks across the whole shot.
- Characters always idle-bob, blink and squash on cuts. You don't need to animate that.

## Shared fields (any shot)

| field | what it does |
|---|---|
| `labels` | `[{"text": "ثروة!", "at": "ثروة", "color": "lime", "x": 1420, "y": 330, "size": 120, "font": "marker"}]`: hand-lettered pop-in words (Marhey; `"font": "marker"` = Lalezar, bolder). Colours: `lime cream red gold sky pink white green orange` or hex. Positions default to the empty side of frame. Up to 3 per shot, 1-4 words each. |
| `stamp` | `{"text": "اتباع", "at": "باعه", "x": .., "y": .., "color": "red", "size": 130}`: rubber stamp slam with camera shake and a thud. At most one per shot. |
| `tag` | `"باريس · 1925"`: location/time tag, lower left, on the first shot in a new place or era. |
| `lower_third` | `{"name": "فيكتور لوستيج", "sub": "نصّاب محترف", "at": "لوستيج"}`: name card, the first time a person appears. |
| `props` | `[{"icon": "moneybag", "x": 1500, "y": 760, "s": 0.6, "at": "الكاش"}]`: world props that pop in (icons below). |
| `bubble` | `{"who": "sam", "text": "طب لو...؟", "icon": "bulb", "at": "فكرة", "thought": true}`: a thought or speech bubble. |
| `time` | `night` (default, moody), `dusk`, `day`. |
| `cam` | `{"zoom": [1.0, 1.12], "focus": [[960, 545], [1100, 500]]}`: override the default slow push-in. Avoid `rot` on world shots: a rotated full-frame draw is about 3x slower to render (table shots drift-rotate only the papers, which is cheap). |
| `whip` | `true`/`false`: force or stop a whip-pan out of this shot. By default whips happen only on a change of place between world shots. |
| `sfx` | `[{"name": "ding", "at": "فكرة"}]`: extra sounds: `pop thud whoosh tick shutter scribble boom ding paper step sting`. |
| `polaroid` | `{"at": "مرتين", "who": "victor", "caption": "باعه... مرتين."}`: the ending. Camera flash, frame freezes into a tilted polaroid, red ring around the character, handwritten payoff. Put it on the last shot, cued 1-2 s before the end. |

## Shot kinds

### `wide`: a set with full-body characters
`set`: `office` (`era`: `modern`/`old`, `wall`, `calendar: "مايو 1925"`: first word on the red strip, the rest big), `home` (living room, `wall`), `street` (`shop: "كافيه"`, `awning`), `board`, `void`.
`wall` colours: `green blue plum teal sand grey cream brick`. 1-3 characters (default positions spread out). `dialogue` is an alias.

### `closeup`: one character, big, over the blurred set
`who`, `side` (`left`/`right`), `set`, `time`, `emotion`, `pose`, `beats`, `talk`, `bubble`, `labels` (they go on the open side). Use it for reactions, a line of dialogue, the "you" moments, and after big claims.

### `walk`: a character walks across a set (default `street`)
`chars` with no `x`; they walk from left to right unless you give `walk: [x0, x1]`. Footsteps come automatically. Use it for transitions in time ("بعد شهر"), journeys and endings.

### `skyline`: establishing city shot
`time`, `tag`. Use it for the first shot in a city or a time jump.

### `crowd`: many small people
`count` (9-30), `emotion`, `highlight` (cast id, ringed at `at`), `set` (`void` default, or `street`). Use it for "ملايين الناس", "أغلب الناس", "الكل".

### `table`: top-down desk with documents sliding in
`items` (1-3): `{"type": "newspaper", "title": "الأهرام اليومي", "text": "خبر عاجل", "ring_at": "كلمة", "at": "كلمة", "stamp": {"text": "مزيف", "at": "كلمة"}}`.
Types: `newspaper`, `letter` (`title`, `text`), `contract`, `receipt` (`rows: [["إيجار", "$1,200"], ...]`, `text` = total; item on the right, price on the left), `photo` (`text` caption), `cash` (`text`), `phone` (`messages: ["...", "..."]`, Arabic messages are right-aligned). `hand`: cast id whose sleeve pushes the first item. This is the best shot for evidence, documents, bank balances and messages.

### `map`: dotted route between places
`places: [{"name": "باريس", "x": 520, "y": 640}, {"name": "فيينا"}]` (positions auto-spread if omitted), `vehicle`: `train plane ship car`, `at` starts the route.

### `chart`: chalkboard or whiteboard chart
`board`: `chalk`/`white`. `chart`: `{"type": "bar" | "line", "values": [..], "labels": [..], "title": "..", "unit": "$", "suffix": "%", "highlight": 1, "trend": "down", "show_values": true, "at": "كلمة"}`. Labels and title in Arabic; bars run left to right in the order given.. `who` adds a presenter pointing at it. Use real numbers or no numbers (`show_values: false`). Never invent data.

### `counter`: a big number counting up
`value: {"from": 0, "to": 244000, "prefix": "$", "suffix": "", "at": "كلمة", "short": false}`, `caption`, `icon` (left), `compare: {"text": "يعني إيجار 6 سنين", "icon": "house", "at": "كلمة"}`. Every big number in the script gets a counter or a label, ideally with an everyday comparison.

### `icon`: 1-3 big icons popping in on paper
`icons: [{"name": "bulb", "label": "الفكرة", "at": "فكرة"}]`, optional small `chars` (one character at the side). Icons: `bulb brain clock moneybag coins house trophy heart lock hourglass warning laptop gift book phone chart_up chart_down calendar (top, text) target car money marshmallow shopping (text)`. Icons that take text (`calendar`, `laptop`, `book`, `shopping`) take `text` and `top`.

### `list`: numbered point for listicles
`number`, `text` (2-6 words), `who`, `emotion`, `badge` colour. One per list item, then show the item with other kinds.

### `versus`: split screen, A vs B
`left` / `right`: `{"who": "rex", "title": "بيصرف كله", "emotion": "happy", "pose": "..", "at": "بيصرف"}`, `colors: ["#BFD9F2", "#F6C7B6"]`. This shot is the workhorse for psychology and self-improvement comparisons.

### `title`: black card with typed handwriting
Spoken (`s` given): the words type in with the voice (from the right), which suits punchlines like "وهنا بقى الغريب.". Silent (no `s`): a chapter card, with `text` plus `sub` (for example "الفصل التاني"). Typed in Aref Ruqaa handwriting. The music cuts out under it with a low boom.

## Pacing rules that make long videos watchable

- **Shot length:** 3-8 s (several short SRT units can share one shot). 3 min is about 30-40 shots, 5 min 50-65, 10 min 100-130, 15 min 150-190. If a unit runs longer than about 9 s, give it two beats or labels (or re-run `srt` with `--max-len 6`).
- **Never more than two of the same kind in a row.** Rotate world shots (wide, closeup, walk) with graphics (icon, counter, chart, table, versus, list).
- **Every number on screen.** Use a counter, chart or label for each figure.
- **A reaction closeup after every big claim or twist.**
- **Re-hook moments** (spoken titles, stamps, versus) every 60-90 s.
- **Chapters:** a silent `title` card every 2-3 minutes in 10-15 min videos (3-6 in total), 1-2 in 5 min videos, 0-1 in 3 min videos.
- **Places:** `tag` the first shot in each new place or era. Give a `lower_third` the first time each person appears.
- **End** on a `polaroid` shot whose caption is the payoff line.


---

# Extended edition: more of everything

## Top-level story fields

| field | meaning |
|---|---|
| `lang` | `ar`, `en` or `auto` (default). Language of the engine's default texts and of the title typing direction. |
| `mood` | music: `mystery upbeat dramatic calm tense epic adventure sad action arabian ancient`. A shot with `"mood": "epic"` switches the music from that shot on (1.2 s crossfade). |
| `music_file` | your own music (`<P>/assets/music/song.mp3`), looped to length. |
| `captions` | `true` or `{"size": 46, "bottom": 78, "highlight": true, "second": "subs_en.srt"}`. Burned-in captions from the SRT with the spoken words highlighted; `second` adds a translated line from another SRT with the same timing (bilingual). Tags and lower thirds move up to stay clear. A shot can set `"no_captions": true`. |
| `grade` | a colour look for every shot (`warm cold sepia vintage bw noir dream neon faded`). |
| `grain` | 0-1 film grain on every shot. `letterbox`: `true` for cinema bars (`letterbox_h`: bar height). |

## Sets (`set`) and `time`

`desert mountains oasis sea forest ancient castle hall village souq cave space battlefield` and the originals. `time`: `night day dusk dawn`; outdoor sets default to `day`, `hall`/`cave`/`space` to `night`, `battlefield` to `dusk`. Set options go in the shot: `snow: true|false` and `lake: true` (mountains); `pyramids palms tent cactus rocks` (desert); `style: "egypt"|"greek"` (ancient); `ship`, `ship_x`, `dock`, `palms` (sea); `roofs` (castle); `crystals` (cave); `planet planet_xy` (space); `seed` (any). Any set works in `wide`, `scene`, `walk`, `closeup`, `crowd`.

## Cast additions

`outfit`: `thobe robe tunic cloak armor`. `bisht` (a hex colour: dark cloak over the thobe, with `trim`), `cape` (cloak colour), `metal` and `belt` (armor). `hat`: `ghutra` (white), `shemagh` (set `hat_col` white and `hat_band` red for the checked cloth), `turban`, `crown`, `helmet` (`plume: false` to drop the plume), `hood`, `safari`, `fez`, `kufi`, `headband`. `item` (right hand) and `item_l` (left hand): `sword spear staff torch scroll shield flag book lantern bow cup map key telescope dagger` (`shield`/`flag` colour keys set their colour). Example: `{"skin": "tan", "outfit": "thobe", "color": "#EFE8D6", "hat": "shemagh", "hat_col": "#F6F2E8", "hat_band": "#C8242C", "moustache": true, "hair": "none", "bisht": "#4A3A2A", "item": "staff"}`.

## New shot kinds

- **`scene`**: same as `wide`, defaults to a desert. `{"kind": "scene", "s": [4], "set": "oasis", "time": "dusk", "chars": [...]}`.
- **`caravan`**: camels cross the set. `count` (3), `riders` (cast ids placed on the first camels; the others carry cargo), `dir` (`right`|`left`), `speed` (px/s, 150), `gap` (430), `scale` (.85), `camel_col`. Set defaults to `desert`; works in any set (mountains, snow...). Footsteps and bells come with it.
- **`battle`**: two armies march in and clash at the `at` cue (default 45 % of the shot) with a horn, a clash sound, shake, dust and a flash. `count` per side (7), `colors` (two hex colours). Set defaults to `battlefield`.
- **`timeline`**: `events: [{"year": "1877", "label": "Named", "at": "word", "color": "red", "icon": "globe"}]`, `title`, `dir` (`rtl` default in Arabic videos, `ltr` otherwise). Up to about 6 events.
- **`quote`**: `text`, `author`, `sub` (role or source), `size`, `bg`, `color`. The words type in with the voice. Use only quotes you have checked and attribute them honestly ("proverb" when unsure).
- **`portrait`**: `who` (cast id), `name`, `dates`, `sub`, `wall` (hex), `backdrop` (hex). A framed bust with a name plate: the way to introduce a historical person (their ready role when there is one).
- **`image`**: `file` (from `<P>/assets/`), `caption`, `frame` (`polaroid`|`ink`|`none`), `zoom` (1.14), `pan` (`[1, 0]` drifts right), `fit` (`cover`|`contain`), `tilt`. The user's own maps, photos and scans.
- **`outro`**: silent or spoken end card: `text`, `lines: [...]`, `bg`, `color`, `"comment": true` (comment bubble), `"font": "bold"` (4.26: Lalezar, for documentaries). `title` takes `"font": "bold"` and `"type": 3.5` (seconds to type the text in) too. A silent one needs `hold` (seconds): text on screen after the voice ends.
- **`map`** `vehicle`: now also `camel` and `horse`. **`crowd`** `style`: `arab|ancient|medieval|modern`. **`table`** item types: `scroll`, `decree`, `treasure_map`, `tablet` (stone tablet), `coin` (`text` = what is stamped on it), `postcard` (`title`, `text`).
- **`icon`** names added: `camel horse falcon palm cactus tree pyramid tent mountain sun moon star fire campfire explosion lightning gem sword shield crown scroll compass ship castle dome treasure skull globe key rocket flag oil question check cross magnifier camera anchor balance book_open wheat dates drum handshake`.

## Atmosphere fields (any shot)

```json
{"weather": "sandstorm", "grade": "cold", "transition": "iris", "cam": {"move": "handheld"},
 "shake": [{"at": "فجأة"}], "flash": [{"at": "storm"}], "flashback": true, "mood": "epic", "ambience": ["wind", "fire"]}
```

- `weather`: `rain storm snow sandstorm fog dust embers fireflies leaves birds clouds smoke shooting_star`, or `{"type": "rain", "amount": 1.6}`. Drawn over the finished frame (not lit), so it also works on closeups and tables.
- `grade`, `flashback` (sepia + grain + heavier vignette), `grain`.
- `transition`: how this shot ends (`fade fade_white iris wipe flash glitch`, `transition_frames` = 12). `transition_in` fades a shot in. A transition replaces the automatic whip.
- `cam.move`: `push pull pan_left pan_right rise fall drift handheld dolly_zoom`, or the old `zoom`/`focus`.
- `shake` and `flash`: lists of `{"at": cue}`. Shake also plays a low rumble.
- `mood`: switch the music from this shot. `ambience`: a name, a list, or `"none"`; by default the bed follows the set, the time of day and the weather.
- `sfx` names (extra, on a cue): `sword clash horn hooves arrow explosion gong drum bell bells coins splash door cheer applause heartbeat typewriter wind_gust thunder fire_whoosh magic fanfare success error sand_step rumble flash glitch iris boing slide knock chop clock swoosh` plus `pop thud whoosh tick shutter scribble boom ding paper step sting`.

## Pacing additions for history and travel videos

- Change place or time of day every 2-3 shots; show the journey with `map`, `caravan` or `walk`, the danger with `weather` + `shake`, the people with `crowd`/`portrait`, the evidence with `table` or `image`, and the numbers with `counter`/`chart`/`timeline`.
- Use `flashback` or `grade: "vintage"` for the far past and a normal grade for "today"; `transition: "fade"` between eras.
- Mood arc: start calm or mysterious, `epic` for the conflict, `sad` or `calm` for the loss or lesson, `adventure` for the win.
- Keep `captions` on when the user wants a silent-friendly video (Shorts, Reels), off for a clean YouTube look.

## Professions pack (roles)

A cast entry can take `"role"` and it fills outfit, hat, item and colours. Any key you add yourself overrides the preset.
```json
"cast": { "cop": {"role": "police", "skin": "brown"}, "dr": {"role": "doctor", "color": "#DDEEF5"} }
```
Roles: police, agent (fbi), detective, judge, lawyer, guard, doctor, nurse, firefighter, paramedic, pilot, chef, farmer, worker, teacher, scientist, astronaut, journalist, reporter. Arabic words also work: شرطي، عميل، محقق، قاضي، محامي، حارس، طبيب، ممرضة، مسعف، طيار، طباخ، مزارع، عامل، معلم، عالم، رائد، صحفي، مراسل.

New outfits: police, guard, trench, judge, labcoat, scrubs, firefighter, hivis, pilot, chef, overalls, astro, press.
New hats: police_cap, chef, hardhat, fire_helmet, pilot_cap, straw, astro_helmet, nurse_cap, beret.
New hand items (`item` right hand, `item_l` left): badge, id_card, water_gun, notebook, magnifier, radio, stethoscope, camera, briefcase, gavel, clipboard, flashlight, pointer, microphone.

Uniforms are generic on purpose: no real logos, no agency marks. The badge is a plain gold shield; put any wording in a `tag` or caption of your own.

## Modern places (new sets)
`hospital  court  police_station  airport  kitchen  classroom  lab  newsroom  factory  construction  city_modern  city_old  city_gulf`
Use them as `"set"` in `scene`, `wide`, `dialogue`, `walk`... They all support `time` (day | dusk | night | dawn) and `text` (the sign wording; default is in the story language).
Indoor places default to day (lights on); `newsroom` defaults to night. All generic: no real logos, flags or agency marks.

## Real maps (`geomap`)
Real borders (Natural Earth 1:50m), real city coordinates, accurate for whatever the story needs. `"kind": "map"` switches to it automatically when the shot has `region`, `bbox`, `highlight`, or cities by name.
```json
{ "kind": "geomap", "s": [3], "region": "arabia", "style": "modern",
  "places": ["الرياض", "جدة", {"city": "Cairo", "at": "القاهرة"}, {"name": "My town", "lat": 24.5, "lon": 39.6, "label": "بلدتي"}],
  "route": true, "route_style": "dots", "vehicle": "camel",
  "highlight": ["Saudi Arabia", {"country": "Egypt", "color": "#4EC27A", "at": "مصر"}],
  "country_labels": "auto" }
```
- `region`: world, arabia, gulf, middle_east, mena, levant, egypt, north_africa, africa, east_africa, europe, mediterranean, iberia, turkey, central_asia, asia, silk_road, east_asia, india, southeast_asia, indian_ocean, north_america, usa, south_america, oceania. Or `bbox: [west, south, east, north]`. Leave both out and the map fits your places.
- `style`: modern (blue sea), paper (old parchment, good for history), dark, night. `projection`: mercator (default for regions), equal_earth (default for the world), equirect.
- Places: any of ~170 cities by English or Arabic name (`python3 -m engine catalog .`), or your own `lat` / `lon`. Place keys: `at`, `label`, `color`, `side` (up|down|left|right).
- `highlight`: countries by English or Arabic name; each can have `color` and `at`. `country_labels`: auto | true | false (names in the story language).
- `route`: false = markers only. `route_style`: dots | line | dash | sea. `vehicle`: camel horse ship plane car train. `bend` curves the route.
- **Journey across parts:** put the whole trip once at story level: `"journey": {"stops": ["Damascus", "Raqqa", "Cairo", "Kairouan", "Almunecar", "Cordoba"], "vehicle": "horse", "color": "#E8503A"}`. Then any geomap takes `"journey": {"upto": "Cairo"}` (or just `"journey": "Cairo"`).
  - The travelled part is already drawn, the new leg draws itself with the vehicle, and the rest is a faint dash (`"future": "hidden"` drops it).
  - `from` defaults to where the previous journey map stopped.
  - `view`: leg (default) | all | follow.
  - Other keys: `at`, `dur`, `vehicle`, `style`, `pad`, `back`.
  - In 9:16 the map uses the tall frame under the part card.
- **Historical map:** `"era": 755` hides today's borders, country names and cities. It keeps the coasts, rivers and your own places, and names the old regions: الشام، العراق، إفريقية، المغرب، الأندلس، بلاد الروم، بحر الروم…
  - `"realms"` colours the states of the time, clipped to the land, with a small key:
    - abbasid, umayyad, andalus, ifriqiya, maghreb, byzantium, franks, asturias.
    - Each can be a string or `{"realm", "color", "alpha", "at", "label_ar", "legend"}`.
  - `"regions": "auto" | false | [names]`. `"legend": false` hides the key.
  - The outlines are approximate (8th century). See docs/HISTORICAL_MAP_ar.md.
- Names for countries use the Natural Earth data; the engine takes no position on disputed borders. Check any border you care about on the output.

## Epic kit (4.17): riders, armies, banners, inserts, night search, year counter
- **Actor keys:**
  - `"ride": true | "#hex" | {"color", "gait": "gallop"|"walk"|"stand", "dust", "scale"}`: on horseback. With walk / enter / exit the horse gallops (hooves, dust).
  - `"banner": faction | "#hex"`: carries the side's flag.
- **Factions:** abbasid (black), umayyad (white), fihri, yemeni, berber, byzantine, franks.
  - `walled_city` `"banner"` takes a faction too.
- **Shot keys:**
  - `"battle"`: `{"left": {"faction", "riders", "foot", "charge"}, "right": ..., "charge_at", "clash_at", "rows", "dust"}`.
  - `"flags"`: `[{"faction", "x", "y", "h", "s", "raise_at", "text", "dir"}]`.
  - `"insert"`: one dict or a list.
    - Types: poster (`who`, `name`, `reward`, `title`), letter (`lines`, `write`, `seal_at`, `seal_text`), ring (`text` with `|` between lines), counter (`rows`: [{n, label, icon: rider|foot}]).
    - Common keys: `at`, `y`, `s`, `rot`.
  - `"meet"`: `{"a", "b", "at", "x", "emotion"}`. The two walk to each other and hug.
  - `"search"`: `{"torches", "from", "dark", "faction", "stop", "speed", "lights": [{x, y, r}]}`. Torch-bearers cross a dark frame.
  - `"year"`: 788, and `"no_year"`.
- **Story keys:**
  - `"years"`: `[{"at": unit | "12.5s", "year", "label", "suffix"}]`. A year counter at the top left that rolls to each new year with a tick.
  - `"year_card"`: `{suffix, size, color, bg}`.
- **Series roles:** abd_rahman_young, abd_rahman, abd_rahman_old, brother_teen, son_child, son_young, yusuf_fihri, ibn_habib, badr, young_wife, abbasid_soldier, umayyad_soldier, berber_warrior, yemeni_rider. Arabic names work too.
- See docs/EPIC_ar.md.
- **4.18:**
  - `"meet"` now ends in a real embrace, and a child is lifted.
  - `"duel"`: `{"a", "b", "at", "until", "winner", "beat", "a_shield", "b_shield"}`. Strikes and parries, sparks, the loser falls.
  - `"pursuit"`: `{"hero", "riders", "faction", "dir", "speed", "gain"}`. The hero rides `"ride": true`; the ground runs past.
  - `"pledge"`: `{"at", "rows", "per_row"}`. A seated crowd seen from behind raises its hands.
  - `"veil"`: `{"type": "silhouette", "sky"}` or `{"type": "blackout", "at", "dur", "text"}`.
  - `"approach"`: `{"faction", "riders", "side": "right"|"left", "at", "until", "s", "horizon", "near", "x"}`. Riders with tall banners grow from the horizon toward the actors (behind them); horn + hooves.
  - Geomap place `{"city", "flag": faction, "capture": faction, "capture_at": cue}`: a small flag over the city that flips to the new side at the cue (ring + drum). The name goes under the pin.
  - Modern war (4.20, docs/MODERN_WAR_ar.md): `"convoy": {"vehicles": ["tank","humvee"], "dir", "at", "until", "s", "gap"}`; `"vehicles": [{"type": "tank"|"humvee"|"recovery", "x", "move", "fire_at", "front"}]`; `"statue": {"who", "fall_at", "dir", "crowd", "chain", "vehicle"}`; `"hole": {"x", "ground", "found_at", "who", "depth", "vent", "marks": [{"text", "x", "at", "miss"}]}`; insert `{"type": "countdown", "from", "to", "unit", "dur", "note"}`; `"search": {"light": "flashlight", "role"}`; grade `nightvision`; roles saddam / bush / us_soldier / iraqi_soldier / uday / qusay / iraqi_man ...; hat `combat_helmet`.
  - Modern war II (4.21, docs/MODERN_WAR_ar.md): story `"dates": [{"at": unit|"12.5s", "date": "2003-03-20"|"2003-12"|"2006", "label"}]` (calendar, replaces `years`; shot `"date"` too, hide with `no_year` / `no_date`); `"skyline": {"city": "baghdad", "night", "arch", "domes", "palms", "y"}`; `"bombing": {"at", "until", "missiles", "tracers", "siren", "skyline", "blast"}`; `"firefight": {"left": {"role", "n"}, "right": {...}, "cover": "sandbags"|"wall", "at", "until", "s"}`; `"aircraft": [{"type": "jet", "at", "dur", "y", "n", "dir"}, {"type": "heli", "x", "y", "at", "until", "enter", "leave", "light"}]`; `"court": {"cage": id, "judge": id, "gavel_at", "room"}`; flags `"design": "usa"|"uk"|"iraq2003"|"iraq"`, vehicle / convoy `"flag"`; inserts `{"type": "news", "headline", "ticker", "who", "channel", "live"}`, `{"type": "cards", "cards": [{"who", "rank", "suit", "name"}], "hero", "title"}`, `{"type": "tally", "n", "title", "dur", "hit", "note"}`, `{"type": "board", "items": [{"who", "label"}], "dur", "title"}`; sfx gunfire gunshot aa jet helicopter air_raid missile gavel news card, ambience warzone city_night.
  - 4.22: `"podium": {"who": id, "flags": ["usa","usa"], "banner", "mics", "seal", "flashes", "backdrop", "color"}`; `"siege": {"x", "at", "until", "blasts": [cues], "soldiers", "role", "color", "s"}`; statue `"drape": "usa" | [{"design", "at"}]`; insert `{"type": "medical", "who", "caption", "rec"}`; places Dujail, Firdos Square.
  - 4.23 (Syria kit, engine/syria.py): vehicles `"type": "howitzer" | "pickup"` with `"fire_at": cue | [cues]` and `"fire_every": s`; `"shelling": {"at", "until", "n", "y", "night", "s", "seed"}`; aircraft `{"type": "cargo", "at", "dur", "y", "dir", "s", "lights_off_at", "color"}`; insert `{"type": "radar", "label", "off", "period", "title", "lost", "dur"}`; `"cellblock": {"open_at", "doors", "gap", "people", "light"}`; `"prison_gate": {"open_at", "dur", "light", "crowd"}`; `"skyline": {"city": "aleppo"|"hama"|"damascus"|"moscow", "night", "y", "s", "dx", "turn", "snow"}`; story `"day_count": {"from": "2024-11-27", "days": 12, "label"}`; `"verdict": {"x", "s", "portrait", "stamp", "stamp_at", "cage"}`; flag designs `syria`, `syria_rev`, `russia`, `iran`; factions `regime`, `opposition`, `russia`, `iran` (map pins fly the real flag); roles `assad hafez sharaa opp_fighter opp_fighter_b syr_soldier syr_officer iran_adviser ru_pilot detainee detainee_b sy_official judge_sy`; places Idlib, Ariha, Western Aleppo, Hama, Homs, Daraa, Latakia, Hmeimim, Saydnaya, Tartus, Qardaha, Deir ez-Zor, Raqqa.
  - 4.24 (engine/syria2.py, publish.py): flags `{"design", "swap_to", "swap_at", "on": "citadel"}`; geomap `"control": {"side", "base", "country", "km", "grow", "alpha", "base_alpha"}`, place `"km"`; `"spotlight": {"country"|"city"|"lon"+"lat", "at", "until", "r", "label"}`; `"sneak": {"from", "to", "at", "dur", "side"}`; `"boarding": {"who", "at", "takeoff_at", "night", "case", "sign", "flag", "lights_off_at", "s", "cs", "door_x", "color"}`; `"celebration": {"at", "n", "flag", "time", "confetti", "chip_y"}`; `"exec_office": {"x", "s", "flag", "portrait", "spin_at"}`; look keys `"neck"`, `"forehead"`; roles `assad assad_coat sharaa_suit asma asma_coat assad_son assad_daughter`; story `"subscribe": {"after": 9, "y": .6, "w": .6, "speed": 1.6, "auto": true, "clear": false, "file"}` (CLI `cut`; 4.24.1: the button is timed into a text-free gap per part, nothing moves for it unless `clear`), `"thumbs": {"title", "sub", "hero", "city", "flag", "parts", "pose", "night", "s"}` (CLI `thumbs`).
  - 4.25: story `"provinces": {"base", "start": {side: [gov ids]}, "events": [{"gov", "side", "date" | "at", "delay"}], "alpha", "names", "label_at"}`; geomap `"provinces": true | {"alpha", "names", "label_at"}` (replaces `control`). Gov ids: aleppo idlib hama homs latakia tartus damascus rif_dimashq daraa suwayda quneitra deir_ez_zor raqqa hasakah; sides regime / opposition / sdf.
  - 4.26 (Yemen): story `"provinces": {"country": "yemen", ...}` with sides houthi / government / stc / saleh / contested and gov ids hadramawt mahrah saada hajjah jawf hudaydah taiz lahij aden abyan shabwah marib sanaa raymah bayda amran dhale ibb mahwit dhamar sanaa_city; `"colors": {side: hex}` overrides; `"legend": {side: text}`.
  - 4.26 documentary: story `"chapters": [{"from": unit|"12.5s", "n": 0|1|..|"end", "title"}]`; shot `"chapter_card": {"n", "title", "dur"}`; story `"timeline": {"marks": [{"year", "label", "at"}], "always"}` + shot `"timeline": true`; shot `"fact": {"kind": "documented"|"claim"|"disputed", "at", "until", "text", "source"}` (or a list), `"source": "..."`; `"contrast": {"first": {"year", "title", "text", "who"}, "then": {"year", "title", "text", "doc"}, "at", "then_at"}`; `"alliance": {"a", "b", "at", "break_at", "label", "year", "break_label"}`; `"fuel": {"from", "to", "unit", "label", "at", "dur"}`; `"chart": {"title", "values", "labels", "at"}`; `"wallet": {"label", "at"}`; `"flashback": {"year", "label"}`; `"protest": {"banner", "signs", "n"}`; `"dialogue_hall": {"banner", "tables", "roles", "flag"}`; `"skyline": {"city": "sanaa"|"saada"|"aden", "gate", "gate_label"}`. CLI `python3 -m engine chapters <P>` → out/chapters.txt.
  - Set `open_sea` (time day | dawn | dusk | night | storm) with `"voyage": {"storm", "s", "x", "rock", "sail", "dir"}`. Actors stand on the deck and rock with it.
  - `"grade": "chronicle"`.
  - Music moods `lament` and `war`. A shot's `"mood"` switches the music there.

## Arrows, marks and signs (any shot)
```json
"arrows": [ {"type": "arrow", "from": [300, 300], "to": [700, 600], "bend": 0.25, "text": "هنا", "at": "word"},
            {"type": "circle", "x": 1300, "y": 600, "r": 120}, {"type": "stop", "x": 1650, "y": 250},
            {"type": "signpost", "x": 300, "y": 640, "texts": ["الرياض 400", "جدة 800"]} ]
```
Types: arrow, block_arrow, circle, underline, box, cross, check, star, exclaim, question, burst, heart, bolt, sparkle, number, pin, target, warning, no, stop, sign, signpost, flag, lens, cursor, compass. Common keys: `at`, `color` (red green blue yellow orange white black pink purple lime cyan gold or #hex), `s`, `rot`, `text`, `sfx`. They draw inside the camera, so they move with the shot. On a geomap, positions can be a city name: `"from": "Riyadh"`.


## Aspect ratio / الأبعاد (16:9 أفقي أو 9:16 عامودي)

Per project, same engine. In `story.json` top level: `"aspect": "9:16"` (or `"16:9"` default, `"1:1"`, `"4:5"`, `"vertical"`, `"square"`), or on the command line `--aspect 9:16`.
- `--res 1080` = short side: 9:16 -> 1080x1920, 16:9 -> 1920x1080. `--res 720` -> 720x1280 / 1280x720.
- Output file gets a suffix: `title_1080p_9x16.mp4`; 16:9 names are unchanged.
- Every shot kind re-lays itself out for narrow frames (actors packed and zoomed, versus = top/bottom, table = stacked, timeline = vertical, geomap fitted to a tall box, captions up to 3 lines).
- Optional per-shot overrides for narrow frames: `vx`, `vy` (positions), and marks/arrows are mapped automatically.
- Check with `python3 -m engine stills <project> --aspect 9:16 --res 720` before a full render.


## Roles v2 / شخصيات جاهزة (114 إضافية)

`"role": "حرامي"` (أو `thief`) في `cast` يعبّي الزي والقبعة والقناع والغرض تلقائياً. أي حقل تكتبه بنفسه يغلب على الـpreset.
- جريمة: حرامي/لص/سارق، سارق منازل، نشال، ملثم، لص مسلح، قاطع طريق، زعيم عصابة، مافيا، مجرم، سجين، محكوم، متهم، مهرب، محتال، هاكر، خاطف، قاتل مأجور، نينجا، قرصان، شرير، لص قديم.
- أمن وعسكر: سجان، جندي، قناص، كوماندوز، قوات خاصة، ضابط، جنرال، قائد، شرطي مرور، مباحث، حارس شخصي، جاسوس، حرس حدود، شريف، كاوبوي.
- تاريخ وخليج: ملك، ملكة، وزير، فارس، محارب، رامي، فايكنغ، شيخ، بدوي، خليجي، صقار، غواص، مقهوي، عازف عود، عالم دين، خليفة، تاجر، رجل قافلة، فرعون، روماني، مصارع، راهب، ساحر، مستكشف، قبطان، بحار، صياد.
- مهن: مهندس، بناء، ميكانيكي، عامل منجم، بستاني، عامل نظافة، توصيل، سائق، نادل، باريستا، خباز، جزار، بائع، صاحب محل، صيدلي، طبيب أسنان، جراح، بيطري، عالم مجنون، مواد خطرة، طالب، أستاذ، فنان، موسيقي، مغني، مصور، مذيع، سياسي، رئيس، مدير، محاسب، مبرمج، عجوز، متسول، مسافر، سائح، رياضي، حكم، مدرب.
- Face options (any cast): `mask` = bandit | balaclava | ninja | bandana | surgical | gas, `mask_col`, `eyepatch`, `sunglasses`, `scar`, `stubble`.
- New outfits: striped jumpsuit camo vest pinstripe apron hazmat uniform ninja hoodie2 jacket. New hats: beanie flat_cap top_hat cowboy tricorn peaked_cap bandana scrub_cap wizard headset. New items: ~45 (moneybag, cash, handcuffs, pistol, rifle, crowbar, baton, knife, falcon, dallah, laptop, ...). `python3 -m engine catalog .` lists all.

## Stage framing rules (after PRO 4.0)
- `angle` + a simple `cam.move` (push, pull, pan, drift, rise, fall, handheld) now combine: the angle frames the subject and the move is layered on top. Before, the move silently replaced the angle and the shot showed the whole set.
- A framed person keeps 12 % of the frame free above the hair (medium, side, rear, over-the-shoulder, high angle).
- `medium` also keeps in frame the front-layer props near the actor (the letter she points at, the bag he holds out).
- A shot with an `angle` and **no actors** frames a prop: `cam.who` or `"focus": "<prop id>"`, else the biggest prop. Props drawn over it (a lock on the door) widen the frame a little, but the subject always stays whole.
- Doors and beds are drawn at least person-sized (door `s` ≥ 2.8, bed ≥ 1.9 for actors at `s` 1). `plan` says when it enlarged one; `"free_scale": true` keeps the size you wrote (for a toy-sized icon on purpose).
- In the `home` set, furniture behind a back-layer door (bookshelf, window, sofa, lamp, plant) or a bed (sofa, lamp, plant) is left out instead of showing through.
- `lie` on a `bed` puts the head on the pillow and the back on the mattress.
- `plan` warns when one actor gets a new move while still walking (usually an `at` word that comes too early); the camera never jumps when an actor goes through a door.

## Joints and sitting (after PRO 4.0)
- Every leg is thigh + knee + shin + shoe; knees bend toward the side the character faces (inverse kinematics), arms bend at a real elbow. `"shoe": "#hex"` in a cast look sets the shoe colour.
- `sit` / `type` on a `chair` or `sofa` puts the hips on that furniture's real seat; the body lowers over 0.35 s. Seen from the side the thighs lie over the lap; seen from the front the knees show under the body. Long garments (thobe, robe, gown, coat...) end at the knees while seated.
- Chairs are drawn at least `s` 1.1 and a little wider, sofas at least 1.5, so the furniture shows around the round body (`"free_scale": true` keeps your size).
- `stand` after sitting: the body rises over 0.35 s, then steps 170 px off the seat toward where the character faces (`"dx": 120` changes the step, `"step": false` stays in place).

## Background depth and shading (4.5)
- `"bg_depth": 0.2` (story level or on any shot): how far the painted set is pushed back behind the characters (less contrast and saturation above the floor line, less in the front floor). `0` turns it off; `0.35` is strong. Night sets keep their darks. Graphic backdrops (`void`, `board`, `table`, `map`, `geomap`, `black`) are never touched.
- Characters get a hard head shadow on the chest, a hair shine and a contact shadow under the feet automatically. Set the environment variable `TS_FLAT=1` for the old flat look.

## Draft from the narration (4.7)
`python3 -m engine draft <P>` (or `ai <P>` when `timing.json` exists) writes a first `story.json`; the old file is kept as `story.before_draft.json` (`--force` overwrites).
Per unit, the first rule that fits wins:
| In the sentence | Shot |
|---|---|
| a list marker at the start (أولاً، ثانياً، أول خطوة، تاني خطوة، first, second) | `list` with that number |
| a number (digits, Arabic-Indic, %, $, مليون، ألف، دولار...) that is not a bare year | `counter`; if the number is said late, it starts with the sentence and `dur` makes it land on the number word |
| a country / city (real data) | `geomap`: country highlight, city zoom, or a route for two cities |
| بينما / أما / مقابل / whereas / versus in the middle | `versus`, titles cut from each half |
| a named person, then actions (walk, open the door...) | `stage` scene, events at `+sec` |
| الناس / الملايين / الجميع / most / everyone | `crowd` |
| money, time, brain, heart, house, idea, phone, danger, secret, goal, success... | `icon` labelled with the spoken word |
| a short question | spoken `title` card (at most every 45 s) |
| anything else | the host on a set, wide and closeup in turn, 1-2 key words as `labels`, a year as `tag`, a big claim as a `stamp` and a shocked closeup after it |
Plain units merge into 3-8 s shots; a place word keeps its set for a few shots, then the set rotates; the last shot is a world shot with a `polaroid`.

## Living idle motion (4.8)
Standing characters are never frozen: they blink at uneven gaps (sometimes a double blink, and once after a pose or emotion change), breathe (the chest rises; faster while talking), shift their weight from foot to foot with the feet planted, and glance aside now and then. Each character has its own rhythm, so a group never moves in step; crowds get the same. Walking, sitting and the stage actions keep their own motion.
Turn it off with `"idle": false` on the story, a shot, or one actor (`{"id": "host", "idle": false}`), or with `TS_IDLE=0` for a whole render; the frames are then exactly those of 4.7.

## Hands and gestures (4.9)
Hands take the shape of the gesture: a pointing finger on `point`, open palms on `present` / `explain` / `shrug`, palm out on `wave` / `stop`, fists on `celebrate`. A hand holding an `item` stays round.
New poses: `thumbs_up`, `count1` .. `count5` (fingers up), `stop`, `palms` (both palms open), `idea` (index up), `fist_pump`, `talk`.
- A character with pose `explain` or `talk` moves the hands while talking: a new gesture every 1-2 s, eased, never the same twice. In a narrated shot (no one lip-synced) the explaining host gestures with the voice. `"hands": false` on an actor keeps them still.
- A `list` card with `who` and no `pose` counts its `number` (1-5) on the host's fingers.
- `TS_HANDS=0` gives the 4.8 frames exactly (round hands, still arms).

## Set variations (4.10)
Every set has 6 looks (variants 0-5). 0 is the classic look; the others change the wall and floor colours (indoor sets: repainted from the picture, every shade and shadow kept, thin lines and writing left alone), the set's own knobs where it has them (window / building seeds, the shop awning, where the ship / plane / tent stand), and give a light warm or cool tone.
- Nothing written: the variant comes from the story `title`, so each video gets its own look, and the same set looks the same in every shot of that video.
- `"variant": 3` on the story: every set of the video in look 3. `"variant": 0`: the classic look.
- `"variant": 2` on a shot: that shot only (a second, different office in the same video).
- An explicit `wall` on a shot is kept. `TS_SETVAR=0` gives the classic look everywhere (4.9 frames exactly).
- Outdoor sets change less (tone, awning, ship / plane / tent position, building seeds): their colours carry the time of day.

## Shorts from the long video (4.11)
`python3 -m engine shorts <P>` picks the 3 best 30-60 s moments of the finished long video and renders each upright (9:16) to `P/out/shorts/short_N.mp4`.
- A moment starts at a shot's start and ends at a shot's end. It scores for a hook in its first sentence (question, number, "imagine", "the strange thing", a superlative; not "and / but / this"), for pictures per minute (counters, maps, versus, charts, acted scenes, numbers), for ending on a full sentence or on the video's own ending, and for a length near 45 s. The best that do not overlap win.
- Each short is its own project in `P/shorts/short_N/` (voice cut, timing from 0, the same cast, sets and set look, chapter cards left out, `subs.srt` to upload with it, `short.json` with why it was picked). Edit its `story.json` and run `shorts <P> --only N` to render it again.
- Captions: `"captions": {"mode": "keywords"}` shows only the 1-3 key words of each sentence (the spoken number first), small, popping in as they are said, in the caption band (other texts keep clear of it). It also works on a long video.
- Options: `--n 3`, `--min 30`, `--max 60`, `--res 720` (faster), `--plan` (build the projects only, to check with `plan` / `stills`).
- In the phone frame, labels with no `y` of their own now go above the heads (or on the bodies when there is no room), never on a face.

## Work recipes (4.12)
A work pose puts a table in front of the character, and the hands really do the job on it while the things on the table change:

| pose | what happens | set that suits it |
|---|---|---|
| `mix_chem` (also `chem`, `experiment`) | picks up the flask, pours into the beaker (it fills and turns purple), stirs with a glass rod (bubbles grow), the reaction: green glow, sparkle, lifts the beaker | `lab` |
| `cook` | chops a carrot (slices pile up), drops them in the pot, stirs (steam grows), tastes from the ladle | `kitchen` |
| `fix` (also `repair`, `build`) | takes the wrench, turns the bolt (sparks, gears), the lamp lights up, raises the wrench | `factory`, `warehouse`, `construction` |
| `write` | takes the pen, writes line after line (page after page; right-to-left in Arabic), holds the page up with a check mark | `office`, `home`, `classroom` |

```json
"chars": [{"id": "host", "pose": "mix_chem", "result_at": "اكتشف"}],
"cam": {"zoom": [1.3, 1.65], "focus": [[900, 700], [900, 790]]}
```
- `result_at`: the word (or `"+2.5"`) where the result lands (the flash, the steam, the lamp, the finished page). Default: once the steps are done, about 60% into the shot. It can also go on the shot.
- `result: "fail"`: it goes wrong (black smoke and soot on the face; the pot catches fire; the machine sparks; the page gets crumpled and thrown).
- The steps squeeze to fit a short shot, and the working step loops until the result. The face is `focus` while working, then `happy` / `proud` / `shocked`, unless the actor has an `emotion` of its own. Sounds come with it (pour, chop, the result).
- It works in the stage engine and in 9:16 too. Best in a wide shot with a push-in (above).
- The draft does it by itself when a sentence says someone works at something: a verb (يطبخ / يصلح / يكتب / يخلط / cook / fix / write / mix), or "يصنع / يسوي / يجرب / makes" with a noun (مواد كيماوية / مختبر / آلة / رسالة / chemicals / machine / letter). Words like "انفجر / احترق / فشل / exploded" make it fail. "فجأة / اكتشف / نجح / اشتغلت / suddenly" give the result its word.
- `TS_WORK=0` turns it off (old frames).

## Prison-break kit (4.13)
**Sets**
- `cell`: inside a cell (cot, sink, toilet, shelf, the vent under the sink). `"vent": "grille" | "hole" | "cardboard" | "none"`. Use `"none"` with a `dig` pose, which draws its own vent. Put the digger at x 1242.
- `catwalk`: the dark service corridor behind the cells (pipes, cell backs, a ladder at x 1380-1480).
- `alcatraz`: the island at night. `"view": "island"` (from the water) or `"shore"` (on the rocks).

**Shot keys**
- `"searchlight": true` (or `{"aim": 165, "sweep": 28, "speed": .55}`): the beacon beam sweeps.
- `"bars": true` (or `{"gap": 170, "rails": [150, 980]}`): cell bars in front of everything.
- `"dummy": [{"x": 470, "y": 700, "s": 1, "who": "<cast id>", "fall_at": "<word>"}]`: the fake sleeper. A blanket hump with a plaster head (the look of `who`); with `fall_at` the head rolls off onto the floor, with sound.

**Actor keys**
- `"beam": true` (or `{"aim": 12}`): the guard's flashlight beam.
- `"climb": [y_from, y_to]`: goes up over the shot (with `"pose": "climb"`).
- `"work"`: recipe options.

**Recipes**
- `dig`: the grille comes off, the spoon scrapes, the hole grows, crumbs pile up. `"result": "hide"` puts a cardboard grille back; `"fail"` snaps the spoon.
- `fake_head`: shape, paint, face, hair, then hold it up. It copies the maker, or `"work": {"skin", "hair"}`.
- `make_raft`: glue three raincoats, then pump it up. `"fail"`: it leaks flat.
- `paddle`: in the raft on the water. It has no result. For several people, give the first `"work": {"raft_w": 820}` and the others `"work": {"raft": false, "phase": .8}`.

**Moves**
- `sneak`
- `crawl` (side-on, hands and knees; move it with `"walk"`)
- `climb`

**Roles:** `inmate` (light blue shirt) and `prisoner` (stripes).

**Sounds:** `scrape`, `pump`, `hiss`, `foghorn`; ambience is picked by set.

**Map places:** `Alcatraz`, `Angel Island`.

**Draft:** يحفرون → dig, سووا رؤوس → fake_head, سووا ... طوف → make_raft, يجدفون → paddle.

See docs/PRISON_ar.md.


## Series parts and escape scenes (4.14)
**Parts (one long video you cut yourself)**
- `"parts": [{"from": 0, "top": "الجزء الأول", "title": "..."}, {"from": 14, "top": "الجزء الثاني", "title": "..."}]` at story level. `from` is the first sentence unit of the part (or `"24.2s"`).
- A card in the top-right corner (black, dark-yellow text, two lines) stays for the whole part. `"part_card": {"size": 38, "bg": "#000000", "color": "#C9A227"}` changes the look; `"no_part_card": true` hides it on one shot.
- Each part starts on a hard cut (no whip), so the video cuts cleanly. In 9:16 the tag moves under the card, the name card (lower third) goes low, the labels keep clear of it.
- `final` writes `out/cuts.txt` (start, end, length of each part); `python3 -m engine parts <P>` prints it.

**New shot keys**
- `"coats": {"n": [2, 12], "x": 1250, "y": 1000, "s": 1, "at": "<word>"}`: a raincoat pile that grows over the shot.
- `"debris": {"x": 960, "y": 780, "s": 1, "items": ["raft", "paddle", "bag"]}`: pieces floating on the water.
- `"search_boats": [{"from": -300, "to": 1500, "y": 690, "s": .75}]`: patrol boats with blinking lights and searchlights; a siren plays (`"siren": false` to mute).
- `"dummy"` takes `"land"` and `"roll"` (local units, default 60 / 150): where the fallen head lands and how far it rolls.
- `cam` `"world": true`: in a narrow frame, `focus` looks at the set itself (for a shot with no actors, for example the vent in the wall).
- `cell` with `"time": "morning"` (or `dawn`): a small barred window and a warm shaft of sun.

**New recipe:** `stuck` (also `stuck_vent`): both hands pull and shake a vent grille that is cemented in; then lets go, sad (Allen West).

**End card:** `outro` takes `"comment": true`: a big comment bubble with typing dots ("اكتب رأيك بالتعليقات").

See docs/SERIES_ar.md.

## Journey kit: the river (4.15)
- Set `river`: a river seen from the side, with a bank on each side (palms, reeds) and hills far off. Options: `"x0"` / `"x1"` (where the water starts and ends, default 600 / 1320) and `"time"`. People on a bank stand on it (floor 780). In narrow frames the actors keep their x (the banks matter); the camera frames them instead.
- Pose `swim`: front crawl. The water in front hides the body (slightly see-through), with rings and splashes. Move with `"walk"`; he faces the way he swims, so reverse the walk to swim back. The y is automatic. Give a second swimmer `"work": {"phase": .5}` and keep 250+ between swimmers.
- Ambience: water and birds.
- Sets `landing` (the beach at al-Munakkab; `"boat": true`), `walled_city` (Andalusian walls, towers, horseshoe-arch gate, minaret; `"gate": "open"|"closed"`, `"banner": "#hex"`), `mosque` (red-and-white horseshoe arches, golden mihrab; `"mihrab": false`) and `berber_camp` (striped tents, the Atlas, a fire pit at x 760). Their main features sit in the middle third so they read in 9:16.
- Shot keys `"sail": {"from", "to", "y", "s"}` (a lateen-sail boat comes in) and `"fire": true | {"x", "y", "s"}` (a camp fire burns).
See docs/JOURNEY_ar.md.
