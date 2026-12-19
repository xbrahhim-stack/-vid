"""PRO 4.24: publishing helpers.

  python3 -m engine cut <P> [--video F] [--subscribe F]
      cut the finished film (P/out/*.mp4, the newest) into one MP4 per part -> P/out/parts/<title>_الجزء_N.mp4;
      with story "subscribe" (or --subscribe) the transparent subscribe button (MOV ProRes 4444 / WebM with alpha) is laid in every
      part at "after" seconds, in the band the engine kept free ("y", "w"). The button's own sound is not used.
  python3 -m engine thumbs <P>
      one thumbnail per part from story "thumbs" -> P/out/thumbs/<title>_الجزء_N.png (1080x1920; everything important inside the
      3:4 crop of the profile grid). Keys: title, sub, hero (cast id or role), city (aleppo|hama|damascus|moscow), flag (a design or
      a side), parts (default: the story's parts), pose ("cross" | "down" | "point")."""
import glob
import json
import math
import os
import subprocess


def _story(P): return json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))


def _timeline(P):
    from .timeline import Timeline
    return Timeline(_story(P), json.load(open(os.path.join(P, "timing.json"), encoding="utf-8")))


def _alpha_bbox(src, dur):
    """The box the button's visible pixels ever cover (16 sampled frames)."""
    import tempfile
    from PIL import Image
    import numpy as np
    box = None
    with tempfile.TemporaryDirectory() as d:
        for i in range(16):
            f = os.path.join(d, f"{i}.png"); tt = dur * (i + .5) / 16
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", src, "-frames:v", "1", "-pix_fmt", "rgba", f], check=False)
            if not os.path.exists(f): continue
            a = np.array(Image.open(f).convert("RGBA"))[..., 3] > 10; ys, xs = a.any(1).nonzero()[0], a.any(0).nonzero()[0]
            if not len(xs): continue
            b = (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1); box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    return box


def _probe(f, what):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", what, "-of", "csv=p=0", f], capture_output=True, text=True)
    return r.stdout.strip().split("\n")[0]


def _busy(P, band):
    """4.24.1: [(t0, t1)] when some text (shot label, stamp, bubble, title card, typo text) crosses the band (y0, y1) of the
    phone frame (1080 high). Built from the shots themselves, without rendering."""
    from . import render as R, shots as SH
    R.setup(P); tl = R._G["tl"]; y0, y1 = band; out = []
    for sh in tl.shots:
        try: shot = SH.build(sh, tl, R._G["cast"], R._G["env"])
        except Exception: continue
        sp_ = shot.spec; t0, t1 = shot.t0, shot.t1
        if sp_.get("kind") == "title" or sp_.get("texts"): out.append((t0, t1)); continue
        try: z, fx, fy = shot.camera(.5)[:3]
        except Exception: z, fy = 1.0, 540
        try: shot._narrow_slots()
        except Exception: pass
        items = [(L, L.get("size", 120), L.get("t", t0)) for L in (shot.labels or [])]
        if shot.stamp: items.append((shot.stamp, shot.stamp.get("size", 130), shot.stamp.get("t", t0)))
        for L, size, ts in items:
            sz = size * .8; sy = (L.get("y", 640) - fy) * z + 540
            if sy + sz * .3 > y0 - 12 and sy - sz * .9 < y1 + 12: out.append((max(t0, ts - .2), t1))
        b = sp_.get("bubble")
        if b: out.append((shot.cue(b.get("at"), .1), t1))
    return out


def _pick(s0, s1, D, pref, busy, lo=4.0):
    """The start in [s0+lo, s1-D-.5] whose window [a, a+D] overlaps text least; ties -> nearest to s0+pref."""
    best = None; a = s0 + lo
    while a <= s1 - D - .5:
        ov = sum(max(0.0, min(a + D, b1) - max(a, b0)) for b0, b1 in busy)
        k = (round(ov, 2), abs(a - (s0 + pref)))
        if best is None or k < best[0]: best = (k, a)
        a += .1
    return (best[1] - s0, best[0][0]) if best else (min(pref, max(0.0, s1 - s0 - D - .5)), None)


