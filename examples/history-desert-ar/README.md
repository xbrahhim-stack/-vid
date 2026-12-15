# مثال: طريق البخور (Arabic history example)

A 1:15 Arabic history video built with the extended toolkit: caravans with riders, a map with a camel, a journey timeline, an oasis, a village crowd (`style: arab`), a sandstorm with shake, a mountain pass with fog, a battle, a table with a scroll, coin and treasure map, flashback grading, a `fade`/`iris` transition, burned-in captions, `mood: arabian` (Hijaz scale, oud, ney, darbuka) and a polaroid ending. All facts are general and illustrative (the Incense Route existed; dates in the voiceover are approximate): check them before publishing a real video.

```
mkdir -p ~/trickat-videos/incense && cp examples/history-desert-ar/* ~/trickat-videos/incense/
# add voice.mp3 (a recording of subs.srt)  -> then:
python3 -m engine all ~/trickat-videos/incense
```
No voiceover is included. To test without one: `python3 scripts/make_test_voice.py subs.srt voice.wav` makes a speech-like placeholder voice.
