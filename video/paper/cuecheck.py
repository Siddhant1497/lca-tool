#!/usr/bin/env python3
"""Check every episode's timing cues the way the engine matches them (case-insensitive, first occurrence wins).

  python3 video/paper/cuecheck.py            # all playlist episodes (p1_1 ... p6_6)

Reports: a scene that starts before the previous one, a scene whose cue first matches the wrong paragraph
(when scenes map 1:1 to paragraphs), an item cue that is first spoken only after its scene has ended,
and cues that are not in the narration at all.
"""
import glob
import json
import os
import re

EP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "episodes")


def para_of(narr, phrase):
    p = phrase.lower()
    return next((i for i, n in enumerate(narr) if p in n.lower()), None)


def check(path):
    d = json.load(open(path, encoding="utf-8"))
    narr, sc, issues = d["narration"], d["spec"]["scenes"], []
    starts = [0] + [para_of(narr, s["at"]) if isinstance(s.get("at"), str) else None for s in sc[1:]]
    prev = -1
    for i, st in enumerate(starts):
        if st is None:
            continue
        if st < prev:
            issues.append(f"scene {i} cue '{sc[i]['at']}' first matches paragraph {st}, before the previous scene")
        elif len(sc) == len(narr) and st != i:
            issues.append(f"scene {i} cue '{sc[i]['at']}' first matches paragraph {st}, expected {i}")
        prev = max(prev, st)
    for i, s in enumerate(sc):
        hi = next((x for x in starts[i + 1:] if x is not None), len(narr) - 1)
        cues = []
        for it in s["items"]:
            for k in ("at", "landAt"):
                v = it.get(k)
                v = v[0] if isinstance(v, list) else v
                if isinstance(v, str):
                    cues.append(v)
            cues += [r["at"] for r in it.get("rows", []) if isinstance(r.get("at"), str)]
        for c in cues:
            pa = para_of(narr, c)
            if pa is None:
                issues.append(f"cue '{c}' is not in the narration")
            elif pa > hi:
                issues.append(f"scene {i}: cue '{c}' is first spoken in paragraph {pa}, after the scene ends")
    return issues


files = sorted(glob.glob(os.path.join(EP, "p[1-6]_*.json")), key=lambda f: [int(x) for x in re.findall(r"\d+", os.path.basename(f))])
bad = 0
for f in files:
    issues = check(f)
    if issues:
        bad += 1
        print(os.path.basename(f), *issues, sep="\n   ")
print(f"{len(files)} episodes checked, {bad} with cue problems")