def cut(P, video=None, button=None):
    from . import series, syria2 as SY2
    st = _story(P); tl = _timeline(P)
    if not video:
        vids = sorted(glob.glob(os.path.join(P, "out", "*.mp4")), key=os.path.getmtime)
        if not vids: raise SystemExit("no finished film in P/out (run final first, or pass --video)")
        video = vids[-1]
    cfg = SY2.subscribe_cfg(tl) or ({} if button else None)
    if cfg is not None and button: cfg = dict(cfg, file=button)
    btn = None
    if cfg is not None and cfg.get("file"):
        btn = cfg["file"] if os.path.isabs(cfg["file"]) else os.path.join(P, cfg["file"])
        if not os.path.exists(btn): print(f"WARNING: subscribe button not found: {btn} (parts are cut without it)"); btn = None
    if cfg is not None and btn is None and not cfg.get("file"):
        for f in ("subscribe.mov", "subscribe.webm"):
            if os.path.exists(os.path.join(P, f)): btn = os.path.join(P, f); break
    W_, H_ = [int(x) for x in _probe(video, "stream=width,height").split(",")]
    spans = series.spans(tl) if st.get("parts") else [(0.0, tl.duration, {})]
    out = os.path.join(P, "out", "parts"); os.makedirs(out, exist_ok=True)
    name = (st.get("thumbs") or {}).get("title") or st.get("title", "film")
    flt = None
    if btn:
        cfg = SY2.subscribe_cfg(tl) or dict(after=9.0, y=.6, w=.6, aspect=.32, speed=1.6)
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", btn], capture_output=True, text=True)
        bd = float(r.stdout.strip() or 7.2); bb = _alpha_bbox(btn, bd); spd = float(cfg.get("speed", 1.6)); D = bd / spd
        bw = int(W_ * float(cfg["w"])) // 2 * 2
        crop = f"crop={bb[2] - bb[0]}:{bb[3] - bb[1]}:{bb[0]}:{bb[1]}," if bb else ""
        bh1080 = (bw * ((bb[3] - bb[1]) / (bb[2] - bb[0]) if bb else float(cfg["aspect"]))) * 1080 / H_
        cy = 1080 * float(cfg["y"]); busy = _busy(P, (cy - bh1080 / 2, cy + bh1080 / 2)) if cfg.get("auto", True) else []
        def flt_for(after):
            return (f"[1:v]{crop}scale={bw}:-2,format=rgba,setpts=(PTS-STARTPTS)/{spd:.3f}+{after:.3f}/TB[b];"
                    f"[0:v][b]overlay=x=(W-w)/2:y=H*{float(cfg['y']):.3f}-h/2:eof_action=pass:format=auto[v]")
        flt = True
    made = []
    for i, (t0, t1, p) in enumerate(spans):
        t1 = min(t1, tl.duration)
        if t1 - t0 < .5: continue
        dst = os.path.join(out, f"{name}_الجزء_{i + 1}.mp4" if st.get("parts") else f"{name}.mp4")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", video]; note = ""
        if flt:
            after, ov = _pick(t0, t1, D, float(cfg["after"]), busy) if busy or cfg.get("auto", True) else (float(cfg["after"]), None)
            note = f"  button {after:.1f}s -> {after + D:.1f}s" + (f" (text under it {ov:.1f}s)" if ov else "")
            cmd += ["-i", btn, "-filter_complex", flt_for(after), "-map", "[v]", "-map", "0:a?"]
        else: cmd += ["-map", "0:v", "-map", "0:a?"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst]
        subprocess.run(cmd, check=True); made.append(dst); print(f"part {i + 1}: {t0:.2f} -> {t1:.2f}{note}  {dst}")
    return made


