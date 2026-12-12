"""Load and validate a story spec (stories/<id>.yaml). Schema: docs/ANIMATION_PIPELINE.md §4."""
import os

import yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class StoryError(ValueError):
    pass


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
