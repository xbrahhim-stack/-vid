"""Storyboard draft from the narration (engine/draft.py). Run: python3 -m tests.test_draft
1. unit classification: number -> counter (years are not counters), place -> geomap, first/second -> list, whereas -> versus, crowd, concept -> icon
2. a full draft on a made-up timing: every unit covered once and in order, every cue a word of its own shot, a polaroid ending,
   never three shots of the same kind in a row
3. the draft of examples/arabic-marshmallow (real SRT) passes the same checks"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import draft as D, story_ai as SA

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def kind(text): return D.classify(dict(text=text), dict(sa=dict(cast={}, last=None)))[0]


check("number -> counter", kind("The price of oil rose by 300%.") == "counter")
check("money unit", D.find_number("It spent 40 million dollars on it") == dict(to=40, prefix="$", suffix=" million", at="40"))
check("arabic digits", (D.find_number("خسر ٢٥ مليون في يوم") or {}).get("to") == 25)
check("a bare year is not a counter", D.find_number("In 1971 they left") is None and D.find_year("In 1971 they left") == "1971")
check("country -> geomap", kind("In 1971 a small company in Japan made a decision.") == "geomap")
check("first -> list", kind("First, the engineers moved to a new office.") == "list")
check("whereas -> versus", kind("The old team worked slowly whereas the new team shipped every week.") == "versus")
check("crowd word -> crowd", kind("Most people thought they were crazy.") == "crowd")
check("concept -> icon", kind("Time and patience changed everything.") == "icon")
check("arabic step -> list", kind("تاني خطوة: خلي التحويل أوتوماتيك من أول يوم في الشهر.") == "list")
check("arabic concept -> icon", kind("والفلوس دي كلها راحت") == "icon")


def fake_timing(texts):
    t = 0; S = []
    for i, x in enumerate(texts):
        ws = x.split(); d = .32 * len(ws) + .6; step = d / len(ws)
        S.append(dict(i=i, text=x, start=round(t, 2), end=round(t + d, 2), words=[dict(w=w, t=round(t + k * step, 2)) for k, w in enumerate(ws)])); t += d + .2
    return dict(sentences=S, duration=t)


def word_ok(shot_text, at):
    if not isinstance(at, str) or at.startswith("+"): return True
    n = SA.norm(at.strip(D.PUNCT)); return any(SA.norm(w.strip(D.PUNCT)).endswith(n) or n in SA.norm(w) for w in shot_text.split())


def audit(name, timing, story):
    U = timing["sentences"]; shots = story["shots"]; cov = []
    for s in shots: cov += list(range(s["s"][0], s["s"][-1] + 1))
    check(name + ": every unit once, in order", cov == list(range(len(U))), f"{len(shots)} shots")
    bad = []
    for s in shots:
        txt = " ".join(U[i]["text"] for i in range(s["s"][0], s["s"][-1] + 1))
        for at in re.findall(r'"at": ("[^"]*"|[0-9.]+)', json.dumps(s, ensure_ascii=False)):
            v = json.loads(at)
            if not word_ok(txt, v): bad.append(v)
    check(name + ": every cue is a word of its own shot", not bad, str(bad[:4]))
    check(name + ": polaroid ending on a world shot", "polaroid" in shots[-1] and shots[-1]["kind"] in ("wide", "closeup"))
    ks = [s["kind"] for s in shots]
    check(name + ": never three of a kind in a row", not any(ks[i] == ks[i + 1] == ks[i + 2] for i in range(len(ks) - 2)), " ".join(ks))


T = fake_timing(["In 1971 a small company in Japan made a strange decision.", "It spent 40 million dollars on one idea.",
                 "First, the engineers moved from Tokyo to Paris.", "The price of oil rose by 300%.", "Most people thought they were crazy.",
                 "The old team worked slowly whereas the new team shipped every week.", "Was it worth it?", "Time and patience changed everything.",
                 "Today the company is worth 12 billion dollars.", "The man opened the door and walked in.", "And it all started with one small notebook."])
st, notes = D.build(T)
audit("english", T, st)
check("english: kinds are varied", len({s["kind"] for s in st["shots"]}) >= 6, str(sorted({s["kind"] for s in st["shots"]})))
check("english: no number invented", all(s["value"]["to"] in (40, 300, 12) for s in st["shots"] if s["kind"] == "counter"))

ex = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples", "arabic-marshmallow", "subs.srt")
from engine.timing import parse_srt
try:
    subs = parse_srt(ex)
    U = [dict(i=k, text=x, start=a, end=b, words=[]) for k, (a, b, x) in enumerate(subs)]
    T2 = dict(sentences=U, duration=U[-1]["end"]); st2, _ = D.build(T2)
    audit("marshmallow", T2, st2)
except (ImportError, AttributeError, KeyError) as e:
    check("marshmallow srt read", False, repr(e))

print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
