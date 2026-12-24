#!/usr/bin/env python3
"""Dogesh machine v2: daily episode plan + fail-closed render gate.

Style lock (Alex, 2026-12-23/24): realistic AI animal characters in human
clothes acting out a Hindi moral/entertainment story, ~60s vertical.
Dogesh face/look SAME every video; side characters, place and script NEW
every day. One speaker per scene; only the speaker's mouth moves.
No captions, no watermark.

Honest limit: GitHub Actions alone cannot render realistic acting animals.
That needs a video-generation provider. This module builds the complete
episode package (script, scene prompts with face lock, meta) and the gate
in check_render_ready() refuses to render/upload a substitute style
(photo scenes / flat 2D) when no provider key is configured.
"""
from __future__ import annotations

import datetime
import json
import os
import sys

DOGESH_LOCK = (
    "Dogesh, a golden-brown dog with the exact same face in every scene: "
    "cream blazer, dark sunglasses, gold chain, red collar with a small bell, "
    "standing upright like a human hero"
)
CATCHPHRASE = "Dogesh hai, to tension khatam!"

# place, side characters, problem, moral — rotates daily, never repeats
# the same combination two days in a row.
EPISODES = [
    ("village hospital", "a big elephant patient and a cat nurse",
     "the elephant is scared of one small injection",
     "Darr ko dost bana lo"),
    ("railway station", "a baby goat and an old monkey porter",
     "the goat loses its ticket before the train leaves",
     "Sach bolne se raasta milta hai"),
    ("village school", "a shy rabbit student and a strict buffalo teacher",
     "the rabbit is scared to speak in class",
     "Bolne ki himmat hi pehli jeet hai"),
    ("sabzi mandi", "a poor mouse vendor and a greedy crow",
     "the crow takes vegetables without paying",
     "Mehnat ka paisa hi izzat hai"),
    ("bus stand", "a blind old tortoise and a young fox conductor",
     "nobody helps the tortoise board the bus",
     "Madad karne wala hi asli hero hai"),
    ("chai dukaan", "a hungry puppy and a kind goat chaiwala",
     "the puppy has no money for food",
     "Bhooke ko khilana sabse badi pooja hai"),
    ("cricket ground", "a small squirrel player and a proud bull captain",
     "the captain never lets the squirrel bat",
     "Chhota khiladi bhi match jeeta sakta hai"),
    ("post office", "an old hen and a lazy donkey postman",
     "the hen's letter to her son is never delivered",
     "Waada nibhana hi bharosa hai"),
    ("mela fairground", "a lost kitten and a magician parrot",
     "the kitten cannot find its mother in the crowd",
     "Ghabrana nahi, sochna seekho"),
    ("river ghat", "a fisherman cat and a drowning duckling",
     "the duckling falls into deep water",
     "Waqt par madad hi zindagi hai"),
]


def episode_for(day: datetime.date) -> dict:
    place, side, problem, moral = EPISODES[day.toordinal() % len(EPISODES)]
    scenes = [
        {"speaker": "side", "action": f"Hook (0-2s): at the {place}, {problem}."},
        {"speaker": "dogesh", "action": f"Dogesh enters, sees the problem, says: {CATCHPHRASE}"},
        {"speaker": "side", "action": "Side character explains the trouble, worried."},
        {"speaker": "dogesh", "action": "Dogesh solves it with a clever, kind idea."},
        {"speaker": "side", "action": "Everyone laughs, problem solved, thank Dogesh."},
        {"speaker": "dogesh", "action": f"Dogesh to camera, moral: {moral}."},
    ]
    prompts = [
        (f"Photorealistic 3D-cartoon style vertical 9:16 video scene, "
         f"{DOGESH_LOCK}; also {side}; place: {place}. {s['action']} "
         f"Only the {s['speaker']} character speaks and its mouth moves; "
         f"others react with mouths closed. Hindi dialogue, no captions, "
         f"no text, no watermark.")
        for s in scenes
    ]
    return {
        "date": day.isoformat(), "place": place, "side_characters": side,
        "problem": problem, "moral": moral, "catchphrase": CATCHPHRASE,
        "dogesh_lock": DOGESH_LOCK, "scenes": scenes, "scene_prompts": prompts,
        "title": f"😱 {place.title()} Mein Hungama! Dogesh Bhai Ne Kya Kiya? | Hindi Kahani #Shorts",
        "description": (f"{problem.capitalize()}. {CATCHPHRASE}\n"
                        f"Seekh: {moral}.\n#DogeshBhai #HindiKahani #MoralStory\n"
                        f"AI-generated entertainment video."),
        "tags": ["dogesh bhai", "hindi kahani", "moral story", "animal story", "shorts"],
        "pinned_comment": f"Aapko kya lagta hai? {moral} — comment karo! 🐶",
    }


def check_render_ready(env: dict | None = None) -> tuple[bool, str]:
    """Fail closed: no video provider key -> no render, no substitute upload."""
    env = os.environ if env is None else env
    if not env.get("VIDEO_GEN_API_KEY"):
        return False, ("VIDEO_GEN_API_KEY nei: realistic acting-animal video "
                       "GitHub runner nije banate pare na. Photo-scene ba flat "
                       "2D substitute upload hobe na (Alex reject koreche).")
    return True, "provider key ache, render cholte pare"


if __name__ == "__main__":
    ep = episode_for(datetime.date.today())
    print(json.dumps(ep, ensure_ascii=False, indent=2))
    ok, why = check_render_ready()
    print(f"RENDER GATE: {'OK' if ok else 'BLOCKED'} — {why}", file=sys.stderr)
    sys.exit(0 if ok else 2)
