"""PRO 3.0 CHARACTER CONTINUITY ENGINE.
A character bible keeps identity (id, head, face, skin, hair, beard, build, age, accessories) fixed for the whole film. Only the wardrobe (outfit / colour / hat / item)
may change, and only through an explicit event (`outfit`) or a `wardrobe` list in the cast entry. Identity keys given in a per-shot override are reported and ignored.
    check(story) -> list of warnings            bible(story) -> {id: identity dict}"""
IDENTITY = ("skin", "hair", "hair_col", "beard", "moustache", "build", "age", "nose", "face_shape", "lashes", "freckles", "glasses", "head", "eyes", "brow", "mouth_style", "wrinkles")
WARDROBE = ("outfit", "color", "color2", "hat", "hat_col", "item", "role", "backpack", "scarf", "necklace", "shoes", "pants")


def cast_from_looks(looks): return {k: dict(v) for k, v in looks.items()}


def bible(story):
    return {cid: {k: v for k, v in look.items() if k in IDENTITY} for cid, look in story.get("cast", {}).items()}


def check(story):
    warns = []; ids = set(story.get("cast", {}))
    for i, sh in enumerate(story.get("shots", [])):
        for a in sh.get("actors", []):
            if a.get("id") not in ids and not str(a.get("id", "")).startswith("@"): warns.append(f"shot {i}: actor '{a.get('id')}' is not in the cast")
            for k in IDENTITY:
                if k in a and story["cast"].get(a.get("id"), {}).get(k) != a[k]: warns.append(f"shot {i}: actor '{a.get('id')}' overrides identity '{k}' (identity stays fixed; use the cast entry)")
        for e in sh.get("events", []):
            if e.get("do") == "outfit":
                for k in e:
                    if k in IDENTITY: warns.append(f"shot {i}: outfit event for '{e.get('who')}' tries to change identity '{k}' (ignored)")
    return warns


def strip_identity(d): return {k: v for k, v in d.items() if k not in IDENTITY}
