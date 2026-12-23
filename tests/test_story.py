import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from story_scripts import STORIES, CHARACTERS, VOICES, youtube_metadata

def test_14_stories_8_scenes():
    assert len(STORIES) == 14
    for s in STORIES:
        assert 7 <= len(s["scenes"]) <= 9, s["title"]
        assert s["moral"] and s["title"]

def test_scenes_complete():
    for s in STORIES:
        speakers = {sc["speaker"] for sc in s["scenes"]}
        assert "dogesh" in speakers, s["title"]
        for sc in s["scenes"]:
            assert sc["speaker"] in CHARACTERS and sc["speaker"] in VOICES
            assert sc["dialogue_hi"] and sc["caption"] and sc["visual"]

def test_metadata():
    t, d, tags = youtube_metadata()
    assert len(t) <= 100 and "#Shorts" in t and tags

def test_prompt_lock_and_duration():
    from story_scripts import scene_prompt, planned_total_seconds, hook_text
    for s in STORIES:
        assert 58 <= planned_total_seconds(s) <= 60, (s["title"], planned_total_seconds(s))
        assert hook_text(s)
        for i, sc in enumerate(s["scenes"]):
            p = scene_prompt(sc, i)
            assert "NOT human" in p or "no humans" in p
            assert "no watermark" in p and "chai dukaan" in p
    dogesh_prompt = scene_prompt(STORIES[0]["scenes"][3], 3)
    assert "white suit" in dogesh_prompt and "gold chain" in dogesh_prompt

def test_thumbnail(tmp_path=None):
    import tempfile
    from make_thumbnail import make_thumbnail, hook_words, TW, TH
    from PIL import Image
    for s in STORIES:
        assert 1 <= len(hook_words(s).split()) <= 4
    out = os.path.join(tempfile.mkdtemp(), "thumb.jpg")
    make_thumbnail(STORIES[0], None, out)  # fallback bg, no image
    im = Image.open(out)
    assert im.size == (TW, TH) == (1280, 720) and os.path.getsize(out) > 5000
