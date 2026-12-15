# Example: The Silk Road (English, bilingual captions)

A 1-minute English video with Arabic as a second caption line (`captions.second` = `subs_ar.srt`): caravan in snow, map with a camel, `portrait`, icons, table (coin, scroll, postcard), `image` (assets/old_map.jpg, a generated placeholder map), souq crowd, sandstorm + shake + flash + cold grade, `mood` switches (adventure -> epic -> calm), a `quote`, a dawn sea polaroid and an `outro`. The proverb is traditionally attributed to Lao Tzu; check any fact before publishing a real video.

```
python3 scripts/make_test_voice.py examples/silk-road-en/subs.srt examples/silk-road-en/voice.wav   # placeholder voice, or record your own
python3 -m engine all examples/silk-road-en
```