# ------------------------------------------------------------------ thumbnails
def thumbs_wide(P):
    """4.26: one 1280x720 thumbnail for a horizontal episode: the hero large on the right over a dim skyline and flag, the title
    in gold on the left (two lines at most), a white sub line, an optional red badge. Keys as thumbs, plus "badge"."""
    import skia
    from . import kit, syria as SY, syria2 as SY2, modern2 as MW2
    from .kit import text_w, label, fp, make_look, draw_char, wrap
    st = _story(P); o = st.get("thumbs") or {}
    title = o.get("title") or st.get("title", ""); sub = o.get("sub", ""); badge = o.get("badge")
    W, H = 1280, 720; k = W / 1920; NUMF = kit._face("Lalezar-Regular.ttf", "Lalezar-Regular.ttf", ar_scale=.98)
    cast = {kk: make_look(v) for kk, v in (st.get("cast") or {}).items()}
    hero = o.get("hero", "abdulmalik"); look = cast.get(hero) or make_look({"role": hero})

    class _S:
        vz = 1.0; info = {"floor": 1010}; night = False; actors = []; cast = {}; spec = {}
        def vmap(self, x): return x
    s_ = skia.Surface(W, H); c = s_.getCanvas(); c.save(); c.scale(k, k)
    night = bool(o.get("night", True))
    cols = [skia.Color(10, 10, 16), skia.Color(36, 26, 30), skia.Color(120, 50, 36), skia.Color(20, 12, 10)] if not night else [skia.Color(6, 8, 16), skia.Color(16, 20, 36), skia.Color(54, 40, 52), skia.Color(10, 8, 10)]
    c.drawRect(skia.Rect(0, 0, 1920, 1080), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1080)], cols, [0, .45, .8, 1])))
    if o.get("flag"):
        des = SY2.design_of(o["flag"]); m = 12; fw, fh, top, x = 900, 560, 120, 1000
        pt = [(x + fw * i / m, top + math.sin(1.3 - i * .55) * 24 * (i / m)) for i in range(m + 1)]
        pb = [(x + fw * i / m, top + fh + math.sin(1.6 - i * .55) * 24 * (i / m)) for i in range(m + 1)]
        c.saveLayerAlpha(None, 70); MW2.flag_cloth(c, des, pt, pb, 2.0); c.restore()
    city = o.get("city")
    if city in SY.SKY_CITIES: SY.city_skyline(c, _S(), {"city": city, "y": 900, "s": .8, "night": night, "gate_label": False}, 0)
    c.drawRect(skia.Rect(0, 900, 1920, 1080), fp('#0C0A0A'))
    c.drawCircle(1440, 560, 520, skia.Paint(Shader=skia.GradientShader.MakeRadial((1440, 560), 520, [skia.Color(255, 200, 120, 90), skia.Color(255, 200, 120, 0)]), AntiAlias=True))
    sc = float(o.get("s", 1.75)); arms = {"cross": ('cross', 'cross'), "down": ('down', 'down'), "point": ('down', 'point')}.get(o.get("pose", "cross"), ('cross', 'cross'))
    draw_char(c, 1440, 300 + 520 * sc, sc, look, face=-.15, eyes='dot', mouth='flat', brow=-.5, arms=arms, light=1)
    c.drawRect(skia.Rect(0, 0, 1100, 1080), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (1100, 0)], [skia.Color(6, 6, 8, 235), skia.Color(6, 6, 8, 0)])))
    c.restore()
    ts = int(o.get("title_size", 118)); lines = wrap(title, ts, 700, NUMF)
    while len(lines) > 2 and ts > 70: ts -= 6; lines = wrap(title, ts, 700, NUMF)
    y = 250 - (len(lines) - 1) * ts * .55
    for i, ln in enumerate(lines): label(c, ln, 720, y + i * ts * 1.12, ts, (236, 190, 76), font=NUMF, align='right', stroke=12, stroke_col=(6, 6, 8))
    y += (len(lines) - 1) * ts * 1.12 + ts * .9
    if sub: label(c, sub, 720, y, kit.fit_size(sub, 50, 680), (242, 236, 222), font=NUMF, align='right', stroke=8, stroke_col=(6, 6, 8)); y += 80
    if badge:
        fs = 52; tw = text_w(badge, fs, NUMF); x1 = 720; hh = 44; y += 30
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x1 - tw - 60, y - hh, x1, y + hh), hh, hh), skia.Paint(Color=skia.Color(0xD8, 0x30, 0x2A), AntiAlias=True))
        label(c, badge, x1 - 30, y + fs * .36, fs, (255, 255, 255), font=NUMF, align='right')
    out = os.path.join(P, "out", "thumbs"); os.makedirs(out, exist_ok=True); f = os.path.join(out, f"{title}_16x9.png")
    s_.makeImageSnapshot().save(f, skia.kPNG); print(f); return [f]


