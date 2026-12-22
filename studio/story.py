"""Load and validate a story spec (stories/<id>.yaml). Schema: docs/ANIMATION_PIPELINE.md §4."""
import os

import yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class StoryError(ValueError):
    pass


# House style → asset version (docs/CHARACTER_DESIGN_GUIDELINES.md §1).
STYLE_VERSION = {"mysore_flat": 1, "painted_cel": 2, "ramayana_epic": 3}   # ramayana_epic: user reference sheet 2026-12-17


def asset_dir(kind, aid, story=None):
    """assets/<kind>/<aid>/v<N> for a story: the version pinned in the cast
    (`rig: jaya/v1`), else the story's house style, else the newest on disk. A published
    episode must keep rendering with the art it was made with."""
    root = os.path.join(BASE_DIR, "assets", kind, aid)
    have = sorted(int(n[1:]) for n in os.listdir(root) if n[:1] == "v" and n[1:].isdigit())
    want = None
    if story:
        pin = ((story.get("cast") or {}).get(aid) or {}).get("rig") if kind == "characters" else None
        if pin and "/v" in pin:
            want = int(pin.rsplit("/v", 1)[1])
        elif story.get("style") in STYLE_VERSION:
            want = STYLE_VERSION[story["style"]]
    if want is None:
        want = have[-1]
    if want not in have:
        raise StoryError(f"{kind}/{aid} has no v{want} (have {have})")
    return os.path.join(root, f"v{want}")


def for_lang(story, lang):
    """The spec as rendered in one language. `lang_style: {te: painted_cel}` renders that
    language in another house style: its cast pins move to that style's version, so a
    published language keeps its art while a later one gets the new rigs."""
    style = (story.get("lang_style") or {}).get(lang)
    if not style:
        return story
    import copy
    st = copy.deepcopy(story)
    st["style"] = style
    v = STYLE_VERSION[style]
    for c in st["cast"].values():
        if c.get("rig") and "/v" in c["rig"]:
            c["rig"] = f"{c['rig'].rsplit('/v', 1)[0]}/v{v}"
    return st


def load(path):
    with open(path, encoding="utf-8") as f:
        story = yaml.safe_load(f)
    problems = validate(story)
    if problems:
        raise StoryError("story spec problems:\n  - " + "\n  - ".join(problems))
    return story


def validate(story):
    p = []
    for key in ("id", "title", "sources", "scenes", "languages", "cast"):
        if not story.get(key):
            p.append(f"missing `{key}`")
    if p:
        return p
    for lang, style in (story.get("lang_style") or {}).items():
        if style not in STYLE_VERSION:
            p.append(f"lang_style {lang}: unknown style `{style}`")
    ids = [s.get("id") for s in story["scenes"]]
    if len(ids) != len(set(ids)):
        p.append("duplicate scene ids")
    for s in story["scenes"]:
        for i, line in enumerate(s.get("lines", [])):
            if line.get("speaker") not in story["cast"]:
                p.append(f"{s['id']} line {i}: speaker `{line.get('speaker')}` not in cast")
            for lang in story["languages"]:
                if not (line.get(lang) or "").strip():
                    p.append(f"{s['id']} line {i}: no `{lang}` text")
    return p


def lines(story, lang):
    """Every spoken line in order: (line_id, scene, line)."""
    for s in story["scenes"]:
        for i, line in enumerate(s.get("lines", [])):
            yield f"{s['id']}_{i}", s, line