def thumbs(P):
    import skia
    from . import kit, syria as SY
    from .kit import text_w, label, fp, sp, linear, radial, make_look, draw_char
    st = _story(P); o = st.get("thumbs") or {}
    if (o.get("aspect") or st.get("aspect")) == "16:9": return thumbs_wide(P)
    title = o.get("title") or st.get("title", ""); sub = o.get("sub", ""); n = int(o.get("parts") or len(st.get("parts") or []) or 1)
    W, H = 1080, 1920; Kx = W / 607.5; NUMF = kit._face("Lalezar-Regular.ttf", "Lalezar-Regular.ttf", ar_scale=.98)
    cast = {k: make_look(v) for k, v in (st.get("cast") or {}).items()}
    hero = o.get("hero", "assad"); look = cast.get(hero) or make_look({"role": hero})

    class _S:   # the bits of a shot the skyline drawing reads
        vz = 1.0; info = {"floor": 1010}; night = False; actors = []; cast = {}; spec = {}
        def vmap(self, x): return x

    def bg(c):
        X0 = 960 - 303.75
        c.save(); c.scale(Kx, Kx); c.translate(-X0, 0)
        night = bool(o.get("night", False))
        cols = [skia.Color(14, 12, 20), skia.Color(60, 30, 26), skia.Color(170, 70, 40), skia.Color(30, 16, 12)] if not night else [skia.Color(6, 8, 18), skia.Color(16, 22, 44), skia.Color(40, 48, 80), skia.Color(8, 8, 14)]
        c.drawRect(skia.Rect(0, 0, 1920, 1080), sp(linear(0, 0, 0, 1080, cols, [0, .4, .74, 1])))
        c.drawCircle(960, 690, 300, sp(radial(960, 690, 300, [skia.Color(255, 210, 140, 200), skia.Color(255, 190, 110, 0)])))
        des = None
        if o.get("flag"):
            from . import syria2 as SY2, modern2 as MW2
            des = SY2.design_of(o["flag"])
        if des:   # a big faint flag behind him
            m = 12; fw, fh, top, x = 560, 360, 330, 960 - 280
            pt = [(x + fw * i / m, top + math.sin(1.3 - i * .55) * 18 * (i / m)) for i in range(m + 1)]
            pb = [(x + fw * i / m, top + fh + math.sin(1.6 - i * .55) * 18 * (i / m)) for i in range(m + 1)]
            c.saveLayerAlpha(None, 110); MW2.flag_cloth(c, des, pt, pb, 1.4); c.restore()
        city = o.get("city")
        if city in SY.SKY_CITIES: SY.city_skyline(c, _S(), {"city": city, "y": 860, "s": .62, "night": night, "snow": city == "moscow"}, 0)
        c.drawRect(skia.Rect(0, 860, 1920, 1080), fp('#140C08'))
        s = float(o.get("s", 1.2)); arms = {"cross": ('cross', 'cross'), "down": ('down', 'down'), "point": ('down', 'point')}.get(o.get("pose", "cross"), ('cross', 'cross'))
        draw_char(c, 960, 800 + 419 * s, s, look, face=.12, eyes='dot', mouth='flat', brow=-.4, arms=arms, light=-1)
        c.restore()

    out = os.path.join(P, "out", "thumbs"); os.makedirs(out, exist_ok=True); made = []
    for i in range(1, n + 1):
        s_ = skia.Surface(W, H); c = s_.getCanvas(); bg(c)
        c.drawRect(skia.Rect(0, 0, W, 680), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 250), (0, 680)], [skia.Color(8, 6, 6, 245), skia.Color(8, 6, 6, 0)])))
        c.drawRect(skia.Rect(0, H - 520, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, H - 520), (0, H)], [skia.Color(8, 6, 6, 0), skia.Color(8, 6, 6, 250)])))
        label(c, title, W / 2, 400, kit.fit_size(title, 150, W - 80), (232, 184, 74), align='center', stroke=14, stroke_col=(8, 6, 6))
        if sub: label(c, sub, W / 2, 505, kit.fit_size(sub, 64, W - 100), (240, 234, 220), align='center', stroke=9, stroke_col=(8, 6, 6), font=NUMF)
        txt = f"الجزء {i}"; fs = 118; tw = text_w(txt, fs, NUMF); cy = 690; hw = tw / 2 + 70; hh = 82
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - hw - 10, cy - hh - 10, W / 2 + hw + 10, cy + hh + 10), hh + 10, hh + 10), skia.Paint(Color=skia.Color(8, 6, 6), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - hw, cy - hh, W / 2 + hw, cy + hh), hh, hh), skia.Paint(Color=skia.Color(0xD8, 0x30, 0x2A), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - hw + 10, cy - hh + 10, W / 2 + hw - 10, cy + hh - 10), hh - 10, hh - 10), skia.Paint(Color=skia.Color(255, 255, 255, 90), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5))
        label(c, txt, W / 2, cy + 42, fs, (255, 255, 255), font=NUMF, align='center')
        f = os.path.join(out, f"{title}_الجزء_{i}.png"); s_.makeImageSnapshot().save(f, skia.kPNG); made.append(f)
    print("\n".join(made)); return made
